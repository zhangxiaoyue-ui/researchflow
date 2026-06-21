"""
BaseAgent 抽象：封装 LLM 调用、重试、超时、降级逻辑。
"""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from app.config import settings


@dataclass
class AgentResult:
    agent_name: str
    success: bool
    output: dict | None = None
    error: str | None = None
    degraded: bool = False
    latency_ms: int = 0
    tokens_in: int = 0
    tokens_out: int = 0
    retry_count: int = 0


@dataclass
class AgentContext:
    """在 Agent 之间传递的共享上下文。"""
    project_id: str
    question: str
    preferences: dict = field(default_factory=dict)
    task_tree: dict | None = None
    papers: list[dict] = field(default_factory=list)
    knowledge_cards: list[dict] = field(default_factory=list)
    experiment: dict | None = None
    reviews: list[dict] = field(default_factory=list)
    sub_questions: list[dict] | None = None
    contradictions: dict | None = None
    experiment_code: str | None = None
    final_report: str | None = None
    overall_score: int | None = None
    degraded: bool = False


class BaseAgent(ABC):
    """所有 Agent 的基类。"""

    name: str = "base"
    model: str = settings.llm_model
    temperature: float = 0.1
    max_retries: int = settings.max_retries
    timeout_s: int = 15

    @abstractmethod
    async def run(self, ctx: AgentContext) -> AgentResult:
        """执行 Agent 主逻辑。子类必须实现。"""
        ...

    @abstractmethod
    async def fallback(self, ctx: AgentContext, error: str) -> AgentResult:
        """降级逻辑。当 run() 失败后自动调用。子类必须实现。"""
        ...

    async def execute(self, ctx: AgentContext) -> AgentResult:
        """带重试和降级的执行入口。"""
        start = time.monotonic()
        last_error: str | None = None

        for attempt in range(self.max_retries + 1):
            try:
                result = await self._with_timeout(self.run(ctx))
                result.latency_ms = int((time.monotonic() - start) * 1000)
                result.retry_count = attempt
                if attempt > 0:
                    result.degraded = True
                return result
            except Exception as e:
                last_error = str(e)
                if attempt < self.max_retries:
                    continue
                # 所有重试耗尽 → 降级
                break

        # 执行降级
        latency_ms = int((time.monotonic() - start) * 1000)
        fallback_result = await self.fallback(ctx, last_error or "unknown")
        fallback_result.latency_ms = latency_ms
        fallback_result.retry_count = self.max_retries
        fallback_result.degraded = True
        return fallback_result

    async def _with_timeout(self, coro):
        """超时控制。"""
        import asyncio

        return await asyncio.wait_for(coro, timeout=self.timeout_s)
