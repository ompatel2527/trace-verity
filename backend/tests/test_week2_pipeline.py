from dataclasses import dataclass

import fitz
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models.citation import Citation
from app.models.source import Source
from app.schemas.report import ReportSectionUpdate
from app.schemas.research_run import ResearchRunCreate
from app.services.citation_verifier import CitationVerifierService
from app.services.evidence_extractor import EvidenceExtractorService
from app.services.fetcher import FetchResult
from app.services.ingestion import SourceIngestionService
from app.services.parsing import DocumentParser
from app.services.planner import PlannerService
from app.services.progress import ProgressService
from app.services.report_writer import ReportWriterService
from app.services.research_runs import ResearchRunService
from app.services.search import SearchService


def make_session() -> Session:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    return Session(engine)


def make_research_run(db: Session):
    return ResearchRunService(db).create(
        ResearchRunCreate(
            topic="AI citation verification",
            project_name="TraceVerity Week 2 Tests",
        )
    )


@dataclass
class FakeFetcher:
    content: bytes
    content_type: str

    def fetch(self, url: str) -> FetchResult:
        return FetchResult(url=url, content=self.content, content_type=self.content_type)


def test_html_parser_extracts_clean_chunks() -> None:
    parser = DocumentParser(max_chunk_chars=120, overlap_chars=20)
    parsed = parser.parse_html(
        b"""
        <html><head><title>Evidence Test</title><script>ignore()</script></head>
        <body><main><p>TraceVerity extracts evidence from source pages. This sentence is long
        enough to become useful evidence for a citation verification report.</p></main></body></html>
        """
    )

    assert parsed.title == "Evidence Test"
    assert "ignore" not in parsed.text
    assert parsed.chunks


def test_pdf_parser_extracts_page_numbered_chunks() -> None:
    document = fitz.open()
    page = document.new_page()
    page.insert_text(
        (72, 72),
        "PDF evidence extraction keeps page numbers for citation traceability. "
        "This page has enough text to become a chunk.",
    )
    pdf_bytes = document.tobytes()
    parser = DocumentParser(max_chunk_chars=120, overlap_chars=20)

    parsed = parser.parse_pdf(pdf_bytes)

    assert parsed.content_type == "application/pdf"
    assert parsed.chunks
    assert parsed.chunks[0].page_number == 1


def test_ingestion_stores_source_chunks_from_html() -> None:
    db = make_session()
    research_run = make_research_run(db)
    source = Source(
        research_run_id=research_run.id,
        url="https://example.com/evidence",
        canonical_url="https://example.com/evidence",
        title="Stored HTML Source",
        source_type="web",
        snippet="Stored snippet",
    )
    db.add(source)
    db.commit()

    html = (
        b"<html><body><p>Source ingestion parses HTML into durable chunks. "
        b"This extracted sentence is specific enough to support evidence generation.</p></body></html>"
    )
    _, chunks = SourceIngestionService(
        db,
        fetcher=FakeFetcher(html, "text/html"),
        parser=DocumentParser(max_chunk_chars=140, overlap_chars=20),
    ).ingest_sources_for_run(research_run)

    assert chunks
    assert source.parse_status == "parsed"
    assert research_run.status == "parsed"


def test_evidence_extraction_and_report_v2_are_chunk_grounded() -> None:
    db = make_session()
    research_run = make_research_run(db)
    PlannerService(db).create_or_replace_plan(research_run)
    SearchService(db).search_for_run(research_run)
    html = (
        b"<html><body><p>AI citation verification requires each claim to link back to stored "
        b"source evidence. The system should preserve source metadata, chunk identifiers, "
        b"and confidence signals so readers can inspect every citation.</p></body></html>"
    )
    SourceIngestionService(
        db,
        fetcher=FakeFetcher(html, "text/html"),
        parser=DocumentParser(max_chunk_chars=180, overlap_chars=20),
    ).ingest_sources_for_run(research_run)

    evidence = EvidenceExtractorService(db).extract_for_run(research_run)
    sections, citations = ReportWriterService(db).build_basic_report(research_run)

    assert evidence
    assert sections
    assert citations
    assert all(citation.status == "evidence_backed" for citation in citations)
    assert all(citation.evidence_id is not None for citation in citations)


def test_citation_verifier_marks_evidence_backed_citations_verified() -> None:
    db = make_session()
    research_run = make_research_run(db)
    PlannerService(db).create_or_replace_plan(research_run)
    SearchService(db).search_for_run(research_run)
    html = (
        b"<html><body><p>TraceVerity citation verification checks that each citation links "
        b"to stored source evidence and a source chunk before marking it verified.</p></body></html>"
    )
    SourceIngestionService(
        db,
        fetcher=FakeFetcher(html, "text/html"),
        parser=DocumentParser(max_chunk_chars=180, overlap_chars=20),
    ).ingest_sources_for_run(research_run)
    EvidenceExtractorService(db).extract_for_run(research_run)
    ReportWriterService(db).build_basic_report(research_run)

    results = CitationVerifierService(db).verify_for_run(research_run)

    assert results
    assert all(result.status == "verified" for result in results)
    assert research_run.status == "verified"


def test_citation_verifier_marks_missing_links_failed() -> None:
    db = make_session()
    research_run = make_research_run(db)
    citation = Citation(
        research_run_id=research_run.id,
        claim_text="A citation without links should fail verification.",
        citation_text="No durable source attached.",
        status="draft",
    )
    db.add(citation)
    db.commit()

    results = CitationVerifierService(db).verify_for_run(research_run)

    assert len(results) == 1
    assert results[0].status == "failed"
    assert "missing source and evidence" in (results[0].reason or "")


def test_citation_verifier_warns_on_metadata_only_citations() -> None:
    db = make_session()
    research_run = make_research_run(db)
    source = Source(
        research_run_id=research_run.id,
        url="https://example.com/source",
        canonical_url="https://example.com/source",
        title="Metadata source",
        source_type="web",
        snippet="Metadata-only citation source.",
    )
    db.add(source)
    db.flush()
    citation = Citation(
        research_run_id=research_run.id,
        source_id=source.id,
        claim_text="Metadata-only citations should warn.",
        citation_text="Metadata source. https://example.com/source",
        status="metadata_only",
    )
    db.add(citation)
    db.commit()

    results = CitationVerifierService(db).verify_for_run(research_run)

    assert len(results) == 1
    assert results[0].status == "warning"


def test_progress_timeline_reflects_completed_pipeline_steps() -> None:
    db = make_session()
    research_run = make_research_run(db)
    PlannerService(db).create_or_replace_plan(research_run)
    SearchService(db).search_for_run(research_run)

    events = ProgressService(db).timeline_for_run(research_run)

    statuses = {event.step: event.status for event in events}
    assert statuses["planning"] == "complete"
    assert statuses["searching"] == "complete"
    assert statuses["fetching"] == "complete"
    assert statuses["parsing"] == "active"


def test_report_section_can_be_edited_after_generation() -> None:
    db = make_session()
    research_run = make_research_run(db)
    PlannerService(db).create_or_replace_plan(research_run)
    sections, _ = ReportWriterService(db).build_basic_report(research_run)

    updated = ReportWriterService(db).update_section(
        research_run,
        sections[0].id,
        ReportSectionUpdate(title="Edited title", content="Edited report content"),
    )

    assert updated is not None
    assert updated.title == "Edited title"
    assert updated.content == "Edited report content"
    assert updated.status == "edited"
