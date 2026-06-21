"""
Pydantic 请求 Schema。
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class ResearchStartRequest(BaseModel):
    question: str = Field(..., min_length=5, max_length=2000, description="研究问题")
    user_id: str | None = Field(None, description="设备 ID（匿名用户）")
    preferences: ResearchPreferences | None = None


class ResearchPreferences(BaseModel):
    paper_count: int = Field(10, ge=3, le=30, description="检索论文数")
    focus: str = Field("balanced", description="methodology | data | theory | balanced")
    data_sources: list[str] = Field(default_factory=list)
    time_range: str | None = Field(None, description='如 "2020-2025"')


class FeedbackRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: str | None = Field(None, max_length=2000)
    section: str | None = Field(None, description="评价的具体章节")
