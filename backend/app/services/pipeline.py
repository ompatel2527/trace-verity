from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from time import sleep
from typing import TypeVar

from sqlalchemy.orm import Session

from app.models.research_run import ResearchRun
from app.services.citation_verifier import CitationVerifierService
from app.services.evidence_extractor import EvidenceExtractorService
from app.services.ingestion import SourceIngestionService
from app.services.planner import PlannerService
from app.services.report_writer import ReportWriterService
from app.services.search import SearchService

T = TypeVar("T")


class ResearchRunCancelled(RuntimeError):
    pass


@dataclass(frozen=True)
class RetryPolicy:
    attempts: int = 3
    backoff_seconds: float = 0.1


class ResearchPipelineService:
    def __init__(
        self,
        db: Session,
        retry_policy: RetryPolicy | None = None,
        cancel_requested: Callable[[ResearchRun], bool] | None = None,
    ) -> None:
        self.db = db
        self.retry_policy = retry_policy or RetryPolicy()
        self.cancel_requested = cancel_requested or (lambda _run: False)

    def run(self, research_run: ResearchRun) -> ResearchRun:
        if research_run.status in {"verified", "cancelled"}:
            return research_run

        research_run.status = "running"
        research_run.started_at = research_run.started_at or datetime.now(UTC)
        self.db.commit()

        try:
            self._check_cancelled(research_run)
            self._with_retry("plan", lambda: PlannerService(self.db).create_or_replace_plan(research_run))
            self._check_cancelled(research_run)
            self._with_retry("search", lambda: SearchService(self.db).search_for_run(research_run))
            self._check_cancelled(research_run)
            self._with_retry(
                "ingest",
                lambda: SourceIngestionService(self.db).ingest_sources_for_run(research_run),
            )
            self._check_cancelled(research_run)
            self._with_retry(
                "evidence",
                lambda: EvidenceExtractorService(self.db).extract_for_run(research_run),
            )
            self._check_cancelled(research_run)
            self._with_retry("report", lambda: ReportWriterService(self.db).build_basic_report(research_run))
            self._check_cancelled(research_run)
            self._with_retry("verify", lambda: CitationVerifierService(self.db).verify_for_run(research_run))
            research_run.completed_at = datetime.now(UTC)
            self.db.commit()
        except ResearchRunCancelled:
            research_run.status = "cancelled"
            research_run.completed_at = datetime.now(UTC)
            self.db.commit()
        except Exception:
            research_run.status = "failed"
            research_run.completed_at = datetime.now(UTC)
            self.db.commit()
            raise

        self.db.refresh(research_run)
        return research_run

    def cancel(self, research_run: ResearchRun) -> ResearchRun:
        if research_run.status not in {"verified", "failed", "cancelled"}:
            research_run.status = "cancelled"
            research_run.completed_at = datetime.now(UTC)
            self.db.commit()
            self.db.refresh(research_run)
        return research_run

    def _with_retry(self, step: str, operation: Callable[[], T]) -> T:
        last_error: Exception | None = None
        for attempt in range(1, self.retry_policy.attempts + 1):
            try:
                return operation()
            except ValueError:
                raise
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                if attempt < self.retry_policy.attempts:
                    sleep(self.retry_policy.backoff_seconds * attempt)
        raise RuntimeError(f"Pipeline step failed after retries: {step}") from last_error

    def _check_cancelled(self, research_run: ResearchRun) -> None:
        self.db.refresh(research_run)
        if research_run.status == "cancelled" or self.cancel_requested(research_run):
            raise ResearchRunCancelled()
