"""Deterministic parser for user-uploaded exam matrices (JSON, CSV, Markdown/DOCX tables)."""

from __future__ import annotations

import csv
import io
import json
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

from exam_baseline.thpt.models import Level, Part, Slot


def _fold(value: str) -> str:
    decomposed = unicodedata.normalize("NFD", value.replace("đ", "d").replace("Đ", "D"))
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return " ".join(stripped.casefold().split())


_PART_MAP: dict[str, Part] = {
    "p1": "P1",
    "phan 1": "P1",
    "phan i": "P1",
    "i": "P1",
    "1": "P1",
    "tn": "P1",
    "trac nghiem": "P1",
    "mcq": "P1",
    "p2": "P2",
    "phan 2": "P2",
    "phan ii": "P2",
    "ii": "P2",
    "2": "P2",
    "ds": "P2",
    "dung sai": "P2",
    "dung/sai": "P2",
    "true_false": "P2",
    "p3": "P3",
    "phan 3": "P3",
    "phan iii": "P3",
    "iii": "P3",
    "3": "P3",
    "tln": "P3",
    "tra loi ngan": "P3",
    "short_answer": "P3",
}

_LEVEL_MAP: dict[str, Level] = {
    "nb": "NB",
    "nhan biet": "NB",
    "th": "TH",
    "thong hieu": "TH",
    "vd": "VD",
    "van dung": "VD",
    "vdc": "VDC",
    "van dung cao": "VDC",
}

_HEADER_ALIASES = {
    "part": {"part", "phan", "muc", "loai", "section"},
    "topic": {"topic", "chu de", "chuyen de", "noi dung", "chuong", "kien thuc"},
    "level": {"level", "muc do", "cap do", "do kho", "nhan thuc"},
    "count": {"count", "so cau", "sl", "so luong", "cau"},
    "objective": {"objective", "muc tieu", "yeu cau can dat", "mo ta"},
}


@dataclass
class MatrixParseResult:
    slots: list[Slot] | None = None
    topics: list[str] = field(default_factory=list)
    difficulty_hints: list[str] = field(default_factory=list)
    warnings: list[dict[str, str]] = field(default_factory=list)
    applied_structured: bool = False


def _normalize_part(raw: str | None) -> Part | None:
    if not raw:
        return None
    key = _fold(str(raw)).rstrip(".:)")
    if key in _PART_MAP:
        return _PART_MAP[key]
    for prefix, target in (
        ("phan iii", "P3"),
        ("phan ii", "P2"),
        ("phan i", "P1"),
        ("p3", "P3"),
        ("p2", "P2"),
        ("p1", "P1"),
    ):
        if key.startswith(prefix):
            return target
    return None


def _normalize_level(raw: str | None) -> Level:
    if not raw:
        return "TH"
    key = _fold(str(raw))
    if key in _LEVEL_MAP:
        return _LEVEL_MAP[key]
    if "van dung cao" in key or "vdc" in key:
        return "VDC"
    if "van dung" in key or "vd" in key:
        return "VD"
    if "nhan biet" in key or "nb" in key:
        return "NB"
    return "TH"


def _parse_positive_int(raw: str | int | None) -> int | None:
    if isinstance(raw, int) and not isinstance(raw, bool):
        return raw if raw > 0 else None
    if not isinstance(raw, str):
        return None
    match = re.search(r"\d+", raw.strip())
    if not match:
        return None
    val = int(match.group(0))
    return val if 0 < val <= 120 else None


def _rows_from_json(text: str) -> list[dict] | None:
    try:
        data = json.loads(text)
    except ValueError:
        return None
    if isinstance(data, dict):
        for key in ("slots", "rows", "matrix", "questions"):
            if isinstance(data.get(key), list):
                data = data[key]
                break
        else:
            return None
    if not isinstance(data, list) or not data or not all(isinstance(x, dict) for x in data):
        return None
    rows: list[dict] = []
    for item in data:
        mapped: dict[str, object] = {}
        for k, v in item.items():
            fk = _fold(str(k))
            for canonical, aliases in _HEADER_ALIASES.items():
                if fk in aliases:
                    mapped[canonical] = v
                    break
            if fk == "statement_levels" and isinstance(v, list):
                mapped["statement_levels"] = v
        if "part" in mapped and "topic" in mapped:
            rows.append(mapped)
    return rows or None


def _map_header_indices(headers: list[str]) -> dict[str, int]:
    mapping: dict[str, int] = {}
    for idx, cell in enumerate(headers):
        key = _fold(cell)
        for canonical, aliases in _HEADER_ALIASES.items():
            if canonical not in mapping and (key in aliases or any(a in key for a in aliases)):
                mapping[canonical] = idx
    return mapping


def _rows_from_tabular(rows_raw: list[list[str]]) -> list[dict] | None:
    cleaned_rows = [
        [cell.strip() for cell in row]
        for row in rows_raw
        if any(cell.strip() for cell in row)
        and not all(re.fullmatch(r"[-:\s]+", cell.strip() or "-") for cell in row)
    ]
    if len(cleaned_rows) < 2:
        return None
    header_idx = None
    col_map: dict[str, int] = {}
    for idx, row in enumerate(cleaned_rows[:5]):
        candidate = _map_header_indices(row)
        if "part" in candidate and "topic" in candidate:
            header_idx = idx
            col_map = candidate
            break
    if header_idx is None:
        return None
    rows: list[dict] = []
    for row in cleaned_rows[header_idx + 1 :]:
        if len(row) <= max(col_map["part"], col_map["topic"]):
            continue
        item: dict[str, object] = {
            "part": row[col_map["part"]],
            "topic": row[col_map["topic"]],
        }
        if "level" in col_map and col_map["level"] < len(row):
            item["level"] = row[col_map["level"]]
        if "count" in col_map and col_map["count"] < len(row):
            item["count"] = row[col_map["count"]]
        if "objective" in col_map and col_map["objective"] < len(row):
            item["objective"] = row[col_map["objective"]]
        rows.append(item)
    return rows or None


def _rows_from_csv(text: str) -> list[dict] | None:
    try:
        reader = csv.reader(io.StringIO(text))
        return _rows_from_tabular(list(reader))
    except csv.Error:
        return None


def _rows_from_pipe_table(text: str) -> list[dict] | None:
    pipe_lines = [line for line in text.splitlines() if "|" in line]
    if len(pipe_lines) < 2:
        return None
    parsed = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in pipe_lines]
    return _rows_from_tabular(parsed)


def _extract_freeform_topics(text: str) -> list[str]:
    topics: list[str] = []
    seen: set[str] = set()
    for match in re.finditer(
        r"^[ \t]*(?:chuyên đề|chủ đề|chương)(?:[ \t]+trọng tâm)?[ \t]*:[ \t]*(\S[^\r\n]*)",
        text,
        re.I | re.M,
    ):
        for chunk in re.split(r"[,;]+", match.group(1)):
            cleaned = chunk.strip()
            key = _fold(cleaned)
            if cleaned and key not in seen:
                seen.add(key)
                topics.append(cleaned[:120])
    return topics[:12]


def parse_matrix_document(
    text: str,
    filename: str,
    section_counts: dict[str, int],
) -> MatrixParseResult:
    """Parse a user-uploaded matrix file into validated Slots or honest topic hints + warnings."""
    ext = Path(filename).suffix.lower()
    rows: list[dict] | None = None
    if ext == ".json":
        rows = _rows_from_json(text)
    elif ext == ".csv":
        rows = _rows_from_csv(text)
    else:
        rows = _rows_from_json(text) or _rows_from_pipe_table(text) or _rows_from_csv(text)

    if not rows:
        topics = _extract_freeform_topics(text)
        warnings = (
            [
                {
                    "code": "matrix_freeform_fallback",
                    "message": (
                        f"Tệp ma trận '{filename}' ở dạng văn bản tự do; hệ thống đã trích chủ đề "
                        "trọng tâm và giữ cấu trúc chuẩn của mẫu đề."
                    ),
                }
            ]
            if topics
            else []
        )
        return MatrixParseResult(topics=topics, warnings=warnings)

    grouped: dict[str, list[tuple[str, Level, str, list[Level]]]] = {
        part: [] for part in section_counts
    }
    topics: list[str] = []
    seen_topics: set[str] = set()
    unexpected_parts: list[str] = []

    for row in rows:
        part = _normalize_part(str(row.get("part", "")))
        topic = str(row.get("topic", "")).strip()
        if not part or not topic:
            continue
        tkey = _fold(topic)
        if tkey not in seen_topics:
            seen_topics.add(tkey)
            topics.append(topic[:120])
        if part not in grouped:
            unexpected_parts.append(part)
            continue
        level = _normalize_level(str(row.get("level", "")))
        count = _parse_positive_int(row.get("count")) or 1
        objective = str(row.get("objective") or "").strip() or (
            f"Kiểm tra kiến thức về {topic} ở mức độ {level}."
        )
        raw_stmt_levels = row.get("statement_levels")
        stmt_levels: list[Level] = []
        if part == "P2":
            if isinstance(raw_stmt_levels, list) and len(raw_stmt_levels) == 4:
                stmt_levels = [_normalize_level(str(lv)) for lv in raw_stmt_levels]
            else:
                stmt_levels = ["NB", "TH", level, "VD" if level in {"NB", "TH"} else level]
        for _ in range(count):
            grouped[part].append((topic, level, objective, stmt_levels))

    actual_counts = {part: len(items) for part, items in grouped.items()}
    if not unexpected_parts and actual_counts == section_counts:
        slots: list[Slot] = []
        for part, expected in section_counts.items():
            for idx in range(expected):
                topic, level, objective, stmt_levels = grouped[part][idx]
                slots.append(
                    Slot(
                        id=f"{part}-{idx + 1}",
                        part=part,
                        topic=topic,
                        objective=objective,
                        level=level,
                        statement_levels=stmt_levels if part == "P2" else [],
                    )
                )
        return MatrixParseResult(slots=slots, topics=topics, applied_structured=True)

    return MatrixParseResult(
        slots=None,
        topics=topics,
        warnings=[
            {
                "code": "matrix_count_mismatch",
                "message": (
                    f"Tệp ma trận '{filename}' có phân bố câu {actual_counts} chưa khớp khung "
                    f"chuẩn {section_counts}; hệ thống giữ khung chuẩn và dùng các chủ đề đã trích."
                ),
            }
        ],
        applied_structured=False,
    )
