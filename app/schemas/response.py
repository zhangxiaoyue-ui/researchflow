"""
Pydantic 响应 Schema。
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    version: str


class ResearchStartResponse(BaseModel):
    project_id: str
    status: str
    stream_url: str


class ProjectSummary(BaseModel):
    project_id: str
    question: str
    status: str
    overall_score: int | None
    created_at: datetime


class HistoryResponse(BaseModel):
    items: list[ProjectSummary]
    total: int
    limit: int
    offset: int


class SSEEvent(BaseModel):
    event: str  # planner | retriever | synthesizer | designer | reviewer | result
    data: dict


class FeedbackResponse(BaseModel):
    feedback_id: str
    received: bool
