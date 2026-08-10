from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.base import Base
from app.schemas.research_run import ResearchRunCreate
from app.services.planner import PlannerService
from app.services.report_writer import ReportWriterService
from app.services.research_runs import ResearchRunService
from app.services.search import SearchService, canonicalize_url


def make_session() -> Session:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    return Session(engine)


def make_research_run(db: Session):
    return ResearchRunService(db).create(
        ResearchRunCreate(
            topic="AI citation verification",
            project_name="TraceVerity Tests",
        )
    )


def test_planner_creates_fallback_plan_without_api_key() -> None:
    db = make_session()
    research_run = make_research_run(db)

    plan = PlannerService(db).create_or_replace_plan(research_run)

    assert plan.research_run_id == research_run.id
    assert "AI citation verification" in plan.objective
    assert len(plan.key_questions) >= 3
    assert research_run.status == "planned"


def test_search_generates_queries_and_deduped_sources() -> None:
    db = make_session()
    research_run = make_research_run(db)
    PlannerService(db).create_or_replace_plan(research_run)

    queries, sources = SearchService(db).search_for_run(research_run)
    second_queries, second_sources = SearchService(db).search_for_run(research_run)

    assert len(queries) >= 3
    assert all(query.status == "complete" for query in queries)
    assert len(sources) >= 3
    assert len(second_queries) == len(queries)
    assert len(second_sources) == len(sources)
    assert research_run.status == "searched"


def test_report_writer_builds_sections_and_metadata_citations() -> None:
    db = make_session()
    research_run = make_research_run(db)
    PlannerService(db).create_or_replace_plan(research_run)
    SearchService(db).search_for_run(research_run)

    sections, citations = ReportWriterService(db).build_basic_report(research_run)

    assert len(sections) >= 4
    assert citations
    assert all(citation.status == "metadata_only" for citation in citations)
    assert research_run.status == "reported"


def test_canonicalize_url_removes_tracking_and_fragments() -> None:
    canonical = canonicalize_url("HTTPS://Example.com/path/?utm_source=x&q=trace#section")

    assert canonical == "https://example.com/path?q=trace"

