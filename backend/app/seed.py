from app.db.session import SessionLocal, create_db_and_tables
from app.schemas.research_run import ResearchRunCreate
from app.services.citation_verifier import CitationVerifierService
from app.services.evidence_extractor import EvidenceExtractorService
from app.services.ingestion import SourceIngestionService
from app.services.planner import PlannerService
from app.services.report_writer import ReportWriterService
from app.services.research_runs import ResearchRunService
from app.services.search import SearchService


def seed() -> str:
    create_db_and_tables()
    db = SessionLocal()
    try:
        research_run = ResearchRunService(db).create(
            ResearchRunCreate(
                topic="How should AI research systems verify citations?",
                project_name="TraceVerity Demo",
            )
        )
        PlannerService(db).create_or_replace_plan(research_run)
        SearchService(db).search_for_run(research_run)
        SourceIngestionService(db).ingest_sources_for_run(research_run)
        try:
            EvidenceExtractorService(db).extract_for_run(research_run)
        except ValueError:
            pass
        ReportWriterService(db).build_basic_report(research_run)
        CitationVerifierService(db).verify_for_run(research_run)
        return research_run.id
    finally:
        db.close()


if __name__ == "__main__":
    run_id = seed()
    print(f"Seeded demo research run: {run_id}")
