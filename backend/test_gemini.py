"""Quick test to verify which Gemini models have available quota."""
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).parent / ".env")

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
print(f"Gemini key: {'yes (' + GEMINI_API_KEY[:10] + '...)' if GEMINI_API_KEY else 'NO'}")

if not GEMINI_API_KEY:
    print("ERROR: No GEMINI_API_KEY in .env")
    exit(1)

client = OpenAI(
    api_key=GEMINI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

models_to_test = [
    "gemini-2.0-flash-lite",
    "gemini-1.5-flash",
    "gemini-1.5-flash-8b",
]

for model in models_to_test:
    print(f"\nTesting {model}...")
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Say hello in one word."}],
            max_tokens=10,
        )
        print(f"  SUCCESS: {response.choices[0].message.content}")
    except Exception as e:
        err = str(e)
        if "429" in err or "quota" in err.lower():
            print(f"  QUOTA EXCEEDED")
        else:
            print(f"  FAILED: {type(e).__name__}: {err[:150]}")
