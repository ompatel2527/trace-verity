from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ResearchPlanRead(BaseModel):
    id: str
    research_run_id: str
    objective: str
    key_questions: list[str]
    search_strategy: list[str]
    report_outline: list[str]
    evaluation_criteria: list[str]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ResearchPlanDraft(BaseModel):
    objective: str = Field(min_length=3)
    key_questions: list[str] = Field(min_length=1)
    search_strategy: list[str] = Field(min_length=1)
    report_outline: list[str] = Field(min_length=1)
    evaluation_criteria: list[str] = Field(min_length=1)

