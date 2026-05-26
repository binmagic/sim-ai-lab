from __future__ import annotations

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_name: str = "AI Game Economy Lab"
    debug: bool = False

    # Database
    postgres_url: str = "postgresql+asyncpg://user:pass@localhost:5432/gamelab"
    duckdb_path: str = "data/analysis.duckdb"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Qdrant
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "agent_memory"

    # LLM providers
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    kimi_api_key: str = ""
    deepseek_api_key: str = ""
    minimax_api_key: str = ""
    glm_api_key: str = ""

    # Celery
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
