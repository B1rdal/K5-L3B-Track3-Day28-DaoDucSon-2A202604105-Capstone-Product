"""Ảnh phiếu giao → lõi: đọc mã đơn và ngày giao kèm vùng ảnh (Ngày 25)."""
from __future__ import annotations

import re
from datetime import date

_ID = re.compile(r"^\s*Mã đơn:\s*(DH-\d{3})\b")
_DATE = re.compile(
    r"^\s*Ngày giao:\s*(?:(?P<iso>\d{4}-\d{2}-\d{2})|"
    r"(?P<day>\d{2})(?P<separator>[-/])(?P<month>\d{2})(?P=separator)(?P<year>\d{4}))(?!\S)"
)


def parse(blocks: list[dict]) -> dict:
    """Trả slot theo hợp đồng anh_phieu (docs/CONTRACTS.md)."""
    out = {"order_id": None, "order_bbox": None, "delivered_date": None, "date_bbox": None,
           "raw_text": [block["text"] for block in blocks], "ask_back": False}
    for block in blocks:
        order = _ID.match(block["text"])
        if order and out["order_id"] is None:
            out["order_id"], out["order_bbox"] = order.group(1), list(block["bbox"])
        delivery = _DATE.match(block["text"])
        if delivery and out["delivered_date"] is None:
            iso = delivery["iso"] or f"{delivery['year']}-{delivery['month']}-{delivery['day']}"
            try:
                value = date.fromisoformat(iso)
            except ValueError:
                continue
            out["delivered_date"], out["date_bbox"] = value.isoformat(), list(block["bbox"])
    out["ask_back"] = out["delivered_date"] is None
    return out
