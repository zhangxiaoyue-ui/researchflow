"""
项目模型：一次研究问题 = 一个 project。
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import String, Text, Boolean, Integer, DateTime, Enum, ForeignKey, func
from sqlalchemy import JSON
from sqlalchemy import Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

import enum


class ProjectStatus(str, enum.Enum):
    drafting = "drafting"
    retrieving = "retrieving"
    synthesizing = "synthesizing"
    designing = "designing"
    reviewing = "reviewing"
    complete = "complete"
    failed = "failed"


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("users.id"), nullable=False, index=True)
    question: Mapped[str] = mapped_column(Text, nullable=False)
    task_tree: Mapped[dict | None] = mapped_column(JSON)
    status: Mapped[ProjectStatus] = mapped_column(Enum(ProjectStatus), default=ProjectStatus.drafting)
    final_report: Mapped[str | None] = mapped_column(Text)
    degraded: Mapped[bool] = mapped_column(Boolean, default=False)
    overall_score: Mapped[int | None] = mapped_column(Integer)
    preferences: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    user = relationship("User", back_populates="projects")
    sessions = relationship("Session", back_populates="project", order_by="Session.agent_step")
    papers = relationship("ProjectPaper", back_populates="project")
    experiments = relationship("Experiment", back_populates="project")
    reviews = relationship("Review", back_populates="project")
    feedbacks = relationship("Feedback", back_populates="project")
