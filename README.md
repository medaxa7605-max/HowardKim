# STARK SOLUTIONS + DOOM UNIFIED AI

Two complementary unified AI systems in one repository.

- STARK SOLUTIONS — EARTH-1438: hybrid local/cloud AI workspace, specialist agents, user-scoped memory, approval queue, device security policy, research knowledge graph and bounded workflows.
- DOOM UNIFIED AI — DOOM INDUSTRIES × DOOM SOLUTIONS: independent DOOM CORE, 18 logical agent profiles, provider adapter and separate /doom API/UI.

## STARK SOLUTIONS V8.0 restored
- Root dashboard: /
- V8 dashboard: /v8
- V5 workspace: /v5
- V5.2 workspace: /v52
- Brand intelligence: /brand-intelligence
- Evidence comparison: /compare
- V5/V5.1/V5.2/V5.3/V6/V7/V8 APIs under documented route prefixes.

STARK specialist roles share configured provider models; they are not independent foundation models. Chat and orchestration remain disabled by default pending deployment security configuration.

## DOOM UNIFIED AI 3.0
DOOM API is mounted at /doom: /doom/ dashboard, /doom/api/v1/health, /doom/api/v1/agents, /doom/api/v1/chat (disabled by default). The two products retain separate app modules, configuration namespaces, and data domains.

## Windows development
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn unified_app:app --host 127.0.0.1 --port 8000 --reload
```
Open http://127.0.0.1:8000. API docs: /docs and /doom/docs.

Configure credentials only in local .env or hosting secrets. Never commit real API keys. Keep both chat systems disabled on public deployments until authentication, rate limiting, quotas, audit and provider spend controls are verified.

## Tests
```powershell
python -m compileall -q .
python -m unittest discover -s tests -v
pytest
ruff check .
```
See docs/STARK_SOLUTIONS_V5.3_TO_V8.0.md, docs/ARCHITECTURE.md, and docs/ROADMAP.md.
