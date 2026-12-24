# STARK SOLUTIONS V5.3–V8.0 — Unified Intelligence Roadmap

## Release architecture

All releases are cumulative. V5.2 APIs and the existing GenRank, comparison, chat and Windows approval components remain available.

| Release | Domain | Deliverable |
|---|---|---|
| V5.3 | Security Foundation | User-scoped device enrollment, one-time device secret, HMAC signed heartbeat, nonce replay defense, device revocation |
| V6.0 | Windows Integration | Desktop capability manifest, authenticated device inventory, approval-queue integration, local allowlist policy |
| V7.0 | Research Intelligence | Research projects, experiment plans/results, knowledge graph nodes and edges, tenant-scoped graph retrieval |
| V8.0 | Unified AI Environment | V8 dashboard, saved multi-step workflows, sequential specialist execution, persistent run history and unified health |

## V5.3 — Security Foundation
- Register and revoke up to ten active devices per user.
- Device secrets are shown once and only their SHA-256 digest is stored.
- Heartbeat requests use HMAC-SHA256 signatures, 90-second clock skew checks, and one-time nonces.
- Nonces are retained for ten minutes to reject replay attempts.
- Every device and research record is scoped to the signed V5.1 subject.
- This is application-level device authentication, not hardware attestation or enterprise identity federation.

## V6.0 — Windows Integration
- Desktop manifest exposes a deliberately narrow set of capabilities.
- Web requests create approval proposals; the API does not silently run PC commands.
- Supported proposal actions remain public HTTPS navigation, local notifications, and Notepad/Calculator/Paint launch.
- Arbitrary shell, PowerShell, Python, registry changes, credential access, silent capture, and remote input are explicitly blocked.
- The local Windows companion and the separate device command channel must be installed/configured before physical PC execution can occur.

## V7.0 — Research Intelligence
- Create and list research projects.
- Record hypotheses, methods, outcomes, and experiment status.
- Create knowledge nodes and typed relationships.
- Search the user's graph and retrieve connected edges.
- Scientific records are user-owned. No claim is made that a real-world experiment or measurement was performed.

## V8.0 — Unified AI Operating Environment
- One website consolidates status, agent chat, parallel orchestration, persistent memory, research graph, devices, and workflows.
- Workflows contain one to eight specialist analysis steps.
- Workflow runs are sequential, bounded by per-user limits, and persisted.
- Workflows perform AI analysis only. External actions require a separate approval path.
- The root route and /v8 serve the V8 console; /v5 and /v52 preserve prior workspaces.

## API summary
- V5.3: /api/v53/devices, /api/v53/security/policy
- V6.0: /api/v6/desktop/manifest, /api/v6/desktop/actions, /api/v6/desktop/health
- V7.0: /api/v7/research/projects, /api/v7/knowledge/nodes, /api/v7/knowledge/edges, /api/v7/knowledge/graph
- V8.0: /api/v8/health, /api/v8/workflows, /api/v8/workflows/{id}/run, /api/v8/runs

## Configuration and deployment
1. Use a managed PostgreSQL database and set STARK_V52_DATABASE_URL in the hosting provider's secret manager.
2. Set strong, unique STARK_AUTH_BOOTSTRAP_KEY and STARK_AUTH_SIGNING_SECRET.
3. Configure the Cloud/Local model provider credentials server-side.
4. Keep STARK_CHAT_ENABLED=false until identity, rate limits, and provider spend caps are configured.
5. Deploy the Render Blueprint from the repository and verify /api/v5/health, /api/v8/health, database connectivity, and the full test suite.
6. Configure the user's custom chatgpt.site domain separately in the site-publishing product. GitHub source changes do not publish or modify that independently hosted site.

## Known limitations
- V5.1 shared bootstrap-secret authentication is not OAuth/OIDC.
- V5.3 device secrets are bearer-like credentials protected by HMAC request signing; no TPM/device attestation.
- V6.0 server APIs expose a policy and approval queue, but a production-grade background Windows service installer, signed update channel, command poll/result channel, and hardware-backed pairing remain future work.
- V7 knowledge graph uses relational tables and lexical search, not vector embeddings or a graph database.
- V8 workflow execution is sequential AI reasoning, not unrestricted autonomous action.
- SQLite is a development fallback; ephemeral host disks are not durable. PostgreSQL, backups, restore drills, encryption-at-rest, migrations and retention controls are operational prerequisites.
- The custom ChatGPT-hosted domain is not editable from this GitHub integration. The V8 web source is prepared in static/v8.html for the connected app deployment or manual republishing.
