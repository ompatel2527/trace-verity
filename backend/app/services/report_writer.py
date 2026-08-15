from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.citation import Citation
from app.models.evidence import Evidence
from app.models.report_section import ReportSection
from app.models.research_run import ResearchRun
from app.models.source import Source
from app.schemas.report import ReportSectionUpdate


class ReportWriterService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def build_basic_report(self, research_run: ResearchRun) -> tuple[list[ReportSection], list[Citation]]:
        existing_sections = self._sections_for_run(research_run.id)
        evidence = self._evidence_for_run(research_run.id)
        existing_citations = self._citations_for_run(research_run.id)
        if existing_sections and not self._should_rebuild_with_evidence(evidence, existing_citations):
            return existing_sections, self._citations_for_run(research_run.id)
        if existing_sections:
            self._clear_report(research_run.id)

        sources = self._sources_for_run(research_run.id)
        outline = self._outline_for_run(research_run)
        sections: list[ReportSection] = []
        citations: list[Citation] = []

        for index, title in enumerate(outline, start=1):
            section_evidence = self._evidence_for_section(evidence, index)
            content = self._section_content(research_run.topic, title, sources, section_evidence)
            section = ReportSection(
                research_run_id=research_run.id,
                section_index=index,
                title=title,
                content=content,
                status="draft",
            )
            self.db.add(section)
            self.db.flush()
            sections.append(section)

            if section_evidence:
                citations.extend(
                    self._evidence_citations_for_section(research_run.id, section, section_evidence)
                )
            elif index <= 3:
                citations.extend(self._metadata_citations_for_section(research_run.id, section, sources))

        research_run.status = "reported"
        self.db.commit()
        return self._sections_for_run(research_run.id), self._citations_for_run(research_run.id)

    def update_section(
        self,
        research_run: ResearchRun,
        section_id: str,
        payload: ReportSectionUpdate,
    ) -> ReportSection | None:
        statement = select(ReportSection).where(
            ReportSection.id == section_id,
            ReportSection.research_run_id == research_run.id,
        )
        section = self.db.scalars(statement).one_or_none()
        if section is None:
            return None
        if payload.title is not None:
            section.title = payload.title
        if payload.content is not None:
            section.content = payload.content
        section.status = "edited"
        self.db.commit()
        self.db.refresh(section)
        return section

    def _outline_for_run(self, research_run: ResearchRun) -> list[str]:
        if research_run.plan is not None and research_run.plan.report_outline:
            return research_run.plan.report_outline
        return ["Executive Summary", "Background", "Key Findings", "Conclusion"]

    def _section_content(
        self,
        topic: str,
        title: str,
        sources: list[Source],
        evidence: list[Evidence],
    ) -> str:
        if evidence:
            evidence_summary = " ".join(
                f"[{index}] {item.claim}" for index, item in enumerate(evidence[:4], start=1)
            )
            return (
                f"{title} for {topic}. This draft section is grounded in extracted evidence. "
                f"{evidence_summary}"
            )
        if not sources:
            return (
                f"This draft section addresses {topic}. No sources have been stored yet, so it "
                "should be treated as a placeholder until search and evidence extraction complete."
            )

        source_summary = " ".join(
            f"[{index}] {source.title}: {source.snippet or 'No snippet available.'}"
            for index, source in enumerate(sources[:3], start=1)
        )
        return (
            f"{title} for {topic}. This first-pass draft is based on stored source metadata. "
            f"{source_summary}"
        )

    def _metadata_citations_for_section(
        self,
        research_run_id: str,
        section: ReportSection,
        sources: list[Source],
    ) -> list[Citation]:
        citations: list[Citation] = []
        for source in sources[:3]:
            citation = Citation(
                research_run_id=research_run_id,
                report_section_id=section.id,
                source_id=source.id,
                claim_text=f"Source metadata contributes to the {section.title} section.",
                citation_text=f"{source.title}. {source.url}",
                status="metadata_only",
            )
            self.db.add(citation)
            citations.append(citation)
        return citations

    def _evidence_citations_for_section(
        self,
        research_run_id: str,
        section: ReportSection,
        evidence_items: list[Evidence],
    ) -> list[Citation]:
        citations: list[Citation] = []
        for evidence in evidence_items[:4]:
            source_chunk = evidence.source_chunk
            source = source_chunk.source if source_chunk is not None else None
            citation = Citation(
                research_run_id=research_run_id,
                report_section_id=section.id,
                source_id=source.id if source is not None else None,
                source_chunk_id=source_chunk.id if source_chunk is not None else None,
                evidence_id=evidence.id,
                claim_text=evidence.claim,
                citation_text=evidence.evidence_text,
                status="evidence_backed",
            )
            self.db.add(citation)
            citations.append(citation)
        return citations

    def _evidence_for_section(self, evidence: list[Evidence], section_index: int) -> list[Evidence]:
        if not evidence:
            return []
        bucket_size = max(1, len(evidence) // 4)
        start = max(0, (section_index - 1) * bucket_size)
        end = start + bucket_size
        return evidence[start:end] or evidence[: min(2, len(evidence))]

    def _should_rebuild_with_evidence(
        self,
        evidence: list[Evidence],
        existing_citations: list[Citation],
    ) -> bool:
        if not evidence:
            return False
        return not existing_citations or any(
            citation.status == "metadata_only" for citation in existing_citations
        )

    def _clear_report(self, research_run_id: str) -> None:
        self.db.execute(delete(Citation).where(Citation.research_run_id == research_run_id))
        self.db.execute(delete(ReportSection).where(ReportSection.research_run_id == research_run_id))
        self.db.flush()

    def _sources_for_run(self, research_run_id: str) -> list[Source]:
        statement = select(Source).where(Source.research_run_id == research_run_id)
        return list(self.db.scalars(statement).all())

    def _sections_for_run(self, research_run_id: str) -> list[ReportSection]:
        statement = (
            select(ReportSection)
            .where(ReportSection.research_run_id == research_run_id)
            .order_by(ReportSection.section_index)
        )
        return list(self.db.scalars(statement).all())

    def _citations_for_run(self, research_run_id: str) -> list[Citation]:
        statement = select(Citation).where(Citation.research_run_id == research_run_id)
        return list(self.db.scalars(statement).all())

    def _evidence_for_run(self, research_run_id: str) -> list[Evidence]:
        statement = select(Evidence).where(Evidence.research_run_id == research_run_id)
        return list(self.db.scalars(statement).all())
