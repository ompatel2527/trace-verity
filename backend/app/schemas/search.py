from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.evidence import EvidenceRead


class SearchQueryRead(BaseModel):
    id: str
    research_run_id: str
    query: str
    source_type: str
    status: str
    results_count: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SourceRead(BaseModel):
    id: str
    research_run_id: str
    search_query_id: str | None
    url: str
    canonical_url: str
    title: str
    source_type: str
    snippet: str | None
    publisher: str | None
    parse_status: str
    content_type: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SourceChunkRead(BaseModel):
    id: str
    source_id: str
    chunk_index: int
    page_number: int | None
    text: str
    char_start: int | None
    char_end: int | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SearchRunRead(BaseModel):
    queries: list[SearchQueryRead]
    sources: list[SourceRead]


class SearchResult(BaseModel):
    url: str
    title: str = Field(min_length=1)
    snippet: str | None = None
    source_type: str = "web"
    publisher: str | None = None


class SourceIngestionRead(BaseModel):
    sources: list[SourceRead]
    chunks: list[SourceChunkRead]


class SourceReviewRead(BaseModel):
    sources: list[SourceRead]
    chunks: list[SourceChunkRead]
    evidence: list[EvidenceRead]
