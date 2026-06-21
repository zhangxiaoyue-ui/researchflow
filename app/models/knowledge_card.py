"""
知识卡片模型：从论文中提取的结构化知识。
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Text, Float, DateTime, ForeignKey, func
from sqlalchemy import JSON
from sqlalchemy import Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class KnowledgeCard(Base):
    __tablename__ = "knowledge_cards"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    session_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("sessions.id"), nullable=False, index=True)
    paper_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("paper_cache.id"), nullable=False, index=True)
    method_summary: Mapped[str | None] = mapped_column(Text)
    key_findings: Mapped[list | None] = mapped_column(JSON)
    data_used: Mapped[list | None] = mapped_column(JSON)
    variables: Mapped[dict | None] = mapped_column(JSON)
    limitations: Mapped[list | None] = mapped_column(JSON)
    relevance_score: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    session = relationship("Session", back_populates="knowledge_cards")
    paper = relationship("PaperCache", back_populates="knowledge_cards")
