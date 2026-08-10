from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


def utc_now() -> datetime:
    return datetime.now(UTC)


class Citation(Base):
    __tablename__ = "citations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    research_run_id: Mapped[str] = mapped_column(
        ForeignKey("research_runs.id"),
        nullable=False,
        index=True,
    )
    report_section_id: Mapped[str | None] = mapped_column(
        ForeignKey("report_sections.id"),
        nullable=True,
        index=True,
    )
    source_id: Mapped[str | None] = mapped_column(ForeignKey("sources.id"), nullable=True, index=True)
    source_chunk_id: Mapped[str | None] = mapped_column(
        ForeignKey("source_chunks.id"),
        nullable=True,
        index=True,
    )
    evidence_id: Mapped[str | None] = mapped_column(ForeignKey("evidence.id"), nullable=True, index=True)
    claim_text: Mapped[str] = mapped_column(Text, nullable=False)
    citation_text: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    research_run = relationship("ResearchRun", back_populates="citations")
    report_section = relationship("ReportSection", back_populates="citations")
    source = relationship("Source", back_populates="citations")
    source_chunk = relationship("SourceChunk", back_populates="citations")
    evidence = relationship("Evidence", back_populates="citations")
    verification_result = relationship(
        "VerificationResult",
        back_populates="citation",
        cascade="all, delete-orphan",
        uselist=False,
    )

