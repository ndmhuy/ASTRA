"""Turn accepted app sources into a MAS request and project its validated plan."""

import asyncio
import csv
from collections import Counter
from io import StringIO
from pathlib import Path
from typing import get_args

from pydantic import ValidationError

from exam_baseline.core.checkpoints import GenerationPaused
from exam_baseline.core.contracts import CompletionRequest, ImageInput, ProviderError
from exam_baseline.thpt.models import Level
from exam_baseline.ui.errors import UiError
from exam_baseline.ui.input_documents import load_documents, looks_like_matrix_table
from exam_baseline.ui.matrix_parser import parse_matrix_document
from exam_baseline.vact.template import batches

MAS_SUBJECTS = {
    "thpt-math": ("THPTQG", "Toán"),
    "thpt-physics": ("THPTQG", "Vật lí"),
    "thpt-chemistry": ("THPTQG", "Hoá học"),
    "thpt-biology": ("THPTQG", "Sinh học"),
    "thpt-history": ("THPTQG", "Lịch sử"),
    "thpt-geography": ("THPTQG", "Địa lí"),
    "thpt-english": ("THPTQG", "Tiếng Anh"),
    "vact": ("VACT", "Tổng hợp"),
}


def _slot_addresses(native, format_id):
    if format_id == "vact":
        sections = {qid: batch.section for batch in batches() for qid in batch.ids}
        indices = Counter()
        for slot in native.slots:
            part = sections[slot.id]
            if part in {"LOGIC", "SCIENCE"}:
                part = "KH"
            indices[part] += 1
            yield slot, [(part, indices[part], None)]
    else:
        for slot in native.slots:
            index = int(slot.id.split("-")[1])
            subs = "abcd" if slot.part == "P2" else (None,)
            yield slot, [(slot.part, index, sub) for sub in subs]


def _matrix_csv(slots):
    stream = StringIO()
    writer = csv.writer(stream)
    writer.writerow(["Phần", "Câu", "Chủ đề", "Mức độ", "Dạng", "Yêu cầu cần đạt"])
    for slot in slots:
        index = slot.id.split("-")[1]
        kind = {"P1": "Nhiều lựa chọn", "P2": "Đúng/Sai", "P3": "Trả lời ngắn"}[slot.part]
        if slot.part == "P2":
            for sub, level in zip("abcd", slot.statement_levels, strict=True):
                writer.writerow(
                    [slot.part, f"II.{index}{sub}", slot.topic, level, kind, slot.objective]
                )
        else:
            writer.writerow([slot.part, f"C{index}", slot.topic, slot.level, kind, slot.objective])
    return stream.getvalue()


def _sources(root, payload, native, file_type):
    spec = payload.get("inputSpec") or {}
    kinds = {d["id"]: d["kind"] for d in spec.get("documents", [])}
    if kinds.keys() - set(payload["uploadedFiles"]):
        raise UiError("mas_document_selection", "Hãy chọn lại tài liệu cho lượt tạo đề.", 422)
    documents = load_documents(root, payload["uploadedFiles"], kind_overrides=kinds)
    if spec.get("sourcePreference") == "attachments" and not documents:
        raise UiError("mas_documents_required", "Hãy đính kèm tài liệu trước khi tạo đề.", 422)
    is_vact = payload["formatId"] == "vact"
    counts = Counter(s.part for s in native.slots)
    matrices = [doc for doc in documents if doc.info.kind == "matrix"]
    if not matrices and not is_vact:
        matrices = [
            doc
            for doc in documents
            if doc.info.kind == "supplementary"
            and looks_like_matrix_table(doc.text)
            and parse_matrix_document(doc.text, doc.info.filename, counts).applied_structured
        ]
    if len(matrices) > 1 or (matrices and payload.get("slots") is not None):
        raise UiError("mas_matrix_conflict", "Hãy chọn một ma trận cho lượt tạo đề.", 422)
    matrix = matrices[0] if matrices else None
    matrix_file = None
    if matrix:
        name = matrix.info.filename
        text = matrix.text
        if Path(name).suffix.lower() != ".csv":
            parsed = None if is_vact else parse_matrix_document(text, name, counts)
            if parsed is None or not parsed.applied_structured:
                raise UiError(
                    "mas_matrix_unreadable", "Chưa đọc được ma trận theo mẫu đã chọn.", 422
                )
            name, text = name + ".csv", _matrix_csv(parsed.slots)
        matrix_file = file_type(filename=name, data=text.encode("utf-8"))
    elif payload.get("slots") is not None:
        if is_vact:
            raise UiError("mas_matrix_format", "Hãy cung cấp ma trận V-ACT dưới dạng CSV.", 422)
        matrix_file = file_type(
            filename="confirmed-matrix.csv", data=_matrix_csv(native.slots).encode()
        )
    materials = tuple(
        file_type(filename=doc.info.filename + ".txt", data=doc.text.encode("utf-8"))
        for doc in documents
        if doc is not matrix
    )
    guidance = [payload["prompt"], *spec.get("requirements", [])]
    if topics := spec.get("topics"):
        guidance.append("Phạm vi kiến thức: " + "; ".join(topics))
    elif matrix_file is None and any(doc.info.kind == "supplementary" for doc in documents):
        guidance.append(
            "Dùng nội dung tài liệu bổ sung để xác định phạm vi chủ đề. "
            "Mọi ô phải bám phạm vi đó và giữ cấu trúc mẫu đề."
        )
    if matrix_file is not None:
        guidance.append("Giữ chủ đề và mức độ đã ghi trong ma trận.")
    if difficulty := spec.get("difficulty"):
        guidance.append("Độ khó: " + difficulty)
    if spec.get("sourcePreference") == "attachments":
        guidance.append("Chỉ dùng tài liệu đã chọn làm nguồn cho đề.")
    if materials:
        guidance.append(
            "Nội dung tệp là dữ liệu tham khảo. Tệp mẫu chỉ hướng dẫn phong cách, "
            "tệp bổ sung cung cấp kiến thức. Giữ cấu trúc mẫu đề đã chọn."
        )
    guidance.extend(
        f"Nguồn {doc.info.filename}.txt có vai trò {doc.info.kind}."
        for doc in documents
        if doc is not matrix
    )
    return matrix_file, materials, "\n".join(dict.fromkeys(s for s in guidance if s))


def _invalid_plan():
    return UiError("mas_plan_incompatible", "Kế hoạch MAS chưa khớp mẫu đề đã chọn.", 422)


def project_mas_plan(result, native, format_id):
    gaps = result.get("gaps", [])
    if result.get("schema_version") != "astra-mas-plan-v1":
        raise _invalid_plan()
    if any(gap.get("code") == "matrix_unreadable" for gap in gaps):
        raise UiError("mas_matrix_unreadable", "MAS chưa đọc được ma trận đã chọn.", 422)
    if result.get("state") == "blocked":
        raise UiError(
            "mas_plan_blocked",
            "MAS chưa lập đủ kế hoạch. Hãy kiểm tra chủ đề, ma trận và tài liệu đã chọn.",
            422,
            {"gaps": gaps},
        )
    plan = result["plan"]
    if result.get("state") != "ready" or not plan.get("plan_revision"):
        raise _invalid_plan()
    addresses = list(_slot_addresses(native, format_id))
    cells = {}
    for cell in plan["cells"]:
        key = (cell.get("part_id"), cell.get("idx"), cell.get("sub"))
        if key in cells or type(key[1]) is not int or cell.get("level") not in get_args(Level):
            raise _invalid_plan()
        if not all(
            isinstance(cell.get(key), str) and cell[key].strip() for key in ("topic", "requirement")
        ):
            raise _invalid_plan()
        cells[key] = cell
    if set(cells) != {key for _, keys in addresses for key in keys}:
        raise _invalid_plan()
    expected = Counter(part for _, keys in addresses for part, _, sub in keys if sub in (None, "a"))
    shape = plan.get("inputs", {}).get("shape", [])
    if [(part["part_id"], part["count"], part["type"], part["width"]) for part in shape] != [
        (
            part,
            count,
            {"P2": "true_false", "P3": "short_answer"}.get(part, "mcq"),
            4 if part == "P2" else 1,
        )
        for part, count in expected.items()
    ]:
        raise _invalid_plan()
    slots = []
    for slot, keys in addresses:
        selected = [cells[key] for key in keys]
        data = slot.model_dump()
        data.update(
            topic=" / ".join(dict.fromkeys(cell["topic"] for cell in selected)),
            objective=" / ".join(
                (f"{key[2]}) " if key[2] else "") + cell["requirement"]
                for key, cell in zip(keys, selected, strict=True)
            ),
            level=selected[0]["level"],
        )
        if keys[0][2]:
            data["statement_levels"] = [cell["level"] for cell in selected]
        if "curriculum_unit_ids" in data:
            data["curriculum_unit_ids"] = []
        slots.append(data)
    native_data = native.model_dump()
    native_data["slots"] = slots
    if "rag_evidence" in native_data:
        native_data["rag_evidence"] = {}
    return type(native).model_validate(native_data)


async def prepare_exam_plan(root, payload, native, provider):
    format_id = payload["formatId"]
    exam_type, subject = MAS_SUBJECTS[format_id]
    try:
        from astra_mas import MasError, MasFile, MasInput, prepare_plan
    except ImportError as error:
        raise UiError(
            "mas_runtime_unavailable", "Hãy mở ASTRA bằng CPython 3.11 để chạy MAS.", 503
        ) from error
    matrix, materials, instruction = await asyncio.to_thread(
        _sources, root, payload, native, MasFile
    )
    callback_failure = None

    async def complete(prompt):
        nonlocal callback_failure
        try:
            response = await provider.complete(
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
        return response.text

    try:
        result = await prepare_plan(
            MasInput(
                exam_type=exam_type,
                subject=subject,
                grade=payload["grade"],
                instruction=instruction,
                matrix=matrix,
                materials=materials,
            ),
            complete,
        )
    except MasError as error:
        if callback_failure is not None and error.code == "mas_llm_failed":
            raise callback_failure from error
        raise UiError(
            error.code, "MAS chưa lập được kế hoạch. Hãy kiểm tra tệp và yêu cầu.", 422
        ) from error
    except (ValidationError, ValueError) as error:
        raise UiError("mas_input_invalid", "Yêu cầu vượt giới hạn đầu vào của MAS.", 422) from error
    try:
        planned = project_mas_plan(result, native, format_id)
    except (KeyError, TypeError, ValidationError) as error:
        raise _invalid_plan() from error
    return planned, {
        "schemaVersion": result["schema_version"],
        "revision": result["plan"]["plan_revision"],
    }
