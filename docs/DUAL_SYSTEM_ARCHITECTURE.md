# Dual-system architecture: STARK + DOOM

## STARK SOLUTIONS — EARTH-1438
Restored cumulative V3–V8 codebase: GenRank brand intelligence, evidence comparison, hybrid local/cloud provider routing, specialist role prompts, V5.1 signed sessions and scoped memory, V5.2 persistence and bounded parallel analysis, V5.3 device registration and signed heartbeat, V6 Windows capability policy, V7 research records and knowledge graph, and V8 saved sequential AI-analysis workflows.

## DOOM UNIFIED AI — DOOM INDUSTRIES × DOOM SOLUTIONS
Independent DOOM CORE, 18 role profiles, provider adapter and API mounted at /doom.

## Gateway
unified_app.py imports STARK V8 as the root ASGI application and mounts DOOM under /doom. Each system retains separate Python modules, environment variables, provider configuration and storage. Do not share user data or credentials implicitly.

## Safety and deployment
Both chat flags default to false. Before enabling either system on a public host, implement and verify authentication, ingress rate limits, per-user quotas, provider budgets, audit logs, CSRF protections where cookie auth is used, persistent database configuration, backup/restore and secret rotation. Review STARK's documented limitations before production use.

The mount is an integration layer, not proof that every capability is production-ready. Run the full test suite and verify both health endpoints after deployment.
