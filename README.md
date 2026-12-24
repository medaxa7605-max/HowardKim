# PROJECT DOOM UNIFIED AI 3.0

DOOM INDUSTRIES × DOOM SOLUTIONS. This repository is a clean replacement baseline, built as an executable, testable software project.

## Implemented in this foundation
- FastAPI backend with versioned /api/v1 routes
- 18 logical agent profiles: six inspired system labels, eleven specialist roles, and DOOM CORE
- Deterministic bounded agent routing
- OpenAI-compatible provider adapter (Ollama-compatible local endpoint or configured cloud endpoint)
- Chat disabled by default; health and agent registry remain available
- Responsive minimal web console
- pytest suite and GitHub Actions CI

These are logical agent profiles routed through a configured model, not 18 separate autonomous model instances.

## Not yet implemented
Production authentication, tenant-scoped persistent memory, RAG, vector indexing, distributed task orchestration, sandboxed code execution, voice, vision, web/mobile/desktop native clients, robotics simulation, billing, and production observability. No unimplemented capability is represented as complete.

## Windows setup
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
Copy-Item .env.example .env
uvicorn doom_ai.main:app --host 127.0.0.1 --port 8000 --reload
```
Open http://127.0.0.1:8000 and /docs for API documentation.

Configure .env for an OpenAI-compatible endpoint. Ollama example: http://127.0.0.1:11434/v1. Chat remains disabled until DOOM_CHAT_ENABLED=true. Never expose enabled chat publicly before adding authentication, rate limits, budgets, and secret management.

## Tests
```powershell
pytest
ruff check .
```

## Architecture
Clients → FastAPI API → DOOM CORE → Agent Registry → Provider Adapter → Local/Cloud LLM.

This baseline does not execute shell commands, mutate files, deploy, browse arbitrary URLs, or invoke external tools. Consequential actions require isolated execution, least-privilege authorization, audit records, and explicit human approval.

See docs/ARCHITECTURE.md and docs/ROADMAP.md.
