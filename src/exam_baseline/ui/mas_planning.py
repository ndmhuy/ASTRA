"""Prepare a THPT plan from the exact confirmed request and uploaded bytes."""

import asyncio
import csv
import json
import re
import unicodedata
from importlib.resources import files
from io import StringIO
from pathlib import Path

from exam_baseline.core.checkpoints import GenerationPaused
from exam_baseline.core.contracts import CompletionRequest, ImageInput, LLMProvider, ProviderError
from exam_baseline.ui.contracts import format_catalog
from exam_baseline.ui.errors import UiError
from exam_baseline.ui.input_documents import StoredDocument, original_document, stored_documents

MAS_SUBJECTS = {
    "thpt-math": "Toán",
    "thpt-physics": "Vật lí",
    "thpt-chemistry": "Hoá học",
    "thpt-biology": "Sinh học",
    "thpt-history": "Lịch sử",
    "thpt-geography": "Địa lí",
    "thpt-english": "Tiếng Anh",
}
THPT_FORMATS = {
    item["id"]: item for item in format_catalog() if item["examType"] == "THPT_STANDARD"
}
INTAKE_PATTERNS = json.loads(
    files("exam_baseline.resources")
    .joinpath("agent/thpt-intake-v1.json")
    .read_text(encoding="utf-8")
)


def _fold(text: str) -> str:
    return "".join(
        char
        for char in unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
        if not unicodedata.category(char).startswith("M")
    ).strip()


def validate_confirmed_intake(payload: dict) -> dict:
    format_id = payload["formatId"]
    if format_id not in MAS_SUBJECTS or format_id not in THPT_FORMATS:
        raise UiError("mas_unsupported_format", "Lập kế hoạch MAS hỗ trợ mẫu THPT.", 422)
    if payload.get("confirmed") is not True:
        raise UiError("mas_confirmation_required", "Hãy xem lại và xác nhận yêu cầu THPT.", 422)
    preset = THPT_FORMATS[format_id]
    for line in payload["prompt"].splitlines():
        text = re.sub(
            r"^(?:chu de|pham vi kien thuc|do kho|yeu cau bo sung)\s*:\s*", "", _fold(line)
        )
        text = " ".join(text.replace(":", " ").split())
        type_conflict = any(
            section["type"] != INTAKE_PATTERNS["types"][kind]
            for kind in re.findall(INTAKE_PATTERNS["typePattern"], text)
            for section in preset["sections"]
        )
        if (
            type_conflict
            or re.search(INTAKE_PATTERNS["changePattern"], text)
            or any(
                requested.lstrip("0") != str(preset[field])
                for pattern, field in (
                    ("countPattern", "totalQuestions"),
                    ("minutesPattern", "durationMinutes"),
                )
                for requested in re.findall(INTAKE_PATTERNS[pattern], text)
            )
        ):
            raise UiError(
                "mas_structure_conflict",
                "Yêu cầu có thể làm đổi cấu trúc cố định. Hãy sửa nội dung rồi xác nhận lại.",
                422,
            )
    return preset


def _matrix_error(message: str) -> UiError:
    return UiError("mas_matrix_incompatible", message + " Hãy sửa hoặc bỏ chọn ma trận.", 422)


def _check_addressed_matrix(document: StoredDocument, preset: dict) -> None:
    # Check explicit part/question rows. MAS still interprets the source itself.
    delimiter = "|" if document.info.filename.lower().endswith(".docx") else ","
    sections = {section["id"]: section for section in preset["sections"]}
    parts = {"i": "P1", "ii": "P2", "iii": "P3"}
    addresses = None
    for row in csv.reader(StringIO(document.text), delimiter=delimiter):
        values = [_fold(value) for value in row]
        part_col = next((i for i, v in enumerate(values) if v in ("phan", "part", "part_id")), None)
        item_col = next((i for i, v in enumerate(values) if v in ("cau", "question", "idx")), None)
        if part_col is not None and item_col is not None:
            addresses = part_col, item_col
            continue
        if addresses is None or len(values) <= max(addresses):
            continue
        part = re.fullmatch(r"(?:p|phan\s*)?([1-9]\d*|i{1,3})", values[addresses[0]])
        item = re.fullmatch(r"(?:c(?:au)?\s*)?(\d+)\s*([a-d])?", values[addresses[1]])
        if part and item:
            code = parts.get(part[1], "P" + part[1])
            if not 1 <= int(item[1]) <= sections.get(code, {}).get("count", 0) or (
                item[2] and code != "P2"
            ):
                raise _matrix_error(f"Ma trận có địa chỉ {code} câu {item[1]} ngoài cấu trúc mẫu.")


async def prepare_thpt_plan(root: Path, payload: dict, provider: LLMProvider) -> dict:
    preset = validate_confirmed_intake(payload)
    try:
        from astra_mas import MasError, MasFile, MasInput, prepare_plan
    except ImportError as error:
        raise UiError(
            "mas_runtime_unavailable",
            "Chưa chạy được bước lập kế hoạch. Hãy mở ASTRA bằng môi trường Python 3.11 của app.",
            503,
        ) from error

    # Parsing and reading attachments stay off the app's chat event loop.
    documents = await asyncio.to_thread(stored_documents, root, payload["uploadedFiles"])
    matrices = [item for item in documents if item.info.kind == "matrix"]
    if len(matrices) > 1:
        raise UiError(
            "mas_matrix_conflict", "Có nhiều ma trận. Hãy chọn một ma trận để soạn đề.", 422
        )
    matrix = matrices[0] if matrices else None
    if matrix and Path(matrix.info.filename).suffix.lower() not in {".csv", ".docx"}:
        raise UiError("mas_matrix_format", "Hãy đính kèm ma trận CSV hoặc DOCX.", 422)

    def as_file(document):
        return MasFile(filename=document.info.filename, data=original_document(root, document))

    matrix_file = await asyncio.to_thread(as_file, matrix) if matrix else None
    if matrix:
        _check_addressed_matrix(matrix, preset)
    materials = await asyncio.to_thread(
        lambda: tuple(as_file(item) for item in documents if item.info.kind != "matrix")
    )
    callback_failure = None

    async def complete(prompt):
        nonlocal callback_failure
        try:
            reply = await provider.complete(
                CompletionRequest(
                    system=prompt.system,
                    user=prompt.user,
                    output_schema={"type": "object"},
                    images=tuple(ImageInput(data) for data in prompt.images),
                )
            )
        except (ProviderError, GenerationPaused) as error:
            callback_failure = error
            raise
        return reply.text

    try:
        result = await prepare_plan(
            MasInput(
                exam_type="THPTQG",
                subject=MAS_SUBJECTS[preset["id"]],
                grade=preset["grades"][0],
                instruction=payload["prompt"],
                matrix=matrix_file,
                materials=materials,
            ),
            complete,
        )
    except MasError as error:
        if callback_failure is not None and error.code == "mas_llm_failed":
            raise callback_failure from error
        raise UiError(
            error.code,
            "Chưa lập được kế hoạch đề. Hãy kiểm tra ma trận, tài liệu và yêu cầu rồi thử lại.",
            422,
        ) from error
    if matrix and any(
        isinstance(gap, dict) and gap.get("code") == "matrix_unreadable"
        for gap in result.get("gaps", [])
    ):
        raise _matrix_error("MAS chưa đọc được ma trận theo cấu trúc mẫu đã chọn.")
    return result
