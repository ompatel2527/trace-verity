from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.research_run import ResearchRun
from app.models.user import User


class ResearchRunRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, research_run_id: str, user: User | None = None) -> ResearchRun | None:
        statement = select(ResearchRun).where(ResearchRun.id == research_run_id)
        if user is not None:
            statement = statement.join(Project).where(Project.owner_id == user.id)
        return self.db.scalars(statement).one_or_none()

    def add(self, research_run: ResearchRun) -> ResearchRun:
        self.db.add(research_run)
        self.db.flush()
        return research_run

    def list_recent(self, limit: int = 20, user: User | None = None) -> list[ResearchRun]:
        statement = select(ResearchRun)
        if user is not None:
            statement = statement.join(Project).where(Project.owner_id == user.id)
        statement = statement.order_by(ResearchRun.created_at.desc()).limit(limit)
        return list(self.db.scalars(statement).all())
