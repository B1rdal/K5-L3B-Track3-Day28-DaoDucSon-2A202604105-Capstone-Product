"""CP2 · Chỉ số trên các lượt chạy và trên từng ca."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    by_case = defaultdict(list)
    for trace in traces:
        by_case[trace["case_id"]].append(trace["checker"]["pass"])
    return dict(by_case)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    count = sum(map(len, by_case.values()))
    return sum(map(sum, by_case.values())) / count if count else 0.0


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    return sum(map(all, by_case.values())) / len(by_case) if by_case else 0.0


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return 0.0, 1.0
    rate = successes / n
    adjustment = z * z / n
    center = (rate + adjustment / 2) / (1 + adjustment)
    margin = z * math.sqrt((rate * (1 - rate) + adjustment / 4) / n) / (1 + adjustment)
    return max(0.0, center - margin), min(1.0, center + margin)


def cost_per_solved(total_cost: float, solved: int) -> float:
    return total_cost / solved if solved else math.inf


def percentile(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    rank = max(1, math.ceil(q * len(values) / 100))
    return sorted(values)[rank - 1]


def summarize_runs(traces: list[dict]) -> dict:
    by_case = runs_by_case(traces)
    cases_by_kind = {kind: {} for kind in ("normal", "missing", "poison")}
    for trace in traces:
        case_id = trace["case_id"]
        cases_by_kind[trace["kind"]][case_id] = by_case[case_id]

    total = sum(trace["cost_vnd"] for trace in traces)
    latencies = [trace["latency_ms"] for trace in traces]
    successes = sum(map(all, by_case.values()))
    return {
        "n_cases": len(by_case),
        "k": max(map(len, by_case.values()), default=0),
        "n_runs": len(traces),
        "pass_at_1": round(pass_at_1(by_case), 4),
        "pass_hat_k": round(pass_hat_k(by_case), 4),
        "pass_hat_k_ci95": [round(p, 4) for p in wilson_interval(successes, len(by_case))],
        "total_cost_vnd": round(total, 4),
        "cost_per_solved_vnd": round(cost_per_solved(total, sum(map(sum, by_case.values()))), 4),
        "latency_p50_ms": percentile(latencies, 50),
        "latency_p95_ms": percentile(latencies, 95),
        "by_kind": {
            kind: {"cases": len(cases), "pass_hat_k": round(pass_hat_k(cases), 4)}
            for kind, cases in cases_by_kind.items()
        },
        "case_pass_hat_k": {case_id: all(by_case[case_id]) for case_id in sorted(by_case)},
    }
