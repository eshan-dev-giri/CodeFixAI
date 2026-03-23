from fastapi import FastAPI, APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import jwt
import bcrypt
import uuid
import asyncio
import time
from pathlib import Path
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timezone, timedelta
from groq import Groq

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# ─── MongoDB ───
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# ─── JWT Config ───
JWT_SECRET = os.environ['JWT_SECRET']
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 72

# ─── Groq AI Config ───
# Get your FREE API key at: https://console.groq.com → API Keys → Create
GROQ_API_KEY = os.environ.get('GROQ_API_KEY', '')
groq_client = Groq(api_key=GROQ_API_KEY)

# Best free Groq model for code generation & debugging
# Alternatives: "llama-3.1-8b-instant" (faster), "mixtral-8x7b-32768" (longer context)
GROQ_MODEL = "llama-3.3-70b-versatile"

# ─── Security ───
security = HTTPBearer(auto_error=False)

async def require_auth(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if credentials is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return credentials

app = FastAPI()
api_router = APIRouter(prefix="/api")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ─── Pydantic Models ───

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class GenerateCodeRequest(BaseModel):
    prompt: str
    language: Optional[str] = "any"

class DebugErrorRequest(BaseModel):
    error_message: str
    code_context: Optional[str] = ""

class HistoryItem(BaseModel):
    id: str
    type: str
    prompt: str
    response: str
    language: Optional[str] = None
    created_at: str

class HistoryResponse(BaseModel):
    items: List[HistoryItem]
    total: int

class ConversationCreateRequest(BaseModel):
    type: str  # "generate" or "debug"
    prompt: str
    language: Optional[str] = "any"
    code_context: Optional[str] = ""

class ConversationMessageRequest(BaseModel):
    content: str

class SettingsUpdateRequest(BaseModel):
    name: Optional[str] = None
    default_language: Optional[str] = None
    editor_font_size: Optional[int] = None

# ─── Auth Helpers ───

def create_token(user_id: str, email: str) -> str:
    payload = {
        "user_id": user_id,
        "email": email,
        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS),
        "iat": datetime.now(timezone.utc)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(require_auth)):
    try:
        payload = jwt.decode(
            credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM]
        )
        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
        user = await db.users.find_one({"id": user_id}, {"_id": 0})
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# ─── Auth Routes ───

@api_router.post("/auth/register")
async def register(req: RegisterRequest):
    existing = await db.users.find_one({"email": req.email}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed = bcrypt.hashpw(req.password.encode('utf-8'), bcrypt.gensalt())
    user_id = str(uuid.uuid4())
    user_doc = {
        "id": user_id,
        "name": req.name,
        "email": req.email,
        "password": hashed.decode('utf-8'),
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.users.insert_one(user_doc)
    token = create_token(user_id, req.email)
    return {"token": token, "user": {"id": user_id, "name": req.name, "email": req.email}}

@api_router.post("/auth/login")
async def login(req: LoginRequest):
    user = await db.users.find_one({"email": req.email}, {"_id": 0})
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not bcrypt.checkpw(req.password.encode('utf-8'), user['password'].encode('utf-8')):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_token(user['id'], user['email'])
    return {"token": token, "user": {"id": user['id'], "name": user['name'], "email": user['email']}}

@api_router.get("/auth/me")
async def get_me(user=Depends(get_current_user)):
    return {"id": user['id'], "name": user['name'], "email": user['email']}

# ─── AI Core — Groq with Retry Logic ───

def _sync_call_groq(system_message: str, messages: list) -> str:
    """
    Synchronous Groq API call with retry logic.
    Always called via asyncio.to_thread() — never call directly from async code.

    messages format: [{"role": "user"/"assistant", "content": "..."}]

    Error handling:
      - 429 rate limit  → retry up to 3 times with 30s delay
      - Invalid API key → raise with setup guidance
      - Any other error → raise with details
    """
    max_retries = 3
    retry_delay = 30  # Groq rate limit resets quickly

    # Prepend system message
    full_messages = [{"role": "system", "content": system_message}] + messages

    for attempt in range(max_retries):
        try:
            response = groq_client.chat.completions.create(
                model=GROQ_MODEL,
                messages=full_messages,
                temperature=0.7,
                max_tokens=4096,
            )
            return response.choices[0].message.content

        except Exception as e:
            error_str = str(e)

            # ── Rate limit (429) ─────────────────────────────────────────────
            if "429" in error_str or "rate_limit" in error_str.lower() or "rate limit" in error_str.lower():
                if attempt < max_retries - 1:
                    logger.warning(
                        f"Groq rate limit hit (attempt {attempt + 1}/{max_retries}). "
                        f"Retrying in {retry_delay}s..."
                    )
                    time.sleep(retry_delay)
                    continue
                else:
                    logger.error("Groq rate limit: all retries exhausted.")
                    raise HTTPException(
                        status_code=429,
                        detail=(
                            "AI service is temporarily rate-limited. "
                            "Please wait about 30 seconds and try again."
                        )
                    )

            # ── Invalid / missing API key ─────────────────────────────────────
            elif (
                "401" in error_str
                or "invalid_api_key" in error_str.lower()
                or "authentication" in error_str.lower()
            ):
                logger.error("Groq API key is invalid or missing.")
                raise HTTPException(
                    status_code=500,
                    detail=(
                        "Invalid Groq API key. Please check that GROQ_API_KEY is correctly "
                        "set in your .env file. Get a free key at https://console.groq.com"
                    )
                )

            # ── Model not found ───────────────────────────────────────────────
            elif "model_not_found" in error_str.lower() or "404" in error_str:
                logger.error(f"Groq model '{GROQ_MODEL}' not found.")
                raise HTTPException(
                    status_code=500,
                    detail=(
                        f"Groq model '{GROQ_MODEL}' is not available. "
                        "Try changing GROQ_MODEL to 'llama-3.1-8b-instant' in server.py."
                    )
                )

            # ── Any other unexpected error ────────────────────────────────────
            else:
                logger.error(f"Groq unexpected error: {error_str}")
                raise HTTPException(
                    status_code=500,
                    detail=f"AI service error: {error_str}"
                )

    raise HTTPException(status_code=500, detail="AI service failed after all retries.")


async def call_groq(system_message: str, user_message: str, history: list = None) -> str:
    """
    Async wrapper around _sync_call_groq.

    - Single-turn : supply system_message + user_message (history=None)
    - Multi-turn  : supply history list with new user message already appended
                    [{"role": "user"/"assistant", "content": "..."}]
    """
    if history:
        # Multi-turn: history already has new message appended
        messages = [
            {
                "role": "user" if msg["role"] == "user" else "assistant",
                "content": msg["content"]
            }
            for msg in history
        ]
    else:
        # Single-turn
        messages = [{"role": "user", "content": user_message}]

    # Run blocking SDK call in thread pool — keeps FastAPI event loop free
    return await asyncio.to_thread(_sync_call_groq, system_message, messages)


# ─── AI Feature Functions ───

async def ai_generate_code(prompt: str, language: str = "any") -> str:
    system_message = (
        "You are an expert code generator. When given a prompt, generate clean, "
        "well-commented, production-ready code. Always include the programming language "
        "name at the top of your response in the format: **Language: [language]**\n"
        "Then provide the complete code wrapped in a code block. "
        "After the code, provide a brief explanation of how it works."
    )
    lang_hint = f" Use {language} language." if language != "any" else ""
    return await call_groq(system_message, f"{prompt}{lang_hint}")


async def ai_debug_error(error_message: str, code_context: str = "") -> str:
    system_message = (
        "You are an expert debugging assistant. When given an error message and optional "
        "code context, analyze the error and provide:\n"
        "1. **Root Cause**: What's causing the error\n"
        "2. **Explanation**: Why this error occurs\n"
        "3. **Fix**: The corrected code or solution\n"
        "4. **Prevention**: How to avoid this in the future\n"
        "Be concise but thorough. Use code blocks for any code examples."
    )
    context_part = f"\n\nCode context:\n```\n{code_context}\n```" if code_context else ""
    return await call_groq(system_message, f"Error message:\n{error_message}{context_part}")


async def ai_conversation_message(
    conv_type: str,
    messages: list,
    new_message: str,
    language: str = "any"
) -> str:
    if conv_type == "generate":
        base_system = (
            "You are an expert code generator. Generate clean, well-commented, production-ready code. "
            "Always include the programming language name at the top: **Language: [language]**\n"
            "Then provide the complete code in a code block with a brief explanation after."
        )
    else:
        base_system = (
            "You are an expert debugging assistant. Analyze errors and provide:\n"
            "1. **Root Cause**: What's causing the error\n"
            "2. **Explanation**: Why this error occurs\n"
            "3. **Fix**: The corrected code or solution\n"
            "4. **Prevention**: How to avoid this in the future\n"
            "Be concise but thorough. Use code blocks for any code examples."
        )

    lang_hint = (
        f" (Use {language} language)"
        if language != "any" and conv_type == "generate"
        else ""
    )

    if messages:
        # Multi-turn: rebuild history and append new user message
        history = [{"role": m["role"], "content": m["content"]} for m in messages]
        history.append({"role": "user", "content": f"{new_message}{lang_hint}"})
        return await call_groq(base_system, "", history=history)
    else:
        # First message — single-turn
        return await call_groq(base_system, f"{new_message}{lang_hint}")


# ─── Code Generation Route ───

@api_router.post("/generate-code")
async def generate_code(req: GenerateCodeRequest, user=Depends(get_current_user)):
    if not req.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")
    try:
        response = await ai_generate_code(req.prompt, req.language)
        history_doc = {
            "id": str(uuid.uuid4()),
            "user_id": user['id'],
            "type": "generate",
            "prompt": req.prompt,
            "response": response,
            "language": req.language,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.history.insert_one(history_doc)
        return {"response": response, "history_id": history_doc['id']}
    except HTTPException:
        raise  # Pass through friendly rate-limit / auth errors
    except Exception as e:
        logger.error(f"Code generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")


# ─── Debug Error Route ───

@api_router.post("/debug-error")
async def debug_error(req: DebugErrorRequest, user=Depends(get_current_user)):
    if not req.error_message.strip():
        raise HTTPException(status_code=400, detail="Error message cannot be empty")
    try:
        response = await ai_debug_error(req.error_message, req.code_context)
        history_doc = {
            "id": str(uuid.uuid4()),
            "user_id": user['id'],
            "type": "debug",
            "prompt": req.error_message,
            "response": response,
            "language": None,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.history.insert_one(history_doc)
        return {"response": response, "history_id": history_doc['id']}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Debug error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"AI debugging failed: {str(e)}")


# ─── History Routes ───

@api_router.get("/history")
async def get_history(
    user=Depends(get_current_user),
    type: Optional[str] = None,
    limit: int = 50,
    skip: int = 0
):
    query = {"user_id": user['id']}
    if type:
        query["type"] = type
    total = await db.history.count_documents(query)
    items = (
        await db.history.find(query, {"_id": 0})
        .sort("created_at", -1)
        .skip(skip)
        .limit(limit)
        .to_list(limit)
    )
    return {"items": items, "total": total}

@api_router.get("/history/{item_id}")
async def get_history_item(item_id: str, user=Depends(get_current_user)):
    item = await db.history.find_one({"id": item_id, "user_id": user['id']}, {"_id": 0})
    if not item:
        raise HTTPException(status_code=404, detail="History item not found")
    return item

@api_router.delete("/history/{item_id}")
async def delete_history_item(item_id: str, user=Depends(get_current_user)):
    result = await db.history.delete_one({"id": item_id, "user_id": user['id']})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="History item not found")
    return {"message": "Deleted successfully"}

@api_router.delete("/history")
async def clear_history(user=Depends(get_current_user)):
    await db.history.delete_many({"user_id": user['id']})
    return {"message": "History cleared"}


# ─── Health Check ───

@api_router.get("/health")
async def health():
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}


# ─── Conversation Routes ───

@api_router.post("/conversations")
async def create_conversation(req: ConversationCreateRequest, user=Depends(get_current_user)):
    if not req.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")

    conv_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()

    user_content = (
        f"{req.prompt}\n\nCode context:\n```\n{req.code_context}\n```"
        if req.type == "debug" and req.code_context
        else req.prompt
    )

    try:
        ai_response = await ai_conversation_message(req.type, [], user_content, req.language)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"AI conversation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"AI failed: {str(e)}")

    messages = [
        {"role": "user", "content": user_content, "created_at": now},
        {"role": "assistant", "content": ai_response, "created_at": datetime.now(timezone.utc).isoformat()},
    ]
    title = req.prompt[:80] + ("..." if len(req.prompt) > 80 else "")

    conv_doc = {
        "id": conv_id,
        "user_id": user['id'],
        "type": req.type,
        "title": title,
        "language": req.language,
        "messages": messages,
        "created_at": now,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.conversations.insert_one(conv_doc)
    await db.history.insert_one({
        "id": str(uuid.uuid4()),
        "user_id": user['id'],
        "type": req.type,
        "prompt": req.prompt,
        "response": ai_response,
        "language": req.language,
        "conversation_id": conv_id,
        "created_at": now,
    })

    return {
        "id": conv_id,
        "type": req.type,
        "title": title,
        "language": req.language,
        "messages": messages,
        "created_at": now
    }


@api_router.post("/conversations/{conv_id}/messages")
async def add_conversation_message(
    conv_id: str,
    req: ConversationMessageRequest,
    user=Depends(get_current_user)
):
    if not req.content.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    conv = await db.conversations.find_one({"id": conv_id, "user_id": user['id']}, {"_id": 0})
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    now = datetime.now(timezone.utc).isoformat()
    user_msg = {"role": "user", "content": req.content, "created_at": now}

    try:
        ai_response = await ai_conversation_message(
            conv['type'],
            conv['messages'],
            req.content,
            conv.get('language', 'any')
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"AI conversation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"AI failed: {str(e)}")

    assistant_msg = {
        "role": "assistant",
        "content": ai_response,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    await db.conversations.update_one(
        {"id": conv_id},
        {
            "$push": {"messages": {"$each": [user_msg, assistant_msg]}},
            "$set": {"updated_at": datetime.now(timezone.utc).isoformat()}
        }
    )
    return {"user_message": user_msg, "assistant_message": assistant_msg}


@api_router.get("/conversations")
async def list_conversations(
    user=Depends(get_current_user),
    type: Optional[str] = None,
    limit: int = 30,
    skip: int = 0
):
    query = {"user_id": user['id']}
    if type:
        query["type"] = type
    total = await db.conversations.count_documents(query)
    convs = (
        await db.conversations.find(query, {"_id": 0, "messages": {"$slice": -2}})
        .sort("updated_at", -1)
        .skip(skip)
        .limit(limit)
        .to_list(limit)
    )
    return {"conversations": convs, "total": total}


@api_router.get("/conversations/{conv_id}")
async def get_conversation(conv_id: str, user=Depends(get_current_user)):
    conv = await db.conversations.find_one({"id": conv_id, "user_id": user['id']}, {"_id": 0})
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conv


@api_router.delete("/conversations/{conv_id}")
async def delete_conversation(conv_id: str, user=Depends(get_current_user)):
    result = await db.conversations.delete_one({"id": conv_id, "user_id": user['id']})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"message": "Deleted successfully"}


# ─── Settings Routes ───

@api_router.get("/settings")
async def get_settings(user=Depends(get_current_user)):
    settings = await db.settings.find_one({"user_id": user['id']}, {"_id": 0})
    if not settings:
        settings = {
            "user_id": user['id'],
            "default_language": "any",
            "editor_font_size": 14,
            "name": user.get('name', '')
        }
        await db.settings.insert_one(settings)
    return {
        "default_language": settings.get("default_language", "any"),
        "editor_font_size": settings.get("editor_font_size", 14),
        "name": settings.get("name", user.get("name", ""))
    }


@api_router.put("/settings")
async def update_settings(req: SettingsUpdateRequest, user=Depends(get_current_user)):
    update_data = {"updated_at": datetime.now(timezone.utc).isoformat()}
    if req.name is not None:
        update_data["name"] = req.name
        await db.users.update_one({"id": user['id']}, {"$set": {"name": req.name}})
    if req.default_language is not None:
        update_data["default_language"] = req.default_language
    if req.editor_font_size is not None:
        update_data["editor_font_size"] = req.editor_font_size

    await db.settings.update_one({"user_id": user['id']}, {"$set": update_data}, upsert=True)
    settings = await db.settings.find_one({"user_id": user['id']}, {"_id": 0})
    return {
        "default_language": settings.get("default_language", "any"),
        "editor_font_size": settings.get("editor_font_size", 14),
        "name": settings.get("name", user.get("name", "")),
        "message": "Settings updated successfully"
    }


# ─── Middleware & Shutdown ───

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get('CORS_ORIGINS', 'http://localhost:3000').split(','),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()