"""
Report Generator：组装 Markdown 格式的研究方案。
纯模板渲染，不调用 LLM，100% 可用。
"""

from __future__ import annotations

from app.agents.base import AgentContext, AgentResult


class ReportGenerator:
    """合并所有 Agent 输出 → Markdown 方案。"""

    name = "report_generator"

    async def run(self, ctx: AgentContext) -> AgentResult:
        report = self._build_report(ctx)
        ctx.final_report = report
        return AgentResult(
            agent_name=self.name,
            success=True,
            output={"report_length": len(report)},
        )

    def _build_report(self, ctx: AgentContext) -> str:
        sections: list[str] = []

        # 标题
        sections.append(f"# 研究方案：{ctx.question}\n")

        # 1. 问题定义
        sections.append("## 1. 问题定义\n")
        sections.append(f"**研究问题**：{ctx.question}\n")
        if ctx.sub_questions:
            sections.append("### 子问题拆解\n")
            for i, sq in enumerate(ctx.sub_questions, 1):
                q = sq.get("question", sq) if isinstance(sq, dict) else str(sq)
                sections.append(f"{i}. {q}\n")
        elif ctx.task_tree:
            subs = ctx.task_tree.get("children", [])
            if subs:
                sections.append("### 子问题拆解\n")
                for i, sub in enumerate(subs, 1):
                    task = sub.get("task", "") if isinstance(sub, dict) else str(sub)
                    sections.append(f"{i}. {task}\n")
        sections.append("")

        # 2. 关键变量
        sections.append("## 2. 关键变量\n")
        design = ctx.experiment or {}
        variables = design.get("variables", {}) or {}
        if variables:
            independent = variables.get("independent", [])
            dependent = variables.get("dependent", [])
            controlled = variables.get("controlled", [])
            if independent:
                sections.append("### 自变量\n")
                for v in independent:
                    name = v.get("name", v) if isinstance(v, dict) else str(v)
                    sections.append(f"- {name}\n")
            if dependent:
                sections.append("### 因变量\n")
                for v in dependent:
                    name = v.get("name", v) if isinstance(v, dict) else str(v)
                    sections.append(f"- {name}\n")
            if controlled:
                sections.append("### 控制变量\n")
                for v in controlled:
                    name = v.get("name", v) if isinstance(v, dict) else str(v)
                    sections.append(f"- {name}\n")
        else:
            sections.append("（待补充）\n")
        sections.append("")

        # 3. 相关工作
        sections.append("## 3. 相关工作\n")
        if ctx.knowledge_cards:
            for i, card in enumerate(ctx.knowledge_cards[:10], 1):
                sections.append(f"### 3.{i} {card.get('title', card.get('method_summary', f'论文 {i}'))}\n")
                if card.get("method_summary"):
                    sections.append(f"**方法**：{card['method_summary']}\n")
                if card.get("key_findings"):
                    sections.append("**关键发现**：\n")
                    for f in card["key_findings"]:
                        sections.append(f"- {f}\n")
                if card.get("data_used"):
                    sections.append(f"**数据**：{', '.join(card['data_used'])}\n")
                if card.get("limitations"):
                    sections.append(f"**局限**：{', '.join(card['limitations'])}\n")
                sections.append("")
        else:
            sections.append("（待检索完成后补充）\n\n")

        # 3.5 矛盾分析
        if ctx.contradictions:
            contradictions = ctx.contradictions.get("contradictions", [])
            if contradictions:
                sections.append("### 3.5 矛盾与争议分析\n")
                for ci, c in enumerate(contradictions, 1):
                    sev = c.get("severity", "minor")
                    sev_icon = {"critical": "🔴", "major": "🟠", "minor": "🟡"}.get(sev, "⚪")
                    sections.append(f"**矛盾 {ci}** {sev_icon} [{c.get('type', '未知')}] ({sev})\n\n")
                    sections.append(f"- **论文A**: {c.get('claim_a', '')}\n")
                    sections.append(f"- **论文B**: {c.get('claim_b', '')}\n")
                    if c.get("analysis"):
                        sections.append(f"- **分析**: {c['analysis']}\n")
                    if c.get("resolution_hint"):
                        sections.append(f"- **验证建议**: {c['resolution_hint']}\n")
                    sections.append("")
                if ctx.contradictions.get("summary"):
                    sections.append(f"> {ctx.contradictions['summary']}\n\n")
            elif ctx.contradictions.get("summary"):
                sections.append("### 3.5 矛盾分析\n")
                sections.append(f"> {ctx.contradictions['summary']}\n\n")

        # 4. 实验设计
        sections.append("## 4. 实验设计\n")
        procedure = design.get("procedure", [])
        if procedure:
            sections.append("### 实验步骤\n")
            for step in procedure:
                s = step if isinstance(step, dict) else {}
                sections.append(f"**步骤 {s.get('step', '?')}**：{s.get('action', '')}\n")
                if s.get("method"):
                    sections.append(f"- 方法：{s['method']}\n")
                if s.get("expected_output"):
                    sections.append(f"- 预期输出：{s['expected_output']}\n")
                sections.append("")
        else:
            sections.append("（待补充）\n\n")

        # 5. 数据建议
        sections.append("## 5. 数据建议\n")
        data_sources = design.get("data_sources", [])
        if data_sources:
            for ds in data_sources:
                d = ds if isinstance(ds, dict) else {}
                sections.append(f"- **{d.get('name', '未知数据源')}**\n")
                if d.get("type"):
                    sections.append(f"  - 类型：{d['type']}\n")
                if d.get("access"):
                    sections.append(f"  - 获取：{d['access']}\n")
                if d.get("time_range"):
                    sections.append(f"  - 时间范围：{d['time_range']}\n")
                sections.append("")
        else:
            sections.append("（待补充）\n\n")

        # 6. 风险分析
        sections.append("## 6. 风险分析\n")
        if ctx.reviews:
            latest_review = ctx.reviews[-1]
            conflicts = latest_review.get("conflicts", [])
            if conflicts:
                for c in conflicts:
                    severity = c.get("severity", "")
                    desc = c.get("description", "")
                    suggestion = c.get("suggestion", "")
                    sections.append(f"- **[{severity}]** {desc}\n")
                    if suggestion:
                        sections.append(f"  - 建议：{suggestion}\n")
                    sections.append("")
            else:
                sections.append("未发现重大风险。\n\n")
        else:
            sections.append("（未经 Review，请人工审查）\n\n")

        # 7. 执行计划
        sections.append("## 7. 执行计划\n")
        timeline = design.get("timeline", [])
        if timeline:
            sections.append("| 阶段 | 时长 | 任务 | 里程碑 |\n")
            sections.append("|------|------|------|--------|\n")
            for phase in timeline:
                p = phase if isinstance(phase, dict) else {}
                name = p.get("phase", "")
                days = p.get("duration_days", "?")
                tasks = ", ".join(p.get("tasks", [])) if isinstance(p.get("tasks"), list) else str(p.get("tasks", ""))
                milestone = p.get("milestone", "")
                sections.append(f"| {name} | {days}天 | {tasks} | {milestone} |\n")
            sections.append("")
        else:
            sections.append("（待补充）\n\n")

        # 8. 可执行代码
        if ctx.experiment_code:
            sections.append("## 8. 可执行实验代码\n")
            sections.append("*以下代码可直接运行（需安装 numpy, pandas, scipy, matplotlib, seaborn, scikit-learn）*\n\n")
            # 去掉 LLM 输出中可能包含的代码块标记
            code = ctx.experiment_code.strip()
            if code.startswith("```"):
                lines = code.split("\n")
                if lines[0].startswith("```"):
                    lines = lines[1:]
                if lines and lines[-1].strip() == "```":
                    lines = lines[:-1]
                code = "\n".join(lines)
            sections.append("```python\n")
            sections.append(code)
            sections.append("\n```\n\n")

        # 附录
        sections.append("---\n\n")
        score_text = f"{ctx.overall_score}" if ctx.overall_score is not None else "N/A"
        sections.append(f"*方案由 ResearchFlow 自动生成 | 综合评分为 {score_text} 分（满分 100）*")
        if ctx.degraded:
            sections.append("\n\n> ⚠️ 注意：本方案在降级模式下生成，部分内容依赖规则引擎而非 AI 分析，建议人工审查。")

        return "".join(sections)
