# System Architecture

> AI-Powered Online Assignment & Assessment Platform
> Status: **Phase 1 – foundation**. This document is the single source of truth for
> module boundaries, data flow and ownership.

## 1. High-level overview

The platform is a modular, service-oriented system composed of **four deployable
components** that share one PostgreSQL database.

```
                          +----------------------------+
                          |        Browser (SPA)       |
                          |   React + Vite + Monaco    |
                          +-------------+--------------+
                                        | HTTPS / JSON
                                        v
                +-----------------------+-----------------------+
                |                 FastAPI Backend               |
                |  auth | assignments | questions | attempts    |
                |  submissions | scoring | results | reports    |
                |  integrity events | audit logs | RBAC        |
                +----+----------------------+-------------+-----+
                     |                      |             |
             SQLAlchemy ORM            HTTP (internal)    |
                     |                      |             |
                     v                      v             v
          +------------------+   +------------------+  +---------------------+
          |   PostgreSQL 16  |   |   AI Service     |  |  Execution Worker   |
          |  (single schema) |   |  FastAPI + LLM   |  | FastAPI + Docker    |
          |                  |   |  skills, agents  |  | sandboxed runners   |
          +------------------+   +------------------+  +---------------------+
```

### Why these four components

| Component          | Responsibility                                                                | Owner   |
|--------------------|-------------------------------------------------------------------------------|---------|
| `frontend/`        | All UI: auth, teacher dashboard, student dashboard, exam interface, reports.   | Member 2 |
| `backend/`         | Source of truth. Auth, RBAC, CRUD, scoring, orchestration, persistence.        | Member 1 + 3 |
| `ai-service/`      | LLM agents: answer evaluation, skill-gap, integrity, question generation.      | Member 4 |
| `execution-worker/`| Isolated, resource-limited execution of student code (Docker per run).         | Member 4 |

The backend is the **only** component the browser talks to. The AI service and the
execution worker are internal, invoked only by the backend. This keeps the trust
boundary and API contract small and auditable.

## 2. Data flow (core journeys)

### 2.1 Teacher creates an assignment
```
Teacher UI -> POST /api/v1/assignments           (draft)
           -> POST /api/v1/assignments/{id}/questions   (add MCQ / descriptive / programming)
           -> POST /api/v1/assignments/{id}/publish     (validates + locks ordering rules)
```

### 2.2 Student attends and submits
```
Student UI -> GET  /api/v1/assignments/available
           -> POST /api/v1/attempts                     (start; server issues timer + random seed)
           -> PUT  /api/v1/attempts/{id}/answers/...    (autosave, per question)
           -> POST /api/v1/attempts/{id}/integrity-events (batched client signals)
           -> POST /api/v1/attempts/{id}/submit
                 backend -> deterministic scoring (MCQ)            [Member 3]
                 backend -> execution-worker (programming tests)    [Member 4]
                 backend -> ai-service (descriptive evaluation)     [Member 4]  (async job)
                 backend -> ai-service (integrity analysis)         [Member 4]  (async job)
```

### 2.3 Results & reports
```
Student UI -> GET  /api/v1/attempts/{id}/result          (marks + AI feedback)
Teacher UI -> GET  /api/v1/assignments/{id}/analytics     (class-level)
           -> POST /api/v1/reports                        (generate, store, download)
```

## 3. Module boundaries (backend)

The backend is a **layered modular monolith**. Each domain module owns its own
router, schemas, service and repository. Cross-module calls go through the service
layer, never through another module's ORM models directly.

```
backend/app/
  core/            # config, security, db session, logging, exceptions
  models/          # SQLAlchemy ORM (shared, but ownership tracked in docs/DATABASE.md)
  schemas/         # Pydantic v2 request/response contracts (API contract source)
  api/v1/          # thin routers; delegate to services
  services/        # business logic per module
  repositories/    # DB access per module (optional thin layer)
  integrations/    # clients for ai-service, execution-worker, mail, storage
```

**Rule:** a router never imports another router. A service may import another
service's *interface* (function signature), never its internals.

## 4. AI agents

All agents live in `ai-service/`. Each agent:

1. receives a **typed Pydantic request**,
2. calls the LLM with **structured output + tool calling**,
3. returns a **typed Pydantic response**,
4. is recorded in `ai_agent_runs` (input hash, model, tokens, latency, status).

| Agent                     | Endpoint                          | Notes |
|---------------------------|-----------------------------------|-------|
| Answer Evaluation         | `POST /agents/evaluate-answer`    | rubric-based, returns per-concept marks + teacher-reviewable |
| Student Performance       | `POST /agents/skill-gap`          | weak/strong topics, repeated mistakes, study plan |
| Anti-Cheating (Integrity) | `POST /agents/integrity-analysis` | **advisory only**, evidence-based, never auto-accuses |
| Teacher Assistant         | `POST /agents/generate-questions` | generation requires teacher approval before publish |
| Report                    | `POST /agents/generate-report`    | narrative sections on top of deterministic aggregates |

**Ethics guardrails (enforced in code + docs):**
- Never state or imply 100% cheating detection.
- Integrity output is a *signal*, always paired with human review + appeal.
- MCQ and programming scoring are **deterministic**; the LLM never overrides them.
- LLM descriptive scores carry a confidence and are flagged for teacher confirmation.

## 5. Anti-cheating layers

| Layer                    | Where            | Signal stored as |
|--------------------------|------------------|------------------|
| Fullscreen enforcement    | frontend         | `integrity_events` (`fullscreen_exit`) |
| Tab / focus changes       | frontend         | `integrity_events` (`visibility_hidden`, `window_blur`) |
| Paste events              | frontend         | `integrity_events` (`paste`) |
| Question randomization    | backend          | attempt seed + per-student order |
| Question variants         | backend          | `question.variant_group_id` |
| Hidden test cases         | execution-worker | `question_test_cases.is_hidden` |
| Code similarity           | ai-service       | `similarity_results` |
| Submission timing         | backend          | `submissions.submitted_at` + attempt timing |
| Teacher monitoring        | frontend         | live attempt dashboard |
| Review + appeal           | backend + UI     | `integrity_reviews` |

No single signal is sufficient. A suspicious activity score is produced and a
teacher must review it before any consequence.

## 6. Technology decisions

| Concern        | Choice                      | Rationale |
|----------------|-----------------------------|-----------|
| Frontend       | React + Vite + TypeScript   | Fast dev server, type safety, matches required React.js |
| Code editor    | Monaco Editor               | Required; VS Code engine |
| Backend        | FastAPI                     | Required; async, OpenAPI/Swagger built-in |
| ORM / DB       | SQLAlchemy 2.0 + PostgreSQL 16 | Required; migrations via Alembic |
| Validation     | Pydantic v2                 | Requirement (#6) strict input validation |
| Auth           | JWT (access + refresh) + RBAC | Requirement; roles teacher/student |
| ML             | scikit-learn                | Requirement; skill-gap clustering/analysis |
| Code execution | Docker, one container/run   | Required isolated execution |
| AI             | LLM API (OpenAI-compatible) | Required structured outputs + tool calling |
| API testing    | Swagger (built-in) + Postman | Requirement |

## 7. Non-functional requirements

- **Security:** secrets only via env vars; input validation on every endpoint; RBAC on every route; hashed passwords (bcrypt); JWT expiry + refresh.
- **Integrity of assessment:** deterministic scoring path is independent of the LLM and testable without network.
- **Testability:** every module has unit tests; deterministic services mock the LLM.
- **Maintainability:** no duplicate APIs/components; reusable UI components; typed contracts shared via OpenAPI.
- **Backward compatibility:** existing API contracts are versioned under `/api/v1`; breaking changes require a new version or additive fields only.

## 8. Environments & deployment (target)

- **dev:** `docker compose up postgres`; backend `uvicorn`; ai-service `uvicorn`; frontend `vite`; execution-worker `uvicorn` + Docker socket.
- **prod (later):** containerised backend + ai-service, managed PostgreSQL, execution-worker on a dedicated host with restricted Docker access.
