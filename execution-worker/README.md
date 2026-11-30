# Execution Worker

Internal FastAPI service that runs student code in **isolated, resource-limited
Docker containers** (one container per run). Called only by the backend.

## Status

Phase 1: **scaffold only** — liveness endpoint implemented. Execution endpoints
(`POST /execute`, `POST /run-tests`) are implemented in Phase 6.

## Sandbox image

`Dockerfile` defines the base sandbox image containing the language runtimes used
to execute submissions. Build it with:

```powershell
docker build -t assess-sandbox:latest .
```

## Run the worker service

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8002
```

Requires the Docker daemon to be running (the worker is the only component with
Docker access).
