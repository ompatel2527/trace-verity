from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


def utc_now() -> datetime:
    return datetime.now(UTC)


class ResearchRun(Base):
    __tablename__ = "research_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)
    idempotency_key: Mapped[str | None] = mapped_column(String(120), nullable=True, index=True)
    topic: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="queued", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    project = relationship("Project", back_populates="research_runs")
    plan = relationship(
        "ResearchPlan",
        back_populates="research_run",
        cascade="all, delete-orphan",
        uselist=False,
    )
    search_queries = relationship(
        "SearchQuery",
        back_populates="research_run",
        cascade="all, delete-orphan",
    )
    sources = relationship(
        "Source",
        back_populates="research_run",
        cascade="all, delete-orphan",
    )
    evidence = relationship(
        "Evidence",
        back_populates="research_run",
        cascade="all, delete-orphan",
    )
    report_sections = relationship(
        "ReportSection",
        back_populates="research_run",
        cascade="all, delete-orphan",
    )
    citations = relationship(
        "Citation",
        back_populates="research_run",
        cascade="all, delete-orphan",
    )
    exports = relationship(
        "Export",
        back_populates="research_run",
        cascade="all, delete-orphan",
    )
