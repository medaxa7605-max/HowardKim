# STARK SOLUTIONS V5.2.0 — Persistent Intelligence & Parallel Agent System

## Release candidate scope
V5.2 extends the V5.1 unified application while retaining V3 GenRank, V4 comparison, V5 hybrid chat, and V5.1 sessions, scoped memory and approval queue.

### Implemented
- SQLAlchemy-backed persistence using PostgreSQL when STARK_V52_DATABASE_URL or DATABASE_URL is configured; local SQLite fallback for development.
- Explicit user-scoped memory create, lexical retrieval, export and delete APIs.
- Parallel specialist model calls (up to four), followed by STARK synthesis.
- Persistent task history and per-user task-rate limiting.
- A V5.2 web console at /v52 for session connection, memory management, parallel agent requests, voice input and task history.
- Optional offline Vosk speech companion (stark_voice.py) using a locally downloaded model and authenticated V5.2 orchestration.
- Windows bridge adds locally confirmed launch of only Notepad, Calculator and Paint, in addition to public HTTPS open and local notifications.
- Existing V3, V4, V5 and V5.1 routes remain mounted.

## APIs
- GET /api/v52/health
- POST /api/v52/memory
- GET /api/v52/memory?q=...
- GET /api/v52/memory/export
- DELETE /api/v52/memory/{id}
- POST /api/v52/orchestrate
- GET /api/v52/tasks
- GET /api/v52/tasks/{id}

All V5.2 endpoints require a V5.1 signed bearer session. Memory writes are explicit; the service does not silently save arbitrary chat content.

## Database setup
For persistent cloud memory, provision PostgreSQL and set STARK_V52_DATABASE_URL to its private connection string in the host's secret manager. The app normalizes postgres:// and postgresql:// URLs to the psycopg 3 SQLAlchemy driver.

If no PostgreSQL URL is configured, the app uses stark_v52.sqlite3. This is suitable for local development only. An ephemeral hosting filesystem is not durable. Backups, restore drills, encryption-at-rest, retention policy and production migrations remain required before production data should be stored.

## AI provider and cost controls
- STARK_CHAT_ENABLED remains false by default.
- Configure cloud/local model provider credentials server-side.
- Parallel orchestration invokes up to N specialist models plus one synthesis call. Per-user task limit is five starts per minute; provider spend caps and ingress rate limiting must also be configured.
- Specialist roles are prompts using configured provider models, not separate foundation models.
- Parallel execution is implemented with bounded concurrency and a 150-second per-agent timeout.

## Voice
Browser SpeechRecognition is supported where available. For offline Windows speech:
1. Install optional packages with pip install -r voice-requirements.txt.
2. Download a Vosk Korean model and set STARK_VOSK_MODEL_PATH.
3. Set STARK_SERVER_URL and run python stark_voice.py.
4. Enter the account ID and bootstrap key in the local console prompt.
5. Say "Jarvis" or "자비스" followed by the request. Ctrl+C stops microphone capture.

This is offline ASR with phrase-based wake-word detection, not a dedicated low-power wake-word model. Microphone capture is active while the process runs.

## Windows companion safety
The bridge supports public HTTPS navigation, notifications and three fixed application identifiers (notepad, calculator, paint). Each operation requires local Windows confirmation. It does not execute arbitrary shell commands, scripts, user-provided paths, registry edits, or remote desktop actions. Device pairing, per-device credentials, replay-proof signed command envelopes, background service installer and broader desktop automation remain V5.3 work.

## Identity and security boundaries
V5.1 uses a shared operator bootstrap secret to issue HMAC-signed short-lived tokens. This is not OAuth and is not a full public multi-user identity provider. Before public launch add OIDC/OAuth login, bootstrap rate limits, token revocation, secret rotation, CSRF protections for cookie auth, ingress rate limiting, and per-user/provider budgets. Use HTTPS only.

## Operational work still required
- Configure a managed PostgreSQL instance and backups.
- Set strong STARK_AUTH_BOOTSTRAP_KEY and STARK_AUTH_SIGNING_SECRET.
- Add cloud AI credentials and deliberately enable STARK_CHAT_ENABLED only after cost controls.
- Deploy to Render and verify health, database connectivity, migrations, backup/restore and model provider calls.
- Connect the user's existing custom domain through the hosting provider; repository commits do not modify the separate ChatGPT-hosted domain.

## Test command
python -m compileall -q .
python -m unittest discover -s tests -v
