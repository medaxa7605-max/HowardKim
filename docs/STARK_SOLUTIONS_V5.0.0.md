# STARK SOLUTIONS V5.0.0 — Unified Hybrid Intelligence

## Product decisions
- Preserve the existing GenRank brand intelligence dashboard as `/brand-intelligence`.
- Preserve the V4 evidence comparison UI at `/compare` and API at `/api/compare`.
- Add the V5 unified workspace at `/`.
- Design direction: Iron Man HUD × premium Stark Industries (titanium, restrained gold, arctic cyan).
- Runtime: cloud + local hybrid model gateway.
- Keep browser chat history in tab memory only; do not persist prompts by default.

## New modules
- `app_v5.py`: ASGI entry point reusing the existing FastAPI app.
- `v5_routes.py`: specialist registry and provider-agnostic chat endpoint.
- `static/v5.html`: responsive command workspace with 14 specialist personas, model status, browser speech synthesis, and links to legacy V3/V4 tools.
- `/api/v5/health`, `/api/v5/agents`, `POST /api/v5/chat`.

## Hybrid provider configuration
Cloud provider uses an OpenAI-compatible Chat Completions endpoint:
- `STARK_CLOUD_BASE_URL` (for example, a provider's OpenAI-compatible API base URL)
- `STARK_CLOUD_API_KEY`
- `STARK_CLOUD_MODEL`

Local provider uses Ollama:
- `STARK_LOCAL_BASE_URL` (default `http://127.0.0.1:11434`)
- `STARK_LOCAL_MODEL` (example `qwen2.5:3b`)

Optional:
- `STARK_DEFAULT_PROVIDER=auto|cloud|local`

The cloud key is read only by the server and is never sent to the browser. Do not commit real secrets. `auto` selects configured cloud first, then local. A provider failure returns a structured 503; it does not fabricate an answer.

## Security and honest capability boundaries
- The chat gateway provides text inference only. It does not expose shell, arbitrary file, browser, or desktop-control tools.
- Agent names represent role-specific system prompts; they are not independent autonomous model instances.
- Conversation history is held in browser memory and is not persisted by the V5 gateway.
- The endpoint should be placed behind authentication, per-user rate limits, and billing/quota controls before unrestricted public production.
- Provider endpoint URLs are server configuration, never user-controlled request fields.
- Do not store credentials or sensitive personal information in prompts.

## Deployment
Render Blueprint uses `uvicorn app_v5:app --host 0.0.0.0 --port $PORT`.
Set provider environment variables in the Render service dashboard. For a public service, use a paid/always-on instance and add authentication/rate limiting before inviting users.

## Legacy routes
- Existing V3 dashboard: `/brand-intelligence`
- Existing V4 comparison page: `/compare`
- Existing V3 APIs and V4 comparison API remain registered through the shared FastAPI app.

## Existing custom domain
The existing `dualbirch8.chatgpt.site` website is a separately hosted ChatGPT site. This GitHub repository cannot publish changes into that hosting surface by itself. To keep that exact URL, its host must support source replacement or reverse-proxy/custom-backend integration. Until that is verified, this repository can be deployed to Render's service URL; do not claim the existing domain has been upgraded.
