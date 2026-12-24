# STARK UNIFIED AI V9.0.0

## Release intent
V9 establishes a clean, modular application entry point for STARK INDUSTRIES × STARK SOLUTIONS. The existing V3–V8 application remains mounted under `/legacy` during migration; this branch is intentionally non-destructive.

## Architecture
- `app_v9.py`: ASGI entry point and legacy mount.
- `stark_v9/agents.py`: 18-agent declarative registry and role prompts.
- `stark_v9/providers.py`: asynchronous Ollama and OpenAI-compatible provider adapters.
- `stark_v9/api.py`: versioned API, validation, and explicitly gated chat.
- `static/v9.html`: V9 dashboard.
- `tests/test_v9.py`: registry and safety tests.

## Endpoints
- `GET /api/v9/health`: runtime and provider configuration status.
- `GET /api/v9/agents`: public assistant registry.
- `GET /api/v9/providers`: provider configuration status (no secrets).
- `POST /api/v9/chat`: provider-backed assistant chat. Requires `STARK_V9_CHAT_ENABLED=true` and a matching `X-STARK-API-KEY` header.

## Configuration
- `STARK_V9_CHAT_ENABLED=false` by default.
- `STARK_V9_API_KEY`: server-side secret; never commit it.
- `STARK_CLOUD_BASE_URL`, `STARK_CLOUD_API_KEY`, `STARK_CLOUD_MODEL`: OpenAI-compatible cloud provider.
- `STARK_LOCAL_BASE_URL`, `STARK_LOCAL_MODEL`: Ollama provider.
- `STARK_DEFAULT_PROVIDER=auto|cloud|local` is reserved for deployment-level routing; request-level provider selection is explicit.

## Deployment
Render starts `uvicorn app_v9:app --host 0.0.0.0 --port $PORT` and checks `/api/v9/health`. Set secrets in Render Environment, not in Git. A Render deployment hook or service-link is required to deploy. The existing ChatGPT-hosted `dualbirch8.chatgpt.site` URL is a separate hosting surface and cannot be replaced by a GitHub commit alone.

## Migration and limitations
- V3–V8 routes and UI are available under `/legacy` for rollback and parity checks.
- V9 currently provides the registry, provider adapters, health diagnostics, and a protected chat endpoint.
- Full multi-agent orchestration, durable per-user memory, authentication/session lifecycle, voice, vision, Windows bridge, and complete dashboard workflows remain subsequent milestones.
- No external side effect or Windows command is executed by this release.
- This fan-inspired project is not affiliated with Marvel; commercial distribution requires independent branding or appropriate permissions.
