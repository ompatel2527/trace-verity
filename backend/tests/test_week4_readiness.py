from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.config import settings
from app.db.base import Base
from app.schemas.research_run import ResearchRunCreate
from app.services.exports import ExportService
from app.services.pipeline import ResearchPipelineService
from app.services.research_runs import ProjectNotFoundError, ResearchRunService
from app.services.users import UserService


def make_session() -> Session:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    return Session(engine)


def test_research_runs_are_scoped_to_current_user() -> None:
    db = make_session()
    users = UserService(db)
    owner = users.get_or_create_by_email("owner@example.com")
    other_user = users.get_or_create_by_email("other@example.com")
    service = ResearchRunService(db)

    research_run = service.create(
        ResearchRunCreate(topic="Private citation workspace", project_name="Owner Project"),
        owner,
    )

    assert research_run.project.owner_id == owner.id
    assert service.get(research_run.id, owner) is not None
    assert service.get(research_run.id, other_user) is None
    assert service.list_recent(user=other_user) == []


def test_research_run_create_is_idempotent_per_project() -> None:
    db = make_session()
    user = UserService(db).get_or_create_by_email("demo@example.com")
    service = ResearchRunService(db)
    payload = ResearchRunCreate(
        topic="Repeatable research job",
        project_name="Idempotency Project",
        idempotency_key="repeatable-job",
    )

    first = service.create(payload, user)
    second = service.create(payload, user)

    assert second.id == first.id


def test_project_lookup_rejects_projects_owned_by_another_user() -> None:
    db = make_session()
    users = UserService(db)
    owner = users.get_or_create_by_email("owner@example.com")
    other_user = users.get_or_create_by_email("other@example.com")
    service = ResearchRunService(db)
    research_run = service.create(
        ResearchRunCreate(topic="Owned project", project_name="Scoped Project"),
        owner,
    )

    try:
        service.create(
            ResearchRunCreate(topic="Unauthorized run", project_id=research_run.project_id),
            other_user,
        )
    except ProjectNotFoundError:
        pass
    else:
        raise AssertionError("Expected ProjectNotFoundError")


def test_pdf_export_creates_downloadable_file(tmp_path: Path) -> None:
    db = make_session()
    old_export_dir = settings.export_dir
    settings.export_dir = str(tmp_path)
    research_run = ResearchRunService(db).create(
        ResearchRunCreate(topic="Exportable research report"),
    )

    try:
        export = ExportService(db).create_pdf_export(research_run)
    finally:
        settings.export_dir = old_export_dir

    assert export.status == "complete"
    assert export.file_path is not None
    assert Path(export.file_path).exists()
    assert Path(export.file_path).suffix == ".pdf"


def test_pipeline_cancel_marks_active_run_cancelled() -> None:
    db = make_session()
    research_run = ResearchRunService(db).create(
        ResearchRunCreate(topic="Cancelable research job"),
    )

    cancelled = ResearchPipelineService(db).cancel(research_run)

    assert cancelled.status == "cancelled"
    assert cancelled.completed_at is not None
