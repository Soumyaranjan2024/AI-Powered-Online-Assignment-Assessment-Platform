# Installation & Development Guide

## 1. Prerequisites

| Tool | Version used | Check |
|---|---|---|
| Git | 2.53+ | `git --version` |
| Python | 3.13 | `python --version` |
| Node.js / npm | 22 / 10 | `node --version`, `npm --version` |
| Docker | 29+ | `docker --version` |
| PostgreSQL | 16 (via Docker) | `docker compose up -d postgres` |

## 2. Clone & configure

```powershell
git clone https://github.com/Soumyaranjan2024/AI-Powered-Online-Assignment-Assessment-Platform.git
cd "AI-Powered-Online-Assignment-Assessment-Platform"
Copy-Item .env.example .env
```

## 3. Database (Docker)

```powershell
docker compose up -d postgres
# optional admin UI at http://localhost:5050
docker compose up -d pgadmin
```

## 4. Backend (FastAPI)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1        # Windows PowerShell
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

- Swagger UI: http://localhost:8000/docs
- Health: http://localhost:8000/api/v1/health
- Tests: `pytest`

## 5. AI service (FastAPI)

```powershell
cd ai-service
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

Set `LLM_API_KEY` in `.env`. Health: http://localhost:8001/health

## 6. Execution worker (Docker sandbox)

```powershell
cd execution-worker
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8002
```

Requires a running Docker daemon. Health: http://localhost:8002/health

## 7. Frontend (React + Vite)

```powershell
cd frontend
npm install
npm run dev
```

- App: http://localhost:5173

## 8. Run everything (quick reference)

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000/api/v1 |
| Backend Swagger | http://localhost:8000/docs |
| AI service | http://localhost:8001 |
| Execution worker | http://localhost:8002 |
| pgAdmin | http://localhost:5050 |

## 9. Troubleshooting

- **Port in use:** change the port flag (`--port`) or stop the conflicting process.
- **PowerShell script blocked:** `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.
- **DB connection refused:** confirm `docker compose ps` shows postgres healthy and `.env` DSN matches.
- **psql not found:** you don't need a local client; use `docker compose exec postgres psql`.
