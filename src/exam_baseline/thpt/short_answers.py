"""Answer-sheet limits and explicit precision rules for THPT short answers."""

import re
from decimal import Decimal

MAX_ANSWER_CHARACTERS = 5
NUMERIC_ANSWER_PATTERN = r"^-?[0-9]+(?:,[0-9]+)?$"

_ROUNDING = re.compile(
    r"làm tròn[^.!?;]{0,90}?\b(?:đến|tới|ở)\s+(?:chữ số\s+)?"
    r"(?:hàng\s+(?P<place>phần mười|phần trăm|phần nghìn|đơn vị|chục|trăm|nghìn)"
    r"|(?P<count>[0-5]|không|một|hai|ba|bốn|năm)\s+(?:chữ số\s+)?"
    r"(?:thập phân|sau dấu phẩy)"
    r"|(?:số\s+)?thập phân thứ\s+(?P<ordinal>[1-5]|nhất|hai|ba|tư|năm)"
    r"|(?P<integer>số nguyên gần nhất))\b"
)
_PLACES = {
    "phần nghìn": 3,
    "phần trăm": 2,
    "phần mười": 1,
    "đơn vị": 0,
    "chục": -1,
    "trăm": -2,
    "nghìn": -3,
    "số nguyên gần nhất": 0,
    "nhất": 1,
    "tư": 4,
    **{word: n for n, word in enumerate(("không", "một", "hai", "ba", "bốn", "năm"))},
    **{str(n): n for n in range(6)},
}


def rounding_places(stem: str) -> int | None:
    text = " ".join(stem.casefold().replace("$", "").split())
    if re.search(r"banker|half[- ]?even|làm tròn[^.!?;]{0,100}(?:chẵn|về 0|xuống|lên)", text):
        raise ValueError("Nonstandard rounding convention requires separate verification")
    text = re.sub(
        r"\bkhông làm tròn\s+(?:các (?:số|giá trị) |giá trị )?"
        r"(?:trung gian|trong quá trình (?:tính|giải))\b",
        "",
        text,
    )
    exact = bool(re.search(r"\b(?:không làm tròn|ghi kết quả chính xác)\b", text))
    rounding_text = text.replace("không làm tròn", "")
    places = {
        _PLACES[next(value for value in match.groups() if value is not None)]
        for match in _ROUNDING.finditer(rounding_text)
    }
    if (exact and (places or "làm tròn" in rounding_text)) or len(places) > 1:
        raise ValueError("P3 has conflicting instructions for rounding the answer")
    if exact:
        return None
    if not places:
        raise ValueError(
            "P3 must state 'không làm tròn' for an exact numeric result or specify a rounding place"
        )
    return places.pop()


def validate_short_answer_precision(stem: str, answer: str) -> None:
    digits = rounding_places(stem)
    if digits is None:
        return
    step = Decimal(1).scaleb(-digits)
    if len(answer.partition(",")[2]) > max(0, digits) or Decimal(answer.replace(",", ".")) % step:
        raise ValueError("P3 key has more precision than the rounding place specified in the stem")


def numeric_answer(answer: str) -> str:
    """Drop a display unit; the question defines the numeric quantity and scale."""
    if not isinstance(answer, str):
        return answer
    # One number followed by unit text, optional powers and compound units.
    # Never evaluate an arithmetic expression or silently convert unit scales.
    match = re.fullmatch(
        r"\s*(-?\d+(?:,\d+)?)\s*"
        r"([%°₫$€£A-Za-zÀ-ỹµμΩ]+(?:[²³]|\^[23])?"
        r"(?:[ /·.%°₫$€£A-Za-zÀ-ỹµμΩ²³]|\^[23])*)\s*",
        answer,
    )
    return match[1] if match else answer.strip()
