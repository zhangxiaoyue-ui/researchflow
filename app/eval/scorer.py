"""
Eval 评分器：5 维度评分。
"""

from __future__ import annotations


def score_result(expected: dict, actual: dict) -> dict:
    """
    5 维度评分：
    - completion (25%): 是否生成所有必需章节
    - citation_accuracy (25%): 论文是否真实
    - executability (25%): 方案是否可执行
    - consistency (15%): 变量→实验→风险是否自洽
    - satisfaction (10%): 用户满意度（人工/模拟）
    """
    scores = {
        "completion": _score_completion(expected.get("report", {}), actual.get("report", "")),
        "citation_accuracy": _score_citations(actual.get("papers", [])),
        "executability": _score_executability(actual),
        "consistency": _score_consistency(actual),
        "satisfaction": actual.get("user_rating", 0) * 20,  # 1-5 → 0-100
    }
    scores["overall"] = int(
        scores["completion"] * 0.25
        + scores["citation_accuracy"] * 0.25
        + scores["executability"] * 0.25
        + scores["consistency"] * 0.15
        + scores["satisfaction"] * 0.10
    )
    return scores


def _score_completion(expected_report: dict, actual_report: str) -> int:
    """检查必需章节是否存在。"""
    required = expected_report.get("sections_all_present", [])
    if not required or not actual_report:
        return 50 if actual_report else 0
    found = sum(1 for section in required if section in actual_report)
    return int(found / len(required) * 100)


def _score_citations(papers: list[dict]) -> int:
    """检查论文引用信息完整性。"""
    if not papers:
        return 0
    score = 0
    for p in papers:
        if p.get("title"):
            score += 1
        if p.get("authors"):
            score += 0.5
        if p.get("year"):
            score += 0.5
    return min(100, int(score / len(papers) * 50))


def _score_executability(actual: dict) -> int:
    """检查实验方案是否可执行。"""
    experiment = actual.get("experiment", {}) or {}
    design = experiment.get("design", {}) or {}
    procedure = design.get("procedure", [])
    data_sources = design.get("data_sources", [])

    score = 50  # base
    if procedure and len(procedure) >= 3:
        score += 25
    if data_sources:
        score += 25
    return min(100, score)


def _score_consistency(actual: dict) -> int:
    """检查变量 ↔ 实验 ↔ 风险之间的一致性。"""
    # 简化：检查是否三者都存在
    score = 0
    experiment = actual.get("experiment", {}) or {}
    reviews = actual.get("reviews", []) or []

    if experiment.get("design", {}).get("variables"):
        score += 40
    if experiment.get("design", {}).get("procedure"):
        score += 30
    if reviews:
        score += 30
    return min(100, score)
