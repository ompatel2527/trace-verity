import asyncio
import json
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session

from app.api.deps import require_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.evidence import EvidenceRunRead
from app.schemas.export import ExportRead
from app.schemas.report import ReportRead, ReportSectionRead, ReportSectionUpdate
from app.schemas.research_plan import ResearchPlanRead
from app.schemas.research_run import ResearchRunCreate, ResearchRunRead
from app.schemas.search import SearchRunRead, SourceIngestionRead, SourceReviewRead
from app.schemas.verification import VerificationRunRead
from app.services.citation_verifier import CitationVerifierService
from app.services.evidence_extractor import EvidenceExtractorService
from app.services.exports import ExportService
from app.services.ingestion import SourceIngestionService
from app.services.pipeline import ResearchPipelineService
from app.services.planner import PlannerService
from app.services.progress import ProgressService
from app.services.report_writer import ReportWriterService
from app.services.research_runs import ProjectNotFoundError, ResearchRunService
from app.services.search import SearchService

router = APIRouter(prefix="/research-runs", tags=["research-runs"])
DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(require_current_user)]


@router.get("", response_model=list[ResearchRunRead])
def list_research_runs(db: DbSession, current_user: CurrentUser, limit: int = 20) -> list[ResearchRunRead]:
    return ResearchRunService(db).list_recent(limit, current_user)


@router.post("", response_model=ResearchRunRead, status_code=status.HTTP_201_CREATED)
def create_research_run(
    payload: ResearchRunCreate,
    db: DbSession,
    current_user: CurrentUser,
) -> ResearchRunRead:
    service = ResearchRunService(db)
    try:
        return service.create(payload, current_user)
    except ProjectNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.get("/{research_run_id}", response_model=ResearchRunRead)
def get_research_run(
    research_run_id: str,
    db: DbSession,
    current_user: CurrentUser,
) -> ResearchRunRead:
    service = ResearchRunService(db)
    research_run = service.get(research_run_id, current_user)
    if research_run is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research run not found",
        )
    return research_run


@router.post("/{research_run_id}/plan", response_model=ResearchPlanRead)
def plan_research_run(
    research_run_id: str,
    db: DbSession,
    current_user: CurrentUser,
) -> ResearchPlanRead:
    research_run = _get_existing_run(research_run_id, db, current_user)
    return PlannerService(db).create_or_replace_plan(research_run)


@router.post("/{research_run_id}/search", response_model=SearchRunRead)
def search_research_run(
    research_run_id: str,
    db: DbSession,
    current_user: CurrentUser,
) -> SearchRunRead:
    research_run = _get_existing_run(research_run_id, db, current_user)
    try:
        queries, sources = SearchService(db).search_for_run(research_run)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return SearchRunRead(queries=queries, sources=sources)


@router.post("/{research_run_id}/ingest", response_model=SourceIngestionRead)
def ingest_research_run_sources(
    research_run_id: str,
    db: DbSession,
    current_user: CurrentUser,
) -> SourceIngestionRead:
    research_run = _get_existing_run(research_run_id, db, current_user)
    sources, chunks = SourceIngestionService(db).ingest_sources_for_run(research_run)
    return SourceIngestionRead(sources=sources, chunks=chunks)


@router.post("/{research_run_id}/evidence", response_model=EvidenceRunRead)
def extract_research_run_evidence(
    research_run_id: str,
    db: DbSession,
    current_user: CurrentUser,
) -> EvidenceRunRead:
    research_run = _get_existing_run(research_run_id, db, current_user)
    try:
        evidence = EvidenceExtractorService(db).extract_for_run(research_run)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return EvidenceRunRead(evidence=evidence)


@router.get("/{research_run_id}/sources", response_model=SourceReviewRead)
def get_research_run_sources(
    research_run_id: str,
    db: DbSession,
    current_user: CurrentUser,
) -> SourceReviewRead:
    research_run = _get_existing_run(research_run_id, db, current_user)
    ingestion = SourceIngestionService(db)
    sources = ingestion._sources_for_run(research_run.id)
    chunks = ingestion._chunks_for_run(research_run.id)
    evidence = EvidenceExtractorService(db)._evidence_for_run(research_run.id)
    return SourceReviewRead(sources=sources, chunks=chunks, evidence=evidence)


@router.post("/{research_run_id}/report", response_model=ReportRead)
def build_research_run_report(
    research_run_id: str,
    db: DbSession,
    current_user: CurrentUser,
) -> ReportRead:
    research_run = _get_existing_run(research_run_id, db, current_user)
    sections, citations = ReportWriterService(db).build_basic_report(research_run)
    return ReportRead(sections=sections, citations=citations)


@router.patch("/{research_run_id}/report-sections/{section_id}", response_model=ReportSectionRead)
def update_report_section(
    research_run_id: str,
    section_id: str,
    payload: ReportSectionUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> ReportSectionRead:
    research_run = _get_existing_run(research_run_id, db, current_user)
    section = ReportWriterService(db).update_section(research_run, section_id, payload)
    if section is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report section not found")
    return section


@router.post("/{research_run_id}/verify", response_model=VerificationRunRead)
def verify_research_run_citations(
    research_run_id: str,
    db: DbSession,
    current_user: CurrentUser,
) -> VerificationRunRead:
    research_run = _get_existing_run(research_run_id, db, current_user)
    results = CitationVerifierService(db).verify_for_run(research_run)
    return VerificationRunRead(results=results)


@router.get("/{research_run_id}/report", response_model=ReportRead)
def get_research_run_report(
    research_run_id: str,
    db: DbSession,
    current_user: CurrentUser,
) -> ReportRead:
    research_run = _get_existing_run(research_run_id, db, current_user)
    sections, citations = ReportWriterService(db).build_basic_report(research_run)
    return ReportRead(sections=sections, citations=citations)


@router.post("/{research_run_id}/pipeline", response_model=ResearchRunRead)
def run_research_pipeline(
    research_run_id: str,
    db: DbSession,
    current_user: CurrentUser,
) -> ResearchRunRead:
    research_run = _get_existing_run(research_run_id, db, current_user)
    try:
        return ResearchPipelineService(db).run(research_run)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.post("/{research_run_id}/cancel", response_model=ResearchRunRead)
def cancel_research_run(
    research_run_id: str,
    db: DbSession,
    current_user: CurrentUser,
) -> ResearchRunRead:
    research_run = _get_existing_run(research_run_id, db, current_user)
    return ResearchPipelineService(db).cancel(research_run)


@router.post("/{research_run_id}/exports/pdf", response_model=ExportRead)
def export_research_run_pdf(
    research_run_id: str,
    db: DbSession,
    current_user: CurrentUser,
) -> ExportRead:
    research_run = _get_existing_run(research_run_id, db, current_user)
    return ExportService(db).create_pdf_export(research_run)


@router.get("/{research_run_id}/exports/{export_id}/download")
def download_research_run_export(
    research_run_id: str,
    export_id: str,
    db: DbSession,
    current_user: CurrentUser,
) -> FileResponse:
    research_run = _get_existing_run(research_run_id, db, current_user)
    export = ExportService(db).get_export(research_run, export_id)
    if export is None or export.file_path is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Export not found")
    return FileResponse(
        export.file_path,
        media_type="application/pdf",
        filename=f"traceverity-{research_run.id}.pdf",
    )


@router.get("/{research_run_id}/events")
async def stream_research_run_events(
    research_run_id: str,
    db: DbSession,
    current_user: CurrentUser,
) -> StreamingResponse:
    service = ResearchRunService(db)
    research_run = service.get(research_run_id, current_user)
    if research_run is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research run not found",
        )

    async def event_stream() -> AsyncIterator[str]:
        timeline = ProgressService(db).timeline_for_run(research_run)
        for progress_event in timeline:
            yield f"event: progress\ndata: {progress_event.model_dump_json()}\n\n"
            await asyncio.sleep(0.05)
        payload = {"research_run_id": research_run.id, "status": research_run.status}
        yield f"event: status\ndata: {json.dumps(payload)}\n\n"
        yield "event: heartbeat\ndata: {}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


def _get_existing_run(research_run_id: str, db: Session, current_user: User):
    service = ResearchRunService(db)
    research_run = service.get(research_run_id, current_user)
    if research_run is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research run not found",
        )
    return research_run
