"""
Retriever Agent：多级联检索论文。
纯工具 Agent，不调用 LLM。
"""

from __future__ import annotations

from app.agents.base import BaseAgent, AgentContext, AgentResult
from app.services.paper_search import PaperSearcher
from app.prompts.fallback_rules import generate_demo_papers


class RetrieverAgent(BaseAgent):
    name = "retriever"
    timeout_s = 5  # 快速失败，交给 demo papers 兜底

    async def run(self, ctx: AgentContext) -> AgentResult:
        searcher = PaperSearcher(timeout=25.0)
        all_papers: list[dict] = []

        try:
            task_tree = ctx.task_tree or {}
            sub_questions = task_tree.get("children", [])

            queries = self._extract_queries(ctx.question, sub_questions)

            paper_count = ctx.preferences.get("paper_count", 10)
            per_query = max(3, paper_count // max(len(queries), 1))

            for query in queries[:4]:
                papers = await searcher.search(query, limit=per_query)
                all_papers.extend(papers)

            seen: set[str] = set()
            unique: list[dict] = []
            for p in all_papers:
                key = p.get("paper_id") or p.get("title", "")
                if key and key not in seen:
                    seen.add(key)
                    unique.append(p)

            if not unique:
                raise RuntimeError("No papers found from any search API")

            ctx.papers = unique[:paper_count]

            return AgentResult(
                agent_name=self.name,
                success=True,
                output={"papers_found": len(ctx.papers), "papers": ctx.papers},
            )
        finally:
            await searcher.close()

    async def fallback(self, ctx: AgentContext, error: str) -> AgentResult:
        papers = generate_demo_papers(ctx.question)
        ctx.papers = papers
        return AgentResult(
            agent_name=self.name,
            success=True,
            output={"papers_found": len(papers), "papers": papers},
            degraded=True,
            error=error,
        )

    @staticmethod
    def _extract_queries(question: str, sub_questions: list) -> list[str]:
        queries = [question]
        for sq in sub_questions:
            if isinstance(sq, dict):
                task = sq.get("task", "")
                if task:
                    queries.append(task)
        return queries
