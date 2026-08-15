from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CitationRead(BaseModel):
    id: str
    research_run_id: str
    report_section_id: str | None
    source_id: str | None
    source_chunk_id: str | None
    evidence_id: str | None
    claim_text: str
    citation_text: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReportSectionRead(BaseModel):
    id: str
    research_run_id: str
    section_index: int
    title: str
    content: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReportRead(BaseModel):
    sections: list[ReportSectionRead]
    citations: list[CitationRead]


class ReportSectionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=240)
    content: str | None = Field(default=None, min_length=1)
