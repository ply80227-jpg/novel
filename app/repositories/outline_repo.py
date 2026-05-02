from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.db.models.outline import Outline


class OutlineRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, **kwargs) -> Outline:
        outline = Outline(**kwargs)
        self.db.add(outline)
        self.db.commit()
        self.db.refresh(outline)
        return outline

    def get_latest_by_project(self, project_id: int) -> Outline | None:
        stmt = select(Outline).where(Outline.project_id == project_id).order_by(desc(Outline.version), desc(Outline.id))
        return self.db.execute(stmt).scalars().first()

    def get(self, outline_id: int) -> Outline | None:
        return self.db.get(Outline, outline_id)

    def update_outline_json(self, outline_id: int, outline_json: dict) -> Outline | None:
        outline = self.get(outline_id)
        if not outline:
            return None
        outline.outline_json = outline_json
        self.db.add(outline)
        self.db.commit()
        self.db.refresh(outline)
        return outline

    def next_version(self, project_id: int) -> int:
        latest = self.get_latest_by_project(project_id)
        return (latest.version if latest else 0) + 1
