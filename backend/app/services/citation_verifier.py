from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.citation import Citation
from app.models.research_run import ResearchRun
from app.models.verification_result import VerificationResult


class CitationVerifierService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def verify_for_run(self, research_run: ResearchRun) -> list[VerificationResult]:
        citations = self._citations_for_run(research_run.id)
        results: list[VerificationResult] = []
        for citation in citations:
            status, reason = self._verify_citation(citation)
            citation.status = status
            if citation.verification_result is None:
                result = VerificationResult(
                    citation_id=citation.id,
                    status=status,
                    reason=reason,
                )
                self.db.add(result)
            else:
                result = citation.verification_result
                result.status = status
                result.reason = reason
            results.append(result)

        research_run.status = "verified"
        self.db.commit()
        return self._verification_results_for_run(research_run.id)

    def _verify_citation(self, citation: Citation) -> tuple[str, str]:
        if citation.evidence is not None:
            if citation.source_chunk is None:
                return "failed", "Citation has evidence but no source chunk."
            if citation.source is None:
                return "failed", "Citation has evidence but no source."
            if citation.evidence.source_chunk_id != citation.source_chunk_id:
                return "failed", "Citation evidence does not match the cited source chunk."
            if not citation.evidence.evidence_text.strip():
                return "failed", "Citation evidence text is empty."
            if citation.citation_text.strip() != citation.evidence.evidence_text.strip():
                return "warning", "Citation text differs from stored evidence text."
            return "verified", "Citation is linked to stored evidence and source chunk."

        if citation.source is not None and citation.citation_text.strip():
            return "warning", "Citation has source metadata but no extracted evidence yet."
        return "failed", "Citation is missing source and evidence links."

    def _citations_for_run(self, research_run_id: str) -> list[Citation]:
        statement = select(Citation).where(Citation.research_run_id == research_run_id)
        return list(self.db.scalars(statement).all())

    def _verification_results_for_run(self, research_run_id: str) -> list[VerificationResult]:
        statement = select(VerificationResult).join(Citation).where(
            Citation.research_run_id == research_run_id
        )
        return list(self.db.scalars(statement).all())

