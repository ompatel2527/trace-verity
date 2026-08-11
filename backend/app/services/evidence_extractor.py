import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.evidence import Evidence
from app.models.research_run import ResearchRun
from app.models.source import Source
from app.models.source_chunk import SourceChunk


class EvidenceExtractorService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def extract_for_run(self, research_run: ResearchRun) -> list[Evidence]:
        existing = self._evidence_for_run(research_run.id)
        if existing:
            return existing

        chunks = self._chunks_for_run(research_run.id)
        if not chunks:
            raise ValueError("Research run must have parsed chunks before evidence extraction")

        tags = self._tags_for_run(research_run)
        for chunk in chunks:
            for evidence_text in self._candidate_evidence(chunk.text):
                evidence = Evidence(
                    research_run_id=research_run.id,
                    source_chunk_id=chunk.id,
                    claim=self._claim_from_text(evidence_text),
                    evidence_text=evidence_text,
                    relevance_score=self._score_evidence(evidence_text),
                    confidence=0.65,
                    tags=tags,
                )
                self.db.add(evidence)

        research_run.status = "evidence_extracted"
        self.db.commit()
        return self._evidence_for_run(research_run.id)

    def _candidate_evidence(self, text: str) -> list[str]:
        sentences = [
            sentence.strip()
            for sentence in re.split(r"(?<=[.!?])\s+", text)
            if len(sentence.strip()) >= 60
        ]
        if not sentences and text.strip():
            sentences = [text.strip()]
        return sentences[: settings.max_evidence_per_chunk]

    def _claim_from_text(self, evidence_text: str) -> str:
        shortened = evidence_text.strip()
        if len(shortened) > 240:
            shortened = f"{shortened[:237].rstrip()}..."
        return shortened

    def _score_evidence(self, evidence_text: str) -> float:
        length_score = min(len(evidence_text) / 600, 1.0)
        specificity_bonus = 0.15 if any(char.isdigit() for char in evidence_text) else 0.0
        return round(min(0.45 + length_score * 0.4 + specificity_bonus, 0.95), 2)

    def _tags_for_run(self, research_run: ResearchRun) -> list[str]:
        if research_run.plan is None:
            return ["general"]
        return [question[:80] for question in research_run.plan.key_questions[:3]]

    def _chunks_for_run(self, research_run_id: str) -> list[SourceChunk]:
        statement = (
            select(SourceChunk)
            .join(Source)
            .where(Source.research_run_id == research_run_id)
            .order_by(SourceChunk.source_id, SourceChunk.chunk_index)
        )
        return list(self.db.scalars(statement).all())

    def _evidence_for_run(self, research_run_id: str) -> list[Evidence]:
        statement = select(Evidence).where(Evidence.research_run_id == research_run_id)
        return list(self.db.scalars(statement).all())

