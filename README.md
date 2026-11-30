# AI-Powered Online Assignment & Assessment Platform

A professional platform where teachers create and publish assignments/exams, and
students attend them online. It includes **AI agents** for answer evaluation,
skill-gap analysis, teacher assistance and reporting, plus a multi-layer
**anti-cheating / integrity monitoring** system with human review and appeals.

> **Status:** Phase 1 (foundation) complete. See [docs/PHASES.md](docs/PHASES.md).

## Stack

| Layer | Technology |
|---|---|
| Frontend | React + Vite + TypeScript, Monaco Editor |
| Backend | Python FastAPI, SQLAlchemy 2.0, Pydantic v2 |
| Database | PostgreSQL 16 (Alembic migrations) |
| AI | LLM API (structured outputs + tool calling), scikit-learn |
| Code execution | Isolated Docker workers |
| API testing | Swagger (built-in) + Postman |

## Repository layout

```
frontend/          React SPA (auth, teacher & student dashboards, exam UI)
backend/           FastAPI modular monolith (auth, assignments, scoring, RBAC)
ai-service/        FastAPI microservice hosting the AI agents
execution-worker/  Isolated Docker-based code execution service
database/          Canonical SQL schema + seed/migration helpers
docs/              Architecture, ER diagram, DB, API contracts, guides
tests/             Cross-service integration tests
```

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [ER diagram](docs/ER_DIAGRAM.md)
- [Database](docs/DATABASE.md)
- [API contracts](docs/API_CONTRACTS.md)
- [Installation](docs/INSTALLATION.md)
- [Contributing / team workflow](docs/CONTRIBUTING.md)
- [Phase checklist](docs/PHASES.md)

## Quick start

```powershell
Copy-Item .env.example .env
docker compose up -d postgres            # PostgreSQL 16

cd backend ; python -m venv .venv ; .\.venv\Scripts\Activate.ps1 ; pip install -r requirements.txt ; uvicorn app.main:app --reload --port 8000
cd frontend ; npm install ; npm run dev  # http://localhost:5173
```

Full instructions: [docs/INSTALLATION.md](docs/INSTALLATION.md).

## Team

| Member | Role |
|---|---|
| 1 | Team Leader — architecture, auth, integration, GitHub |
| 2 | Frontend — dashboards, exam interface |
| 3 | Backend — database, APIs, scoring, reports |
| 4 | AI/Agent — evaluation, skill-gap, integrity, question generation |

## Core principles

- MCQ and programming scoring are **deterministic**; the LLM never overrides them.
- Anti-cheating signals are **advisory only** — no automatic accusations; human
  review and appeals are mandatory.
- Secrets live in env vars; every endpoint validates input and enforces RBAC.
