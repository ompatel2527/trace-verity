from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import api_router
from app.api.v1 import research_runs
from app.config import settings
from app.db.session import create_db_and_tables

app = FastAPI(
    title="TraceVerity API",
    description="Backend API for evidence-grounded AI research workflows.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)
app.include_router(research_runs.router)


@app.on_event("startup")
def on_startup() -> None:
    create_db_and_tables()


@app.get("/health")
async def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "traceverity-backend",
        "environment": settings.app_env,
    }
