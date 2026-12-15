"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations

import re
from datetime import date

from logix.world import DATE_PATTERN


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md)."""
    if not isinstance(day, str) or not re.fullmatch(DATE_PATTERN, day):
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao hợp lệ"}
    try:
        date.fromisoformat(day)
    except ValueError:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao hợp lệ"}

    applicable = (
        policy for policy in policies
        if policy.get("source") == "policy_db"
        and policy["valid_from"] <= day
        and (policy.get("valid_to") is None or day <= policy["valid_to"])
    )
    policy = max(applicable, key=lambda policy: policy["valid_from"], default=None)
    if policy is None:
        return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
    return {**policy, "abstain": False}
