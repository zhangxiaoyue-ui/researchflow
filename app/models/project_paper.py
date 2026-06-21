"""
项目-论文关联表（N:M）。
"""

from __future__ import annotations

import uuid

from sqlalchemy import Float, Text, ForeignKey
from sqlalchemy import Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ProjectPaper(Base):
    __tablename__ = "project_papers"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("projects.id"), nullable=False, index=True)
    paper_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("paper_cache.id"), nullable=False, index=True)
    relevance: Mapped[float] = mapped_column(Float, default=0.0)
    notes: Mapped[str | None] = mapped_column(Text)

    project = relationship("Project", back_populates="papers")
    paper = relationship("PaperCache", back_populates="project_papers")
