"""
Reviewer Agent：4 维度审查实验方案质量。
"""

from __future__ import annotations

import json
import logging

from app.agents.base import BaseAgent, AgentContext, AgentResult
from app.config import settings
from app.prompts.reviewer import REVIEWER_SYSTEM_PROMPT, REVIEWER_USER_PROMPT
from app.services.llm import call_llm

logger = logging.getLogger(__name__)


class ReviewerAgent(BaseAgent):
    name = "reviewer"
    temperature = 0.0
    timeout_s = settings.reviewer_timeout_s

    async def run(self, ctx: AgentContext) -> AgentResult:
        try:
            experiment_json = json.dumps(ctx.experiment or {}, ensure_ascii=False, indent=2)
            knowledge_summary = json.dumps(
                [
                    {
                        "method": c.get("method_summary", ""),
                        "limitations": c.get("limitations", []),
                    }
                    for c in ctx.knowledge_cards[:10]
                ],
                ensure_ascii=False,
                indent=2,
            )

            prompt = REVIEWER_USER_PROMPT.format(
                question=ctx.question,
                experiment=experiment_json,
                knowledge_summary=knowledge_summary,
            )

            result = await call_llm(
                system=REVIEWER_SYSTEM_PROMPT,
                prompt=prompt,
                model=self.model,
                temperature=self.temperature,
                extract_json=True,
                timeout_s=self.timeout_s,
            )
        except Exception as e:
            logger.warning("Reviewer run failed: %s", e, exc_info=True)
            raise

        output = result.json or {
            "scores": {},
            "overall_score": 0,
            "conflicts": [],
            "summary": "Review failed",
            "passed": False,
        }

        ctx.overall_score = output.get("overall_score") or 0
        ctx.reviews.append(output)

        return AgentResult(
            agent_name=self.name,
            success=True,
            output=output,
            tokens_in=result.tokens_in,
            tokens_out=result.tokens_out,
            latency_ms=result.latency_ms,
        )

    async def fallback(self, ctx: AgentContext, error: str) -> AgentResult:
        output = {
            "scores": {},
            "overall_score": 0,
            "conflicts": [],
            "summary": "Review skipped due to error",
            "passed": False,
        }
        ctx.overall_score = 0
        ctx.reviews.append(output)
        return AgentResult(
            agent_name=self.name,
            success=False,
            output=output,
            degraded=True,
            error=error,
        )
