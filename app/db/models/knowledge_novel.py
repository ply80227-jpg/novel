from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.models.common import TimestampMixin, json_type


class KnowledgeNovel(TimestampMixin, Base):
    __tablename__ = "knowledge_novels"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    author: Mapped[str] = mapped_column(String(100), nullable=False, default="未知")
    genre: Mapped[str] = mapped_column(String(100), nullable=False, default="未分类")
    synopsis: Mapped[str] = mapped_column(Text, nullable=False, default="")
    content: Mapped[str] = mapped_column(Text, nullable=False, default="")
    tags_json: Mapped[list] = mapped_column(json_type, nullable=False, default=list)
    source: Mapped[str] = mapped_column(String(255), nullable=False, default="manual")
