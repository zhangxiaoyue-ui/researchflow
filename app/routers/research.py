"""
研究 API 路由。
POST /research/start — 发起研究
GET  /research/{id}/stream — SSE 进度流
GET  /research/{id} — 查看方案详情
GET  /research/history — 历史记录
POST /research/{id}/feedback — 提交反馈
"""

from __future__ import annotations

import json
import asyncio
import uuid
import logging

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sse_starlette.sse import EventSourceResponse

from app.schemas.request import ResearchStartRequest, FeedbackRequest
from app.schemas.response import ResearchStartResponse, HistoryResponse, ProjectSummary, FeedbackResponse
from app.agents.orchestrator import Orchestrator

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/research", tags=["research"])

# 内存中暂存项目状态（MVP，后续迁移到数据库）
_project_store: dict[str, dict] = {}


def _get_orchestrator() -> Orchestrator:
    # TODO: 使用依赖注入容器管理
    return Orchestrator()


@router.post("/start", response_model=ResearchStartResponse)
async def start_research(body: ResearchStartRequest):
    """发起一次新的研究。创建 project 并启动 Agent 流水线（异步）。"""
    project_id = str(uuid.uuid4())
    stream_url = f"/api/v1/research/{project_id}/stream"

    _project_store[project_id] = {
        "question": body.question,
        "status": "drafting",
        "preferences": (body.preferences.model_dump() if body.preferences else {}),
        "user_id": body.user_id,
    }

    # 触发后台流水线
    # asyncio.create_task(_run_pipeline(project_id))

    return ResearchStartResponse(
        project_id=project_id,
        status="drafting",
        stream_url=stream_url,
    )


@router.get("/{project_id}/stream")
async def stream_progress(project_id: str, request: Request):
    """SSE 流式推送 Agent 进度。"""
    project = _project_store.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    question = project["question"]
    preferences = project.get("preferences", {})

    orchestrator = _get_orchestrator()

    async def event_generator():
        try:
            async for event in orchestrator.run_stream(question, project_id, preferences):
                if await request.is_disconnected():
                    break
                yield {
                    "event": event["event"],
                    "data": json.dumps(event["data"], ensure_ascii=False),
                }
        except Exception as e:
            logger.exception(f"Pipeline error for {project_id}")
            yield {
                "event": "error",
                "data": json.dumps({"message": str(e)}, ensure_ascii=False),
            }

    return EventSourceResponse(event_generator())


@router.get("/{project_id}")
async def get_project(project_id: str):
    """获取项目完整详情。"""
    project = _project_store.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.get("/history", response_model=HistoryResponse)
async def get_history(
    user_id: str = Query(..., description="设备 ID"),
    limit: int = 10,
    offset: int = 0,
):
    """获取用户历史研究项目。"""
    # TODO: 从 PostgreSQL 查询
    return HistoryResponse(items=[], total=0, limit=limit, offset=offset)


@router.post("/{project_id}/feedback", response_model=FeedbackResponse)
async def submit_feedback(project_id: str, body: FeedbackRequest):
    """提交用户反馈。"""
    feedback_id = str(uuid.uuid4())
    # TODO: 写入 PostgreSQL feedbacks 表
    logger.info(f"Feedback received: project={project_id}, rating={body.rating}")
    return FeedbackResponse(feedback_id=feedback_id, received=True)
