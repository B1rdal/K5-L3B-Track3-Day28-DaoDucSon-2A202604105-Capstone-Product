"""CP3 · Gắn nhãn cho phần hỏng đầu tiên trong trace."""
from __future__ import annotations

import re
from collections import Counter
from datetime import date

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")
_LOCAL_DATE = re.compile(r"(\d{2})([-/])(\d{2})\2(\d{4})")


def normalize_date(value) -> str | None:
    if not isinstance(value, str):
        return None
    local = _LOCAL_DATE.fullmatch(value)
    if local:
        day, _, month, year = local.groups()
        value = f"{year}-{month}-{day}"
    if not re.fullmatch(DATE_PATTERN, value):
        return None
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        return None


def tag_failure(trace: dict) -> str | None:
    checker = trace["checker"]
    if checker.get("read_from", "state") != "state" and "state_pass" in checker:
        if checker["pass"] != checker["state_pass"]:
            return "CHECKER"
    if checker["pass"]:
        return None

    steps, gold = trace["steps"], trace["gold"]
    voice, receipt = steps.get("voice"), steps.get("receipt")
    if not voice or not receipt:
        return "SENSE"
    delivery = receipt.get("delivered_date")
    slots = gold["slots"]
    if (voice.get("order_id") != slots["voice_order_id"]
            or receipt.get("order_id") != slots["receipt_order_id"]
            or normalize_date(delivery) != slots["delivered_date"]):
        return "SENSE"
    if delivery is not None and normalize_date(delivery) != delivery:
        return "CONTRACT"

    knowledge = steps.get("knowledge") or {}
    memory = steps.get("memory") or {}
    if (knowledge.get("policy_id") != gold["policy_id"]
            or (gold["outcome"] != "ASK_BACK" and memory.get("prior_comp") != gold["prior_comp"])):
        return "KNOW"
    decision = steps.get("decision") or {}
    if (decision.get("outcome"), decision.get("amount")) != (gold["outcome"], gold["amount"]):
        return "DECIDE"
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    counts = Counter(map(tag_failure, traces))
    return {label: counts[label] for label in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    candidates = (label for label, count in table.items() if count > 0)
    return min(candidates, key=lambda label: (-table[label] / fix_cost[label], label), default=None)


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    counts: dict[str, dict[str, int]] = {}
    for trace in traces:
        label = tag_failure(trace)
        if label is not None:
            row = counts.setdefault(trace["kind"], {})
            row[label] = row.get(label, 0) + 1
    return counts
