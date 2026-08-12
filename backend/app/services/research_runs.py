from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.research_run import ResearchRun
from app.repositories.research_runs import ResearchRunRepository
from app.schemas.research_run import ResearchRunCreate


class ProjectNotFoundError(ValueError):
    pass


class ResearchRunService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = ResearchRunRepository(db)

    def create(self, payload: ResearchRunCreate) -> ResearchRun:
        project = self._resolve_project(payload)
        research_run = ResearchRun(
            project_id=project.id,
            topic=payload.topic,
            status="queued",
        )
        self.db.add(research_run)
        self.db.commit()
        self.db.refresh(research_run)
        return research_run

    def get(self, research_run_id: str) -> ResearchRun | None:
        return self.repository.get(research_run_id)

    def list_recent(self, limit: int = 20) -> list[ResearchRun]:
        bounded_limit = min(max(limit, 1), 100)
        return self.repository.list_recent(bounded_limit)

    def _resolve_project(self, payload: ResearchRunCreate) -> Project:
        if payload.project_id is not None:
            project = self.db.get(Project, payload.project_id)
            if project is not None:
                return project
            raise ProjectNotFoundError(f"Project not found: {payload.project_id}")

        project_name = payload.project_name or "Default Project"
        statement = select(Project).where(Project.name == project_name)
        project = self.db.scalars(statement).first()
        if project is not None:
            return project

        project = Project(name=project_name)
        self.db.add(project)
        self.db.flush()
        return project
