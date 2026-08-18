from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.research_run import ResearchRun
from app.models.user import User
from app.repositories.research_runs import ResearchRunRepository
from app.schemas.research_run import ResearchRunCreate


class ProjectNotFoundError(ValueError):
    pass


class ResearchRunService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = ResearchRunRepository(db)

    def create(self, payload: ResearchRunCreate, user: User | None = None) -> ResearchRun:
        project = self._resolve_project(payload, user)
        if payload.idempotency_key is not None:
            existing = self._get_by_idempotency_key(project.id, payload.idempotency_key)
            if existing is not None:
                return existing
        research_run = ResearchRun(
            project_id=project.id,
            idempotency_key=payload.idempotency_key,
            topic=payload.topic,
            status="queued",
        )
        self.db.add(research_run)
        self.db.commit()
        self.db.refresh(research_run)
        return research_run

    def get(self, research_run_id: str, user: User | None = None) -> ResearchRun | None:
        return self.repository.get(research_run_id, user)

    def list_recent(self, limit: int = 20, user: User | None = None) -> list[ResearchRun]:
        bounded_limit = min(max(limit, 1), 100)
        return self.repository.list_recent(bounded_limit, user)

    def _resolve_project(self, payload: ResearchRunCreate, user: User | None = None) -> Project:
        if payload.project_id is not None:
            project = self.db.get(Project, payload.project_id)
            if project is not None and (user is None or project.owner_id == user.id):
                return project
            raise ProjectNotFoundError(f"Project not found: {payload.project_id}")

        project_name = payload.project_name or "Default Project"
        statement = select(Project).where(Project.name == project_name)
        if user is not None:
            statement = statement.where(Project.owner_id == user.id)
        project = self.db.scalars(statement).first()
        if project is not None:
            return project

        project = Project(name=project_name, owner_id=user.id if user is not None else None)
        self.db.add(project)
        self.db.flush()
        return project

    def _get_by_idempotency_key(
        self,
        project_id: str,
        idempotency_key: str,
    ) -> ResearchRun | None:
        statement = select(ResearchRun).where(
            ResearchRun.project_id == project_id,
            ResearchRun.idempotency_key == idempotency_key,
        )
        return self.db.scalars(statement).one_or_none()
