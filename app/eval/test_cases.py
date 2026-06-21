"""
Eval 测试用例定义。
smoke: 5 个基础用例（每次提交）
full: 20 个跨学科用例（每日）
edge: 5 个边界用例（每次发布）
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TestCase:
    name: str
    domain: str
    question: str
    expected: dict = field(default_factory=dict)


# ── 5 个 Smoke 用例 ──

SMOKE_CASES: list[TestCase] = [
    TestCase(
        name="climate_SSW_energy",
        domain="atmospheric_science",
        question="研究突然平流层增温期间多尺度能量演化机制",
        expected={
            "task_tree": {"min_sub_questions": 2, "max_sub_questions": 6},
            "papers": {"min_count": 3, "must_include_keywords": ["SSW", "energy", "scale"]},
            "experiment": {"variables_not_empty": True, "data_sources_not_empty": True, "procedure_steps_gte": 3},
            "review": {"overall_score_gte": 60},
            "report": {
                "sections_all_present": [
                    "问题定义",
                    "关键变量",
                    "相关工作",
                    "实验设计",
                    "数据建议",
                    "风险分析",
                    "执行计划",
                ]
            },
        },
    ),
    TestCase(
        name="ml_federated_learning",
        domain="machine_learning",
        question="如何提高联邦学习在非IID数据上的收敛速度？",
        expected={
            "task_tree": {"min_sub_questions": 2},
            "papers": {"min_count": 3, "must_include_keywords": ["federated", "non-IID", "convergence"]},
            "experiment": {"procedure_steps_gte": 3},
            "report": {
                "sections_all_present": [
                    "问题定义", "关键变量", "相关工作", "实验设计",
                    "数据建议", "风险分析", "执行计划",
                ]
            },
        },
    ),
    TestCase(
        name="materials_perovskite",
        domain="materials_science",
        question="钙钛矿太阳能电池的稳定性改进策略有哪些？",
        expected={
            "task_tree": {"min_sub_questions": 2},
            "papers": {"min_count": 3, "must_include_keywords": ["perovskite", "stability", "solar"]},
            "report": {
                "sections_all_present": [
                    "问题定义", "关键变量", "相关工作", "实验设计",
                    "数据建议", "风险分析", "执行计划",
                ]
            },
        },
    ),
    TestCase(
        name="biology_crispr",
        domain="biology",
        question="CRISPR-Cas9 基因编辑的脱靶效应如何预测和降低？",
        expected={
            "task_tree": {"min_sub_questions": 2},
            "papers": {"min_count": 3, "must_include_keywords": ["CRISPR", "off-target", "prediction"]},
            "report": {
                "sections_all_present": [
                    "问题定义", "关键变量", "相关工作", "实验设计",
                    "数据建议", "风险分析", "执行计划",
                ]
            },
        },
    ),
    TestCase(
        name="social_sentiment",
        domain="social_science",
        question="社交媒体情绪传播的网络结构特征及其对群体极化的影响",
        expected={
            "task_tree": {"min_sub_questions": 2},
            "papers": {"min_count": 3, "must_include_keywords": ["social", "sentiment", "polarization"]},
            "report": {
                "sections_all_present": [
                    "问题定义", "关键变量", "相关工作", "实验设计",
                    "数据建议", "风险分析", "执行计划",
                ]
            },
        },
    ),
]

# ── 完整用例集 (smoke + 15 additional = 20) ──

FULL_CASES = SMOKE_CASES  # TODO: 扩充到 20 个

# ── 边界用例 ──

EDGE_CASES: list[TestCase] = [
    TestCase(
        name="edge_empty_keywords",
        domain="unknown",
        question="研究一种不存在的现象 X",
        expected={"report": {"sections_all_present": []}, "papers": {"min_count": 0}},
    ),
]
