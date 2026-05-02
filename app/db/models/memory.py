from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.common import TimestampMixin, json_type


class Memory(TimestampMixin, Base):
    __tablename__ = "memories"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)
    memory_type: Mapped[str] = mapped_column(String(100), nullable=False)
    memory_key: Mapped[str] = mapped_column(String(255), nullable=False)
    memory_json: Mapped[dict] = mapped_column(json_type, nullable=False)

    project = relationship("Project", back_populates="memories")
