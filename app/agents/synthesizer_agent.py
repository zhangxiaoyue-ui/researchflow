"""
Knowledge Synthesizer Agent：从论文摘要提取结构化知识卡片。
"""

from __future__ import annotations

import asyncio
import logging

from app.agents.base import BaseAgent, AgentContext, AgentResult
from app.config import settings
from app.prompts.synthesizer import SYNTHESIZER_SYSTEM_PROMPT, SYNTHESIZER_USER_PROMPT
from app.prompts.fallback_rules import synthesizer_fallback
from app.services.llm import call_llm
from app.services.translator import translate_to_chinese

logger = logging.getLogger(__name__)


class SynthesizerAgent(BaseAgent):
    name = "synthesizer"
    temperature = 0.1
    timeout_s = settings.synthesizer_timeout_s

    async def run(self, ctx: AgentContext) -> AgentResult:
        papers = ctx.papers[:10]
        sem = asyncio.Semaphore(3)  # 最多 3 个并发 LLM 调用

        async def process_one(paper: dict) -> dict:
            async with sem:
                try:
                    return await self._synthesize_paper(ctx.question, paper)
                except Exception as e:
                    logger.warning(
                        "Paper synthesis failed for %s: %s",
                        paper.get("title", "")[:50], e,
                    )
                    return synthesizer_fallback(paper, ctx.question)

        tasks = [process_one(p) for p in papers]
        cards = await asyncio.gather(*tasks)

        ctx.knowledge_cards = [c for c in cards if c]
        return AgentResult(
            agent_name=self.name,
            success=True,
            output={"cards_generated": len(ctx.knowledge_cards), "cards": ctx.knowledge_cards},
        )

    async def _synthesize_paper(self, question: str, paper: dict) -> dict:
        abstract = (paper.get("abstract") or "")[:3000]

        # 将英文摘要翻译为中文，确保知识卡片输出为中文
        if abstract:
            try:
                abstract = await translate_to_chinese(abstract, timeout_s=20)
            except Exception:
                pass  # 翻译失败则使用原文

        prompt = SYNTHESIZER_USER_PROMPT.format(
            question=question,
            title=paper.get("title", ""),
            authors=", ".join(paper.get("authors", [])[:5]),
            year=paper.get("year", ""),
            abstract=abstract,
        )

        result = await call_llm(
            system=SYNTHESIZER_SYSTEM_PROMPT,
            prompt=prompt,
            model=self.model,
            temperature=self.temperature,
            extract_json=True,
            timeout_s=self.timeout_s,
        )

        card = result.json or synthesizer_fallback(paper, question)
        card["title"] = paper.get("title", "")
        card["paper_id"] = paper.get("paper_id", "")
        card["source"] = paper.get("source", "")
        return card

    async def fallback(self, ctx: AgentContext, error: str) -> AgentResult:
        cards = [synthesizer_fallback(p, ctx.question) for p in ctx.papers[:10]]
        ctx.knowledge_cards = cards
        return AgentResult(
            agent_name=self.name,
            success=True,
            output={"cards_generated": len(cards), "cards": cards},
            degraded=True,
            error=error,
        )
