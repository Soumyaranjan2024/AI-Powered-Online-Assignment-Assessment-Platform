"""Version 1 API router. New domain routers are registered here."""
from fastapi import APIRouter

from app.api.v1 import health

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])

# Phase 2+ routers (registered as they are implemented):
# api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
# api_router.include_router(assignments.router, prefix="/assignments", tags=["assignments"])
# api_router.include_router(questions.router, prefix="/questions", tags=["questions"])
# api_router.include_router(attempts.router, prefix="/attempts", tags=["attempts"])
