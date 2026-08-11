from datetime import datetime

from pydantic import BaseModel, ConfigDict


class EvidenceRead(BaseModel):
    id: str
    research_run_id: str
    source_chunk_id: str | None
    claim: str
    evidence_text: str
    relevance_score: float
    confidence: float
    tags: list[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EvidenceRunRead(BaseModel):
    evidence: list[EvidenceRead]

