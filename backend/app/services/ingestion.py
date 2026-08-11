from datetime import UTC, datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.research_run import ResearchRun
from app.models.source import Source
from app.models.source_chunk import SourceChunk
from app.services.fetcher import SourceFetcher, SourceFetchError
from app.services.parsing import DocumentParser


class SourceIngestionService:
    def __init__(
        self,
        db: Session,
        fetcher: SourceFetcher | None = None,
        parser: DocumentParser | None = None,
    ) -> None:
        self.db = db
        self.fetcher = fetcher or SourceFetcher()
        self.parser = parser or DocumentParser(
            max_chunk_chars=settings.max_source_chunk_chars,
            overlap_chars=settings.source_chunk_overlap_chars,
        )

    def ingest_sources_for_run(self, research_run: ResearchRun) -> tuple[list[Source], list[SourceChunk]]:
        sources = self._sources_for_run(research_run.id)
        for source in sources:
            self.ingest_source(source)
        research_run.status = "parsed"
        self.db.commit()
        return self._sources_for_run(research_run.id), self._chunks_for_run(research_run.id)

    def ingest_source(self, source: Source) -> list[SourceChunk]:
        self.db.execute(delete(SourceChunk).where(SourceChunk.source_id == source.id))
        try:
            fetch_result = self.fetcher.fetch(source.url)
            parsed = self.parser.parse(
                fetch_result.content,
                fetch_result.content_type,
                fetch_result.url,
            )
        except (SourceFetchError, RuntimeError, ValueError) as exc:
            source.parse_status = "failed"
            source.content_type = source.content_type or "unknown"
            source.snippet = source.snippet or str(exc)[:500]
            self.db.flush()
            return []

        if parsed.title and source.title.startswith("Research overview for"):
            source.title = parsed.title
        source.url = fetch_result.url
        source.content_type = parsed.content_type
        source.fetched_at = datetime.now(UTC)
        source.parse_status = "parsed" if parsed.chunks else "empty"
        chunks: list[SourceChunk] = []
        for chunk in parsed.chunks:
            source_chunk = SourceChunk(
                source_id=source.id,
                chunk_index=chunk.chunk_index,
                page_number=chunk.page_number,
                text=chunk.text,
                char_start=chunk.char_start,
                char_end=chunk.char_end,
            )
            self.db.add(source_chunk)
            chunks.append(source_chunk)
        self.db.flush()
        return chunks

    def _sources_for_run(self, research_run_id: str) -> list[Source]:
        statement = select(Source).where(Source.research_run_id == research_run_id)
        return list(self.db.scalars(statement).all())

    def _chunks_for_run(self, research_run_id: str) -> list[SourceChunk]:
        statement = (
            select(SourceChunk)
            .join(Source)
            .where(Source.research_run_id == research_run_id)
            .order_by(SourceChunk.source_id, SourceChunk.chunk_index)
        )
        return list(self.db.scalars(statement).all())
