"""Prepare a THPT plan from the exact confirmed request and uploaded bytes."""

import asyncio
from pathlib import Path

from exam_baseline.core.checkpoints import GenerationPaused
from exam_baseline.core.contracts import CompletionRequest, ImageInput, LLMProvider, ProviderError
from exam_baseline.ui.errors import UiError
from exam_baseline.ui.input_documents import DocumentKind, load_documents, original_document


def mas_runtime_available() -> bool:
    try:
        from astra_mas import prepare_plan
    except ImportError:
        return False
    return callable(prepare_plan)


def _confirmed_instruction(prompt: str, spec: dict) -> str:
    lines = [prompt] if prompt else []
    if topics := spec.get("topics"):
        lines.append("Chủ đề: " + ", ".join(topics))
    if difficulty := spec.get("difficulty"):
        lines.append("Độ khó: " + difficulty)
    if requirements := spec.get("requirements"):
        lines.append("Yêu cầu bổ sung:\n" + "\n".join(f"- {item}" for item in requirements))
    return "\n".join(lines)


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
    matrices = [item for item in documents if item.info.kind == "matrix"]
    if len(matrices) > 1:
        raise UiError(
            "mas_matrix_conflict", "Có nhiều ma trận. Hãy chọn một ma trận để soạn đề.", 422
        )
    matrix = matrices[0] if matrices else None
    if matrix and Path(matrix.info.filename).suffix.lower() not in {".csv", ".docx", ".xlsx"}:
        raise UiError("mas_matrix_format", "Hãy đính kèm ma trận CSV, DOCX hoặc XLSX.", 422)

    def as_file(document):
        return MasFile(filename=document.info.filename, data=original_document(root, document))

    matrix_file = await asyncio.to_thread(as_file, matrix) if matrix else None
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
                subject={
                    "thpt-math": "Toán",
                    "thpt-physics": "Vật lí",
                    "thpt-chemistry": "Hoá học",
                    "thpt-geography": "Địa lí",
                }.get(payload["formatId"], payload["subject"]),
                grade=payload["grade"],
                instruction=_confirmed_instruction(payload["prompt"], spec),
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
    return result
