"""Execution worker entrypoint.

Phase 1 exposes only a liveness endpoint. Isolated, resource-limited execution
(`POST /execute`, `POST /run-tests`) is implemented in Phase 6 using one
short-lived Docker container per submission (see `app/runner.py`).
"""
from fastapi import FastAPI

from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


@app.get("/health", tags=["health"], summary="Execution worker liveness")
def health() -> dict:
    return {
        "status": "ok",
        "service": "execution-worker",
        "environment": settings.environment,
        "supported_languages": ["python", "javascript"],
    }


@app.get("/", include_in_schema=False)
def root() -> dict:
    return {"service": settings.app_name, "health": "/health", "docs": "/docs"}
