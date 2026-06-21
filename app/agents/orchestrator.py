"""
LangGraph Agent Orchestrator：编排 8 阶段流水线。

Pipeline:
  ① Planner → ② Retriever → ③ Knowledge Synthesizer
  → ③.5 矛盾分析 → ④ Experiment Designer → ⑤ Reviewer
  → (score < 80 → retry ④, max 2 rounds)
  → ⑤.5 代码生成 → ⑥ Report Generator
"""

from __future__ import annotations

import asyncio
import json
import logging
from typing import AsyncIterator

from app.agents.base import AgentContext, AgentResult
from app.agents.planner_agent import PlannerAgent
from app.agents.retriever_agent import RetrieverAgent
from app.agents.synthesizer_agent import SynthesizerAgent
from app.agents.designer_agent import DesignerAgent
from app.agents.reviewer_agent import ReviewerAgent
from app.agents.report_generator import ReportGenerator
from app.config import settings
from app.services.llm import call_llm
from app.prompts.contradictions import CONTRADICTIONS_SYSTEM_PROMPT, CONTRADICTIONS_USER_PROMPT
from app.prompts.code_generator import CODE_GENERATOR_SYSTEM_PROMPT, CODE_GENERATOR_USER_PROMPT

logger = logging.getLogger(__name__)


class Orchestrator:
    """串行执行 8 个阶段，管理状态传递和全局超时。"""

    def __init__(self):
        self.planner = PlannerAgent()
        self.retriever = RetrieverAgent()
        self.synthesizer = SynthesizerAgent()
        self.designer = DesignerAgent()
        self.reviewer = ReviewerAgent()
        self.reporter = ReportGenerator()

    async def _analyze_contradictions(self, ctx: AgentContext) -> dict | None:
        """③.5 矛盾分析：对比所有知识卡片，发现论文间的结论冲突。"""
        if len(ctx.knowledge_cards) < 2:
            return None
        try:
            cards_json = json.dumps(
                [
                    {
                        "title": c.get("title", ""),
                        "method": c.get("method_summary", ""),
                        "findings": c.get("key_findings", []),
                        "data": c.get("data_used", []),
                        "limitations": c.get("limitations", []),
                    }
                    for c in ctx.knowledge_cards[:10]
                ],
                ensure_ascii=False, indent=2,
            )
            prompt = CONTRADICTIONS_USER_PROMPT.format(
                question=ctx.question,
                paper_count=len(ctx.knowledge_cards),
                knowledge_cards=cards_json,
            )
            result = await call_llm(
                system=CONTRADICTIONS_SYSTEM_PROMPT,
                prompt=prompt,
                temperature=0.1,
                extract_json=True,
                timeout_s=30,
            )
            return result.json or {"contradictions": [], "summary": "矛盾分析未完成"}
        except Exception as e:
            logger.warning("Contradiction analysis failed: %s", e)
            return {"contradictions": [], "summary": "矛盾分析暂时不可用"}

    async def _generate_code(self, ctx: AgentContext) -> str | None:
        """⑤.5 代码生成：将实验方案转化为可执行 Python 代码。"""
        if not ctx.experiment:
            return None
        try:
            experiment_json = json.dumps(ctx.experiment, ensure_ascii=False, indent=2)
            prompt = CODE_GENERATOR_USER_PROMPT.format(
                question=ctx.question,
                experiment=experiment_json,
            )
            result = await call_llm(
                system=CODE_GENERATOR_SYSTEM_PROMPT,
                prompt=prompt,
                temperature=0.1,
                max_tokens=4096,
                extract_json=False,
                timeout_s=45,
            )
            return result.content or None
        except Exception as e:
            logger.warning("Code generation failed: %s", e)
            return None

    async def run(
        self,
        question: str,
        project_id: str,
        preferences: dict | None = None,
    ) -> AgentContext:
        """完整流水线，带全局超时。"""
        ctx = AgentContext(
            project_id=project_id,
            question=question,
            preferences=preferences or {},
        )

        try:
            ctx = await asyncio.wait_for(
                self._pipeline(ctx),
                timeout=settings.global_timeout_s,
            )
        except asyncio.TimeoutError:
            logger.warning(f"Global timeout reached for project {project_id}")
            ctx.degraded = True

        # 即使超时或降级，也生成报告
        if not ctx.final_report:
            await self.reporter.run(ctx)

        return ctx

    async def run_stream(
        self,
        question: str,
        project_id: str,
        preferences: dict | None = None,
    ) -> AsyncIterator[dict]:
        """运行流水线并通过 AsyncIterator 推送 SSE 事件。"""
        ctx = AgentContext(
            project_id=project_id,
            question=question,
            preferences=preferences or {},
        )

        # ① Planner
        yield {"event": "planner", "data": {"status": "running"}}
        result = await self.planner.execute(ctx)
        yield {"event": "planner", "data": {"status": "done", "task_tree": ctx.task_tree}}

        # ② Retriever
        yield {"event": "retriever", "data": {"status": "running", "query": question}}
        result = await self.retriever.execute(ctx)
        yield {
            "event": "retriever",
            "data": {"status": "done", "papers_found": len(ctx.papers)},
        }

        # ③ Knowledge Synthesizer
        yield {"event": "synthesizer", "data": {"status": "running", "total": len(ctx.papers)}}
        result = await self.synthesizer.execute(ctx)
        yield {
            "event": "synthesizer",
            "data": {"status": "done", "cards_generated": len(ctx.knowledge_cards)},
        }

        # ③.5 矛盾分析
        yield {"event": "contradictions", "data": {"status": "running"}}
        ctx.contradictions = await self._analyze_contradictions(ctx)
        yield {"event": "contradictions", "data": {"status": "done"}}

        # ④ Experiment Designer + ⑤ Reviewer (重试循环)
        max_review_rounds = 2
        for round_num in range(max_review_rounds + 1):
            yield {"event": "designer", "data": {"status": "running", "round": round_num + 1}}
            result = await self.designer.execute(ctx)
            yield {"event": "designer", "data": {"status": "done", "experiment": ctx.experiment}}

            yield {"event": "reviewer", "data": {"status": "running", "round": round_num + 1}}
            result = await self.reviewer.execute(ctx)
            review_passed = result.output.get("passed", False) if result.output else False
            yield {
                "event": "reviewer",
                "data": {
                    "status": "done",
                    "score": ctx.overall_score,
                    "passed": review_passed,
                    "round": round_num + 1,
                },
            }

            if review_passed or result.degraded:
                break

            if round_num < max_review_rounds:
                yield {
                    "event": "reviewer",
                    "data": {
                        "status": "retrying",
                        "message": f"得分 {ctx.overall_score} < 80，重新设计实验方案",
                        "conflicts": result.output.get("conflicts", []) if result.output else [],
                    },
                }

        # ⑤.5 代码生成
        yield {"event": "codegen", "data": {"status": "running"}}
        ctx.experiment_code = await self._generate_code(ctx)
        yield {"event": "codegen", "data": {"status": "done"}}

        # ⑥ Report Generator
        yield {"event": "report", "data": {"status": "generating"}}
        await self.reporter.run(ctx)
        yield {
            "event": "result",
            "data": {
                "project_id": project_id,
                "report_markdown": ctx.final_report,
                "score": ctx.overall_score,
                "degraded": ctx.degraded,
            },
        }

    async def _pipeline(self, ctx: AgentContext) -> AgentContext:
        """内部流水线（非流式）。"""

        # ① Planner
        await self.planner.execute(ctx)

        # ② Retriever
        await self.retriever.execute(ctx)

        # ③ Knowledge Synthesizer
        await self.synthesizer.execute(ctx)

        # ③.5 矛盾分析
        ctx.contradictions = await self._analyze_contradictions(ctx)

        # ④ Experiment Designer + ⑤ Reviewer (重试循环)
        for round_num in range(settings.max_retries + 1):
            await self.designer.execute(ctx)
            result = await self.reviewer.execute(ctx)

            if result.output.get("passed", False) if result.output else False:
                break
            if result.degraded:
                break

        # ⑤.5 代码生成
        ctx.experiment_code = await self._generate_code(ctx)

        # ⑥ Report Generator
        await self.reporter.run(ctx)

        return ctx
