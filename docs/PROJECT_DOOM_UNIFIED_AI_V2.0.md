# PROJECT DOOM UNIFIED AI V2.0
## OFFICIAL MASTER DEVELOPMENT SPECIFICATION
### DOOM INDUSTRIES × DOOM SOLUTIONS

> Version: 2.0.0  
> Status: Official development baseline  
> Operation: Unified  
> Platforms: Windows + Web + Mobile  
> Scope: ALL  
> Owner / Product Lead: Kim Dojun  
> Primary language: Korean  
> Secondary language: English

---

## 1. Mission and product definition

Build an independent, modular, multi-platform AI assistant ecosystem named **PROJECT DOOM UNIFIED AI**. DOOM INDUSTRIES is the parent-company concept and DOOM SOLUTIONS is its AI research and engineering division.

The product must be an executable, testable software system—not merely a chatbot, mockup, or architecture document. It should coordinate specialist AI agents for research, reasoning, software engineering, data analysis, knowledge management, voice, vision, workflow automation, and robotics simulation.

This is an original fan-inspired software project. Names such as SCHEMEBOTS, DOOMBOTS, SERVO-GUARDS, MISTER DOOMBOT, C53, and Vincent Doonan are inspiration/reference labels, not claims of official Marvel software or technology. Implement original software, prompts, interfaces, and behavior. Do not use copyrighted character artwork, logos, scripts, or actor voice likenesses without appropriate rights.

## 2. Corporate and product architecture

### DOOM INDUSTRIES — parent organization concept
Responsibilities:
- Corporate-level strategy and portfolio oversight.
- Governance of research and engineering divisions.
- Resource, project, and release management.
- Oversight of AI, robotics simulation, security, and engineering initiatives.

### DOOM SOLUTIONS — AI research and engineering division
Responsibilities:
- AI assistant and agent development.
- LLM integration and evaluation.
- Multi-agent orchestration.
- Software engineering and developer tooling.
- Data, memory, and retrieval systems.
- Voice, vision, and multimodal capabilities.
- Robotics simulation and safe automation research.

Organizational labels are logical product boundaries in the software; they do not imply a legally incorporated company.

## 3. Product principles

1. User authority: the authenticated user retains final control.
2. Modular architecture: each capability is independently testable and replaceable.
3. Evidence-first responses: distinguish sourced facts, model inference, and uncertainty.
4. Secure-by-default: least privilege, explicit consent, auditability, and safe execution.
5. Honest status: never label unimplemented or untested features as complete.
6. Platform consistency: share core APIs and data contracts across desktop, web, and mobile.
7. Provider independence: support local and cloud model providers through adapters.
8. Human approval: require confirmation for consequential external actions.
9. Privacy: minimize collection, isolate users, and provide export and deletion controls.
10. Maintainability: typed interfaces, migrations, tests, documentation, and reproducible builds.

## 4. Central intelligence — DOOM CORE

DOOM CORE is the central coordinator and user-facing assistant.

Required capabilities:
- Natural-language intent classification.
- Task decomposition and dependency planning.
- Agent discovery, routing, and delegation.
- Context and permission checks before tool use.
- Parallel and sequential task execution.
- Result aggregation and conflict detection.
- Evidence and citation tracking.
- Progress reporting, cancellation, retry, and timeout handling.
- User approval workflows.
- Usage, latency, and cost monitoring.

DOOM CORE must not bypass access controls, silently elevate privileges, or execute consequential actions without the required authorization.

## 5. Agent catalogue

### 5.1 Inspired system concepts

These are original implementations inspired by fictional concepts; they are not official reproductions.

| Agent label | Intended responsibility |
|---|---|
| SCHEMEBOTS | Strategic planning, scenario analysis, decision support |
| DOOMBOTS | Bounded autonomous software agents and simulated avatars |
| SERVO-GUARDS | Defensive monitoring, security events, policy enforcement |
| MISTER DOOMBOT | Learning support, documentation, knowledge assistance |
| DOOMBOT C53 | Experimental persona and independent-context research |
| VINCENT DOONAN | Experimental conversational agent and persona research |

### 5.2 DOOM SOLUTIONS specialist agents

| Agent | Responsibility |
|---|---|
| DOOM SCIENTIST | Scientific research, mathematics, scientific literature |
| DOOM ENGINEER | Software, systems, mechanical and electrical engineering |
| DOOM STRATEGIST | Strategy, planning, scenario comparison |
| DOOM ANALYST | Statistics, data analysis, visualization, forecasting |
| DOOM ARCHITECT | System architecture, design reviews, technical decisions |
| DOOM SECURITY | Defensive security, threat modeling, vulnerability remediation |
| DOOM MEMORY | User memory, project memory, knowledge lifecycle |
| DOOM RESEARCHER | AI/ML research, papers, experiments, reproducibility |
| DOOM AUTOMATION | Approved workflows and repetitive task automation |
| DOOM ORACLE | Advanced reasoning, formal checks, independent verification |
| DOOM COMMANDER | Agent scheduling, coordination, and status aggregation |

DOOM CORE is the coordinator and is counted as the eighteenth system-level agent when reporting the 18-agent target. The six inspired systems plus eleven specialist agents plus DOOM CORE form the initial catalogue. Keep this count consistent in code and documentation; do not create duplicate DOOM CORE instances to satisfy a count.

## 6. Multi-agent orchestration

Supported modes:
- SINGLE_AGENT
- MULTI_AGENT
- AUTO_ROUTING
- MANUAL_SELECTION
- STRATEGY
- RESEARCH
- ENGINEERING
- DEVELOPMENT
- COUNCIL
- SIMULATION
- BACKGROUND_TASK

Canonical workflow:

`USER_REQUEST → INTENT_ANALYSIS → TASK_DECOMPOSITION → PERMISSION_CHECK → AGENT_SELECTION → EXECUTION → VALIDATION → SYNTHESIS → USER_RESPONSE`

Required controls:
- Typed task and message schemas.
- Agent capability registry.
- Explicit task ownership and correlation IDs.
- Per-agent context boundaries.
- Shared context only when permitted.
- Bounded concurrency, recursion, retries, and execution time.
- Cancellation and failure recovery.
- Idempotency for retryable operations.
- Budget and token limits.
- Tool allowlists and per-tool permissions.
- Audit events for all external tool actions.
- Human approval gates for writes, purchases, publishing, deletion, deployment, and other consequential actions.

Agents must not create uncontrolled agent swarms, replicate themselves persistently, evade monitoring, or grant themselves permissions.

## 7. Model provider engine

Create provider adapters for local and cloud models.

Potential local integrations:
- Ollama-compatible models.
- Hugging Face Transformers.
- Other locally hosted inference servers.

Potential cloud integrations:
- OpenAI API.
- Anthropic API.
- Google Gemini API.
- Other explicitly configured OpenAI-compatible providers.

Capabilities:
- Provider and model registry.
- Per-agent model selection.
- Streaming responses.
- Context-window and token tracking.
- Timeouts and retry policies.
- Rate-limit handling.
- Optional fallback provider.
- Offline/local-only mode.
- Cost and usage budgets.
- Model health checks.
- Provider-specific configuration validation.

Never hard-code API keys. Use OS credential storage or encrypted secrets management. Provide a safe `.env.example` containing placeholders only. Do not claim a model is available until the provider connection and model identifier have been verified.

## 8. Memory and personalization engine

Memory categories:
- Short-term conversation context.
- Long-term user-approved memory.
- Episodic interaction records.
- Semantic knowledge.
- Procedural preferences and workflows.
- User profile and preferences.
- Project-specific memory.
- Agent-private working context.
- Explicitly shared agent context.

Requirements:
- User-scoped access controls.
- Clear provenance and timestamps.
- Search, review, correction, export, and deletion.
- Retention policies.
- Data minimization.
- Separation of private agent context and shared project context.
- No cross-user memory leakage.
- Sensitive-data safeguards and consent-aware handling.

## 9. RAG knowledge engine

Supported ingestion formats:
PDF, DOCX, TXT, Markdown, CSV, XLSX, JSON, HTML, and source code.

Pipeline:
`IMPORT → EXTRACT → NORMALIZE → CHUNK → EMBED → INDEX → RETRIEVE → RERANK → GENERATE → CITE`

Use a pluggable vector-store adapter; Qdrant is the preferred initial option. Store document metadata, source path, ingestion time, chunk identity, and access policy. Responses must cite retrieved documents when factual claims depend on them. Handle deleted or updated source documents and prevent retrieval across unauthorized users or workspaces.

## 10. Voice engine

Capabilities:
- Korean and English speech-to-text.
- Text-to-speech.
- Push-to-talk and optional wake-word mode.
- Streaming voice interaction.
- Interrupt and mute controls.
- Configurable voice profiles.
- Speech speed and volume controls.
- Clear microphone permission indicators.

Use original or properly licensed voices. Do not clone actors or real people without authorization. Voice recording retention must be configurable and transparent.

## 11. Vision and multimodal engine

Capabilities:
- Image understanding.
- OCR.
- Document and chart interpretation.
- User-provided screenshot analysis.
- Optional video-frame analysis.
- Camera input with explicit permission.
- Multimodal model adapters.

Camera, microphone, screen capture, and file access must be permission-gated and visibly indicated. Do not perform covert recording or surveillance.

## 12. Research and science engine

Support research assistance in:
- Artificial intelligence and machine learning.
- Computer science and software engineering.
- Mathematics and statistics.
- Physics and engineering.
- Biology, biochemistry, and related sciences.
- Law and other knowledge domains where appropriate.

Functions:
- Literature search and source evaluation.
- Hypothesis and experiment planning.
- Mathematical derivation assistance.
- Dataset inspection and analysis.
- Reproducibility checklists.
- Research-note and report generation.
- Citation management.
- Explicit separation of established evidence and speculative interpretation.

Do not present generated conclusions as experimentally verified results.

## 13. Software engineering engine

Functions:
- Requirements analysis.
- Architecture and interface design.
- Code generation and explanation.
- Code review and refactoring.
- Debugging.
- Unit, integration, and end-to-end test generation.
- API and database development.
- Git workflows.
- CI/CD configuration.
- Build, packaging, and release support.
- Technical documentation.

Supported language targets should include Python, TypeScript, JavaScript, Rust, C, C++, C#, Java, and SQL as needed.

Code execution must occur in a sandbox with resource limits, network restrictions by default, filesystem boundaries, and explicit approval for privileged operations.

## 14. Robotics simulation engine

Initial scope is simulation-first:
- 2D/3D robot representations.
- Virtual movement and task simulation.
- Joint and kinematic modeling.
- Collision detection.
- Physics integration.
- Simulation logs and replay.
- ROS 2 integration adapter where appropriate.

Physical robot control is out of scope until a separate safety case, hardware-specific validation, emergency-stop design, and explicit user authorization are completed. Never allow an AI agent to independently operate hazardous machinery.

## 15. Platform architecture

### Windows
- Windows 10/11 support, subject to dependency compatibility.
- Desktop client.
- Local model integration.
- Secure file selection.
- System status and approved automation.

### Web
- Responsive dashboard.
- Authentication and session management.
- AI chat and agent controls.
- Project and task management.
- Administrative settings.

### Mobile
- Android and iOS clients.
- Chat and voice interface.
- Push notifications with user consent.
- Task status and approval workflows.

All clients should use versioned APIs and shared domain contracts. Do not expose privileged backend credentials in client applications.

## 16. Recommended technology baseline

| Layer | Preferred technology |
|---|---|
| Backend | Python 3.11+, FastAPI, Pydantic |
| Web | React, TypeScript, Next.js |
| Desktop | Tauri + Rust |
| Mobile | React Native |
| AI/ML | PyTorch, Transformers, provider adapters |
| Local inference | Ollama-compatible adapter |
| Relational database | PostgreSQL; SQLite for local/single-user mode |
| Cache/queue | Redis where operationally justified |
| Vector database | Qdrant |
| Containers | Docker |
| CI | GitHub Actions |
| Testing | pytest, frontend test runner, Playwright |
| Observability | Structured logs, metrics, tracing |

Pin and verify actual dependency versions during implementation. Do not assume compatibility without testing.

## 17. DOOM HUD interface

Visual direction:
- Near-black surfaces.
- Doom green accents.
- Metallic silver.
- Deep red and restrained gold.
- High-contrast, accessible typography.
- Responsive layouts and reduced-motion support.

Required navigation:
- HOME
- DOOM CORE
- AI ASSISTANTS
- MULTI-AGENT
- SCHEMEBOTS
- DOOMBOTS
- SERVO-GUARDS
- AI CHAT
- VOICE
- VISION
- RESEARCH LAB
- ENGINEERING LAB
- ROBOTICS LAB
- MEMORY CENTER
- KNOWLEDGE BASE
- AUTOMATION
- PROJECTS
- SECURITY CENTER
- MODEL MANAGER
- SETTINGS

Required UI states:
- Agent availability and health.
- Current task and progress.
- Approval requests.
- Tool execution status.
- Errors and retry actions.
- Model/provider health.
- Memory and privacy controls.
- Emergency stop for running workflows.

Do not use copyrighted Marvel logos or character artwork unless licensed; create original visual assets.

## 18. Database domain model

Initial entities:
- users
- user_profiles
- organizations
- business_divisions
- projects
- tasks
- agents
- agent_capabilities
- agent_permissions
- model_providers
- models
- conversations
- messages
- memories
- knowledge_documents
- document_chunks
- embeddings_metadata
- agent_runs
- tool_executions
- approval_requests
- automations
- schedules
- robot_profiles
- robot_simulations
- system_events
- audit_logs
- user_settings

Use migrations, constraints, indexes, transaction boundaries, backup/restore procedures, and data-retention policies. Define tenant and ownership boundaries before enabling multi-user access.

## 19. Security and governance

Implement:
- Authentication and secure session handling.
- RBAC and least privilege.
- Secret encryption and rotation.
- Input validation and output encoding.
- CSRF protection where applicable.
- SQL injection and XSS defenses.
- SSRF and unsafe URL protections.
- Prompt-injection-aware tool boundaries.
- Sandboxed code execution.
- File path and upload validation.
- Network egress controls.
- Rate limits and abuse prevention.
- Audit logging.
- Backup and recovery.
- Dependency and container scanning.
- User data export and deletion.
- Approval gates for consequential actions.

Never implement stealth persistence, credential theft, unauthorized access, privilege escalation, destructive automation, or control evasion.

## 20. Repository layout

```text
doom-unified-ai/
  apps/
    desktop/
    web/
    mobile/
  backend/
    api/
    core/
    orchestrator/
    agents/
      inspired/
      solutions/
    engines/
      llm/
      memory/
      rag/
      voice/
      vision/
      research/
      coding/
      robotics/
      automation/
      security/
    database/
    services/
  packages/
    contracts/
    shared/
    ui/
  infrastructure/
  config/
  scripts/
  tests/
    unit/
    integration/
    e2e/
    security/
  docs/
  assets/
  README.md
  AGENTS.md
  pyproject.toml
  .env.example
  .gitignore
```

Adapt the layout to the existing repository after inspection; do not overwrite existing work blindly.

## 21. Development roadmap

1. Repository audit, requirements, and risk register.
2. Architecture decision records and domain contracts.
3. Development environment and CI baseline.
4. Authentication, authorization, and user settings.
5. DOOM CORE API and agent registry.
6. Single-agent execution lifecycle.
7. Multi-agent orchestration and approval gates.
8. Provider adapters and model management.
9. Conversation and memory services.
10. RAG ingestion and retrieval.
11. SCHEMEBOTS strategy workflows.
12. DOOMBOTS bounded agent runtime.
13. SERVO-GUARDS defensive security monitoring.
14. Specialist research and engineering agents.
15. Voice and multimodal vision.
16. Developer tooling and sandboxed execution.
17. Robotics simulation.
18. Web dashboard.
19. Windows desktop application.
20. Mobile application.
21. End-to-end integration and performance testing.
22. Security review, documentation, packaging, and release.

Deliver incrementally. Establish a working vertical slice before expanding to all modules.

## 22. Quality gates and acceptance criteria

A feature is complete only when:
- Its requirements and permissions are documented.
- Implementation exists in the repository.
- Automated tests pass.
- Relevant failure paths are tested.
- Security and privacy implications are reviewed.
- User-facing behavior is documented.
- Build or deployment verification is recorded.

Test:
- Authentication and authorization boundaries.
- Agent routing and cancellation.
- Multi-agent failure and timeout handling.
- User and agent memory isolation.
- RAG retrieval and citations.
- Provider errors and rate limits.
- Voice and vision permission flows.
- Sandboxed code execution.
- Database migrations and recovery.
- Windows, web, Android, and iOS build paths.
- Accessibility and responsive behavior.
- Security and dependency scanning.

Use explicit statuses: COMPLETED, PARTIALLY IMPLEMENTED, NOT IMPLEMENTED, BLOCKED, and REQUIRES VERIFICATION.

## 23. Required deliverables

- Source code and repository documentation.
- DOOM CORE and agent registry.
- Agent implementations and orchestration.
- Local/cloud model adapters.
- Memory and RAG systems.
- Voice and vision modules.
- Research and software engineering workflows.
- Robotics simulation module.
- Windows, web, and mobile clients.
- Database schema and migrations.
- API documentation.
- Automated test suites and reports.
- Security and privacy documentation.
- Installation, configuration, backup, and user guides.
- Reproducible build and deployment instructions.

## 24. Instructions to the coding agent

Begin by inspecting the repository, its current branch, working tree, existing architecture, and project conventions. Preserve existing functionality. Before any destructive change, create a recoverable backup or a dedicated branch and explain the proposed change.

Then:
1. Produce a concise repository audit.
2. Identify the smallest useful end-to-end milestone.
3. Write or update architecture and implementation plans.
4. Implement a working vertical slice.
5. Run tests, linting, type checks, and builds.
6. Fix regressions.
7. Document actual results and remaining gaps.
8. Continue through the roadmap in reviewable increments.

Do not fabricate files, test results, integrations, model availability, deployment success, or completion status. Do not attempt to implement all 22 roadmap steps in one unreviewed change. Prefer small, coherent commits and pull requests.

### Final directive

Build PROJECT DOOM UNIFIED AI V2.0 as a secure, maintainable, extensible, and genuinely executable unified AI ecosystem for Windows, Web, and Mobile.

**PROJECT:** PROJECT DOOM UNIFIED AI  
**VERSION:** V2.0.0 OFFICIAL  
**PARENT:** DOOM INDUSTRIES  
**AI DIVISION:** DOOM SOLUTIONS  
**OPERATION:** UNIFIED  
**PLATFORMS:** WINDOWS + WEB + MOBILE  
**SCOPE:** ALL  
**PRODUCT OWNER:** KIM DOJUN

**BEGIN WITH REPOSITORY AUDIT, THEN IMPLEMENT IN VERIFIED MILESTONES.**
