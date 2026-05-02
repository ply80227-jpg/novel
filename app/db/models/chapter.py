from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import CHAPTER_STATUS_DRAFT
from app.db.base import Base
from app.db.models.common import TimestampMixin, json_type


class Chapter(TimestampMixin, Base):
    __tablename__ = "chapters"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)
    chapter_no: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    chapter_plan_json: Mapped[dict] = mapped_column(json_type, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default=CHAPTER_STATUS_DRAFT, nullable=False)
    quality_score: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    goal_score: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    consistency_pass: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    project = relationship("Project", back_populates="chapters")
    run_logs = relationship("RunLog", back_populates="chapter", cascade="all, delete-orphan")
