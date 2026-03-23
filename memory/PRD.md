# CodeFixAI - PRD

## Original Problem Statement
Build an AI Code Generator and Debugging Assistant allowing developers to:
1. Enter prompts to generate code
2. Paste error messages to debug
3. Receive AI-generated code or debugging suggestions

## Architecture
- **Frontend**: React.js + TailwindCSS + Shadcn UI
- **Backend**: FastAPI (Python) 
- **Database**: MongoDB (users, history, conversations, settings collections)
- **AI**: GPT-5.2 via emergentintegrations with Emergent LLM Key

## User Personas
- Software developers needing quick code generation
- Developers debugging errors and seeking AI-assisted fixes

## Core Requirements
- JWT authentication (register/login)
- Code generation from natural language prompts
- Error debugging with root cause analysis
- History of all sessions saved to MongoDB
- Dark developer-friendly theme

## What's Been Implemented (March 2026)
- [x] JWT authentication (register/login/me)
- [x] Code Generator page with language selector and example prompts
- [x] Debugging Assistant page with optional code context
- [x] History page with filtering, detail view, delete
- [x] GPT-5.2 integration via emergentintegrations
- [x] Dark terminal theme with neon green accents
- [x] Responsive sidebar layout with Settings
- [x] Syntax highlighted code output
- [x] Input validation and proper error handling
- [x] MongoDB persistence for users and history
- [x] **Code Export/Download** - Download code blocks as files, Export full conversation as markdown
- [x] **Multi-turn Conversation** - Follow-up messages in both Code Generator and Debugger, AI remembers full context
- [x] **User Settings/Preferences** - Default language, editor font size, profile name management

## Prioritized Backlog
### P0 (Done)
- Auth, Code Gen, Debugger, History, Conversations, Settings, Export - all complete

### P1 (Next)
- Code sharing with unique shareable links
- Code templates library
- Conversation history browser (list past conversations)

### P2 (Future)
- Team collaboration features
- Usage analytics dashboard
- Multiple AI model selection (Claude, Gemini)
- Keyboard shortcuts panel

## Next Tasks
1. Add shareable code links feature
2. Build conversation history browser to resume past conversations
3. Add code templates library for common patterns
