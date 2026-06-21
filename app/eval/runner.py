"""
Eval 运行器：执行测试用例并收集结果。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from app.eval.test_cases import SMOKE_CASES, FULL_CASES, EDGE_CASES, TestCase
from app.eval.scorer import score_result


@dataclass
class EvalResult:
    test_case: str
    score: int
    passed: bool
    details: dict = field(default_factory=dict)


async def run_eval(suite: str = "smoke") -> list[EvalResult]:
    """运行指定测试套件。"""
    cases: list[TestCase] = {
        "smoke": SMOKE_CASES,
        "full": FULL_CASES,
        "edge": EDGE_CASES,
    }.get(suite, SMOKE_CASES)

    results: list[EvalResult] = []

    for case in cases:
        # 实际运行 Agent pipeline
        # TODO: 调用 Orchestrator.run(case.question)
        actual = {}  # placeholder

        scores = score_result(case.expected, actual)
        overall = int(sum(scores.values()) / max(len(scores), 1))

        results.append(EvalResult(
            test_case=case.name,
            score=overall,
            passed=overall >= 60,
            details={"scores": scores, "expected": case.expected, "actual": actual},
        ))

    return results
