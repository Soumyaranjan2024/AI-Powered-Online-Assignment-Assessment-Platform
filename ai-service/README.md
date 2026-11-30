# AI Service

Internal FastAPI microservice that hosts the platform's LLM agents. Called only
by the backend (never by the browser).

## Status

Phase 1: **scaffold only** — liveness endpoint implemented. Agents are added in
Phases 7-9 (see [../docs/PHASES.md](../docs/PHASES.md)).

## Planned agents (`app/agents/`)

| Module | Contract endpoint | Phase |
|---|---|---|
| `answer_evaluation.py` | `POST /agents/evaluate-answer` | 7 |
| `skill_gap.py` | `POST /agents/skill-gap` | 7 |
| `integrity.py` | `POST /agents/integrity-analysis` | 8 |
| `question_generation.py` | `POST /agents/generate-questions` | 9 |
| `reporting.py` | `POST /agents/generate-report` | 10 |

## Run

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

Requires `LLM_API_KEY` in the root `.env`.
