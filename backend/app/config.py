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

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
