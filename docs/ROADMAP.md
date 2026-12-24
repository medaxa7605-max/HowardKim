# Roadmap

| Phase | Deliverable | Acceptance gate |
|---|---|---|
| 0 | Clean repository, core API, provider adapter, 18-role registry | Tests pass, CI green |
| 1 | OIDC authentication and authorization | AuthZ and isolation tests |
| 2 | User/project memory | Consent, tenant isolation, export/delete tests |
| 3 | RAG | Ingestion, access-aware retrieval, citations |
| 4 | Multi-agent task graphs | Bounded concurrency, timeout, cancellation, audit |
| 5 | Engineering tools | Isolated sandbox, quotas, approval gates |
| 6 | React web application | Typed client, accessible UI, E2E tests |
| 7 | Windows desktop | Secure local bridge, signed package |
| 8 | Mobile client | Secure auth, push consent, offline handling |
| 9 | Voice and vision | Permission controls and retention policy |
| 10 | Robotics simulation | Reproducible simulation and collision validation |

A phase is complete only after implementation, automated tests, security/privacy review, reproducible deployment instructions, and a green CI run. Physical robot actuation is out of scope until a hardware-specific safety case and emergency-stop design exist.
