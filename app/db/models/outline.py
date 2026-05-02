from sqlalchemy import ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import OUTLINE_VERSION
from app.db.base import Base
from app.db.models.common import TimestampMixin, json_type


class Outline(TimestampMixin, Base):
    __tablename__ = "outlines"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)
    outline_json: Mapped[dict] = mapped_column(json_type, nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=OUTLINE_VERSION, nullable=False)

    project = relationship("Project", back_populates="outlines")
