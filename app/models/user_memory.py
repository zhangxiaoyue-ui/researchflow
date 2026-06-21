"""
用户记忆模型：长期偏好学习。
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import String, Float, DateTime, Enum, ForeignKey, func
from sqlalchemy import JSON
from sqlalchemy import Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

import enum
import uuid


class MemoryType(str, enum.Enum):
    domain = "domain"
    keyword = "keyword"
    datasource = "datasource"
    style = "style"


class UserMemory(Base):
    __tablename__ = "user_memory"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("users.id"), nullable=False, index=True)
    type: Mapped[MemoryType] = mapped_column(Enum(MemoryType), nullable=False)
    key: Mapped[str] = mapped_column(String(255), nullable=False)
    value: Mapped[dict] = mapped_column(JSON, default=dict)
    weight: Mapped[float] = mapped_column(Float, default=1.0)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
