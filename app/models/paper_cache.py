"""
论文缓存模型。
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import String, Text, Integer, DateTime, func
from sqlalchemy import JSON
from sqlalchemy import Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class PaperCache(Base):
    __tablename__ = "paper_cache"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    arxiv_id: Mapped[str | None] = mapped_column(String(100), unique=True, index=True)
    doi: Mapped[str | None] = mapped_column(String(200))
    title: Mapped[str | None] = mapped_column(Text)
    authors: Mapped[list | None] = mapped_column(JSON)
    year: Mapped[int | None] = mapped_column(Integer)
    abstract: Mapped[str | None] = mapped_column(Text)
    citation_count: Mapped[int] = mapped_column(Integer, default=0)
    source: Mapped[str] = mapped_column(String(30), default="semantic_scholar")  # semantic_scholar | arxiv | pubmed | scopus | user_upload
    embedding: Mapped[bytes | None] = mapped_column(None)  # pgvector VECTOR(1536) — created via raw SQL
    cached_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    project_papers = relationship("ProjectPaper", back_populates="paper")
    knowledge_cards = relationship("KnowledgeCard", back_populates="paper")
