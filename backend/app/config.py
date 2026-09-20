from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    log_level: str = "info"
    database_url: str = "postgresql+psycopg://traceverity:traceverity@postgres:5432/traceverity"
    redis_url: str = "redis://redis:6379/0"
    openai_api_key: str | None = None
    openai_model: str = "gpt-5"
    search_provider: str = "local"
    max_search_results_per_query: int = 3
    fetch_timeout_seconds: float = 15.0
    max_source_chunk_chars: int = 1400
    source_chunk_overlap_chars: int = 180
    max_evidence_per_chunk: int = 2
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    export_dir: str = "exports"
    demo_user_email: str = "demo@traceverity.local"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @field_validator("database_url")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        if value.startswith("postgres://"):
            return value.replace("postgres://", "postgresql+psycopg://", 1)
        if value.startswith("postgresql://"):
            return value.replace("postgresql://", "postgresql+psycopg://", 1)
        return value

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
