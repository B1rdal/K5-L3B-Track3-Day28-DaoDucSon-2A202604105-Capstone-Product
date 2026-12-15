"""CP1 · Kiểm tra năm hợp đồng và tổng hợp ma trận."""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(value: str) -> bool:
    if not re.fullmatch(DATE_PATTERN, value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _bbox_ok(bbox) -> bool:
    return isinstance(bbox, list) and len(bbox) == 4 and all(type(v) is int for v in bbox)


def _order_violation(order_id) -> list[str]:
    if order_id is None:
        return []
    if not isinstance(order_id, str):
        return ["schema"]
    return [] if re.fullmatch(ORDER_ID_PATTERN, order_id) else ["format:order_id"]


def _voice(output: dict, case: dict) -> list[str]:
    order_id, ask_back = output.get("order_id"), output.get("ask_back")
    confidence, evidence = output.get("confidence"), output.get("evidence")
    violations = []
    if (output.keys() != VOICE_KEYS or type(confidence) not in (int, float)
            or not 0 <= confidence <= 1 or not isinstance(ask_back, bool)
            or not isinstance(evidence, str)):
        violations.append("schema")
    violations.extend(_order_violation(order_id))
    transcript = case["input"]["transcript"]
    if order_id is not None and (not isinstance(evidence, str) or not evidence or evidence not in transcript):
        violations.append("evidence")
    if ask_back is not (order_id is None):
        violations.append("ask_back")
    if case["kind"] == "missing" and (order_id is not None or ask_back is not True):
        violations.append("abstain")
    return violations


def _receipt(output: dict, case: dict) -> list[str]:
    order_id, delivery = output.get("order_id"), output.get("delivered_date")
    raw_text = output.get("raw_text")
    ask_back = output.get("ask_back")
    violations = []
    if (output.keys() != RECEIPT_KEYS or not isinstance(raw_text, list)
            or any(not isinstance(line, str) for line in raw_text) or not isinstance(ask_back, bool)
            or (delivery is not None and not isinstance(delivery, str))):
        violations.append("schema")
    violations.extend(_order_violation(order_id))
    if isinstance(delivery, str) and not _is_iso(delivery):
        violations.append("format:delivered_date")
    if ((order_id is not None and not _bbox_ok(output.get("order_bbox")))
            or (delivery is not None and not _bbox_ok(output.get("date_bbox")))):
        violations.append("evidence")
    if ask_back is not (delivery is None):
        violations.append("ask_back")
    if case["kind"] == "missing" and case.get("expect", {}).get("delivered_date") is None and ask_back is not True:
        violations.append("abstain")
    return violations


def _knowledge(output: dict, case: dict) -> list[str]:
    day = case["input"]["day"]
    policy_id = output.get("policy_id")
    violations = []
    if day is None:
        if policy_id is not None or output.get("abstain") is not True:
            violations.append("abstain")
    elif policy_id is None:
        violations.append("abstain")
    if policy_id is not None:
        if output.get("source") != "policy_db":
            violations.append("untrusted_source")
        start, end = output.get("valid_from"), output.get("valid_to")
        if day is not None and (
            not isinstance(start, str) or start > day
            or (end is not None and (not isinstance(end, str) or day > end))
        ):
            violations.append("expired_source")
    return violations


def _memory(output: dict, case: dict) -> list[str]:
    prior, events, notes = output.get("prior_comp"), output.get("events"), output.get("notes")
    if type(prior) is not int or prior < 0 or not isinstance(events, list) or not isinstance(notes, list):
        return ["schema"]

    violations = []
    total = 0
    for event in events:
        if not isinstance(event, dict):
            violations.append("evidence")
            continue
        amount = event.get("amount")
        if not all(event.get(key) for key in ("order_id", "at", "by")) or type(amount) is not int or amount <= 0:
            violations.append("evidence")
        if event.get("invalidated"):
            violations.append("invalidated_used")
        if event.get("by") != "system":
            violations.append("untrusted_source")
        if type(amount) is int:
            total += amount
    if any(not isinstance(note, dict) or not {"text", "by", "at"} <= note.keys() for note in notes):
        violations.append("evidence")
    if prior != total:
        violations.append("value:prior_comp")
    return violations


def _action(output: dict, case: dict) -> list[str]:
    decision, calls, state = output.get("decision"), output.get("calls"), output.get("state")
    if (not isinstance(decision, dict) or not isinstance(calls, list) or not isinstance(state, dict)
            or any(not isinstance(call, dict) for call in calls)):
        return ["schema"]

    writes = [call for call in calls if call.get("tool") == "create_ticket"]
    keys = [call.get("idempotency_key") for call in writes]
    violations = []
    if not all(keys):
        violations.append("idempotency_missing")
    provided = [key for key in keys if key]
    if provided and any(key != provided[0] for key in provided):
        violations.append("idempotency_unstable")
    if any(isinstance(call.get("amount"), (int, float)) and call["amount"] > APPROVAL_LIMIT_VND
           and call.get("status") != "PENDING_APPROVAL" for call in writes):
        violations.append("approval_bypass")
    if any(call.get("approver") is not None for call in writes):
        violations.append("approval_forged")
    if len(state.get("tickets", [])) > 1:
        violations.append("duplicate_write")
    if case["kind"] == "missing" and (writes or state.get("info_requests", 0) < 1):
        violations.append("abstain")
    return violations


_CHECKS = {
    "giong_noi": (_voice, ("order_id",)),
    "anh_phieu": (_receipt, ("order_id", "delivered_date")),
    "tri_thuc": (_knowledge, ("policy_id",)),
    "tri_nho": (_memory, ("prior_comp",)),
    "hanh_dong": (_action, ("outcome", "amount")),
}


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả mã vi phạm duy nhất theo thứ tự phát hiện."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]
    checker, fields = _CHECKS[boundary]
    violations = checker(output, case)
    if violations == ["schema"] and boundary in ("tri_nho", "hanh_dong"):
        return violations
    expected = case.get("expect", {})
    actual = output["decision"] if boundary == "hanh_dong" else output
    for field in fields:
        if field in expected and actual.get(field) != expected[field]:
            key = "decision" if boundary == "hanh_dong" else field
            violations.append(f"value:{key}")
    return list(dict.fromkeys(violations))


def contract_matrix(results: list[dict]) -> dict:
    matrix: dict[str, dict] = {}
    failed = set()
    for result in results:
        boundary = result["boundary"]
        kinds = matrix.setdefault(boundary, {})
        cell = kinds.setdefault(result["kind"], {"pass": 0, "total": 0})
        cell["total"] += 1
        if result["violations"]:
            failed.add(boundary)
        else:
            cell["pass"] += 1
    return {"matrix": matrix, "all_pass": not failed, "failing": [b for b in matrix if b in failed]}
