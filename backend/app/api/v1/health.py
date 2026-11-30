"""Health check endpoints.

Kept dependency-free (no database access) so orchestration and CI can probe
liveness even before the database is available.
"""
from datetime import datetime, timezone

from fastapi import APIRouter

from app.core.config import get_settings

router = APIRouter()


@router.get("/health", summary="Service liveness")
def health() -> dict:
    settings = get_settings()
    return {
        "status": "ok",
        "service": "backend",
        "environment": settings.environment,
        "version": "0.1.0",
        "time": datetime.now(timezone.utc).isoformat(),
    }
