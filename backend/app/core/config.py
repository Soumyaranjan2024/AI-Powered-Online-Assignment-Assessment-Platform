"""Application configuration loaded from environment variables / .env.

Secrets are never hard-coded here; `.env.example` documents every variable.
"""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        # backend/ is the working dir at runtime, so look one level up first.
        env_file=("../.env", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # general
    app_name: str = "AI-Powered Online Assignment & Assessment Platform"
    environment: str = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # database
    database_url: str = "postgresql+psycopg://assess:assess@localhost:5432/assessment"

    # auth
    jwt_secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7

    # cors (comma separated)
    backend_cors_origins: str = "http://localhost:5173"

    # internal services
    ai_service_url: str = "http://localhost:8001"
    execution_worker_url: str = "http://localhost:8002"
    execution_timeout_seconds: int = 10

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.backend_cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Cached settings accessor so the env is read once per process."""
    return Settings()
