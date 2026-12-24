# STARK SOLUTIONS V5.1.0 — All-in-One Unified Intelligence

## Release scope
V5.1 begins the full-unification work while retaining the V3 GenRank dashboard, V4 evidence comparison, and V5 hybrid chat gateway.

### Implemented in this branch
- **Signed sessions:** short-lived HMAC-signed bearer tokens issued only when both STARK_AUTH_BOOTSTRAP_KEY and STARK_AUTH_SIGNING_SECRET are configured.
- **Scoped long-term memory:** SQLite records are partitioned by the signed token subject; list, create, and owner-only delete endpoints are available. Saving is explicit and opt-in.
- **Multi-agent orchestration:** one to three specialist agents are called sequentially, then STARK synthesizes the reports. This is real provider delegation, but not parallel agents or autonomous tool-using agents.
- **Approval queue:** allowlisted open_url and show_notification proposals can be approved/rejected. The bridge queue exposes approved commands to a separately authenticated local companion. Approval does not itself execute anything.
- **Audit events:** session issuance, memory changes, orchestration outcomes, and action state changes are recorded per subject.
- **Web voice input:** browser SpeechRecognition support where available; speech output remains browser SpeechSynthesis.
- **V3/V4 preservation:** existing routes and pages are still mounted in the same FastAPI application.

## API
- POST /api/v51/session — issue a signed session using the bootstrap secret.
- GET /api/v51/me — inspect authenticated subject.
- POST /api/v51/memory, GET /api/v51/memory, DELETE /api/v51/memory/{id} — explicit, user-scoped memory.
- POST /api/v51/orchestrate — delegate to 1–3 specialists and synthesize with STARK.
- POST /api/v51/actions — create an allowlisted action proposal.
- POST /api/v51/actions/{id}/approve or reject — owner-only approval decision.
- GET /api/v51/bridge/commands, POST /api/v51/bridge/commands/{id}/ack — authenticated bridge queue and acknowledgement.
- GET /api/v51/audit — owner-scoped audit events.
- GET /api/v5/health — reports V5.1 module readiness.

All V5.1 user endpoints except session issuance require Authorization: Bearer <token>.

## Required environment
- STARK_AUTH_BOOTSTRAP_KEY: high-entropy secret used by the trusted operator to issue a user session.
- STARK_AUTH_SIGNING_SECRET: independent random secret, at least 32 characters.
- STARK_SESSION_TTL: session lifetime in seconds, default 86400, max 604800.
- STARK_V51_DB: SQLite database path, default stark_v51.sqlite3.
- STARK_CHAT_ENABLED=true: required to enable paid model inference and multi-agent orchestration. Keep false until authenticated ingress, rate limiting, quotas and spend controls are in place.
- Existing STARK_CLOUD_*, STARK_LOCAL_*, and STARK_DEFAULT_PROVIDER variables configure model providers.

Never put bootstrap keys, signing secrets, or provider keys in browser code or commit them to Git.

## Security and deployment limitations
- Session issuance currently uses a shared bootstrap secret. Add a rate-limited admin identity provider / user login and rotate secrets before public multi-user launch.
- Signed bearer tokens are stored in the current browser tab's sessionStorage, not localStorage. Use HTTPS only and provide logout/token revocation in a production identity layer.
- SQLite memory is suitable for local development and a persistent single-instance volume. Render's ephemeral filesystem can lose data on restart/redeploy. Do not promise durable cloud memory until a persistent disk or managed PostgreSQL backend is configured.
- The approved-command queue is paired with `windows_bridge.py`, an opt-in Windows companion. It supports only public HTTPS URL opening and local notification display, requires a second local confirmation, and records completed command IDs to reduce replay after acknowledgement failures. It does not expose shell, arbitrary Python, filesystem, registry, or remote-desktop execution. Run it manually with `STARK_SERVER_URL` and `STARK_BRIDGE_TOKEN` after obtaining an authenticated session.
- Browser speech recognition depends on browser support and permission. It is not a background wake-word listener. The local companion is a manually started polling process, not a background Windows service.
- Multi-agent work is sequential and makes up to N+1 model calls; it can incur provider costs and latency.
- Agent personas are role prompts sharing configured model providers, not independent foundation models.

## Tests
Run: python -m unittest discover -s tests -v
Tests cover legacy route retention, V5 health, signed session issuance, auth rejection, memory isolation and ownership, approval queue, action validation, orchestration safety gate, and audit isolation.

## Windows bridge setup (limited actions)\n\n1. Install Python 3.11+ and run `pip install -r requirements.txt`.\n2. Configure `STARK_SERVER_URL=https://<your-service-host>` and `STARK_BRIDGE_TOKEN=<short-lived bearer token>` in the local Windows environment.\n3. Run `python windows_bridge.py`.\n4. Each approved action still triggers a local Windows confirmation dialog.\n5. Keep the token private; revoke by rotating the signing secret or allowing it to expire.\n\nThe current companion is intentionally limited to two low-risk actions. Do not add arbitrary command execution without a separate threat model, per-device enrollment, signed command envelopes, nonce/expiry checks, and a strict allowlist.\n\n## Deferred V5.2+ work
- Managed user identity / OAuth and token revocation.
- PostgreSQL-backed persistent memory, semantic retrieval (RAG), memory retention/export controls.
- Windows companion installer, signed command protocol, per-action local confirmation, device pairing and audit.
- Browser/desktop automation with capability-scoped tool adapters.
- Background wake word and native voice pipeline.
- Parallel agent execution, shared task state, retries, budgets, and model evaluation.
- Production deployment, domain integration, monitoring, backup/restore and load/security testing.

## Legacy route map
- V3: /brand-intelligence and existing /api/* GenRank endpoints.
- V4: /compare and /api/compare.
- V5: /, /api/v5/*.
- V5.1: /api/v51/*.
