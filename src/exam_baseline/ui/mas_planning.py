"""Use the public MAS plan as a validated THPT blueprint."""

import asyncio
from pathlib import Path

from exam_baseline.core.contracts import CompletionRequest, ImageInput, LLMProvider, ProviderError
from exam_baseline.thpt.models import Request
from exam_baseline.ui.errors import UiError
from exam_baseline.ui.input_documents import original_document, stored_documents


def _slots_from_plan(request: Request, plan: dict) -> Request:
    cells = {}
    for cell in plan["cells"]:
        part, index, sub = cell["part_id"], cell["idx"], cell["sub"]
        key = (part, index, sub)
        if type(index) is not int or key in cells:
            raise ValueError("Invalid MAS cell address")
        cells[key] = cell

    slots = []
    for slot in request.slots:
        index = int(slot.id.split("-")[1])
        subs = tuple("abcd") if slot.part == "P2" else (None,)
        selected = [cells.pop((slot.part, index, sub)) for sub in subs]
        topics = list(dict.fromkeys(cell["topic"].strip() for cell in selected))
        objectives = [cell["requirement"].strip() for cell in selected]
        if not all(topics) or not all(objectives):
            raise ValueError("Missing MAS slot content")
        slots.append(
            {
                **slot.model_dump(),
                "topic": " / ".join(topics),
                "objective": " / ".join(objectives),
                "level": slot.level if slot.part == "P2" else selected[0]["level"],
                "statement_levels": [cell["level"] for cell in selected]
                if slot.part == "P2"
                else [],
                "curriculum_unit_ids": [],
            }
        )
    if cells:
        raise ValueError("Unexpected MAS cells")
    return type(request).model_validate({**request.model_dump(), "slots": slots})


async def prepare_thpt_plan(
    root: Path, payload: dict, request: Request, provider: LLMProvider
) -> tuple[Request, dict]:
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
    if matrix and Path(matrix.info.filename).suffix.lower() not in {".csv", ".docx", ".xlsx"}:
        raise UiError("mas_matrix_format", "Hãy dùng ma trận CSV, DOCX hoặc XLSX.", 422)

    def as_file(document):
        return MasFile(filename=document.info.filename, data=original_document(root, document))

    matrix_file = await asyncio.to_thread(as_file, matrix) if matrix else None
    materials = await asyncio.to_thread(
        lambda: tuple(as_file(item) for item in documents if item.info.kind != "matrix")
    )
    provider_failure = None

    async def complete(prompt):
        nonlocal provider_failure
        try:
            reply = await provider.complete(
                CompletionRequest(
                    system=prompt.system,
                    user=prompt.user,
                    output_schema={"type": "object"},
                    images=tuple(ImageInput(data) for data in prompt.images),
                )
            )
        except ProviderError as error:
            provider_failure = error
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
                instruction=payload["prompt"],
                matrix=matrix_file,
                materials=materials,
            ),
            complete,
        )
    except MasError as error:
        if provider_failure is not None and error.code == "mas_llm_failed":
            raise provider_failure from error
        raise UiError(
            error.code,
            "Chưa lập được kế hoạch đề. Hãy kiểm tra ma trận, tài liệu và yêu cầu rồi thử lại.",
            422,
        ) from error

    if (
        result.get("schema_version") != "astra-mas-plan-v1"
        or result.get("state") not in ("ready", "blocked")
        or not isinstance(result.get("gaps"), list)
    ):
        raise UiError("mas_plan_incompatible", "Chưa đọc được kết quả lập kế hoạch đề.", 422)
    gaps = [
        {"code": gap["code"]}
        for gap in result["gaps"]
        if isinstance(gap, dict) and isinstance(gap.get("code"), str)
    ]
    if result["state"] != "ready":
        raise UiError(
            "mas_plan_blocked",
            "Kế hoạch đề còn thiếu nội dung. Hãy ghi rõ chủ đề hoặc kiểm tra lại ma trận đính kèm.",
            422,
            {"gaps": gaps},
        )
    try:
        plan = result["plan"]
        revision = plan["plan_revision"]
        if not isinstance(revision, str) or not revision:
            raise ValueError("MAS plan has no revision")
        return _slots_from_plan(request, plan), {"revision": revision, "gaps": gaps}
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        raise UiError(
            "mas_plan_incompatible",
            "Kế hoạch chưa khớp cấu trúc mẫu THPT. Hãy kiểm tra ma trận và yêu cầu bổ sung.",
            422,
        ) from error
