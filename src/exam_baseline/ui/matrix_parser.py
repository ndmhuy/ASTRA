"""Deterministic parser for user-uploaded exam matrices (JSON, CSV, Markdown/DOCX, PDF tables)."""

from __future__ import annotations

import csv
import io
import json
import re
import unicodedata
from bisect import bisect_right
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
    "grade": {"grade", "lop", "khoi"},
    "topic": {"topic", "chu de", "chuyen de", "noi dung", "chuong", "kien thuc"},
    "level": {"level", "muc do", "cap do", "do kho", "nhan thuc"},
    "count": {"count", "so cau", "sl", "so luong", "cau"},
    "objective": {"objective", "muc tieu", "yeu cau can dat", "mo ta"},
}

_SECTION_HEADING_RE = re.compile(
    r"^\s*(?:phần|phan)\s+(iii|ii|i|3|2|1)\b",
    re.IGNORECASE,
)

_TOTAL_ROW_RE = re.compile(r"^\s*(?:tổng|tong|total)\b", re.IGNORECASE)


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
        ("phan 3", "P3"),
        ("phan 2", "P2"),
        ("phan 1", "P1"),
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


def _classify_level_bucket(header_text: str) -> str | None:
    key = _fold(header_text)
    if not key:
        return None
    has_nb = "nhan biet" in key or bool(re.search(r"\bnb\b", key))
    has_th = "thong hieu" in key or bool(re.search(r"\bth\b", key))
    has_vdc = "van dung cao" in key or bool(re.search(r"\bvdc\b", key))
    has_vd = ("van dung" in key and not has_vdc) or bool(re.search(r"\bvd\b", key))
    if has_nb and has_th:
        return "NB_TH"
    if (has_vd or "van dung" in key) and has_vdc:
        return "VD_VDC"
    if has_vdc:
        return "VDC"
    if has_vd:
        return "VD"
    if has_nb:
        return "NB"
    if has_th:
        return "TH"
    return None


def _expand_bucket_levels(bucket: str, count: int, part: Part) -> list[tuple[Level, list[Level]]]:
    """Expand a level bucket (NB, TH, NB_TH, VD, VDC, VD_VDC) into per-slot levels."""
    items: list[tuple[Level, list[Level]]] = []
    for idx in range(count):
        if bucket == "NB":
            lvl: Level = "NB"
            stmts: list[Level] = ["NB", "NB", "TH", "TH"]
        elif bucket == "TH":
            lvl = "TH"
            stmts = ["NB", "TH", "TH", "VD"]
        elif bucket == "NB_TH":
            if part == "P2":
                lvl = "TH"
                stmts = ["NB", "TH", "TH", "VD"]
            elif count >= 2:
                lvl = "NB" if idx % 2 == 0 else "TH"
                stmts = []
            else:
                lvl = "TH"
                stmts = []
        elif bucket == "VD":
            lvl = "VD"
            stmts = ["NB", "TH", "VD", "VD"]
        elif bucket == "VDC":
            lvl = "VDC"
            stmts = ["TH", "TH", "VD", "VDC"]
        elif bucket == "VD_VDC":
            if part == "P2":
                lvl = "VD"
                stmts = ["NB", "TH", "VD", "VDC"]
            elif count >= 2:
                lvl = "VD" if idx < count - 1 else "VDC"
                stmts = []
            else:
                lvl = "VD"
                stmts = []
        else:
            lvl = _normalize_level(bucket)
            stmts = ["NB", "TH", lvl, "VD" if lvl in {"NB", "TH"} else lvl]
        items.append((lvl, stmts if part == "P2" else []))
    return items


def _parse_positive_int(raw: str | int | None) -> int | None:
    if isinstance(raw, int) and not isinstance(raw, bool):
        return raw if 0 < raw <= 120 else None
    if not isinstance(raw, str):
        return None
    stripped = raw.strip()
    if not stripped:
        return None
    match = re.fullmatch(r"\d+", stripped)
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


def _map_header_indices(headers: list[str]) -> tuple[dict[str, int], dict[int, str]]:
    mapping: dict[str, int] = {}
    level_cols: dict[int, str] = {}
    for idx, cell in enumerate(headers):
        bucket = _classify_level_bucket(cell)
        if bucket:
            level_cols[idx] = bucket
            continue
        key = _fold(cell)
        for canonical, aliases in _HEADER_ALIASES.items():
            if canonical not in mapping and (key in aliases or any(a in key for a in aliases)):
                mapping[canonical] = idx
    return mapping, level_cols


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
    level_cols: dict[int, str] = {}
    for idx, row in enumerate(cleaned_rows[:6]):
        cand_map, cand_levels = _map_header_indices(row)
        if "topic" in cand_map and ("part" in cand_map or cand_levels):
            header_idx = idx
            col_map = cand_map
            level_cols = cand_levels
            break
    if header_idx is None:
        return None

    rows: list[dict] = []
    current_part: Part | None = None
    for row in cleaned_rows[header_idx + 1 :]:
        joined = " ".join(cell for cell in row if cell)
        if _TOTAL_ROW_RE.match(joined):
            break
        section_part = (
            _normalize_part(row[0]) if row and _SECTION_HEADING_RE.match(row[0]) else None
        )
        if not section_part and _SECTION_HEADING_RE.match(joined):
            section_part = _normalize_part(joined)
        if section_part and (len(row) == 1 or all(not c for c in row[1:])):
            current_part = section_part
            continue
        if section_part and (col_map["topic"] >= len(row) or not row[col_map["topic"]].strip()):
            current_part = section_part
            continue

        if col_map["topic"] >= len(row):
            continue
        topic = row[col_map["topic"]].strip()
        if not topic or _TOTAL_ROW_RE.match(topic):
            continue
        part_raw = (
            row[col_map["part"]]
            if "part" in col_map and col_map["part"] < len(row)
            else current_part
        )
        part = _normalize_part(str(part_raw or "")) or current_part
        if not part:
            continue
        current_part = part
        grade = (
            row[col_map["grade"]].strip()
            if "grade" in col_map and col_map["grade"] < len(row)
            else ""
        )
        objective = (
            row[col_map["objective"]].strip()
            if "objective" in col_map and col_map["objective"] < len(row)
            else ""
        )
        if level_cols:
            for col_idx, bucket in sorted(level_cols.items()):
                if col_idx >= len(row):
                    continue
                count = _parse_positive_int(row[col_idx])
                if count:
                    rows.append(
                        {
                            "part": part,
                            "topic": topic,
                            "grade": grade,
                            "bucket": bucket,
                            "count": count,
                            "objective": objective,
                        }
                    )
        else:
            item: dict[str, object] = {
                "part": part,
                "topic": topic,
                "grade": grade,
                "objective": objective,
            }
            if "level" in col_map and col_map["level"] < len(row):
                item["level"] = row[col_map["level"]]
            if "count" in col_map and col_map["count"] < len(row):
                item["count"] = row[col_map["count"]]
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


def _detect_layout_level_columns(header_lines: list[str]) -> list[tuple[float, str]]:
    """Detect horizontal level-column centers from 1-or-2-line layout PDF headers."""
    spans: list[tuple[int, int, str]] = []
    for line in header_lines:
        for match in re.finditer(r"\S(?:[^\n]*?\S)?(?=\s{2,}|$)", line):
            chunk = match.group(0).strip()
            if _classify_level_bucket(chunk):
                spans.append((match.start(), match.end(), chunk))
    if not spans:
        return []
    # Merge vertically wrapped header spans whose x-intervals overlap (e.g. NB / TH).
    clusters: list[dict[str, object]] = []
    for start, end, chunk in spans:
        matched = None
        for cluster in clusters:
            c_start = int(cluster["start"])
            c_end = int(cluster["end"])
            if start <= c_end + 3 and end >= c_start - 3:
                matched = cluster
                break
        if matched is not None:
            matched["start"] = min(int(matched["start"]), start)
            matched["end"] = max(int(matched["end"]), end)
            matched["texts"].append(chunk)  # type: ignore[union-attr]
        else:
            clusters.append({"start": start, "end": end, "texts": [chunk]})
    columns: list[tuple[float, str]] = []
    for cluster in clusters:
        combined = " ".join(cluster["texts"])  # type: ignore[arg-type]
        bucket = _classify_level_bucket(combined)
        if bucket:
            center = (int(cluster["start"]) + int(cluster["end"])) / 2.0
            columns.append((center, bucket))
    columns.sort(key=lambda item: item[0])
    return columns


_LAYOUT_CELL = re.compile(r"\S+(?: \S+)*")
_GROUPED_LEVELS: tuple[Level, ...] = ("NB", "TH", "VD")


def _rows_from_grouped_pdf(text: str) -> list[dict] | None:
    """Read a PDF with the three parts as column groups and an assessment totals row."""
    table = [list(_LAYOUT_CELL.finditer(line)) for line in text.splitlines() if line.strip()]
    for row_index, cells in enumerate(table):
        parts = tuple(
            _normalize_part(cell.group())
            for cell in cells
            if _SECTION_HEADING_RE.match(cell.group())
        )
        if parts == ("P1", "P2", "P3"):
            part_row = row_index
            break
    else:
        return None

    for row_index, cells in enumerate(table[part_row + 1 : part_row + 5], start=part_row + 1):
        if tuple(_fold(cell.group()) for cell in cells[:10]) == (
            *("biet", "hieu", "van") * 3,
            "tn",
        ):
            level_row = row_index
            break
    else:
        return None

    centers = [(cell.start() + cell.end() - 1) / 2 for cell in cells[:10]]
    boundaries = [centers[0] - (centers[1] - centers[0]) / 2]
    boundaries.extend(
        (left + right) / 2 for left, right in zip(centers[:-1], centers[1:], strict=True)
    )
    topics: list[str] = []
    allocations: list[list[int]] = []
    totals: list[int] = []
    for cells in table[level_row + 1 :]:
        first = cells[0].group()
        if _fold(first) == "so cau tn":
            matches = [re.fullmatch(r"(\d+)\s*TN", cell.group(), re.I) for cell in cells[1:10]]
            totals = [int(match[1]) for match in matches if match]
            break

        if first.isdecimal():
            if len(cells) < 2 or cells[1].group().isdecimal():
                continue  # Printed column numbers, not a topic row.
            if int(first) != len(topics) + 1 or cells[1].start() >= boundaries[0]:
                return None
            topics.append(cells[1].group())
            allocations.append([0] * 9)
            values = cells[2:]
        elif topics and cells[0].start() < boundaries[0]:
            topics[-1] += " " + first
            values = cells[1:]
        else:
            continue

        for cell in values:
            center = (cell.start() + cell.end() - 1) / 2
            column = bisect_right(boundaries, center) - 1
            if 0 <= column < len(allocations[-1]):
                count = _parse_positive_int(cell.group())
                if count is None or allocations[-1][column]:
                    return None
                allocations[-1][column] = count

    if not allocations or totals != [sum(column) for column in zip(*allocations, strict=True)]:
        return None

    rows: list[dict] = []
    for topic, allocation in zip(topics, allocations, strict=True):
        # The middle group counts statements. A row with four specifies one question.
        statements = [
            level
            for level, count in zip(_GROUPED_LEVELS, allocation[3:6], strict=True)
            for _ in range(count)
        ]
        if statements and len(statements) != 4:
            return None  # The distribution across multiple questions is unspecified.
        if statements:
            rows.append(
                {
                    "part": "P2",
                    "topic": topic,
                    "level": statements[-1],
                    "statement_levels": statements,
                }
            )
        for part, counts in (("P1", allocation[:3]), ("P3", allocation[6:])):
            rows.extend(
                {"part": part, "topic": topic, "level": level, "count": count}
                for level, count in zip(_GROUPED_LEVELS, counts, strict=True)
                if count
            )
    return rows or None


def _rows_from_layout_matrix(text: str) -> list[dict] | None:
    """Parse layout-preserved PDF matrix tables with section headings and aligned level columns."""
    lines = [line.rstrip() for line in text.splitlines() if line.strip()]
    first_section = next(
        (idx for idx, line in enumerate(lines) if _SECTION_HEADING_RE.match(line)),
        None,
    )
    if first_section is None:
        return None
    header_lines = lines[max(0, first_section - 8) : first_section]
    level_columns = _detect_layout_level_columns(header_lines)
    if not level_columns:
        return None

    rows: list[dict] = []
    current_part: Part | None = None
    row_re = re.compile(r"^\s*(\d{1,2})\s+(?:(10|11|12)\s+)?(.+?)\s{2,}(\d[\d\s]*)$")
    for line in lines[first_section:]:
        if _TOTAL_ROW_RE.match(line):
            break
        if _SECTION_HEADING_RE.match(line):
            part = _normalize_part(line)
            if part:
                current_part = part
            continue
        if not current_part:
            continue
        match = row_re.match(line)
        if not match:
            continue
        grade = match.group(2) or ""
        topic = " ".join(match.group(3).split()).strip()
        if not topic or _TOTAL_ROW_RE.match(topic):
            continue
        nums_start = match.start(4)
        nums_slice = match.group(4)
        for num_match in re.finditer(r"\d+", nums_slice):
            count = _parse_positive_int(num_match.group(0))
            if not count:
                continue
            center = nums_start + (num_match.start() + num_match.end()) / 2.0
            _, bucket = min(level_columns, key=lambda col: abs(col[0] - center))
            rows.append(
                {
                    "part": current_part,
                    "topic": topic,
                    "grade": grade,
                    "bucket": bucket,
                    "count": count,
                }
            )
    return rows or None


def _rows_from_flattened_section_lines(text: str) -> tuple[list[dict] | None, bool]:
    """Fallback parser for pypdf default-mode tables where each cell sits on its own line."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    first_section = next(
        (idx for idx, line in enumerate(lines) if _SECTION_HEADING_RE.match(line)),
        None,
    )
    if first_section is None:
        return None, False

    raw_entries: list[dict[str, object]] = []
    current_part: Part | None = None
    total_counts: list[int] = []
    idx = first_section
    while idx < len(lines):
        line = lines[idx]
        if _TOTAL_ROW_RE.match(line):
            for tail in lines[idx + 1 : idx + 6]:
                val = _parse_positive_int(tail)
                if val is not None:
                    total_counts.append(val)
                else:
                    break
            break
        if _SECTION_HEADING_RE.match(line):
            part = _normalize_part(line)
            if part:
                current_part = part
            idx += 1
            continue
        if not current_part:
            idx += 1
            continue
        # Pattern: STT (1..30) -> optional grade (10|11|12) -> non-numeric topic -> count (1..20)
        stt = _parse_positive_int(line)
        if stt is not None and stt <= 40 and idx + 2 < len(lines):
            cursor = idx + 1
            grade = ""
            if lines[cursor] in {"10", "11", "12"} and cursor + 2 < len(lines):
                grade = lines[cursor]
                cursor += 1
            topic_cand = lines[cursor]
            if (
                not re.fullmatch(r"\d+", topic_cand)
                and not _SECTION_HEADING_RE.match(topic_cand)
                and not _TOTAL_ROW_RE.match(topic_cand)
            ):
                count_cand = (
                    _parse_positive_int(lines[cursor + 1]) if cursor + 1 < len(lines) else None
                )
                if count_cand is not None and count_cand <= 20:
                    raw_entries.append(
                        {
                            "part": current_part,
                            "grade": grade,
                            "topic": topic_cand,
                            "count": count_cand,
                        }
                    )
                    idx = cursor + 2
                    continue
        idx += 1

    if not raw_entries:
        return None, False

    # Assign part-aware buckets cleanly; use total_counts [basic, advanced] when it matches total.
    total_slots = sum(int(item["count"]) for item in raw_entries)
    basic_remaining = (
        total_counts[0] if len(total_counts) == 2 and sum(total_counts) == total_slots else None
    )
    rows: list[dict] = []
    for entry in raw_entries:
        part = entry["part"]
        count = int(entry["count"])
        if basic_remaining is not None:
            if basic_remaining >= count:
                bucket = "NB_TH"
                basic_remaining -= count
            elif basic_remaining == 0:
                bucket = "VD_VDC"
            else:
                rows.append({**entry, "count": basic_remaining, "bucket": "NB_TH"})
                rows.append({**entry, "count": count - basic_remaining, "bucket": "VD_VDC"})
                basic_remaining = 0
                continue
        else:
            bucket = "NB_TH" if part == "P1" else ("TH" if part == "P2" else "VD")
        rows.append({**entry, "bucket": bucket})
    return rows, True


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
    inferred_levels = False
    if ext == ".json":
        rows = _rows_from_json(text)
    elif ext == ".csv":
        rows = _rows_from_csv(text)
    else:
        rows = (
            _rows_from_json(text)
            or _rows_from_pipe_table(text)
            or (_rows_from_grouped_pdf(text) if ext == ".pdf" else None)
            or _rows_from_layout_matrix(text)
            or _rows_from_csv(text)
        )
        if not rows:
            rows, inferred_levels = _rows_from_flattened_section_lines(text)

    if not rows:
        topics = _extract_freeform_topics(text)
        if topics:
            warnings = [
                {
                    "code": "matrix_freeform_fallback",
                    "message": (
                        f"Tệp ma trận '{filename}' ở dạng văn bản tự do; hệ thống đã trích chủ đề "
                        "trọng tâm và giữ cấu trúc chuẩn của mẫu đề."
                    ),
                }
            ]
        else:
            warnings = [
                {
                    "code": "matrix_unparsed",
                    "message": (
                        f"Chưa đọc được cấu trúc bảng từ tệp ma trận '{filename}'; hệ thống giữ "
                        "khung chuẩn của mẫu đề. Nên dùng DOCX/CSV/JSON hoặc PDF bảng rõ cột."
                    ),
                }
            ]
        return MatrixParseResult(topics=topics, warnings=warnings)

    grouped: dict[str, list[tuple[str, Level, str, list[Level]]]] = {
        part: [] for part in section_counts
    }
    topics: list[str] = []
    seen_topics: set[str] = set()
    unexpected_parts: list[str] = []
    grouped_levels = False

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
        count = _parse_positive_int(row.get("count")) or 1
        grade = str(row.get("grade") or "").strip()
        grade_prefix = f"Lớp {grade} — " if grade in {"10", "11", "12"} else ""
        custom_obj = str(row.get("objective") or "").strip()

        bucket = str(row.get("bucket") or "")
        if bucket:
            grouped_levels |= bucket in {"NB_TH", "VD_VDC"} or part == "P2"
            expanded = _expand_bucket_levels(bucket, count, part)
            for lvl, stmt_levels in expanded:
                objective = custom_obj or (
                    f"{grade_prefix}Kiểm tra kiến thức về {topic} ở mức độ {lvl}."
                )
                grouped[part].append((topic, lvl, objective, stmt_levels))
        else:
            level = _normalize_level(str(row.get("level", "")))
            objective = custom_obj or (
                f"{grade_prefix}Kiểm tra kiến thức về {topic} ở mức độ {level}."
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
        extra_warnings = (
            [
                {
                    "code": "matrix_levels_inferred",
                    "message": (
                        f"Tệp ma trận '{filename}' đã áp dụng đủ {len(slots)} câu theo từng phần "
                        "và chuyên đề; mức độ được ước lượng từ cột tổng do PDF cũ không giữ tọa "
                        "độ cột. Tải lại tệp PDF để trích tọa độ cột chính xác hơn."
                    ),
                }
            ]
            if inferred_levels
            else []
        )
        if grouped_levels and not inferred_levels:
            extra_warnings.append(
                {
                    "code": "matrix_grouped_levels",
                    "message": (
                        f"Tệp ma trận '{filename}' đã áp dụng số câu và chủ đề. Bảng không nêu "
                        "mức độ chi tiết ở một số cột gộp hoặc ý Đúng/Sai. "
                        "Hệ thống đã ước lượng các mức này."
                    ),
                }
            )
        return MatrixParseResult(
            slots=slots, topics=topics, warnings=extra_warnings, applied_structured=True
        )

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
