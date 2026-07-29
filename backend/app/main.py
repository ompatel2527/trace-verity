from fastapi import FastAPI

from app.config import settings

app = FastAPI(
    title="TraceVerity API",
    description="Backend API for evidence-grounded AI research workflows.",
    version="0.1.0",
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "traceverity-backend",
        "environment": settings.app_env,
    }

