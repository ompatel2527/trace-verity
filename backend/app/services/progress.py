from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.citation import Citation
from app.models.evidence import Evidence
from app.models.report_section import ReportSection
from app.models.research_run import ResearchRun
from app.models.search_query import SearchQuery
from app.models.source import Source
from app.models.source_chunk import SourceChunk
from app.models.verification_result import VerificationResult
from app.schemas.progress import ProgressEvent


class ProgressService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def timeline_for_run(self, research_run: ResearchRun) -> list[ProgressEvent]:
        checks = [
            ("planning", research_run.plan is not None, "Research plan created"),
            ("searching", self._count(SearchQuery, research_run.id) > 0, "Search queries generated"),
            ("fetching", self._count(Source, research_run.id) > 0, "Candidate sources stored"),
            ("parsing", self._chunk_count(research_run.id) > 0, "Source chunks parsed"),
            (
                "extracting_evidence",
                self._count(Evidence, research_run.id) > 0,
                "Evidence records extracted",
            ),
            (
                "writing_report",
                self._count(ReportSection, research_run.id) > 0,
                "Report sections drafted",
            ),
            (
                "verifying_citations",
                self._verification_count(research_run.id) > 0,
                "Citation verification completed",
            ),
        ]
        first_pending_seen = False
        events: list[ProgressEvent] = []
        for step, complete, message in checks:
            if complete:
                status = "complete"
            elif not first_pending_seen:
                status = "active"
                first_pending_seen = True
            else:
                status = "pending"
            events.append(ProgressEvent(step=step, status=status, message=message))
        return events

    def _count(self, model, research_run_id: str) -> int:
        statement = select(func.count()).select_from(model).where(model.research_run_id == research_run_id)
        return int(self.db.scalar(statement) or 0)

    def _chunk_count(self, research_run_id: str) -> int:
        statement = (
            select(func.count())
            .select_from(SourceChunk)
            .join(Source)
            .where(Source.research_run_id == research_run_id)
        )
        return int(self.db.scalar(statement) or 0)

    def _verification_count(self, research_run_id: str) -> int:
        statement = (
            select(func.count())
            .select_from(VerificationResult)
            .join(Citation)
            .where(Citation.research_run_id == research_run_id)
        )
        return int(self.db.scalar(statement) or 0)
