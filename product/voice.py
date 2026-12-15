"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_MENTION = re.compile(r"\bdh[ \t-]?(?P<written>\d{3})\b|\bđê[ \t]+hát\b", re.I)
_TOKEN = re.compile(r"[ \t]+([^\s,.!?;:]+)")


def _spoken_digits(transcript: str, position: int) -> tuple[str, int]:
    digits = []
    while token_match := _TOKEN.match(transcript, position):
        token = token_match[1].lower()
        position = token_match.end()
        if token in WORD2DIGIT:
            digits.append(WORD2DIGIT[token])
            if len(digits) == 3:
                break
        elif token not in FILLERS:
            break
    return "".join(digits), position


def parse(transcript: str) -> dict:
    """Dùng lần nhắc cuối cùng và giữ nguyên đoạn transcript làm bằng chứng."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    mention = next(reversed(list(_MENTION.finditer(transcript))), None)
    if mention is None:
        return out

    written = mention["written"]
    if written is not None:
        digits, end, confidence = written, mention.end(), 0.95
    else:
        digits, end = _spoken_digits(transcript, mention.end())
        confidence = 0.8
    if len(digits) == 3:
        out.update(order_id=f"DH-{digits}", confidence=confidence,
                   evidence=transcript[mention.start():end], ask_back=False)
    return out
