from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.research_run import ResearchRun


class ResearchRunRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, research_run_id: str) -> ResearchRun | None:
        statement = select(ResearchRun).where(ResearchRun.id == research_run_id)
        return self.db.scalars(statement).one_or_none()

    def add(self, research_run: ResearchRun) -> ResearchRun:
        self.db.add(research_run)
        self.db.flush()
        return research_run

    def list_recent(self, limit: int = 50) -> list[ResearchRun]:
        statement = select(ResearchRun).order_by(ResearchRun.created_at.desc()).limit(limit)
        return list(self.db.scalars(statement).all())

