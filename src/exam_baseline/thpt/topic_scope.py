"""Small topic catalog for explicit THPT specialist requests."""

import re
from dataclasses import dataclass

from rag_workflow.query_parser import normalize


@dataclass(frozen=True)
class TopicScope:
    title: str
    aliases: tuple[str, ...]
    related: tuple[str, ...]
    conflicting: tuple[str, ...]

    @property
    def requirement(self) -> str:
        return f"Chỉ đánh giá kiến thức thuộc chuyên đề {self.title}."


SCOPES = {
    "thpt-math": TopicScope(
        "Xác suất",
        ("xac suat", "to hop xac suat"),
        ("bayes", "bien co", "khong gian mau", "bien ngau nhien"),
        ("dao ham", "nguyen ham", "tich phan", "cuc tri", "hinh hoc", "toa do", "logarit"),
    ),
    "thpt-chemistry": TopicScope(
        "Hóa hữu cơ",
        ("hoa huu co", "huu co", "hoa hoc huu co"),
        (
            "ester",
            "este",
            "lipid",
            "carbohydrate",
            "glucose",
            "saccharose",
            "polymer",
            "amine",
            "amin",
            "amino acid",
            "amino axit",
            "peptide",
            "protein",
            "hydrocarbon",
            "alcohol",
            "aldehyde",
            "ketone",
            "carboxylic",
            "hop chat chua nitrogen",
        ),
        ("dien phan", "pin dien", "vo co", "phuc chat", "day dien hoa", "do dan dien"),
    ),
    "thpt-physics": TopicScope(
        "Khí lí tưởng",
        ("khi li tuong", "khi ly tuong"),
        ("boyle", "charles", "clapeyron", "phuong trinh trang thai", "qua trinh dang"),
        ("cam ung dien tu", "tu truong", "hat nhan", "phong xa", "dao dong"),
    ),
}

_ONLY = re.compile(r"\bchi\s+(?:(?:co|gom|ve|dung|tap trung vao|ra cau hoi ve)\s+)?([^,.;!?\n]+)")


def _clean(text: str) -> str:
    return " ".join(normalize(text).split()).strip(" .!:?")


def _mentions(text: str, phrases: tuple[str, ...]) -> bool:
    return any(re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", text) for phrase in phrases)


def confirmed_topic_scope(payload: dict) -> TopicScope | None:
    scope = SCOPES.get(payload["formatId"])
    if scope is None:
        return None
    spec = payload.get("inputSpec") or {}
    topics = spec.get("topics", [])
    if len(topics) > 1:
        return None
    texts = [payload.get("prompt", ""), *spec.get("requirements", [])]
    requested = [
        _clean(re.sub(r"\s+(?:lop\s+12|thoi)$", "", match[1].strip()))
        for text in texts
        for match in _ONLY.finditer(normalize(text))
    ]
    if any(topic in scope.aliases for topic in requested):
        return scope
    # Chat can summarize the teacher's wording as a single confirmed topic.
    # A multi-topic selection is kept intact.
    if not requested and topics and _clean(topics[0]) in scope.aliases:
        return scope
    return None


def fit_topic_cell(cell: dict, scope: TopicScope) -> dict:
    """Keep plans moving by replacing only recognizably incompatible targets."""
    allowed = scope.aliases + scope.related
    topic = _clean(cell["topic"])
    objective = _clean(cell["requirement"])
    guidance = " ".join(_clean(str(cell.get(key) or "")) for key in ("assessment", "idea"))
    if (
        _mentions(topic, allowed)
        and not _mentions(topic, scope.conflicting)
        and not (_mentions(objective, scope.conflicting) and not _mentions(objective, allowed))
        and not (_mentions(guidance, scope.conflicting) and not _mentions(guidance, allowed))
    ):
        return cell

    return {
        **{key: cell[key] for key in ("part_id", "idx", "sub", "level") if key in cell},
        "topic": scope.title,
        "requirement": scope.requirement,
        "source": "assistant",
        "provenance": "assistant_added",
    }
