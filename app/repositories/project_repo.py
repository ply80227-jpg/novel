from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.db.models.chapter import Chapter
from app.db.models.memory import Memory
from app.db.models.outline import Outline
from app.db.models.project import Project
from app.db.models.run_log import RunLog


class ProjectRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, **kwargs) -> Project:
        project = Project(**kwargs)
        self.db.add(project)
        self.db.commit()
        self.db.refresh(project)
        return project

    def get(self, project_id: int) -> Project | None:
        return self.db.get(Project, project_id)

    def reset_generated_data(self, project_id: int) -> dict[str, int]:
        run_logs_deleted = int(self.db.execute(delete(RunLog).where(RunLog.project_id == project_id)).rowcount or 0)
        memories_deleted = int(self.db.execute(delete(Memory).where(Memory.project_id == project_id)).rowcount or 0)
        chapters_deleted = int(self.db.execute(delete(Chapter).where(Chapter.project_id == project_id)).rowcount or 0)
        outlines_deleted = int(self.db.execute(delete(Outline).where(Outline.project_id == project_id)).rowcount or 0)
        self.db.commit()
        return {
            "outlines_deleted": outlines_deleted,
            "chapters_deleted": chapters_deleted,
            "memories_deleted": memories_deleted,
            "run_logs_deleted": run_logs_deleted,
        }
