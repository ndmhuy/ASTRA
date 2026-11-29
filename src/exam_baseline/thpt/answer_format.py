"""Parse the independent P2 answer without guessing missing or repeated labels."""

import re

_TRUE = frozenset({"đúng", "dung", "đ", "d", "true", "t"})
_TOKEN = r"đúng|dung|sai|true|false|đ|d|s|t|f"


def _parse_p2_booleans(answer: str) -> list[bool] | None:
    lowered = answer.casefold()
    has_labels = re.search(r"(?<!\w)[a-z]\s*[):.\-=]", lowered)
    pattern = (
        rf"(?<!\w)([a-z])\s*[):.\-=]\s*({_TOKEN})(?!\w)"
        if has_labels
        else rf"(?<!\w)({_TOKEN})(?!\w)"
    )
    matches = re.findall(pattern, lowered)
    # Consume the whole answer: an extra/unknown value must not be ignored.
    if len(matches) != 4 or re.sub(pattern, "", lowered).strip(" \t\r\n;,/|.[](){}"):
        return None
    if has_labels:
        if {label for label, _ in matches} != set("abcd"):
            return None
        by_label = {label: value in _TRUE for label, value in matches}
        return [by_label[label] for label in "abcd"]
    return [value in _TRUE for value in matches]
