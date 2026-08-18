from pydantic_settings import BaseSettings, SettingsConfigDict


class WorkerSettings(BaseSettings):
    app_env: str = "development"
    api_base_url: str = "http://backend:8000"
    database_url: str = "postgresql+psycopg://traceverity:traceverity@postgres:5432/traceverity"
    redis_url: str = "redis://redis:6379/0"
    traceverity_worker_email: str = "worker@traceverity.local"
    max_job_attempts: int = 3
    job_retry_backoff_seconds: float = 1.0
    job_poll_seconds: float = 30.0

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = WorkerSettings()
