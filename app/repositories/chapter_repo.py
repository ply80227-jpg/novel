from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models.chapter import Chapter


class ChapterRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, commit: bool = True, refresh: bool = True, **kwargs) -> Chapter:
        chapter = Chapter(**kwargs)
        self.db.add(chapter)
        self.db.flush()
        if commit:
            self.db.commit()
        if refresh:
            self.db.refresh(chapter)
        return chapter

    def get(self, chapter_id: int) -> Chapter | None:
        return self.db.get(Chapter, chapter_id)

    def list_by_project(self, project_id: int, limit: int = 5) -> list[Chapter]:
        stmt = select(Chapter).where(Chapter.project_id == project_id).order_by(Chapter.chapter_no.desc()).limit(limit)
        return list(self.db.execute(stmt).scalars().all())

    def list_latest_versions_by_project(self, project_id: int, limit: int = 10) -> list[Chapter]:
        latest_ids = (
            select(func.max(Chapter.id).label("id"))
            .where(Chapter.project_id == project_id)
            .group_by(Chapter.chapter_no)
            .subquery()
        )
        stmt = (
            select(Chapter)
            .join(latest_ids, Chapter.id == latest_ids.c.id)
            .order_by(Chapter.chapter_no.desc())
            .limit(limit)
        )
        return list(self.db.execute(stmt).scalars().all())
