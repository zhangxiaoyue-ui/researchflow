"""
Experiment Designer Agent：基于知识卡片设计实验方案。
"""

from __future__ import annotations

import json
import logging

from app.agents.base import BaseAgent, AgentContext, AgentResult
from app.config import settings
from app.prompts.designer import DESIGNER_SYSTEM_PROMPT, DESIGNER_USER_PROMPT
from app.prompts.fallback_rules import designer_fallback
from app.services.llm import call_llm

logger = logging.getLogger(__name__)


class DesignerAgent(BaseAgent):
    name = "designer"
    temperature = 0.3
    timeout_s = settings.designer_timeout_s

    async def run(self, ctx: AgentContext) -> AgentResult:
        cards_text = json.dumps(
            [
                {
                    "title": c.get("title", c.get("method_summary", "")),
                    "method": c.get("method_summary", ""),
                    "findings": c.get("key_findings", []),
                    "data": c.get("data_used", []),
                    "relevance": c.get("relevance_score", 0),
                }
                for c in ctx.knowledge_cards[:10]
            ],
            ensure_ascii=False,
            indent=2,
        )

        prompt = DESIGNER_USER_PROMPT.format(
            question=ctx.question,
            paper_count=len(ctx.knowledge_cards),
            knowledge_cards=cards_text,
            task_tree=json.dumps(ctx.task_tree, ensure_ascii=False, indent=2),
        )

        result = await call_llm(
            system=DESIGNER_SYSTEM_PROMPT,
            prompt=prompt,
            model=self.model,
            temperature=self.temperature,
            extract_json=True,
            timeout_s=self.timeout_s,
        )

        output = result.json or designer_fallback(ctx.knowledge_cards, ctx.question)
        design = output.get("design", {})
        # Some LLMs put timeline/resource_estimate outside the design dict; fold them in
        for key in ("timeline", "resource_estimate"):
            if key in output and key not in design:
                design[key] = output[key]
        ctx.experiment = design

        return AgentResult(
            agent_name=self.name,
            success=True,
            output=output,
            tokens_in=result.tokens_in,
            tokens_out=result.tokens_out,
            latency_ms=result.latency_ms,
        )

    async def fallback(self, ctx: AgentContext, error: str) -> AgentResult:
        output = designer_fallback(ctx.knowledge_cards, ctx.question)
        ctx.experiment = output.get("design", {})
        return AgentResult(
            agent_name=self.name,
            success=True,
            output=output,
            degraded=True,
            error=error,
        )
