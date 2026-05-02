from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import PROJECT_STATUS_ACTIVE
from app.db.base import Base
from app.db.models.common import TimestampMixin


class Project(TimestampMixin, Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    genre: Mapped[str] = mapped_column(String(100), nullable=False)
    target_audience: Mapped[str] = mapped_column(String(100), nullable=False)
    style_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    core_selling_points: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default=PROJECT_STATUS_ACTIVE, nullable=False)

    outlines = relationship("Outline", back_populates="project", cascade="all, delete-orphan")
    chapters = relationship("Chapter", back_populates="project", cascade="all, delete-orphan")
    memories = relationship("Memory", back_populates="project", cascade="all, delete-orphan")
    run_logs = relationship("RunLog", back_populates="project", cascade="all, delete-orphan")
