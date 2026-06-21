"""
Planner Agent：将研究问题拆解为子问题任务树。
"""

from __future__ import annotations

import logging

from app.agents.base import BaseAgent, AgentContext, AgentResult
from app.config import settings
from app.prompts.planner import PLANNER_SYSTEM_PROMPT, PLANNER_USER_PROMPT
from app.prompts.fallback_rules import planner_fallback
from app.services.llm import call_llm

logger = logging.getLogger(__name__)


class PlannerAgent(BaseAgent):
    name = "planner"
    temperature = 0.2
    timeout_s = settings.planner_timeout_s

    async def run(self, ctx: AgentContext) -> AgentResult:
        prompt = PLANNER_USER_PROMPT.format(question=ctx.question)

        result = await call_llm(
            system=PLANNER_SYSTEM_PROMPT,
            prompt=prompt,
            model=self.model,
            temperature=self.temperature,
            extract_json=True,
            timeout_s=self.timeout_s,
        )

        output = result.json or {"sub_questions": [], "task_tree": {}}
        ctx.task_tree = output.get("task_tree", {})
        ctx.sub_questions = output.get("sub_questions", [])

        return AgentResult(
            agent_name=self.name,
            success=True,
            output=output,
            tokens_in=result.tokens_in,
            tokens_out=result.tokens_out,
            latency_ms=result.latency_ms,
        )

    async def fallback(self, ctx: AgentContext, error: str) -> AgentResult:
        output = planner_fallback(ctx.question)
        ctx.task_tree = output["task_tree"]
        ctx.sub_questions = output.get("sub_questions", [])
        return AgentResult(
            agent_name=self.name,
            success=True,
            output=output,
            degraded=True,
            error=error,
        )
