"""Execution worker configuration."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=("../.env", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "AI-Powered Assignment Platform - Execution Worker"
    environment: str = "development"

    execution_timeout_seconds: int = 10
    sandbox_image: str = "assess-sandbox:latest"
    sandbox_memory_limit_mb: int = 256
    sandbox_cpu_limit: float = 0.5


@lru_cache
def get_settings() -> Settings:
    return Settings()
