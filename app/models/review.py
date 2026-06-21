"""
审稿结果模型。
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Text, Integer, Boolean, DateTime, ForeignKey, func
from sqlalchemy import JSON
from sqlalchemy import Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("projects.id"), nullable=False, index=True)
    scores: Mapped[dict | None] = mapped_column(JSON)  # {feasibility, rigor, completeness, novelty}
    conflicts: Mapped[list | None] = mapped_column(JSON)
    suggestion: Mapped[str | None] = mapped_column(Text)
    overall_score: Mapped[int] = mapped_column(Integer, default=0)
    retry_round: Mapped[int] = mapped_column(Integer, default=0)
    passed: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    project = relationship("Project", back_populates="reviews")
