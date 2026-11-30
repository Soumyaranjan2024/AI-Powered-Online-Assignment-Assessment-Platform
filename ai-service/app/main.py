"""AI service entrypoint.

Phase 1 exposes only a liveness endpoint. The specialized agents (answer
evaluation, skill-gap, integrity analysis, question generation, reporting) are
implemented in Phases 7-9 under `app/agents/`.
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


@app.get("/health", tags=["health"], summary="AI service liveness")
def health() -> dict:
    return {
        "status": "ok",
        "service": "ai-service",
        "environment": settings.environment,
        "llm_provider": settings.llm_provider,
        "llm_configured": settings.llm_configured,
    }


@app.get("/", include_in_schema=False)
def root() -> dict:
    return {"service": settings.app_name, "health": "/health", "docs": "/docs"}
