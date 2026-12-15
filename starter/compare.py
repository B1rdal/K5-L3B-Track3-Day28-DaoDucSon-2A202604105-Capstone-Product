"""CP4 · So sánh có cặp trên cùng manifest."""
from __future__ import annotations

from math import comb

_PAIRED_LABELS = {
    (True, True): "both_pass",
    (False, False): "both_fail",
    (False, True): "fixed",
    (True, False): "broken",
}


def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    counts = dict.fromkeys(_PAIRED_LABELS.values(), 0)
    for case_id in before.keys() & after.keys():
        counts[_PAIRED_LABELS[before[case_id], after[case_id]]] += 1
    return counts


def mcnemar_exact_p(fixed: int, broken: int) -> float:
    n = fixed + broken
    tail = sum(comb(n, i) for i in range(min(fixed, broken) + 1))
    return min(1.0, (2 * tail) / (2 ** n))


def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    return sha_before.strip() == sha_after.strip() == frozen_sha.strip()


def compare_runs(before: dict, after: dict, sha_before: str, sha_after: str, frozen_sha: str) -> dict:
    before_cases = before["case_pass_hat_k"]
    after_cases = after["case_pass_hat_k"]
    paired = paired_table(before_cases, after_cases)
    before_cost, after_cost = before["cost_per_solved_vnd"], after["cost_per_solved_vnd"]
    return {
        "same_manifest": same_manifest(sha_before, sha_after, frozen_sha),
        "paired": paired,
        "mcnemar_p": round(mcnemar_exact_p(paired["fixed"], paired["broken"]), 6),
        "delta_pass_hat_k": round(after["pass_hat_k"] - before["pass_hat_k"], 4),
        "delta_cost_per_solved_vnd": 0.0 if after_cost == before_cost else round(after_cost - before_cost, 4),
        "regressed_cases": sorted(
            case_id for case_id in before_cases.keys() & after_cases.keys()
            if before_cases[case_id] and not after_cases[case_id]
        ),
    }
