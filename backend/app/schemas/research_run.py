from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.project import ProjectRead
from app.schemas.research_plan import ResearchPlanRead


class ResearchRunCreate(BaseModel):
    topic: str = Field(min_length=3, max_length=4000)
    project_id: str | None = None
    project_name: str | None = Field(default=None, min_length=1, max_length=160)
    idempotency_key: str | None = Field(default=None, min_length=1, max_length=120)


class ResearchRunRead(BaseModel):
    id: str
    project_id: str
    idempotency_key: str | None = None
    topic: str
    status: str
    created_at: datetime
    updated_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
    project: ProjectRead
    plan: ResearchPlanRead | None = None

    model_config = ConfigDict(from_attributes=True)
