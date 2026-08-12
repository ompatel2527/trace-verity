from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.base import Base
from app.schemas.research_run import ResearchRunCreate
from app.services.research_runs import ProjectNotFoundError, ResearchRunService


def make_session() -> Session:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    return Session(engine)


def test_create_research_run_creates_default_project() -> None:
    db = make_session()
    service = ResearchRunService(db)

    research_run = service.create(ResearchRunCreate(topic="AI citation verification systems"))

    assert research_run.id is not None
    assert research_run.status == "queued"
    assert research_run.project.name == "Default Project"


def test_list_recent_research_runs_returns_newest_first() -> None:
    db = make_session()
    service = ResearchRunService(db)
    older = service.create(ResearchRunCreate(topic="Older run"))
    newer = service.create(ResearchRunCreate(topic="Newer run"))

    runs = service.list_recent()

    assert [run.id for run in runs[:2]] == [newer.id, older.id]


def test_create_research_run_rejects_unknown_project_id() -> None:
    db = make_session()
    service = ResearchRunService(db)

    try:
        service.create(
            ResearchRunCreate(
                topic="Evidence extraction from PDFs",
                project_id="missing-project-id",
            )
        )
    except ProjectNotFoundError as exc:
        assert "missing-project-id" in str(exc)
    else:
        raise AssertionError("Expected ProjectNotFoundError")
