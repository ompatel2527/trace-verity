from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import JSON, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


def utc_now() -> datetime:
    return datetime.now(UTC)


class ResearchPlan(Base):
    __tablename__ = "research_plans"

    id: Mapped[str] = mapped_column(Text, primary_key=True, default=lambda: str(uuid4()))
    research_run_id: Mapped[str] = mapped_column(
        ForeignKey("research_runs.id"),
        nullable=False,
        unique=True,
        index=True,
    )
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    key_questions: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    search_strategy: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    report_outline: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    evaluation_criteria: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )

    research_run = relationship("ResearchRun", back_populates="plan")

