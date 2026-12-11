"""Prepare a THPT plan from the exact confirmed request and uploaded bytes."""

import asyncio
import csv
from io import StringIO
from pathlib import Path

from exam_baseline.core.checkpoints import GenerationPaused
from exam_baseline.core.contracts import CompletionRequest, ImageInput, LLMProvider, ProviderError
from exam_baseline.thpt.models import COUNTS, Slot
from exam_baseline.thpt.subjects import PROFILES, SECTION_SPEC
from exam_baseline.thpt.topic_scope import confirmed_topic_scope
from exam_baseline.ui.errors import UiError
from exam_baseline.ui.input_documents import (
    PDF_VISUAL_READ,
    DocumentKind,
    load_documents,
    original_document,
)
from exam_baseline.ui.matrix_parser import parse_matrix_document


def mas_runtime_available() -> bool:
    try:
        from astra_mas import prepare_plan
    except ImportError:
        return False
    return callable(prepare_plan)


def _confirmed_instruction(prompt: str, spec: dict, counts: dict[str, int]) -> str:
    shape = ", ".join(
        f"{part}: {count} câu ({SECTION_SPEC[part][0]})" for part, count in counts.items()
    )
    lines = [f"Cấu trúc cố định của mẫu ASTRA: {shape}. Giữ nguyên số câu và dạng câu từng phần."]
    if "P2" in counts:
        lines.append("Mỗi câu P2 có đúng bốn ý a, b, c, d.")
    if prompt:
        lines.append(prompt)
    if topics := spec.get("topics"):
        lines.append("Chủ đề: " + ", ".join(topics))
    if difficulty := spec.get("difficulty"):
        lines.append("Độ khó: " + difficulty)
    if requirements := spec.get("requirements"):
        lines.append("Yêu cầu bổ sung:\n" + "\n".join(f"- {item}" for item in requirements))
    if spec.get("sourcePreference") == "attachments":
        lines.append("Chỉ dùng các tài liệu đính kèm đã xác nhận làm nguồn nội dung.")
    return "\n".join(lines)


def _matrix_csv(slots: list[Slot]) -> bytes:
    stream = StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerow(["Phần", "Câu", "Chủ đề", "Mức độ", "Dạng", "Yêu cầu cần đạt"])
    for slot in slots:
        index = slot.id.split("-")[1]
        kind = SECTION_SPEC[slot.part][0]
        if slot.part == "P2":
            for sub, level in zip("abcd", slot.statement_levels, strict=True):
                writer.writerow(
                    [slot.part, f"II.{index}{sub}", slot.topic, level, kind, slot.objective]
                )
        else:
            writer.writerow([slot.part, f"C{index}", slot.topic, slot.level, kind, slot.objective])
    return stream.getvalue().encode("utf-8")


async def prepare_thpt_plan(
    root: Path,
    payload: dict,
    provider: LLMProvider,
    *,
    document_roles: dict[str, DocumentKind] | None = None,
) -> dict:
    try:
        from astra_mas import MasError, MasFile, MasInput, prepare_plan
    except ImportError as error:
        raise UiError(
            "mas_runtime_unavailable",
            "Chưa chạy được bước lập kế hoạch. Hãy mở ASTRA bằng môi trường Python 3.11 của app.",
            503,
        ) from error

    # Parsing and reading attachments stay off the app's chat event loop.
    spec = payload.get("inputSpec") or {}
    if document_roles is None:
        document_roles = {
            document["id"]: document["kind"] for document in spec.get("documents", [])
        }
    documents = await asyncio.to_thread(
        load_documents, root, payload["uploadedFiles"], kind_overrides=document_roles
    )
    if spec.get("sourcePreference") == "attachments" and not documents:
        raise UiError("mas_documents_required", "Hãy đính kèm tài liệu trước khi tạo đề.", 422)
    format_id = payload["formatId"]
    profile = PROFILES.get(format_id)
    counts = profile.sections if profile else dict(COUNTS)
    matrices = [item for item in documents if item.info.kind == "matrix"]
    if len(matrices) > 1:
        raise UiError(
            "mas_matrix_conflict", "Có nhiều ma trận. Hãy chọn một ma trận để soạn đề.", 422
        )
    matrix = matrices[0] if matrices else None

    def as_file(document):
        return MasFile(filename=document.info.filename, data=original_document(root, document))

    def matrix_as_file(document):
        name = document.info.filename
        suffix = Path(name).suffix.lower()
        if suffix == ".pdf":
            original = original_document(root, document)
            parsed = parse_matrix_document(document.text, name, counts)
            if (
                PDF_VISUAL_READ in document.info.warnings
                or not parsed.applied_structured
                or parsed.slots is None
            ):
                return MasFile(filename=name, data=original)
            return MasFile(filename=f"{name}.csv", data=_matrix_csv(parsed.slots))
        if suffix not in {".csv", ".docx", ".xlsx"}:
            raise UiError(
                "mas_matrix_format", "Hãy đính kèm ma trận PDF, CSV, DOCX hoặc XLSX.", 422
            )
        return as_file(document)

    matrix_file = await asyncio.to_thread(matrix_as_file, matrix) if matrix else None
    materials = await asyncio.to_thread(
        lambda: tuple(as_file(item) for item in documents if item.info.kind != "matrix")
    )
    instruction = _confirmed_instruction(payload["prompt"], spec, counts)
    if scope := confirmed_topic_scope(payload):
        instruction += "\n" + scope.requirement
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
                subject={
                    "thpt-math": "Toán",
                    "thpt-physics": "Vật lí",
                    "thpt-chemistry": "Hoá học",
                    "thpt-geography": "Địa lí",
                    "thpt-biology": "Sinh học",
                    "thpt-history": "Lịch sử",
                    "thpt-english": "Tiếng Anh",
                }.get(payload["formatId"], payload["subject"]),
                grade=payload["grade"],
                instruction=instruction,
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
    if matrix_file and Path(matrix_file.filename).suffix.lower() == ".pdf":
        expected = {
            (part, index, sub)
            for part, count in counts.items()
            for index in range(1, count + 1)
            for sub in ("abcd" if part == "P2" else (None,))
        }
        observed = {
            (cell.get("part_id"), cell.get("idx"), cell.get("sub"))
            for cell in result["plan"].get("cells", ())
            if cell.get("source") == "file" and cell.get("file_value")
        }
        missing = expected - observed
        if missing:
            raise UiError(
                "mas_matrix_unreadable",
                "Chưa đọc đủ các ô của ma trận PDF theo mẫu đề. "
                "Hãy kiểm tra ảnh quét hoặc dùng DOCX/CSV.",
                422,
                {
                    "missingCells": [
                        {"part_id": part, "idx": index, "sub": sub}
                        for part, index, sub in sorted(missing)
                    ],
                },
            )
    return result
