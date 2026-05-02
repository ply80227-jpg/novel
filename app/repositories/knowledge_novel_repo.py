from sqlalchemy import delete, desc, or_, select
from sqlalchemy.orm import Session

from app.db.models.knowledge_novel import KnowledgeNovel


class KnowledgeNovelRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, **kwargs) -> KnowledgeNovel:
        record = KnowledgeNovel(**kwargs)
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record

    def get(self, novel_id: int) -> KnowledgeNovel | None:
        return self.db.get(KnowledgeNovel, novel_id)

    def get_by_source(self, source: str) -> KnowledgeNovel | None:
        stmt = select(KnowledgeNovel).where(KnowledgeNovel.source == source)
        return self.db.execute(stmt).scalars().first()

    def upsert_by_source(self, source: str, **kwargs) -> KnowledgeNovel:
        record = self.get_by_source(source)
        if record:
            for key, value in kwargs.items():
                setattr(record, key, value)
            record.source = source
            self.db.add(record)
            self.db.commit()
            self.db.refresh(record)
            return record

        return self.create(source=source, **kwargs)

    def list(self, limit: int = 20, query: str | None = None, file_type: str | None = None) -> list[KnowledgeNovel]:
        stmt = select(KnowledgeNovel)
        if query:
            keyword = f"%{query}%"
            stmt = stmt.where(
                or_(
                    KnowledgeNovel.title.ilike(keyword),
                    KnowledgeNovel.synopsis.ilike(keyword),
                    KnowledgeNovel.source.ilike(keyword),
                )
            )
        if file_type:
            stmt = stmt.where(KnowledgeNovel.genre == file_type)
        stmt = stmt.order_by(desc(KnowledgeNovel.id)).limit(limit)
        return list(self.db.execute(stmt).scalars().all())

    def delete(self, novel_id: int) -> bool:
        record = self.get(novel_id)
        if not record:
            return False
        self.db.delete(record)
        self.db.commit()
        return True

    def cleanup_legacy(self) -> int:
        stmt = delete(KnowledgeNovel).where(KnowledgeNovel.source.in_(["manual", "webui"]))
        result = self.db.execute(stmt)
        self.db.commit()
        return int(result.rowcount or 0)
