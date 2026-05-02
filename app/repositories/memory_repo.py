from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.memory import Memory


class MemoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, commit: bool = True, refresh: bool = True, **kwargs) -> Memory:
        memory = Memory(**kwargs)
        self.db.add(memory)
        self.db.flush()
        if commit:
            self.db.commit()
        if refresh:
            self.db.refresh(memory)
        return memory

    def list_by_project(self, project_id: int) -> list[Memory]:
        stmt = select(Memory).where(Memory.project_id == project_id).order_by(Memory.id.desc())
        return list(self.db.execute(stmt).scalars().all())
