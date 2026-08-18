from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProjectRead(BaseModel):
    id: str
    owner_id: str | None = None
    name: str = Field(min_length=1, max_length=160)
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
