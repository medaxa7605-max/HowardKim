# Architecture

Current release is a single-process API foundation, not a production multi-tenant system.

```text
Web / future desktop and mobile clients
                |
          FastAPI /api/v1
                |
             DOOM CORE
                |
       18-role agent registry
                |
      OpenAI-compatible adapter
          /             \
     Ollama          Cloud LLM
```

## Request pipeline
1. Validate the typed request and size.
2. Enforce the chat feature flag.
3. Select one registered agent.
4. Build a bounded system/user message pair.
5. Call the configured provider with a timeout.
6. Return response, agent identity, model, and correlation ID.

No tools, shell, file mutation, recursive delegation, or external side effects are available.

## Security gaps
- Production authentication and authorization are not implemented.
- No per-user memory is persisted; this avoids unsafe cross-user data storage before identity boundaries exist.
- Enabled chat must remain on a protected private deployment.
- Provider endpoint is operator configuration; production egress allowlisting is required to mitigate SSRF.
- Add rate limits, budgets, secret manager, audit events and approval tokens before public exposure.

## Target production architecture
OIDC identity → RBAC/tenant policy → API gateway → DOOM CORE task graph → specialist agents → provider and permission-scoped tools. PostgreSQL for tenant-scoped records; Qdrant for access-filtered RAG; Redis/queue only where measured; OpenTelemetry for tracing. Tool execution must use an isolated sandbox with resource limits and network disabled by default.

Clients: React/TypeScript web, Tauri/Rust Windows, React Native mobile. Provider credentials remain server-side.
