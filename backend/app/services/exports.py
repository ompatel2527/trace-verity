from collections.abc import Iterator
from pathlib import Path

import fitz
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.citation import Citation
from app.models.export import Export
from app.models.research_run import ResearchRun
from app.models.source import Source
from app.models.verification_result import VerificationResult
from app.services.report_writer import ReportWriterService


def _wrap_pdf_text(text: str, size: int, width: float) -> Iterator[str]:
    """Keep words together when possible, splitting oversized URLs at glyph boundaries."""
    current = ""
    for word in text.split():
        candidate = f"{current} {word}" if current else word
        if fitz.get_text_length(candidate, fontsize=size) <= width:
            current = candidate
            continue
        if current:
            yield current
        current = ""
        used = 0.0
        for char in word:
            advance = fitz.get_text_length(char, fontsize=size)
            if used + advance > width:
                yield current
                current = ""
                used = 0.0
            current += char
            used += advance
    yield current


class ExportService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_pdf_export(self, research_run: ResearchRun) -> Export:
        sections, citations = ReportWriterService(self.db).build_basic_report(research_run)
        export = Export(research_run_id=research_run.id, export_type="pdf", status="pending")
        self.db.add(export)
        self.db.flush()

        export_path = self._export_path(research_run.id, export.id)
        export_path.parent.mkdir(parents=True, exist_ok=True)
        self._write_pdf(
            export_path,
            research_run=research_run,
            citations=citations,
            sources=self._sources_for_run(research_run.id),
            sections=sections,
            verification_results=self._verification_results_for_run(research_run.id),
        )

        export.status = "complete"
        export.file_path = str(export_path)
        self.db.commit()
        self.db.refresh(export)
        return export

    def get_export(self, research_run: ResearchRun, export_id: str) -> Export | None:
        statement = select(Export).where(
            Export.id == export_id,
            Export.research_run_id == research_run.id,
        )
        return self.db.scalars(statement).one_or_none()

    def _export_path(self, research_run_id: str, export_id: str) -> Path:
        return Path(settings.export_dir) / research_run_id / f"{export_id}.pdf"

    def _write_pdf(
        self,
        path: Path,
        research_run: ResearchRun,
        sections,
        citations: list[Citation],
        sources: list[Source],
        verification_results: list[VerificationResult],
    ) -> None:
        document = fitz.open()
        page = document.new_page()
        y = 54
        margin = 54
        width = page.rect.width - 2 * margin

        def draw_line(text: str = "", size: int = 10, gap: int = 14) -> None:
            nonlocal page, y
            if y > 760:
                page = document.new_page()
                y = 54
            page.insert_text((margin, y), text, fontsize=size, fontname="helv", color=(0.08, 0.12, 0.11))
            y += gap

        def line(text: str, size: int = 10, gap: int = 14) -> None:
            for wrapped in _wrap_pdf_text(text, size, width):
                draw_line(wrapped, size=size, gap=gap)

        def block(text: str, size: int = 10, gap: int = 13) -> None:
            line(text, size=size, gap=gap)
            draw_line("", gap=6)

        line("TraceVerity Research Report", size=18, gap=24)
        block(research_run.topic, size=12, gap=16)
        if research_run.plan is not None:
            line("Research Plan", size=14, gap=18)
            block(research_run.plan.objective)
            for question in research_run.plan.key_questions:
                block(f"- {question}")

        line("Report Sections", size=14, gap=18)
        for section in sections:
            line(section.title, size=12, gap=16)
            block(section.content)

        line("Citations", size=14, gap=18)
        for index, citation in enumerate(citations, start=1):
            block(f"[{index}] {citation.claim_text} ({citation.status})")

        line("Sources", size=14, gap=18)
        for index, source in enumerate(sources, start=1):
            block(f"[{index}] {source.title}. {source.url}")

        line("Verification Summary", size=14, gap=18)
        if verification_results:
            for result in verification_results:
                block(f"- {result.status}: {result.reason or 'No reason recorded.'}")
        else:
            block("No verification results were available when this PDF was generated.")

        document.save(path)
        document.close()

    def _sources_for_run(self, research_run_id: str) -> list[Source]:
        statement = select(Source).where(Source.research_run_id == research_run_id)
        return list(self.db.scalars(statement).all())

    def _verification_results_for_run(self, research_run_id: str) -> list[VerificationResult]:
        statement = select(VerificationResult).join(Citation).where(
            Citation.research_run_id == research_run_id
        )
        return list(self.db.scalars(statement).all())
