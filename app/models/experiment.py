"""
实验设计模型。
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy import JSON
from sqlalchemy import Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Experiment(Base):
    __tablename__ = "experiments"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("projects.id"), nullable=False, index=True)
    session_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("sessions.id"), index=True)
    variables: Mapped[dict | None] = mapped_column(JSON)
    data_sources: Mapped[list | None] = mapped_column(JSON)
    procedure: Mapped[list | None] = mapped_column(JSON)
    metrics: Mapped[list | None] = mapped_column(JSON)
    timeline: Mapped[list | None] = mapped_column(JSON)
    resource_estimate: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    project = relationship("Project", back_populates="experiments")
