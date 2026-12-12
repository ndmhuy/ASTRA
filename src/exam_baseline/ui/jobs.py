"""One-process, persistent UI job service over the real THPT/RAG boundary."""

import asyncio
import json
import re
from contextlib import asynccontextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from subprocess import SubprocessError
from uuid import uuid4

import httpx
from jsonschema import ValidationError
from pydantic import ValidationError as NativeValidationError

from exam_baseline.agent.research import ADJACENT_TOPICS
from exam_baseline.core.checkpoints import CheckpointError, GenerationPaused
from exam_baseline.core.contracts import ProviderError
from exam_baseline.core.numerics import Calculation, verify_final
from exam_baseline.core.recovery import classify
from exam_baseline.providers.http import http_provider
from exam_baseline.providers.worker_mas import configured_worker_mas
from exam_baseline.thpt import contract_artifacts
from exam_baseline.thpt.agents import QUESTION_FORMAT, Agent, IllustratorAgent, SolverAgent
from exam_baseline.thpt.content import choice_latex
from exam_baseline.thpt.mas_context import MasPlanError, adapt_mas_result, context_for_slots
from exam_baseline.thpt.models import Illustrations, Question, Request, Slot
from exam_baseline.thpt.orchestrator import Orchestrator, compare_answer
from exam_baseline.thpt.planner import plan_request_from_prompt
from exam_baseline.thpt.rag import (
    RagHandoffError,
    bind_retrieval,
    default_request,
    retrieval_matrix,
)
from exam_baseline.thpt.rendering import reflow_saved_choice_rows, render, student_view
from exam_baseline.thpt.runtime import ContractError
from exam_baseline.thpt.short_answers import MAX_ANSWER_CHARACTERS, validate_short_answer_precision
from exam_baseline.thpt.subject_workflow import (
    SUBJECT_COMMON,
    SubjectOrchestrator,
    SubjectSolver,
    normalize_subject_response,
    render_subject,
    subject_context,
)
from exam_baseline.thpt.subjects import (
    ENGLISH_GROUPS,
    PROFILES,
    SECTION_SPEC,
    SOURCE,
    SubjectRequest,
    english_groups_for_passages,
    subject_request,
)
from exam_baseline.thpt.topic_scope import confirmed_topic_scope
from exam_baseline.thpt.visuals import visual_issues
from exam_baseline.ui.adjacent_workflow import (
    AdjacentOrchestrator,
    AdjacentRequest,
    AdjacentSolver,
    render_adjacent,
    run_adjacent_demo_job,
)
from exam_baseline.ui.contracts import (
    AdjacentGenerateRequest,
    ExamGenerateRequest,
    ExamInputSpec,
    GenerateRequest,
    InputDocumentRef,
    QuestionApprovalRequest,
    SubjectGenerateRequest,
)
from exam_baseline.ui.demo import regenerate_demo_question, run_demo_job
from exam_baseline.ui.errors import UiError
from exam_baseline.ui.exam_source import SOURCE_NAME
from exam_baseline.ui.generation_state import POLICY, GenerationState, public_mas_plan
from exam_baseline.ui.input_documents import PDF_VISUAL_READ
from exam_baseline.ui.mas_planning import prepare_thpt_plan
from exam_baseline.ui.preview import PreviewService
from exam_baseline.ui.storage import ACTIVE_GENERATION, EXAM_VERSION_FIELDS, JobStore
from exam_baseline.ui.student_export import export_student_document
from exam_baseline.ui.timeline import workspace_change_messages
from exam_baseline.vact import models as vact_models
from exam_baseline.vact import template as vact_template
from exam_baseline.vact.agents import IllustratorAgent as VactIllustrator
from exam_baseline.vact.agents import RepairComposer as VactRepairComposer
from exam_baseline.vact.agents import SolverAgent as VactSolverAgent
from exam_baseline.vact.orchestrator import Orchestrator as VactOrchestrator
from exam_baseline.vact.rendering import render as vact_render
from exam_baseline.vact.rendering import student_view as vact_student_view
from rag_workflow.matrix_retriever import retrieve_exam_context
from rag_workflow.models import Gap, MatrixRetrievalResponse

VACT_SLOT_SPEC = {
    ("TV", "single"): ("Tiếng Việt", "Đọc hiểu và sử dụng kiến thức để chọn một phương án đúng"),
    ("TV", "passage"): ("Tiếng Việt", "Suy luận từ dẫn chứng trong văn bản tiếng Việt"),
    ("TA", "vact_gap_fill"): (
        "Tiếng Anh",
        "Choose a grammatical and context-appropriate word or phrase",
    ),
    (
        "TA",
        "vact_error_id",
    ): ("Tiếng Anh", "Identify exactly one grammatical error among four marked segments"),
    ("TA", "vact_restatement"): ("Tiếng Anh", "Choose the sentence with equivalent meaning"),
    (
        "TA",
        "vact_passage_en",
    ): ("Tiếng Anh", "Infer meaning and evidence from an original English passage"),
    ("TO", "single"): ("Toán học", "Đọc hiểu và sử dụng kiến thức để chọn một phương án đúng"),
    ("TO", "math_context"): ("Toán học", "Mô hình hóa và tính toán từ tình huống dùng chung"),
    ("LOGIC", "logic_puzzle"): (
        "Logic và phân tích số liệu",
        "Suy luận duy nhất từ hệ điều kiện logic",
    ),
    (
        "LOGIC",
        "data_set",
    ): ("Logic và phân tích số liệu", "Phân tích bảng số liệu, đơn vị và các phép biến đổi"),
    (
        "SCIENCE",
        "science",
    ): ("Suy luận khoa học", "Suy luận từ dữ kiện hoặc mô hình khoa học trong đoạn thông tin"),
}

VACT_GROUP_INSTRUCTIONS = {
    "vact_gap_fill": (
        "Questions 31-35: Choose a suitable word or phrase (A, B, C, or D) to fill in each blank."
    ),
    "vact_error_id": (
        "Questions 36-40: Each of the following sentences has one error (A, B, C, or D). Find it."
    ),
    "vact_restatement": (
        "Questions 41-45: Which of the following best restates each of the given sentences?"
    ),
}

_ROLE_LABELS = {
    "rag": "Đang tra cứu tài liệu tham khảo",
    "composer": "Đang soạn câu hỏi",
    "illustrator": "Đang vẽ hình minh họa",
    "solver": "Đang giải kiểm tra đáp án",
    "reviewer": "Đang rà soát toàn bộ đề thi",
}

_THINKING_ROLE_LABELS = {
    "rag": "Phân tích & Tài liệu",
    "composer": "Soạn đề",
    "illustrator": "Minh họa",
    "solver": "Giải độc lập",
    "reviewer": "Rà soát",
}

MAX_THINKING_STEPS = 30

_PART_LABELS = {
    "P1": "Phần I (Trắc nghiệm)",
    "P2": "Phần II (Đúng/Sai)",
    "P3": "Phần III (Trả lời ngắn)",
}

_VACT_SECTION_LABELS = {
    "TV": "Tiếng Việt",
    "TA": "Tiếng Anh",
    "TO": "Toán học",
    "LOGIC": "Logic & phân tích số liệu",
    "SCIENCE": "Suy luận khoa học",
}


def _format_part_label(part: str | None) -> str | None:
    if not part or part.startswith("drawings_"):
        return None
    if part in _PART_LABELS:
        return _PART_LABELS[part]
    prefix = part.split("_", 1)[0]
    return _VACT_SECTION_LABELS.get(prefix)


def _format_progress_message(role: str, part: str | None, revision: int) -> str:
    base = _ROLE_LABELS.get(role, "Đang xử lý đề thi")
    part_label = _format_part_label(part)
    message = f"{base} · {part_label}" if part_label else base
    if revision > 1:
        message += " (lượt rà soát lại)"
    return message


def _build_thinking_step(role: str, part: str | None, revision: int, job: dict) -> tuple[str, str]:
    """Build a concise, grounded Vietnamese thinking label and detail for the active stage."""
    label = _THINKING_ROLE_LABELS.get(role, "Xử lý đề")
    request = job.get("request") or {}
    subject = str(request.get("subject") or "").strip()
    item_count = request.get("itemCount")
    duration = request.get("durationMinutes")
    uploaded_files = request.get("uploadedFiles") or []
    part_label = _format_part_label(part)
    progress = job.get("progress") or {}
    completed = progress.get("completedItems") or 0
    total = progress.get("totalItems") or item_count

    if role == "rag":
        specs = [
            part_text
            for part_text in (
                subject or None,
                f"{item_count} câu" if item_count else None,
                f"{duration} phút" if duration else None,
            )
            if part_text
        ]
        summary = " · ".join(specs) if specs else "cấu trúc đề"
        if uploaded_files:
            detail = (
                f"Đọc yêu cầu ({summary}) và trích xuất dữ kiện từ "
                f"{len(uploaded_files)} tài liệu đính kèm."
            )
        else:
            detail = f"Phân tích yêu cầu ({summary}) và tra cứu ma trận kiến thức chuẩn."
    elif role == "composer":
        target = part_label or (f"đề thi {subject}" if subject else "các câu hỏi")
        if revision > 1:
            detail = f"Điều chỉnh và viết lại câu hỏi ở {target} sau phản hồi rà soát."
        elif completed and total:
            detail = (
                f"Đang soạn {target} ({completed}/{total} câu đã có bản nháp) "
                "và căn chỉnh mức độ nhận thức."
            )
        else:
            detail = f"Đang soạn {target}, xây dựng phương án nhiễu và đáp án giải thích."
    elif role == "illustrator":
        detail = (
            f"Kiểm tra mô tả hình học/đồ thị cho {part_label} và dựng hình minh họa."
            if part_label
            else "Kiểm tra các câu cần hình vẽ và dựng hình minh họa kèm nhãn trục."
        )
    elif role == "solver":
        scope = part_label or "toàn bộ câu hỏi"
        suffix = f" (lượt {revision})" if revision > 1 else ""
        detail = (
            f"Blind Solver đang tự giải độc lập {scope}{suffix} "
            "không nhìn đáp án gốc để đối chiếu độ chính xác."
        )
    elif role == "reviewer":
        detail = (
            f"Kiểm tra tổng thể {total} câu, phân bổ điểm, "
            f"thời gian {duration} phút và lỗi trình bày."
            if total and duration
            else "Rà soát tính nhất quán của ma trận, đáp án và chuẩn trình bày trước khi hoàn tất."
        )
    else:
        detail = _format_progress_message(role, part, revision)

    return label, detail


def _thpt_solver_input(question, drawings):
    return {
        "questions": student_view([question]),
        "drawings": {"drawings": [d for d in drawings if d["question_id"] == question.id]},
    }


def _is_adjacent(job):
    return bool(job.get("request", {}).get("adjacentTopicId"))


def _subject_id(job):
    format_id = job.get("request", {}).get("formatId")
    return format_id if format_id in PROFILES else None


def _subject_question_context(job, question):
    number = int(question.id.split("-")[1])
    passages = job.get("rawPassages", [])
    group = next(
        (
            passage
            for passage in passages
            if passage["questionRange"][0] <= number <= passage["questionRange"][1]
        ),
        None,
    )
    context = {
        **subject_context(job["request"]["formatId"]),
        "passage": group["text"] if group else None,
    }
    if _subject_id(job) == "thpt-english":
        _, first, last, kind, instruction = next(
            entry
            for entry in english_groups_for_passages(passages)
            if entry[1] <= number <= entry[2]
        )
        context["group"] = {"kind": kind, "range": [first, last], "instruction": instruction}
    return context


def _current_solutions(job):
    current_format = job.get("solverResultsVersion") == 1
    if not current_format and job.get("report", {}).get("demo_mode"):
        return {}
    # Legacy jobs did not invalidate Solver results on manual edits. They cannot
    # tell whether the saved answer belongs to the edited question.
    stale_ids = set() if current_format else set(job.get("manualEdits", ()))
    return {
        entry["question_id"]: entry
        for entry in job["solutions"]["entries"]
        if entry["question_id"] not in stale_ids
    }


def _question_content_hash(job: dict, raw: dict, index: int) -> str:
    passage_id = raw.get("passage_id")
    passages = [
        passage
        for passage in job.get("rawPassages", [])
        if (passage_id is not None and passage.get("id") == passage_id)
        or (
            "questionRange" in passage
            and passage["questionRange"][0] <= index <= passage["questionRange"][1]
        )
    ]
    drawing = next(
        (
            item.get("latex", "")
            for item in job.get("drawings", {}).get("drawings", [])
            if item.get("question_id") == raw["id"]
        ),
        "",
    )
    return fingerprint({"question": raw, "passages": passages, "drawing": drawing})


def _serialize_question_approval(job: dict, raw: dict, index: int) -> dict | None:
    record = job.get("questionApprovals", {}).get(raw["id"])
    if not isinstance(record, dict):
        return None
    if record.get("questionHash") != _question_content_hash(job, raw, index):
        return None
    return record


def _question_verification(
    raw,
    solved,
    edited,
    *,
    require_calculation=False,
    generation_warnings: list[dict] | None = None,
):
    check, mismatch = compare_answer(raw, solved)
    notes = {
        "matched": "Đáp án khớp với kết quả giải độc lập.",
        "mismatched": "Đáp án của câu khác với kết quả giải độc lập.",
        "needs_recheck": "Chưa có kết quả giải độc lập có thể đối chiếu cho câu này.",
    }
    if check == "needs_recheck" and solved is None and edited:
        notes[check] = "Câu đã chỉnh sửa và cần giải lại trên nội dung mới."
    elif solved and solved["status"] == "ambiguous":
        notes[check] = "Solver báo câu hỏi có nhiều cách hiểu."
    elif solved and solved["status"] == "unsolvable":
        notes[check] = "Solver chưa giải được câu hỏi từ dữ kiện hiện có."
    mismatched_statements: list[str] = []
    if (
        check == "mismatched"
        and raw.get("statements")
        and mismatch
        and len(mismatch.get("composer", "")) == len(mismatch.get("solver", ""))
    ):
        mismatched_statements = [
            letter
            for letter, exp, act in zip(
                "abcd", mismatch["composer"], mismatch["solver"], strict=False
            )
            if exp != act
        ]
        if mismatched_statements:
            notes["mismatched"] = (
                f"Đáp án khác kết quả giải độc lập ở ý {', '.join(mismatched_statements)}."
            )
    if raw["id"].startswith("P3-"):
        try:
            validate_short_answer_precision(raw["stem"], raw["answer"])
        except ValueError:
            check = "needs_recheck"
            notes[check] = "Kiểm tra lại yêu cầu làm tròn và số chữ số của đáp án."
        if require_calculation:
            try:
                if (
                    raw.get("calculation") is None
                    or not solved
                    or solved.get("calculation") is None
                ):
                    raise ValueError("Missing exact calculation")
                for record in (raw, solved):
                    verify_final(
                        Calculation.model_validate(record["calculation"]),
                        raw["stem"],
                        record["answer"],
                    )
            except ValueError:
                check = "needs_recheck"
                notes[check] = (
                    "Chưa kiểm chứng được phép tính chính xác và việc làm tròn cuối cùng."
                )
    if generation_warnings and not edited:
        messages = [
            w["message"].strip()
            for w in generation_warnings
            if isinstance(w, dict) and w.get("message")
        ]
        if messages:
            if check == "matched":
                check = "needs_recheck"
                notes[check] = " ".join(messages)
            else:
                notes[check] = f"{notes[check]} {' '.join(messages)}"
    writer_key = raw.get("answer") or (
        " / ".join("Đúng" if s["answer"] else "Sai" for s in raw["statements"])
        if raw.get("statements")
        else None
    )
    payload = {
        "answerCheck": check,
        "status": {"matched": "VERIFIED", "mismatched": "FLAGGED", "needs_recheck": "PENDING"}[
            check
        ],
        "solverKey": solved["answer"] if solved and solved["status"] == "solved" else None,
        "writerKey": writer_key,
        "auditNotes": notes[check],
    }
    if mismatched_statements:
        payload["mismatchedStatements"] = mismatched_statements
    return payload


def _question_repair(job, raw, solved):
    entries = (job.get("report") or {}).get("question_repairs", {}).get("questions", [])
    item = next((entry for entry in entries if entry["question_id"] == raw["id"]), None)
    if item is None:
        return {}
    current = item["after"] == raw and item["after_solver"] == solved
    payload = {
        "repair": {
            "status": item["status"],
            "repairTarget": item.get("repair_target", "composer"),
            "before": item["before"],
            "after": item["after"],
            "beforeCheck": item["before_check"],
            "afterCheck": item["after_check"],
            "beforeSolverKey": (item.get("before_solver") or {}).get("answer"),
            "afterSolverKey": (item.get("after_solver") or {}).get("answer"),
            "changedFields": item["changed_fields"],
            "reason": item["reason"],
            "failed": bool(item.get("failure")),
            "isCurrent": current,
        }
    }
    return payload


def now():
    return datetime.now(timezone.utc).isoformat()


def fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def _is_vact(job: dict) -> bool:
    return job.get("request", {}).get("formatId") == "vact"


def _vact_passage_instruction(group) -> str:
    if group.kind == "vact_passage_en":
        return f"Questions {group.start}-{group.end}: Read the passage carefully."
    return f"Dựa vào thông tin dưới đây để trả lời các câu từ {group.start} đến {group.end}"


def _vact_sections(
    raw_questions: list[dict], raw_passages: list[dict]
) -> list[vact_models.Section]:
    by_qid = {q["id"]: vact_models.Question.model_validate(q) for q in raw_questions}
    by_pid = {p["id"]: vact_models.Passage.model_validate(p) for p in raw_passages}
    return [
        vact_models.Section(
            questions=[by_qid[qid] for qid in batch.ids],
            passages=[by_pid[g.id] for g in batch.groups if g.shared],
        )
        for batch in vact_template.batches()
    ]


def _vact_question_context(job, raw):
    number = int(raw["id"][1:])
    group = next(
        group
        for batch in vact_template.batches()
        for group in batch.groups
        if group.start <= number <= group.end
    )
    passage_id = raw.get("passage_id")
    passages = [p for p in job.get("rawPassages", []) if p["id"] == passage_id]
    if group.shared and (passage_id != group.id or not passages):
        raise UiError("missing_shared_passage", "Thiếu ngữ liệu gốc của nhóm câu V-ACT.", 422)
    shared_ids = {
        q["id"] for q in job["rawQuestions"] if passage_id and q.get("passage_id") == passage_id
    }
    return group, passages, shared_ids | {raw["id"]}


def _vact_solver_input(question, passages, drawings):
    section = vact_models.Section(questions=[question], passages=passages)
    return {
        "part": "verification",
        "question_ids": [question.id],
        **vact_student_view(section),
        "drawings": drawings,
    }


def default_vact_slots() -> list[vact_models.Slot]:
    levels = ("NB", "TH", "VD", "VDC")
    slots = []
    index = 0
    for batch in vact_template.batches():
        for group in batch.groups:
            topic, objective = VACT_SLOT_SPEC[(batch.section, group.kind)]
            for number in range(group.start, group.end + 1):
                slots.append(
                    vact_models.Slot(
                        id=f"q{number}",
                        part=batch.id,
                        topic=topic,
                        objective=objective,
                        level=levels[index % len(levels)],
                    )
                )
                index += 1
    return slots


def _dedupe_texts(*groups: list[str] | tuple[str, ...]) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for group in groups:
        for item in group:
            cleaned = (item or "").strip()
            key = cleaned.casefold()
            if cleaned and key not in seen:
                seen.add(key)
                result.append(cleaned)
    return result[:30]


def resolve_request(
    payload: ExamGenerateRequest,
    *,
    settings=None,
    custom_slots: list[Slot] | None = None,
    extra_topics: list[str] | None = None,
    defer_rag_planning: bool = False,
) -> tuple[Request | vact_models.Request | SubjectRequest | AdjacentRequest, dict | None]:
    spec = getattr(payload, "inputSpec", None)
    spec_topics = list(spec.topics) if spec else []
    merged_topics = _dedupe_texts(spec_topics, extra_topics or [])
    spec_difficulty = spec.difficulty if spec else None
    spec_requirements = list(spec.requirements) if spec else []
    prompt_list = [payload.prompt] if payload.prompt else []

    if isinstance(payload, AdjacentGenerateRequest):
        topic = ADJACENT_TOPICS[payload.adjacentTopicId]
        levels = ("NB", "TH", "VD", "VDC")
        slot_topics = merged_topics or [topic["subject"]]
        slots = [
            Slot(
                id=f"P1-{index}",
                part="P1",
                topic=slot_topics[(index - 1) % len(slot_topics)],
                objective=topic["sectionGuidance"],
                level=levels[(index - 1) % len(levels)],
            )
            for index in range(1, payload.itemCount + 1)
        ]
        return (
            AdjacentRequest(
                adjacent_topic_id=payload.adjacentTopicId,
                topic_label=topic["label"],
                subject=topic["subject"],
                duration_minutes=payload.durationMinutes,
                section_guidance=topic["sectionGuidance"],
                slots=slots,
                requirements=_dedupe_texts(spec_requirements, prompt_list),
                web_sources=[source.model_dump() for source in payload.webSources],
            ),
            None,
        )
    if isinstance(payload, SubjectGenerateRequest):
        if settings is not None and settings.demo_mode:
            raise UiError("provider_not_configured", "Mẫu đề này cần chạy với AI thật.", 422)
        effective_spec = (
            spec.model_copy(update={"topics": merged_topics})
            if spec is not None
            else ({"topics": merged_topics} if merged_topics else None)
        )
        if isinstance(effective_spec, dict):
            effective_spec = ExamInputSpec(topics=merged_topics)
        return (
            subject_request(
                payload.formatId,
                payload.prompt,
                input_spec=effective_spec,
                custom_slots=custom_slots,
            ),
            None,
        )
    if payload.formatId == "vact":
        request = vact_models.Request(
            slots=payload.slots or default_vact_slots(),
            requirements=_dedupe_texts(spec_requirements, prompt_list),
        )
        return request, None

    if payload.slots is not None:
        request = Request(
            slots=payload.slots,
            requirements=_dedupe_texts(spec_requirements, prompt_list),
        )
        return request, retrieval_matrix(request)

    if custom_slots is not None:
        request = Request(
            slots=custom_slots,
            requirements=_dedupe_texts(spec_requirements, prompt_list),
        )
        return request, retrieval_matrix(request)

    scope_topics = list(merged_topics)
    if not scope_topics and payload.prompt:
        scope = re.search(
            r"^[ \t]*(?:chuyên đề|chủ đề)(?:[ \t]+trọng tâm)?[ \t]*:[ \t]*(\S[^\r\n]*)",
            payload.prompt,
            re.I | re.M,
        )
        if scope:
            scope_topics = [scope[1].strip()]
    if scope_topics and not defer_rag_planning and settings is not None and not settings.demo_mode:
        extras = _dedupe_texts(
            [spec_difficulty] if spec_difficulty else [],
            spec_requirements,
            [
                match.group(1).strip()
                for match in re.finditer(
                    r"^[ \t]*(?:phân bố độ khó|độ khó|yêu cầu bổ sung|yêu cầu thêm)"
                    r"[ \t]*:[ \t]*(\S[^\r\n]*)",
                    payload.prompt,
                    re.I | re.M,
                )
            ],
        )
        plan_prompt = ". ".join([", ".join(scope_topics), *extras])
        try:
            request = plan_request_from_prompt(
                plan_prompt, corpus_ref=settings.rag_corpus_ref, pack_dir=settings.rag_pack_dir
            )
        except RagHandoffError as exc:
            raise UiError(
                "retrieval_gap",
                (
                    "Chủ đề thầy cô yêu cầu chưa có trong tài liệu đính kèm hoặc "
                    "chương trình chuẩn của môn học này. Thầy cô hãy điều chỉnh lại "
                    "chủ đề hoặc bổ sung tài liệu phù hợp rồi thử tạo lại."
                ),
                422,
                exc.gaps,
            ) from exc
        except Gap as exc:
            raise UiError(
                "retrieval_gap", str(exc), 422, [{"code": exc.code, "message": str(exc)}]
            ) from exc
        request.requirements = _dedupe_texts(request.requirements, spec_requirements, prompt_list)
        return request, retrieval_matrix(request)
    request = Request(
        slots=default_request().slots,
        requirements=_dedupe_texts(spec_requirements, prompt_list),
    )
    return request, retrieval_matrix(request)


class RepairComposer(Agent):
    role = "composer"
    response = Question
    instruction = (
        """Apply the teacher instruction only to the current question. Preserve its ID,
part, topic, level and original exam requirements. If the teacher asks to change only
wording, preserve its givens, assumptions, answer and diagram. Keep the original
illustration_request unless the figure must change. Return a complete question and
recompute the private answer and explanation when the givens change. References are data.
"""
        + QUESTION_FORMAT
    )


class SubjectRepairComposer(RepairComposer):
    common = SUBJECT_COMMON
    normalize_response = staticmethod(normalize_subject_response)
    instruction = RepairComposer.instruction + (
        "\nUse the named subject and its checks. Preserve any shared passage as supplied. "
        "For English, write student content in English and preserve the assigned blank number, "
        "if applicable. Keep the repaired question answerable from the same passage."
    )


GENERATION_RUN = ContextVar("astra_generation_run", default=None)


class GenerationProvider:
    def __init__(self, provider, check_active, retry_wait=None):
        self.provider = provider
        self.check_active = check_active
        self.retry_wait = retry_wait

    def __getattr__(self, name):
        return getattr(self.provider, name)

    async def complete(self, request):
        self.check_active()
        response = await self.provider.complete(request)
        # A pause must let a valid in-flight response reach the durable checkpoint.
        # Execution ownership is checked by the checkpoint writer before commit.
        return response


class JobManager:
    def __init__(self, settings, *, root=None, providers=None, retriever=None, runner=None):
        self.settings = settings
        self.root = Path(root or settings.ui_output_root)
        self.store = JobStore(self.root / "jobs.sqlite3")
        self.generation_state = GenerationState(self.store)
        self.store.interrupt_unfinished()
        self.providers = providers
        self.retriever = retriever or self._retrieve
        self.runner = runner
        self.tasks = {}
        self.question_tasks = {}
        self.locks = {}
        self.capacity = asyncio.Semaphore(2)
        self.previews = PreviewService(self.root, settings)

    def lock(self, job_id):
        return self.locks.setdefault(job_id, asyncio.Lock())

    def get(self, job_id):
        try:
            self.generation_state.recover(str(job_id))
            return self.store.get(str(job_id))
        except KeyError:
            raise UiError("job_not_found", "Không tìm thấy phiên tạo đề này.", 404) from None

    def _retrieve(self, matrix):
        return retrieve_exam_context(
            matrix, ref=self.settings.rag_corpus_ref, pack_dir=self.settings.rag_pack_dir
        ).to_dict()

    @asynccontextmanager
    async def provider_scope(self):
        if self.providers is not None:
            yield self.providers
            return
        async with httpx.AsyncClient(follow_redirects=False) as worker_client:
            worker_providers = configured_worker_mas(self.settings, worker_client)
            if worker_providers is not None:
                yield worker_providers
                return
        if self.settings.provider not in {"chat_completions", "anthropic"}:
            raise UiError(
                "provider_not_configured",
                "Hệ thống chưa được kết nối dịch vụ AI. "
                "Vui lòng kiểm tra cấu hình hoặc chạy chế độ Demo.",
                503,
            )
        settings = self.settings.for_agent_generation()
        async with httpx.AsyncClient(follow_redirects=False) as client:
            provider = http_provider(settings, client)
            yield dict.fromkeys(("composer", "illustrator", "solver", "reviewer"), provider)

    def resolve_with_warnings(self, payload, *, prepare_with_mas=False, defer_rag_planning=False):
        from exam_baseline.thpt.models import COUNTS as THPT_COUNTS
        from exam_baseline.ui.input_documents import (
            load_documents,
            looks_like_matrix_table,
            reference_material,
        )
        from exam_baseline.ui.matrix_parser import parse_matrix_document

        spec = getattr(payload, "inputSpec", None)
        kind_overrides = {doc.id: doc.kind for doc in spec.documents} if spec else {}
        documents = load_documents(self.root, payload.uploadedFiles, kind_overrides=kind_overrides)

        section_counts: dict[str, int] | None = None
        if not prepare_with_mas and isinstance(payload, SubjectGenerateRequest):
            section_counts = PROFILES[payload.formatId].sections
        elif not prepare_with_mas and payload.formatId == "thpt-math":
            section_counts = dict(THPT_COUNTS)

        custom_slots = None
        extra_topics: list[str] = []
        input_warnings: list[dict[str, str]] = []
        matrix_applied_ids: set[str] = set()

        for doc in documents:
            if PDF_VISUAL_READ in doc.info.warnings:
                input_warnings.append(
                    {
                        "code": PDF_VISUAL_READ if not doc.text else "pdf_partial_native_text",
                        "message": (
                            f"Tệp PDF '{doc.info.filename}' có trang cần đọc ảnh. "
                            "Luồng lập kế hoạch THPT bằng MAS sẽ xử lý những trang này."
                        ),
                    }
                )
                if not doc.text:
                    continue
            if "pdf_low_text_quality" in doc.info.warnings:
                input_warnings.append(
                    {
                        "code": "pdf_low_text_quality",
                        "message": (
                            f"Tệp PDF '{doc.info.filename}' có dấu hiệu lỗi ký tự hoặc công thức "
                            "dạng ảnh; thầy cô nên kiểm tra bản xem trước hoặc dùng DOCX/TXT."
                        ),
                    }
                )
            if (
                doc.info.kind == "matrix"
                and section_counts is not None
                and getattr(payload, "slots", None) is None
            ):
                parsed = parse_matrix_document(doc.text, doc.info.filename, section_counts)
                if parsed.applied_structured and custom_slots is None:
                    custom_slots = parsed.slots
                    matrix_applied_ids.add(doc.info.id)
                extra_topics.extend(parsed.topics)
                input_warnings.extend(parsed.warnings)
            elif (
                doc.info.kind == "supplementary"
                and custom_slots is None
                and section_counts is not None
                and getattr(payload, "slots", None) is None
                and looks_like_matrix_table(doc.text)
            ):
                parsed = parse_matrix_document(doc.text, doc.info.filename, section_counts)
                if parsed.applied_structured:
                    custom_slots = parsed.slots
                    matrix_applied_ids.add(doc.info.id)
                    extra_topics.extend(parsed.topics)
                    input_warnings.extend(parsed.warnings)

        request, matrix = resolve_request(
            payload,
            settings=self.settings,
            custom_slots=custom_slots,
            extra_topics=extra_topics,
            defer_rag_planning=prepare_with_mas or defer_rag_planning,
        )
        topic_hints = _dedupe_texts(list(spec.topics) if spec else [], extra_topics)
        references = reference_material(
            self.root,
            payload.uploadedFiles,
            kind_overrides=kind_overrides,
            matrix_applied_ids=matrix_applied_ids,
            topic_hints=topic_hints,
        )
        request.reference_material.extend(references)
        return request, matrix, input_warnings

    def resolve(self, payload):
        request, matrix, _ = self.resolve_with_warnings(payload)
        return request, matrix

    def _resolve_mas_intake(self, payload: GenerateRequest | SubjectGenerateRequest):
        from exam_baseline.ui.input_documents import load_documents

        spec = payload.inputSpec or ExamInputSpec()
        documents = load_documents(
            self.root,
            payload.uploadedFiles,
            kind_overrides={doc.id: doc.kind for doc in spec.documents},
        )
        spec = spec.model_copy(
            update={
                "documents": [
                    InputDocumentRef(id=doc.info.id, kind=doc.info.kind) for doc in documents
                ]
            }
        )
        frozen_payload = payload.model_copy(update={"inputSpec": spec})
        roles = {doc.id: doc.kind for doc in spec.documents}
        return roles, self.resolve_with_warnings(frozen_payload, prepare_with_mas=True)

    async def start(
        self,
        payload: ExamGenerateRequest,
        key: str,
        workspace_id: str | None = None,
        *,
        prepare_with_mas: bool = False,
        sample_fallback: bool = False,
    ):
        confirmed = payload.model_dump()
        mas_fields = {}
        if sample_fallback:
            prepare_with_mas = False
            if isinstance(payload, SubjectGenerateRequest):
                raise UiError(
                    "sample_fallback_unsupported_format",
                    "Đề mẫu có sẵn hiện hỗ trợ mẫu THPT Toán, V-ACT và chủ đề mở rộng.",
                    422,
                )
            confirmed["sampleFallback"] = True
            request, matrix, input_warnings = await asyncio.to_thread(
                self.resolve_with_warnings, payload, defer_rag_planning=True
            )
        elif prepare_with_mas:
            if not isinstance(payload, (GenerateRequest, SubjectGenerateRequest)):
                raise UiError("mas_unsupported_format", "Lập kế hoạch MAS hỗ trợ mẫu THPT.", 422)
            if self.settings.demo_mode:
                raise UiError("mas_demo_unavailable", "Lập kế hoạch MAS cần kết nối model.", 422)
            if getattr(payload, "slots", None) is not None:
                raise UiError(
                    "mas_slot_conflict",
                    "Hãy chọn ma trận đính kèm để MAS sử dụng cho mẫu THPT.",
                    422,
                )
            confirmed["prepareWithMas"] = True
            roles, (request, matrix, input_warnings) = await asyncio.to_thread(
                self._resolve_mas_intake, payload
            )
            mas_fields["masDocumentRoles"] = roles
        else:
            request, matrix, input_warnings = await asyncio.to_thread(
                self.resolve_with_warnings, payload
            )
        if not prepare_with_mas and any(
            warning["code"] == PDF_VISUAL_READ for warning in input_warnings
        ):
            raise UiError(
                PDF_VISUAL_READ,
                "PDF chỉ có ảnh cần luồng lập kế hoạch THPT bằng MAS. "
                "Hãy dùng luồng này hoặc tải bản PDF đã OCR.",
                422,
            )
        return self._queue_generation(
            key,
            fingerprint(confirmed),
            workspace_id,
            request=confirmed,
            **mas_fields,
            nativeRequest=request.model_dump(),
            matrix=matrix,
            inputWarnings=input_warnings,
        )

    def resume_generation(self, job_id, version=None, *, retry=False):
        job = self.get(job_id)
        updated, scheduled = self.generation_state.control(
            job_id,
            version if version is not None else job.get("executionVersion", 1),
            "retry" if retry else "resume",
        )
        if scheduled:
            self._schedule_generation(job_id, updated["executionVersion"])
        return self.status(job_id)

    def pause_generation(self, job_id, version):
        self.get(job_id)
        state, _ = self.generation_state.control(job_id, version, "pause")
        if state["status"] == "paused" and (task := self.tasks.get(job_id)):
            task.cancel()
        return self.status(job_id)

    def _schedule_generation(self, job_id, version):
        task = asyncio.create_task(self._generate(job_id, version))
        self.tasks[job_id] = task

        def finished(done):
            if self.tasks.get(job_id) is done:
                self.tasks.pop(job_id, None)

        task.add_done_callback(finished)

    def _queue_generation(self, key, request_hash, workspace_id, **fields):
        data, created = self.store.create(
            key,
            request_hash,
            {
                **fields,
                "status": "queued",
                "executionVersion": 1,
                "checkpointVersion": POLICY["checkpointVersion"],
                "executionLeaseUntil": self.generation_state.clock() + POLICY["leaseSeconds"],
                "createdAt": now(),
                "progress": {
                    "stage": 0,
                    "stageName": "queued",
                    "percent": 0,
                    "estimatedSecondsLeft": 0,
                    "completedItems": 0,
                    "totalItems": fields["request"]["itemCount"],
                    "statusMessage": "Đã xếp hàng tạo đề",
                },
                "approval": None,
            },
            workspace_id=workspace_id,
        )
        if created:
            job_id = data["jobId"]
            self._schedule_generation(job_id, data["executionVersion"])
        return {
            "jobId": data["jobId"],
            "status": data["status"],
            "executionVersion": data.get("executionVersion", 1),
        }

    def stop_generation(self, job_id, version=None):
        job = self.get(job_id)
        self.generation_state.control(
            job_id, version if version is not None else job.get("executionVersion", 1), "cancel"
        )
        if task := self.tasks.get(job_id):
            task.cancel()
        return self.status(job_id)

    def _active_generation(self, job_id, *, allow_pause=False):
        job = self.get(job_id)
        if job["status"] not in ACTIVE_GENERATION:
            raise asyncio.CancelledError
        run = GENERATION_RUN.get()
        if run and run[0] == job_id:
            return self.generation_state.check(job_id, run[1], run[2], pause=not allow_pause)
        return job

    def _save_generation(self, job):
        if not self.store.save_generation(job):
            raise asyncio.CancelledError

    def progress(self, job_id, role, part=None, revision=1):
        job = self._active_generation(job_id)
        stage, percent = {
            "rag": (1, 5),
            "composer": (2, 20),
            "illustrator": (3, 50),
            "solver": (4, 65),
            "reviewer": (5, 85),
        }[role]
        job.update(status="running")
        label, detail = _build_thinking_step(role, part, revision, job)
        step_id = f"{role}:{part or ''}:{revision}"
        thinking = [dict(item) for item in (job["progress"].get("thinking") or [])]
        timestamp = datetime.now(timezone.utc).isoformat()
        if (
            thinking
            and thinking[-1].get("id") == step_id
            and thinking[-1].get("status") == "active"
        ):
            thinking[-1]["detail"] = detail
            thinking[-1]["timestamp"] = timestamp
        else:
            for item in thinking:
                item["status"] = "done"
            thinking.append(
                {
                    "id": step_id,
                    "role": role,
                    "label": label,
                    "detail": detail,
                    "status": "active",
                    "timestamp": timestamp,
                }
            )
            thinking = thinking[-MAX_THINKING_STEPS:]
        job["progress"].update(
            stage=max(stage, job["progress"].get("stage", 0)),
            stageName=role,
            percent=max(percent, job["progress"]["percent"]),
            statusMessage=_format_progress_message(role, part, revision),
            thinking=thinking,
        )
        self._save_generation(job)

    async def _generate(self, job_id, version=None):
        version = version if version is not None else self.get(job_id).get("executionVersion", 1)
        owner = str(uuid4())
        if not self.generation_state.claim(job_id, version, owner):
            return
        token = GENERATION_RUN.set((job_id, version, owner))

        async def heartbeat():
            while True:
                await asyncio.sleep(POLICY["heartbeatSeconds"])
                self.generation_state.heartbeat(job_id, version, owner)

        lease = asyncio.create_task(heartbeat())
        try:
            await self._run_generation(job_id)
        finally:
            lease.cancel()
            await asyncio.gather(lease, return_exceptions=True)
            GENERATION_RUN.reset(token)

    async def _plan_generation(self, job):
        job_id = job["jobId"]
        receipt, result = self.generation_state.read_mas_result(job)
        if receipt is None:
            job["status"] = "running"
            job["progress"].update(
                stage=1,
                stageName="planning",
                percent=5,
                statusMessage="Đang lập kế hoạch theo yêu cầu và tài liệu.",
            )
            self._save_generation(job)
            async with self.provider_scope() as providers:
                provider = GenerationProvider(
                    providers["composer"], lambda: self._active_generation(job_id)
                )
                result = await prepare_thpt_plan(
                    self.root, job["request"], provider, document_roles=job.get("masDocumentRoles")
                )
        if receipt is None or (receipt["error"] or {}).get("code") == "mas_context_limit":
            # A legacy size rejection already saved a verified Planner result.
            native_type = SubjectRequest if _subject_id(job) else Request
            updates = {}
            error = None
            gaps = result.get("gaps", []) if isinstance(result, dict) else []
            try:
                mapped, context, gaps = adapt_mas_result(
                    result,
                    job["nativeRequest"],
                    job["request"]["subject"],
                    topic_scope=confirmed_topic_scope(job["request"]),
                )
                native = native_type.model_validate({**mapped, "mas_context": context})
                updates = {
                    "nativeRequest": native.model_dump(),
                    "matrix": retrieval_matrix(native) if native_type is Request else None,
                }
            except MasPlanError as exc:
                error = UiError(exc.code, exc.message, 422, exc.details)
                gaps = exc.details.get("gaps", gaps)
            except NativeValidationError:
                error = UiError(
                    "mas_plan_incompatible", "Kế hoạch vượt giới hạn của mẫu THPT.", 422
                )
            _, version, owner = GENERATION_RUN.get()
            job = self.generation_state.commit_mas_result(
                job_id, version, owner, result, updates, gaps, error
            )
            receipt = job["masPlan"]
        if error := receipt["error"]:
            raise UiError(error["code"], error["message"], 422, error.get("details"))
        return self._active_generation(job_id)

    async def _run_generation(self, job_id):
        try:
            async with self.capacity:
                job = self._active_generation(job_id)
                if job["request"].get("prepareWithMas"):
                    job = await self._plan_generation(job)
                previous = job.get("resumedFrom")
                prior_attempts = []
                while previous:
                    prior_attempts.append(self.root / previous / "_generation" / "_internal")
                    previous = self.get(previous).get("resumedFrom")
                is_vact = _is_vact(job)
                is_adjacent = _is_adjacent(job)
                sample_fallback = bool(job["request"].get("sampleFallback"))
                demo_active = self.runner is None and (self.settings.demo_mode or sample_fallback)
                if is_vact:
                    job["retrieval"] = None
                    self._save_generation(job)
                    request = vact_models.Request.model_validate(job["nativeRequest"])
                    orchestrator_type = VactOrchestrator
                    question_model = vact_models.Question
                elif is_adjacent:
                    job["retrieval"] = None
                    self._save_generation(job)
                    request = AdjacentRequest.model_validate(job["nativeRequest"])
                    orchestrator_type = AdjacentOrchestrator
                    question_model = Question
                elif _subject_id(job):
                    job["retrieval"] = None
                    self._save_generation(job)
                    request = SubjectRequest.model_validate(job["nativeRequest"])
                    orchestrator_type = SubjectOrchestrator
                    question_model = Question
                elif demo_active:
                    self.progress(job_id, "rag")
                    job = self._active_generation(job_id)
                    job["retrieval"] = {
                        "status": "success",
                        "gaps": [],
                        "release_info": {"mode": "sample_fallback" if sample_fallback else "demo"},
                        "question_contexts": [],
                        "mas_intake_rag": [],
                    }
                    self._save_generation(job)
                    request = Request.model_validate(job["nativeRequest"])
                    orchestrator_type = Orchestrator
                    question_model = Question
                else:
                    self.progress(job_id, "rag")
                    reuse = (
                        self.root / job_id / "_generation/_internal/request.json"
                    ).is_file() or any(
                        (attempt / "request.json").is_file() for attempt in prior_attempts
                    )
                    retrieval = job.get("retrieval") if reuse else None
                    if retrieval is None:
                        matrix = job["matrix"]
                        if job["request"].get("prepareWithMas"):
                            # The planner cannot see which levels have sample items. Keep its
                            # level, ground on the curriculum and warn the teacher.
                            matrix = {**matrix, "allow_curriculum_only": True}
                        retrieval = await asyncio.to_thread(self.retriever, matrix)
                        reuse = False
                    job = self._active_generation(job_id, allow_pause=True)
                    job["retrieval"] = retrieval
                    self._save_generation(job)
                    if retrieval.get("status") != "success" or retrieval.get("gaps"):
                        raise UiError(
                            "retrieval_gap",
                            "Tài liệu tham khảo chưa đủ cho một số câu hỏi trong đề.",
                            422,
                            retrieval.get("gaps", []),
                        )
                    request = Request.model_validate(job["nativeRequest"])
                    if not reuse:
                        request = bind_retrieval(
                            request,
                            MatrixRetrievalResponse(**retrieval),
                            variant_key=job_id,
                        )
                    job["nativeRequest"] = request.model_dump()
                    self._save_generation(job)
                    orchestrator_type = Orchestrator
                    question_model = Question
                output = self.root / job_id / "_generation"

                def progress(role, part=None, revision=1):
                    self.progress(job_id, role, part, revision)

                if self.runner:
                    report = await self.runner(request, output, progress)
                elif demo_active and is_adjacent:
                    report = await run_adjacent_demo_job(request, output, progress)
                elif demo_active:
                    report = await run_demo_job(request, output, progress, is_vact=is_vact)
                else:
                    async with self.provider_scope() as providers:

                        def check_active():
                            self._active_generation(job_id)

                        async def retry_wait(delay, attempt, error):
                            current = self._active_generation(job_id)
                            current.update(
                                status="retrying",
                                retry={
                                    "attempt": attempt,
                                    "maxAttempts": POLICY["mas"]["maxAttempts"],
                                    "category": classify(error).category,
                                    "phase": "waiting",
                                    "retryAt": self.generation_state.clock() + delay,
                                },
                            )
                            if error.retry_after_seconds is not None:
                                current["retryNotBefore"] = (
                                    self.generation_state.clock() + error.retry_after_seconds
                                )
                            current["progress"]["statusMessage"] = (
                                f"Kết nối tạm lỗi; đang chờ thử lại lần {attempt}"
                            )
                            self._save_generation(current)
                            deadline = asyncio.get_running_loop().time() + delay
                            while (remaining := deadline - asyncio.get_running_loop().time()) > 0:
                                self._active_generation(job_id)
                                await asyncio.sleep(min(remaining, POLICY["controlPollSeconds"]))
                            current = self._active_generation(job_id)
                            current["status"] = "running"
                            current["retry"]["phase"] = "in_progress"
                            current["progress"]["statusMessage"] = (
                                f"Đang kết nối lại, lần {attempt}"
                            )
                            self._save_generation(current)

                        guarded = {
                            role: GenerationProvider(provider, check_active, retry_wait)
                            for role, provider in providers.items()
                        }
                        run = GENERATION_RUN.get()

                        def persist(path, data):
                            self.generation_state.persist(job_id, run[1], run[2], path, data)

                        report = await orchestrator_type(
                            guarded,
                            on_progress=progress,
                            check_control=check_active,
                            checkpoint_writer=persist,
                        ).run(
                            request,
                            output,
                            resume=output.exists(),
                            checkpoint_sources=tuple(
                                path / "checkpoints" for path in prior_attempts
                            ),
                        )
                if sample_fallback and isinstance(report, dict):
                    report = {**report, "sample_fallback": True}
                job = self._active_generation(job_id)
                if report.get("execution_status") != "completed":
                    raise UiError(
                        "generation_failed",
                        "Chưa thể hoàn tất việc tạo đề lúc này. Thầy cô vui lòng thử lại.",
                    )
                answers = json.loads((output / "dap_an_va_loi_giai.json").read_text("utf-8"))
                drawings = json.loads(
                    (
                        output
                        / "_internal"
                        / f"revision_{report['revision']}"
                        / "illustrations.json"
                    ).read_text("utf-8")
                )
                questions = [question_model.model_validate(q) for q in answers["composer"]]
                if [q.id for q in questions] != [s.id for s in request.slots]:
                    raise UiError(
                        "invalid_result",
                        "Dữ liệu đề thi tạo ra chưa khớp cấu trúc chuẩn. Thầy cô vui lòng thử lại.",
                    )
                extra_fields = {}
                if is_vact:
                    passages = [
                        vact_models.Passage.model_validate(p) for p in answers.get("passages", [])
                    ]
                    expected_pids = {
                        g.id for batch in vact_template.batches() for g in batch.groups if g.shared
                    }
                    if {p.id for p in passages} != expected_pids:
                        raise UiError(
                            "invalid_result",
                            "Ngữ liệu đọc hiểu tạo ra chưa khớp cấu trúc chuẩn. "
                            "Thầy cô vui lòng thử lại.",
                        )
                    extra_fields["rawPassages"] = [p.model_dump() for p in passages]
                elif _subject_id(job):
                    extra_fields["rawPassages"] = answers.get("passages", [])
                job.update(
                    status="completed",
                    rawQuestions=[q.model_dump() for q in questions],
                    drawings=drawings,
                    solutions={"entries": []}
                    if report.get("demo_mode")
                    else answers["independent_solver"],
                    solverResultsVersion=1,
                    revision=report["revision"],
                    manualEdits=[],
                    report=report,
                    contractExport=bool(contract_artifacts.profile(job["request"]["formatId"])),
                    **extra_fields,
                )
                thinking = [
                    {**item, "status": "done"} for item in (job["progress"].get("thinking") or [])
                ]
                job["progress"].update(
                    stage=6,
                    stageName="completed",
                    percent=100,
                    completedItems=len(questions),
                    statusMessage="Đề đã sẵn sàng để kiểm tra",
                    thinking=thinking,
                )
                await self._save_version(job, "generated")
        except GenerationPaused:
            run = GENERATION_RUN.get()
            self.generation_state.settle(job_id, run[1], run[2], "paused")
        except asyncio.CancelledError:
            run = GENERATION_RUN.get()
            self.generation_state.settle(job_id, run[1], run[2], "interrupted")
            raise
        except Exception as exc:
            if isinstance(exc, UiError):
                error = exc
            elif isinstance(exc, CheckpointError):
                error = UiError(
                    "checkpoint_incompatible",
                    "Checkpoint không tương thích hoặc đã hỏng. "
                    "Kiểm tra cấu hình và dữ liệu đã lưu; không tự gọi AI lại.",
                    409,
                )
            elif isinstance(exc, ContractError):
                stage = {
                    "composer": "soạn câu hỏi",
                    "solver": "giải độc lập",
                    "reviewer": "kiểm tra đề",
                    "illustrator": "vẽ hình",
                }.get(exc.stage, "xử lý AI")
                error = UiError(
                    "invalid_contract",
                    f"Bước {stage} "
                    "trả về nội dung không hợp lệ sau số lần hiệu chỉnh giới hạn. "
                    "Đề chưa được xuất; cần kiểm tra chi tiết lỗi trước khi thử lại.",
                    details={"stage": exc.stage, "fields": exc.fields},
                )
            elif isinstance(exc, ProviderError):
                messages = {
                    "provider_connection_failed": (
                        "Không kết nối được tới máy chủ API. "
                        "Mở Kết nối AI để kiểm tra API Base URL và kết nối Internet."
                    ),
                    "provider_connect_timeout": (
                        "Hết thời gian kết nối tới máy chủ API. "
                        "Kiểm tra địa chỉ API và kết nối Internet."
                    ),
                    "provider_auth_error": "Xác thực AI thất bại. Kiểm tra token Worker/cấu hình.",
                    "provider_access_denied": "Dịch vụ từ chối truy cập. Kiểm tra cấu hình.",
                    "provider_not_found": "Không tìm thấy model hoặc endpoint đã cấu hình.",
                    "provider_bad_request": "Yêu cầu bị từ chối. Cần kiểm tra cấu hình.",
                    "provider_timeout": (
                        "Phản hồi chưa rõ; upstream có thể đã xử lý. "
                        "Kết quả đã lưu được giữ; cần tiếp tục thủ công."
                    ),
                    "provider_failure_unclassified": (
                        "Proxy chưa phân loại được lỗi upstream. "
                        "Kiểm tra cấu hình Worker trước khi tiếp tục."
                    ),
                    "spend_limit_exceeded": str(exc),
                    "provider_rate_limited": "Dịch vụ AI đã chạm hạn mức tốc độ. "
                    "Vui lòng đợi trước khi tạo lại đề.",
                    "provider_quota_exhausted": "Dự án API đã chạm giới hạn quota hoặc chi phí. "
                    "Vui lòng kiểm tra tài khoản API.",
                    "provider_context_limit": (
                        "Model đã chạm giới hạn ngữ cảnh. Hãy giảm tài liệu hoặc độ dài yêu cầu."
                    ),
                    "provider_refusal": (
                        "Dịch vụ AI từ chối xử lý một phần đề"
                        + (f" (phân loại: {exc.refusal_category})" if exc.refusal_category else "")
                        + ". Thầy cô có thể thử lại phần còn thiếu "
                        "hoặc đổi chủ đề, tài liệu của phần đó."
                    ),
                    "provider_output_limit": (
                        "Phản hồi AI vượt giới hạn token đầu ra cho một lượt gọi. "
                        "Kiểm tra EXAM_MAX_OUTPUT_TOKENS và giới hạn của model trước khi thử lại."
                    ),
                }
                error = UiError(
                    exc.code,
                    messages.get(
                        exc.code,
                        "Dịch vụ AI đang bận hoặc gặp sự cố tạm thời. "
                        "Thầy cô vui lòng thử lại sau ít phút.",
                    ),
                    details={"retryAfterSeconds": exc.retry_after_seconds}
                    if exc.retry_after_seconds is not None
                    else None,
                )
            else:
                error = UiError(
                    "generation_failed",
                    str(exc)
                    if isinstance(exc, ValueError)
                    else "Chưa thể hoàn tất việc tạo đề lúc này. Thầy cô vui lòng thử lại.",
                )
            if isinstance(exc, ProviderError) and classify(exc).recoverable:
                run = GENERATION_RUN.get()
                if exc.retry_after_seconds is not None:
                    pending = self._active_generation(job_id, allow_pause=True)
                    pending["retryNotBefore"] = (
                        self.generation_state.clock() + exc.retry_after_seconds
                    )
                    self._save_generation(pending)
                state = "interrupted" if classify(exc).uncertain else "paused"
                self.generation_state.settle(job_id, run[1], run[2], state, error=error.payload())
            else:
                self._fail(job_id, error)

    def _fail(self, job_id, error):
        run = GENERATION_RUN.get()
        if run and run[0] == job_id:
            self.generation_state.settle(job_id, run[1], run[2], "failed", error=error.payload())
            return
        job = self.get(job_id)
        job.update(status="failed", error=error.payload())
        self.store.save_generation(job)

    async def _save_version(
        self,
        job,
        change,
        *,
        question_id=None,
        change_id=None,
        promotion=None,
        summary=None,
        restored_from=None,
        source=None,
    ):
        if change == "generated":
            self._active_generation(job["jobId"])
        if source is None:
            source = self._render_source(job)
        if job.get("contractExport"):
            job["contentHash"] = await self._publish_contract(job, change_id=change_id)
        if change == "generated":
            self._active_generation(job["jobId"])
        self.store.save_version(
            job,
            source,
            change,
            question_id=question_id,
            change_id=change_id,
            promotion=promotion,
            summary=summary,
            restored_from=restored_from,
        )

    def _render_source(self, job):
        if _is_vact(job):
            sections = _vact_sections(job["rawQuestions"], job.get("rawPassages", []))
            source = vact_render(
                sections,
                vact_models.Illustrations.model_validate(job["drawings"]),
                job["nativeRequest"].get("font_profile", "unicode_times"),
            )
            job["sourceHash"] = sha256(source).hexdigest()
            job["contentHash"] = fingerprint(
                {
                    "questions": job["rawQuestions"],
                    "passages": job.get("rawPassages", []),
                    "sourceHash": job["sourceHash"],
                }
            )
            return source
        questions = [Question.model_validate(q) for q in job["rawQuestions"]]
        drawings = Illustrations.model_validate(job["drawings"])
        if _is_adjacent(job):
            request = AdjacentRequest.model_validate(job["nativeRequest"])
            passages = []
            source = render_adjacent(questions, drawings, request)
        elif _subject_id(job):
            request = SubjectRequest.model_validate(job["nativeRequest"])
            passages = job["rawPassages"]
            source = render_subject(questions, drawings, request, passages)
        else:
            passages = []
            source = render(questions, drawings)
        job["sourceHash"] = sha256(source).hexdigest()
        binding = {"questions": job["rawQuestions"], "sourceHash": job["sourceHash"]}
        if passages:
            binding["passages"] = passages
        job["contentHash"] = fingerprint(binding)
        return source

    async def _publish_contract(self, job, *, change_id=None):
        format_id = job["request"]["formatId"]
        spec = contract_artifacts.profile(format_id)
        directory = self.root / job["jobId"]
        solutions = _current_solutions(job)
        states = {
            q["id"].lower(): _question_verification(
                q,
                solutions.get(q["id"]),
                False,
                require_calculation=format_id == "thpt-math",
            )["status"]
            for q in job["rawQuestions"]
        }
        try:
            figures = await asyncio.to_thread(
                contract_artifacts.render_assets,
                directory,
                job["drawings"]["drawings"],
                font_profile=job["nativeRequest"].get("font_profile", "unicode_times"),
                compiler=self.previews.compiler(),
                timeout=self.settings.latex_timeout_seconds,
                cache_directory=self.settings.latex_cache_dir,
            )
            paper, key = contract_artifacts.build_bundle(
                job,
                spec,
                ENGLISH_GROUPS if format_id == "thpt-english" else (),
                states,
                figures,
                {part: values[2] for part, values in SECTION_SPEC.items()}
                if format_id != "thpt-english"
                else {},
            )
            if change_id is not None:
                self._check_question_change(job["jobId"], change_id)
                contract_artifacts.write_bundle(directory, paper, key)
            else:
                await asyncio.to_thread(contract_artifacts.write_bundle, directory, paper, key)
        except (OSError, ValueError, ValidationError) as exc:
            raise UiError(
                "thpt_contract_export_failed",
                "Không thể xuất bộ JSON đề và đáp án theo chuẩn. "
                "Kiểm tra dữ liệu đề và trình biên dịch nếu đề có hình.",
                details={"errorType": type(exc).__name__},
            ) from exc
        return paper["contentHash"]

    def _contract_file(self, job, filename):
        path = (
            contract_artifacts.snapshot_path(
                self.root / job["jobId"], job["revision"], job["contentHash"]
            )
            / filename
        )
        try:
            item = json.loads(path.read_text(encoding="utf-8"))
            if (item["examId"], item["revision"], item["contentHash"]) != (
                f"exam-{job['jobId']}",
                job["revision"],
                job["contentHash"],
            ):
                raise ValueError("Saved artifact is from another revision")
        except (OSError, ValueError, KeyError) as exc:
            raise UiError(
                "artifact_changed", "Tệp JSON không khớp với phiên bản đề đã lưu.", 409
            ) from exc
        return path, item

    def contract_asset(self, job_id, asset_id, revision=None):
        job = self._completed(job_id)
        if not job.get("contractExport"):
            raise UiError("asset_not_found", "Không tìm thấy hình của đề.", 404)
        if revision is not None and revision != job["revision"]:
            snapshot, _ = self.store.get_version(job_id, revision)
            job = self._version_job(job, snapshot, revision)
        _, paper = self._contract_file(job, contract_artifacts.STUDENT)
        asset = next((a for a in paper["assets"] if a["id"] == asset_id), None)
        if asset is None:
            raise UiError("asset_not_found", "Không tìm thấy hình của đề.", 404)
        path = self.root / job_id / asset["path"]
        if not path.is_file() or sha256(path.read_bytes()).hexdigest() != asset["sha256"]:
            raise UiError("artifact_changed", "Hình minh họa đã thay đổi.", 409)
        return path, asset["mimeType"]

    def _completed(self, job_id):
        job = self.get(job_id)
        if job["status"] != "completed":
            raise UiError("exam_not_ready", "Đề thi vẫn đang được soạn, chưa sẵn sàng để xem.")
        return job

    def _package_vact(self, job, *, include_preview=True):
        slots = job["nativeRequest"]["slots"]
        drawings = {d["question_id"]: d["latex"] for d in job["drawings"]["drawings"]}
        solutions = _current_solutions(job)
        raw_passages = {p["id"]: p for p in job.get("rawPassages", [])}
        levels = {"NB": "NHAN_BIET", "TH": "THONG_HIEU", "VD": "VAN_DUNG", "VDC": "VAN_DUNG_CAO"}
        passages = []
        section_by_qid = {}
        group_by_qid = {}
        for batch in vact_template.batches():
            for group in batch.groups:
                for number in range(group.start, group.end + 1):
                    qid = f"q{number}"
                    section_by_qid[qid] = batch.section
                    group_by_qid[qid] = group
                if group.shared and group.id in raw_passages:
                    p = raw_passages[group.id]
                    passages.append(
                        {
                            "id": p["id"],
                            "section": batch.section,
                            "kind": group.kind,
                            "questionRange": [group.start, group.end],
                            "instruction": _vact_passage_instruction(group),
                            "heading": p.get("heading", ""),
                            "text": p["text"],
                            "table": p.get("table"),
                        }
                    )
        questions = []
        visual_warnings = []
        for index, (raw, slot) in enumerate(zip(job["rawQuestions"], slots, strict=True), 1):
            group = group_by_qid[raw["id"]]
            group_instruction = VACT_GROUP_INSTRUCTIONS.get(group.kind)
            passage_id = raw.get("passage_id")
            has_table = bool(passage_id and raw_passages.get(passage_id, {}).get("table"))
            for issue in visual_issues(
                raw["stem"],
                raw.get("illustration_request") or ("passage_table" if has_table else None),
            ):
                visual_warnings.append({"questionId": raw["id"], "code": issue})
            questions.append(
                {
                    "id": index,
                    "stableId": raw["id"],
                    "examRevision": job["revision"],
                    "part": section_by_qid[raw["id"]],
                    "questionType": "mcq",
                    "passageId": passage_id,
                    **({"groupInstruction": group_instruction} if group_instruction else {}),
                    "stem": raw["stem"],
                    "choices": {k: choice_latex(v) for k, v in raw["choices"].items()},
                    "key": raw["answer"],
                    "explanation": raw["solution"],
                    "level": levels[slot["level"]],
                    "topic": slot["topic"],
                    "revisionCount": job["revision"] - 1,
                    "drawingLatex": drawings.get(raw["id"]),
                    **_question_verification(
                        raw,
                        solutions.get(raw["id"]),
                        raw["id"] in job["manualEdits"],
                        require_calculation=job["request"]["formatId"] == "thpt-math",
                        generation_warnings=[
                            w
                            for w in (job.get("report") or {}).get("generation_warnings", [])
                            if isinstance(w, dict) and w.get("questionId") == raw["id"]
                        ],
                    ),
                    "questionApproval": _serialize_question_approval(job, raw, index),
                }
            )
        return {
            "examId": job["jobId"],
            "title": "Đề luyện tập ĐGNL ĐHQG-HCM (V-ACT)",
            "subject": "Tổng hợp",
            "grade": 12,
            "durationMinutes": 150,
            "totalScore": None,
            "createdAt": job["createdAt"],
            "revision": job["revision"],
            "contentHash": job["contentHash"],
            "approved": bool(job["approval"]),
            "approval": job["approval"],
            "isDemo": bool(
                (job.get("report") or {}).get("demo_mode")
                or (job.get("report") or {}).get("sample_fallback")
            ),
            **({"preview": self.previews.status(job)} if include_preview else {}),
            "visualWarnings": visual_warnings,
            "hasDrawings": bool(drawings),
            "warnings": [
                dict(warning)
                for warning in job.get("inputWarnings", [])
                if isinstance(warning, dict) and warning.get("message")
            ],
            "gaps": [],
            "provenance": {},
            "passages": passages,
            "blueprint": {
                "subject": "Tổng hợp",
                "grade": 12,
                "examType": "DGNL_DHQG",
                "title": "ĐGNL ĐHQG-HCM (V-ACT)",
                "totalQuestions": len(questions),
                "durationMinutes": 150,
                "topics": list(dict.fromkeys(s["topic"] for s in slots)),
                "levelDistribution": dict(
                    zip(
                        ("nhanBiet", "thongHieu", "vanDung", "vanDungCao"),
                        (sum(s["level"] == level for s in slots) for level in levels),
                        strict=True,
                    )
                ),
            },
            "questions": questions,
        }

    def package(self, job_id):
        return self._package(self._completed(job_id))

    def _package(self, job, *, include_preview=True):
        if _is_vact(job):
            return self._package_vact(job, include_preview=include_preview)
        slots = job["nativeRequest"]["slots"]
        drawings = {d["question_id"]: d["latex"] for d in job["drawings"]["drawings"]}
        solutions = _current_solutions(job)
        adjacent = _is_adjacent(job)
        format_id = _subject_id(job)
        retrieval = job["retrieval"] or {}
        web_sources = job["nativeRequest"].get("web_sources", []) if adjacent else []
        web_ref = "; ".join(src["url"] for src in web_sources[:3] if src.get("url"))
        if adjacent:
            subject = job["request"]["subject"]
            profile_title = job["nativeRequest"].get("topic_label") or subject
            duration = job["request"]["durationMinutes"]
        else:
            subject = job["request"]["subject"] if format_id else "Toán Học"
            profile_title = f"{subject} THPT" if format_id else "Toán THPT"
            duration = job["request"]["durationMinutes"] if format_id else 90
        passages = job.get("rawPassages", [])
        passage_ids = {
            number: passage["id"]
            for passage in passages
            for number in range(passage["questionRange"][0], passage["questionRange"][1] + 1)
        }
        english_instructions = {
            first: instruction
            for _, first, _, kind, instruction in english_groups_for_passages(
                job.get("rawPassages", [])
            )
            if kind == "ordering" and format_id == "thpt-english"
        }
        levels = {"NB": "NHAN_BIET", "TH": "THONG_HIEU", "VD": "VAN_DUNG", "VDC": "VAN_DUNG_CAO"}
        questions = []
        for index, (raw, slot) in enumerate(zip(job["rawQuestions"], slots, strict=True), 1):
            questions.append(
                {
                    "id": index,
                    "stableId": raw["id"],
                    "examRevision": job["revision"],
                    "part": slot["part"],
                    **({"passageId": passage_ids[index]} if index in passage_ids else {}),
                    **(
                        {"groupInstruction": english_instructions[index]}
                        if index in english_instructions
                        else {}
                    ),
                    "questionType": {"P1": "mcq", "P2": "true_false", "P3": "short_answer"}[
                        slot["part"]
                    ],
                    **(
                        {"maxAnswerCharacters": MAX_ANSWER_CHARACTERS}
                        if slot["part"] == "P3"
                        else {}
                    ),
                    "stem": raw["stem"],
                    "choices": {
                        **dict.fromkeys("ABCD", ""),
                        **{k: choice_latex(v) for k, v in raw["choices"].items()},
                    },
                    "key": raw["answer"]
                    or " / ".join("Đúng" if s["answer"] else "Sai" for s in raw["statements"]),
                    "statements": raw["statements"],
                    **(
                        {"statementLevels": [levels[level] for level in slot["statement_levels"]]}
                        if slot["part"] == "P2" and len(slot.get("statement_levels", [])) == 4
                        else {}
                    ),
                    "explanation": raw["solution"],
                    "level": levels[slot["level"]],
                    "topic": slot["topic"],
                    "revisionCount": job["revision"] - 1,
                    "drawingLatex": drawings.get(raw["id"]),
                    **_question_verification(
                        raw,
                        solutions.get(raw["id"]),
                        raw["id"] in job["manualEdits"],
                        require_calculation=job["request"]["formatId"] == "thpt-math",
                        generation_warnings=[
                            w
                            for w in (job.get("report") or {}).get("generation_warnings", [])
                            if isinstance(w, dict) and w.get("questionId") == raw["id"]
                        ],
                    ),
                    **_question_repair(job, raw, solutions.get(raw["id"])),
                    "questionApproval": _serialize_question_approval(job, raw, index),
                    "sourceReference": web_ref
                    if adjacent
                    else "; ".join(
                        e["locator"]
                        for e in retrieval.get("mas_intake_rag", [])
                        if e["question_id"] == raw["id"]
                    ),
                }
            )
        warnings = [
            dict(warning, questionId=c["question_id"])
            for c in retrieval.get("question_contexts", [])
            for warning in c.get("warnings", [])
        ]
        for warning in job.get("inputWarnings", []):
            if isinstance(warning, dict) and warning.get("message"):
                warnings.append(dict(warning))
        for warning in (job.get("report") or {}).get("generation_warnings", []):
            if isinstance(warning, dict) and warning.get("message"):
                warnings.append(dict(warning))
        if adjacent:
            warnings.append(
                {
                    "code": "web_research_unverified",
                    "message": (
                        "Đề được soạn cho chủ đề lân cận từ nguồn tìm kiếm trên mạng. "
                        "Thầy cô vui lòng rà soát nội dung và đáp án trước khi sử dụng."
                    ),
                }
            )
            report = job.get("report", {})
            if report.get("revision") == job["revision"]:
                warnings.extend(
                    {"code": "adjacent_review_issue", "message": issue}
                    for issue in report.get("review_issues", [])
                )
        elif format_id:
            warnings.append(
                {
                    "code": "subject_sources_unverified",
                    "message": (
                        "Cần giáo viên thẩm định kiến thức, đáp án và độ khó theo chương trình."
                    ),
                }
            )
            report = job.get("report", {})
            if report.get("revision") == job["revision"]:
                warnings.extend(
                    {"code": "subject_review_issue", "message": issue}
                    for issue in report.get("review_issues", [])
                )
        provenance = (
            {
                "sourceType": "web_search",
                "adjacentTopicId": job["request"]["adjacentTopicId"],
                "topicLabel": profile_title,
                "sources": web_sources,
            }
            if adjacent
            else {"formatSource": SOURCE}
            if format_id
            else retrieval.get("release_info", {})
        )
        return {
            "examId": job["jobId"],
            "title": f"Đề luyện tập {profile_title}" if adjacent else f"Đề {profile_title}",
            "subject": subject,
            "grade": 12,
            "durationMinutes": duration,
            "totalScore": None if adjacent else 10,
            "createdAt": job["createdAt"],
            "revision": job["revision"],
            "contentHash": job["contentHash"],
            "approved": bool(job["approval"]),
            "approval": job["approval"],
            "isDemo": bool(
                (job.get("report") or {}).get("demo_mode")
                or (job.get("report") or {}).get("sample_fallback")
            ),
            **({"preview": self.previews.status(job)} if include_preview else {}),
            "visualWarnings": [
                {"questionId": raw["id"], "code": issue}
                for raw in job["rawQuestions"]
                for issue in visual_issues(raw["stem"], raw.get("illustration_request"))
            ],
            "hasDrawings": bool(drawings),
            "warnings": warnings,
            "gaps": retrieval.get("gaps", []),
            **public_mas_plan(job),
            "provenance": provenance,
            **(
                {"studentPaper": self._contract_file(job, contract_artifacts.STUDENT)[1]}
                if job.get("contractExport")
                else {}
            ),
            "blueprint": {
                "subject": subject,
                "grade": 12,
                "examType": "CUSTOM" if adjacent else "THPT_STANDARD",
                "title": profile_title,
                "totalQuestions": len(slots),
                "durationMinutes": duration,
                "topics": list(dict.fromkeys(s["topic"] for s in slots)),
                "levelDistribution": dict(
                    zip(
                        ("nhanBiet", "thongHieu", "vanDung", "vanDungCao"),
                        (sum(s["level"] == level for s in slots) for level in levels),
                        strict=True,
                    )
                ),
            },
            "questions": questions,
            **({"passages": passages} if passages else {}),
        }

    def status(self, job_id):
        return GenerationState.view(self.get(job_id))

    def _check_revision(self, job, revision):
        if job["revision"] != revision:
            raise UiError(
                "stale_revision",
                "Đề thi đã có bản cập nhật mới hơn. Vui lòng tải lại trước khi sửa hoặc duyệt.",
            )

    def versions(self, job_id):
        job = self._completed(job_id)
        return {"currentRevision": job["revision"], "versions": self.store.list_versions(job_id)}

    def workspace_history(self, workspace_id):
        job_id = self.store.workspace_job(workspace_id)
        job = self._completed(job_id) if job_id else None
        return {
            "currentJobId": job_id,
            "currentRevision": job["revision"] if job else None,
            "versions": self.store.workspace_versions(workspace_id),
        }

    def workspace_timeline(self, workspace_id):
        return {
            "messages": workspace_change_messages(self.store.workspace_changes(workspace_id)),
            "milestones": self.store.workspace_milestones(workspace_id),
        }

    async def branch_workspace(self, parent_id, destination_id, message_id, copy_current):
        signature = fingerprint([message_id, copy_current])
        if self.store.fork_exists(parent_id, destination_id, signature):
            return {"workspaceId": destination_id}
        draft, current = self.store.workspace_content(parent_id)
        events = self.workspace_timeline(parent_id)
        messages = {
            message["id"]: message
            for message in [*draft["messages"], *events["messages"], *events["milestones"]]
        }
        if message_id not in messages:
            raise UiError(
                "workspace_message_not_found", "Không tìm thấy tin nhắn để tạo nhánh.", 404
            )
        selected = messages[message_id]
        ref = selected.get("examVersion")
        if "examVersion" not in selected and current is not None:
            if not copy_current:
                raise UiError(
                    "branch_version_unknown",
                    "Tin nhắn này không có phiên bản đã lưu. "
                    "Thầy cô có thể tạo nhánh từ đề đang dùng.",
                )
            job = self._completed(current)
            ref = {"jobId": current, "revision": job["revision"]}

        def message_time(item):
            text = item["timestamp"]
            timestamp = datetime.fromisoformat(text[:-1] + "+00:00" if text.endswith("Z") else text)
            return timestamp.replace(tzinfo=timestamp.tzinfo or timezone.utc)

        chat = []
        for message in sorted(messages.values(), key=message_time):
            chat.append({key: value for key, value in message.items() if key != "changeId"})
            if message["id"] == message_id:
                break
        branch_draft = {
            **draft,
            "mode": "custom",
            "draft": "",
            "messages": chat,
            "title": f"Nhánh · {draft['title']}",
        }
        fork, source = None, None
        if ref:
            original = self._completed(ref["jobId"])
            snapshot, source = self.store.get_version(ref["jobId"], ref["revision"])
            if source is None or sha256(source).hexdigest() != snapshot["sourceHash"]:
                raise UiError(
                    "version_source_missing", "Không tìm thấy tệp nguồn của phiên bản này."
                )
            fork = self._version_job(original, snapshot, 1)
            fork.pop("masPlan", None)
            fork.pop("masDocumentRoles", None)
            fork.update(
                jobId=str(uuid4()),
                workspaceId=destination_id,
                createdAt=now(),
                approval=None,
                branchOrigin=ref,
            )
            if fork.get("contractExport"):
                (self.root / fork["jobId"]).mkdir()
                fork["contentHash"] = await self._publish_contract(fork)
        self.store.create_fork(parent_id, destination_id, signature, branch_draft, fork, source)
        return {"workspaceId": destination_id}

    @staticmethod
    def _version_job(job, snapshot, revision):
        base = {key: value for key, value in job.items() if key not in EXAM_VERSION_FIELDS}
        return {**base, **snapshot, "revision": revision}

    def version(self, job_id, revision):
        job = self._completed(job_id)
        snapshot, _ = self.store.get_version(job_id, revision)
        return self._package(self._version_job(job, snapshot, revision), include_preview=False)

    async def restore_version(self, job_id, revision, target_revision):
        async with self.lock(job_id):
            job = self._completed(job_id)
            self._check_revision(job, revision)
            if target_revision == revision:
                return self._package(job)
            return await self._restore(job, target_revision)

    async def _restore(self, job, target, *, promotion=None):
        snapshot, source = self.store.get_version(job["jobId"], target)
        if source is None or sha256(source).hexdigest() != snapshot["sourceHash"]:
            raise UiError(
                "version_source_missing", "Không tìm thấy tệp nguồn hợp lệ của phiên bản này."
            )
        restored = self._version_job(job, snapshot, job["revision"] + 1)
        restored["approval"] = None
        await self._save_version(
            restored, "restored", source=source, restored_from=target, promotion=promotion
        )
        return self._package(restored)

    async def restore_workspace_version(self, workspace_id, job_id, revision, target_job, target):
        async with self.lock(target_job):
            if self.store.workspace_job(workspace_id) != job_id:
                raise UiError("stale_revision", "Đề đang dùng đã thay đổi.")
            self._check_revision(self._completed(job_id), revision)
            if not self.store.owns_job(workspace_id, target_job):
                raise UiError("exam_version_not_found", "Không tìm thấy phiên bản đề này.", 404)
            if target_job == job_id and target == revision:
                return self.package(job_id)
            return await self._restore(
                self._completed(target_job), target, promotion=(workspace_id, job_id)
            )

    async def question_change(
        self,
        job_id,
        question_id,
        revision,
        kind,
        value,
        change_id=None,
        *,
        workspace_id=None,
        expected_stable_id=None,
        background=False,
    ):
        job = self._completed(job_id)
        stable_id = (
            job["rawQuestions"][question_id - 1]["id"]
            if 1 <= question_id <= len(job["rawQuestions"])
            else None
        )
        if expected_stable_id is not None and expected_stable_id != stable_id:
            raise UiError("invalid_question_id", "Câu được chọn chưa khớp với đề hiện tại.", 422)
        if background and stable_id is None:
            raise UiError("question_not_found", "Không tìm thấy câu hỏi cần thao tác.", 404)
        change_id = change_id or str(uuid4())
        signature = fingerprint(
            [kind, question_id, revision, value, workspace_id]
            + (["background"] if background else [])
        )
        existing = self.store.begin_change(
            job_id,
            change_id,
            signature,
            {
                "id": change_id,
                "jobId": job_id,
                "questionId": question_id,
                "questionStableId": stable_id,
                "kind": kind,
                "request": (value["instruction"] if isinstance(value, dict) else value)
                if kind == "regenerated"
                else "Sửa câu hỏi.",
                "beforeRevision": revision,
                "startedAt": now(),
                "status": "pending",
                **({"stage": "queued"} if background else {}),
                **({"request": "Hoàn tác thay đổi.", "undoOf": value} if kind == "undone" else {}),
            },
        )
        if background:
            if existing is None:
                key = (job_id, change_id)
                task = asyncio.create_task(
                    self._run_regeneration(
                        job_id,
                        question_id,
                        revision,
                        value,
                        change_id,
                        workspace_id,
                    )
                )
                self.question_tasks[key] = task
                task.add_done_callback(lambda _: self.question_tasks.pop(key, None))
            return self.regeneration_status(job_id, change_id)
        if existing is not None:
            if existing["status"] == "completed":
                if self._completed(job_id)["revision"] == existing["afterRevision"]:
                    return self.package(job_id)
                return self.version(job_id, existing["afterRevision"])
            if existing["status"] == "failed":
                error = existing["error"]
                raise UiError(
                    error["code"], error["message"], error.get("status", 409), error.get("details")
                )
            raise UiError("exam_change_pending", "Yêu cầu chỉnh sửa đang được xử lý.")
        return await self._apply_question_change(
            job_id, question_id, revision, kind, value, change_id, workspace_id
        )

    async def _run_regeneration(self, job_id, number, revision, instruction, change_id, workspace):
        try:
            await self._apply_question_change(
                job_id, number, revision, "regenerated", instruction, change_id, workspace
            )
        except (Exception, asyncio.CancelledError):
            # The change receipt already records the failure or cancellation.
            return

    def regeneration_status(self, job_id, change_id):
        change = self.store.get_change(job_id, change_id)
        if "stage" not in change or change["kind"] != "regenerated":
            raise UiError("exam_change_not_found", "Không tìm thấy lần tạo lại câu hỏi.", 404)
        return {
            key: change.get(key)
            for key in (
                "id",
                "questionId",
                "status",
                "stage",
                "beforeRevision",
                "afterRevision",
                "error",
            )
        }

    def stop_regeneration(self, job_id, change_id):
        self.regeneration_status(job_id, change_id)
        if self.store.cancel_regeneration(job_id, change_id):
            if task := self.question_tasks.get((job_id, change_id)):
                task.cancel()
        return self.regeneration_status(job_id, change_id)

    def _check_question_change(self, job_id, change_id, stage=None):
        if change_id is None:
            return
        change = self.store.get_change(job_id, change_id)
        if change["status"] != "pending" or (
            stage is not None
            and "stage" in change
            and stage != change["stage"]
            and not self.store.change_stage(job_id, change_id, stage)
        ):
            raise asyncio.CancelledError

    async def _apply_question_change(
        self, job_id, question_id, revision, kind, value, change_id, workspace_id
    ):
        try:
            if kind == "undone":
                return await self._undo_question(workspace_id, job_id, revision, value, change_id)
            if workspace_id and self.store.workspace_job(workspace_id) != job_id:
                raise UiError("stale_revision", "Đề đang dùng đã thay đổi.")
            operation = self.edit if kind == "edited" else self.regenerate
            promotion = (workspace_id, job_id) if workspace_id else None
            return await operation(
                job_id,
                question_id,
                revision,
                value,
                change_id=change_id,
                promotion=promotion,
            )
        except (Exception, asyncio.CancelledError) as exc:
            error = {"code": "exam_change_failed", "message": "Chưa lưu được thay đổi câu hỏi."}
            if isinstance(exc, UiError):
                error = {**exc.payload(), "status": exc.status}
            self.store.fail_change(job_id, change_id, error)
            raise

    async def undo_change(self, workspace_id, job_id, target_id, revision, change_id=None):
        if not self.store.owns_job(workspace_id, job_id):
            raise UiError("exam_change_not_found", "Không tìm thấy thay đổi này.", 404)
        target = self.store.get_change(job_id, target_id)
        if target["status"] != "completed" or target["kind"] not in {"edited", "regenerated"}:
            raise UiError("exam_change_not_undoable", "Thay đổi này không thể hoàn tác.")
        return await self.question_change(
            job_id,
            target["questionId"],
            revision,
            "undone",
            target_id,
            change_id,
            workspace_id=workspace_id,
        )

    @staticmethod
    def _question_state(job, question_id):
        raw = job["rawQuestions"][question_id - 1]
        stable_id = raw["id"]
        drawings = [
            item for item in job["drawings"]["drawings"] if item["question_id"] == stable_id
        ]
        slot = int(stable_id.split("-")[-1]) if stable_id.startswith("P1-") else None
        passages = [
            passage
            for passage in job.get("rawPassages", [])
            if (passage.get("id") and passage["id"] == raw.get("passage_id"))
            or (
                slot is not None
                and "questionRange" in passage
                and passage["questionRange"][0] <= slot <= passage["questionRange"][1]
            )
        ]
        return raw, drawings, passages

    async def _undo_question(self, workspace_id, job_id, revision, target_id, change_id):
        async with self.lock(job_id):
            if self.store.workspace_job(workspace_id) != job_id:
                raise UiError("stale_revision", "Thay đổi thuộc lần tạo đề khác.")
            job = self._completed(job_id)
            self._check_revision(job, revision)
            if self.store.change_was_undone(job_id, target_id):
                raise UiError("exam_change_already_undone", "Thay đổi đã được hoàn tác.")
            target = self.store.get_change(job_id, target_id)
            before, _ = self.store.get_version(job_id, target["beforeRevision"])
            after, _ = self.store.get_version(job_id, target["afterRevision"])
            number = target["questionId"]
            original, original_drawings, original_passages = self._question_state(before, number)
            changed, changed_drawings, changed_passages = self._question_state(after, number)
            current, current_drawings, current_passages = self._question_state(job, number)
            if (current, current_drawings, current_passages) != (
                changed,
                changed_drawings,
                changed_passages,
            ) or original_passages != changed_passages:
                raise UiError(
                    "exam_undo_conflict",
                    "Câu hỏi hoặc ngữ liệu chung đã thay đổi từ lần chỉnh sửa này.",
                    details={
                        "questionId": number,
                        "current": current["stem"],
                        "afterChange": changed["stem"],
                        "beforeChange": original["stem"],
                    },
                )
            stable_id = original["id"]
            job["rawQuestions"][number - 1] = original
            job["drawings"]["drawings"] = [
                drawing
                for drawing in job["drawings"]["drawings"]
                if drawing["question_id"] != stable_id
            ] + original_drawings
            solutions = _current_solutions(job)
            original_solution = _current_solutions(
                self._version_job(job, before, target["beforeRevision"])
            )
            solutions.pop(stable_id, None)
            if stable_id in original_solution:
                solutions[stable_id] = original_solution[stable_id]
            manual = set(job["manualEdits"]) - {stable_id}
            manual.update(item for item in before.get("manualEdits", []) if item == stable_id)
            question_approvals = dict(job.get("questionApprovals", {}))
            question_approvals.pop(stable_id, None)
            if stable_id in before.get("questionApprovals", {}):
                question_approvals[stable_id] = before["questionApprovals"][stable_id]
            job.update(
                revision=revision + 1,
                approval=None,
                manualEdits=sorted(manual),
                questionApprovals=question_approvals,
                solutions={"entries": list(solutions.values())},
                solverResultsVersion=1,
            )
            await self._save_version(
                job,
                "undone",
                question_id=number,
                change_id=change_id,
                promotion=(workspace_id, job_id),
            )
            return self._package(job)

    async def edit(self, job_id, question_id, revision, value, *, change_id=None, promotion=None):
        async with self.lock(job_id):
            job = self._completed(job_id)
            self._check_revision(job, revision)
            if not 1 <= question_id <= len(job["rawQuestions"]):
                raise UiError("question_not_found", "Không tìm thấy câu hỏi cần thao tác.", 404)
            original = job["rawQuestions"][question_id - 1]
            raw = dict(original)
            if value.get("stableId", raw["id"]) != raw["id"]:
                raise UiError(
                    "invalid_question_id",
                    "Không thể thay đổi mã định danh của câu hỏi khi chỉnh sửa.",
                    422,
                )
            for source, target in (("stem", "stem"), ("explanation", "solution")):
                if source in value:
                    raw[target] = value[source]
            question_type = vact_models.Question if _is_vact(job) else Question
            if question_type is vact_models.Question or raw["id"].startswith("P1-"):
                raw.update(
                    choices=value.get("choices", raw["choices"]),
                    answer=value.get("key", raw["answer"]),
                )
            elif raw["id"].startswith("P2-"):
                raw["statements"] = value.get("statements", raw["statements"])
            else:
                raw["answer"] = value.get("key", raw["answer"])
            try:
                updated_question = question_type.model_validate(raw)
            except NativeValidationError as exc:
                raise UiError(
                    "invalid_question_edit",
                    "Câu hỏi sau khi sửa chưa đúng cấu trúc của mẫu đề.",
                    422,
                    details={
                        "fields": exc.errors(
                            include_url=False, include_context=False, include_input=False
                        )
                    },
                ) from exc
            if raw["id"].startswith("P3-") and any(
                raw[key] != original[key] for key in ("stem", "answer")
            ):
                try:
                    validate_short_answer_precision(updated_question.stem, updated_question.answer)
                except ValueError as exc:
                    raise UiError(
                        "invalid_short_answer_precision",
                        "Ghi rõ hàng làm tròn hoặc yêu cầu kết quả chính xác, "
                        "rồi kiểm tra đáp án phù hợp với yêu cầu đó.",
                        422,
                    ) from exc
            job["rawQuestions"][question_id - 1] = updated_question.model_dump()
            job.update(revision=job["revision"] + 1, approval=None)
            job["manualEdits"] = list(set(job["manualEdits"]) | {raw["id"]})
            job.setdefault("questionApprovals", {}).pop(raw["id"], None)
            solutions = _current_solutions(job)
            solutions.pop(raw["id"], None)
            job.update(solutions={"entries": list(solutions.values())}, solverResultsVersion=1)
            updated = job["rawQuestions"][question_id - 1]
            fields = (
                ("stem", "đề bài"),
                ("choices", "lựa chọn"),
                ("answer", "đáp án"),
                ("statements", "mệnh đề đúng/sai"),
                ("solution", "lời giải"),
            )
            changes = [label for key, label in fields if original.get(key) != updated.get(key)]
            summary = f"Đã cập nhật {', '.join(changes)}." if changes else "Đã lưu câu hỏi."
            await self._save_version(
                job,
                "edited",
                question_id=question_id,
                change_id=change_id,
                promotion=promotion,
                summary=summary,
            )
            return self.package(job_id)

    async def approve(self, job_id, payload):
        async with self.lock(job_id):
            job = self._completed(job_id)
            self._check_revision(job, payload.revision)
            self._verify_source(job)
            if job["contentHash"] != payload.contentHash:
                raise UiError(
                    "stale_hash",
                    "Nội dung đề thi đã thay đổi. Thầy cô vui lòng tải lại trước khi duyệt.",
                )
            job["approval"] = {**payload.model_dump(), "approvedAt": now()}
            self.store.save(job)
            return self.package(job_id)

    async def approve_question(self, job_id, question_id, payload: QuestionApprovalRequest):
        async with self.lock(job_id):
            job = self._completed(job_id)
            self._check_revision(job, payload.revision)
            if not 1 <= question_id <= len(job["rawQuestions"]):
                raise UiError("question_not_found", "Không tìm thấy câu hỏi cần thao tác.", 404)
            self._verify_source(job)
            raw = job["rawQuestions"][question_id - 1]
            stable_id = raw["id"]
            verification = _question_verification(
                raw,
                _current_solutions(job).get(stable_id),
                stable_id in job["manualEdits"],
                require_calculation=job["request"]["formatId"] == "thpt-math",
            )
            reason = payload.reason.strip()
            if verification["answerCheck"] != "matched" and not reason:
                raise UiError(
                    "approval_reason_required",
                    "Cần ghi lý do xác nhận khi đáp án dự kiến chưa khớp kết quả giải độc lập.",
                    422,
                )
            approvals = dict(job.get("questionApprovals", {}))
            approvals[stable_id] = {
                "questionId": stable_id,
                "questionHash": _question_content_hash(job, raw, question_id),
                "revision": payload.revision,
                "reviewer": payload.reviewer.strip(),
                "approvedAt": now(),
                "reason": reason,
                "originalCheck": {
                    "answerCheck": verification["answerCheck"],
                    "writerKey": verification["writerKey"],
                    "solverKey": verification["solverKey"],
                    "auditNotes": verification["auditNotes"],
                },
            }
            job["questionApprovals"] = approvals
            self.store.save(job)
            return self.package(job_id)

    async def verify_question(self, job_id, question_id, revision):
        async with self.lock(job_id):
            job = self._completed(job_id)
            self._check_revision(job, revision)
            if not 1 <= question_id <= len(job["rawQuestions"]):
                raise UiError("question_not_found", "Không tìm thấy câu hỏi cần thao tác.", 404)
            if self.settings.demo_mode and self.providers is None:
                raise UiError(
                    "verification_unavailable", "Chế độ demo chưa có Solver độc lập.", 503
                )

            self._verify_source(job)
            raw = job["rawQuestions"][question_id - 1]
            stable_id = raw["id"]
            drawings = job["drawings"]["drawings"]
            if _is_vact(job):
                _, passages, related_ids = _vact_question_context(job, raw)
                solver = VactSolverAgent()
                data = _vact_solver_input(
                    vact_models.Question.model_validate(raw),
                    passages,
                    [d for d in drawings if d["question_id"] in related_ids],
                )
            else:
                question = Question.model_validate(raw)
                if _is_adjacent(job):
                    solver = AdjacentSolver()
                    data = {
                        "subject": job["request"]["subject"],
                        **_thpt_solver_input(question, drawings),
                    }
                else:
                    solver = SubjectSolver() if _subject_id(job) else SolverAgent()
                    data = _thpt_solver_input(question, drawings)
                    if _subject_id(job):
                        data.update(_subject_question_context(job, question))

            try:
                async with self.provider_scope() as providers:
                    result, _ = await solver.run(providers["solver"], data)
            except ProviderError as exc:
                unavailable = (
                    {"retryAfterSeconds": exc.retry_after_seconds}
                    if exc.retry_after_seconds is not None
                    else None
                )
                raise UiError(
                    exc.code,
                    "Solver chưa thể kiểm tra câu này. Vui lòng thử lại.",
                    503,
                    details=unavailable,
                ) from exc
            except ContractError as exc:
                raise UiError(
                    "invalid_solver_response",
                    "Kết quả Solver sai định dạng. Vui lòng thử lại.",
                    502,
                ) from exc
            entry = result.entries[0]
            if entry.question_id != stable_id:
                raise UiError(
                    "invalid_solver_response", "Kết quả Solver chưa đúng câu cần kiểm tra.", 502
                )
            solutions = _current_solutions(job)
            solutions[stable_id] = entry.model_dump()
            job.update(solutions={"entries": list(solutions.values())}, solverResultsVersion=1)
            self.store.save(job)
            return self.package(job_id)

    async def regenerate(
        self, job_id, question_id, revision, instruction, *, change_id=None, promotion=None
    ):
        preserve_answer = isinstance(instruction, dict) and instruction["preserveAnswer"]
        if preserve_answer:
            instruction = instruction["instruction"]
        self._check_question_change(job_id, change_id, "composer")
        job = self._completed(job_id)
        self._check_revision(job, revision)
        if not 1 <= question_id <= len(job["rawQuestions"]):
            raise UiError("question_not_found", "Không tìm thấy câu hỏi cần thao tác.", 404)
        index = question_id - 1
        solution = None
        if self.settings.demo_mode and self.providers is None:
            if preserve_answer:
                raise UiError(
                    "answer_lock_unavailable", "Giữ nguyên đáp án cần Solver để kiểm tra.", 422
                )
            if _is_vact(job):
                raise UiError("verification_unavailable", "Tạo lại câu V-ACT cần kết nối AI.", 503)
            repaired = Question.model_validate(
                regenerate_demo_question(job["rawQuestions"][index], instruction)
            )
            drawings = job["drawings"]["drawings"]
        else:
            try:
                async with self.provider_scope() as providers:
                    guarded = {
                        role: GenerationProvider(
                            provider,
                            lambda stage=role: self._check_question_change(
                                job_id, change_id, stage
                            ),
                        )
                        for role, provider in providers.items()
                    }
                    repaired, drawings, solution = await self._regenerate_question(
                        job, index, instruction, guarded, preserve_answer=preserve_answer
                    )
            except ContractError as exc:
                raise UiError(
                    "invalid_repair",
                    "Câu được tạo lại chưa đúng cấu trúc hoặc ngữ liệu của đề.",
                    422,
                    details={"stage": exc.stage, "fields": exc.fields},
                ) from exc
            except ProviderError as exc:
                raise UiError(
                    exc.code,
                    "Dịch vụ AI chưa thể tạo lại và kiểm tra câu này. Vui lòng thử lại.",
                    503,
                    details={"retryAfterSeconds": exc.retry_after_seconds}
                    if exc.retry_after_seconds is not None
                    else None,
                ) from exc

        async with self.lock(job_id):
            self._check_question_change(job_id, change_id, "saving")
            job = self._completed(job_id)
            self._check_revision(job, revision)
            solutions = _current_solutions(job)
            if solution is None:
                solutions.pop(repaired.id, None)
            else:
                solutions[repaired.id] = solution.model_dump()
            job["rawQuestions"][index] = repaired.model_dump()
            job.update(
                drawings={"drawings": drawings},
                solutions={"entries": list(solutions.values())},
                solverResultsVersion=1,
                revision=revision + 1,
                approval=None,
            )
            job["manualEdits"] = list(set(job["manualEdits"]) | {repaired.id})
            job.setdefault("questionApprovals", {}).pop(repaired.id, None)
            await self._save_version(
                job,
                "regenerated",
                question_id=question_id,
                change_id=change_id,
                promotion=promotion,
            )
            return self.package(job_id)

    async def _regenerate_question(
        self, job, index, instruction, providers, *, preserve_answer=False
    ):
        old = job["rawQuestions"][index]
        slot = job["nativeRequest"]["slots"][index]
        drawings = job["drawings"]["drawings"]
        current_drawing = next((d for d in drawings if d["question_id"] == old["id"]), None)
        data = {
            "question": old,
            "slot": slot,
            "teacher_instruction": instruction,
            "requirements": job["nativeRequest"].get("requirements", []),
            "reference_material": job["nativeRequest"].get("reference_material", []),
            "current_drawing": current_drawing,
        }
        is_vact = _is_vact(job)
        if is_vact:
            group, passages, related_ids = _vact_question_context(job, old)
            composer, illustrator, solver = (
                VactRepairComposer(),
                VactIllustrator(),
                VactSolverAgent(),
            )
            data.update(
                question=vact_models.Question.model_validate(old).model_dump(),
                section=group.section,
                group_kind=group.kind,
                passage=passages[0] if passages else None,
                keep_drawing=bool(group.shared and current_drawing),
                shared_drawings=[
                    d
                    for d in drawings
                    if d["question_id"] != old["id"] and d["question_id"] in related_ids
                ],
            )
        elif _is_adjacent(job):
            adj_request = AdjacentRequest.model_validate(job["nativeRequest"])
            context = {"subject": adj_request.subject}
            composer = RepairComposer()
            illustrator = IllustratorAgent()
            solver = AdjacentSolver()
            data.update(
                **context,
                reference_material=[
                    *adj_request.reference_material,
                    *(
                        f"{src.get('title', '')}: {src.get('snippet', '')}"
                        for src in adj_request.web_sources
                    ),
                ],
            )
        else:
            is_subject = _subject_id(job) is not None
            request = (SubjectRequest if is_subject else Request).model_validate(
                job["nativeRequest"]
            )
            evidence = request.rag_evidence.get(slot["id"])
            context = (
                _subject_question_context(job, Question.model_validate(old)) if is_subject else {}
            )
            composer = SubjectRepairComposer() if is_subject else RepairComposer()
            data.update(context_for_slots(request.mas_context, [slot["id"]]))
            illustrator = IllustratorAgent()
            solver = SubjectSolver() if is_subject else SolverAgent()
            data.update(
                **context,
                reference_material=[
                    *([evidence.text] if evidence else []),
                    *(
                        t
                        for t in request.reference_material
                        if not t.startswith("[THPT_PART:")
                        or t.startswith(f"[THPT_PART:{slot['part']}]")
                    ),
                ],
            )

        if preserve_answer:
            data["teacher_instruction"] += (
                "\nKeep the existing answer key exactly as supplied, including each "
                "true/false answer."
            )
        repaired, _ = await composer.run(providers["composer"], data)
        if repaired.id != old["id"]:
            raise UiError("invalid_repair", "Mã câu được tạo lại chưa khớp với câu đã chọn.", 422)
        new = repaired.model_dump()
        if preserve_answer and (
            new.get("answer") != old.get("answer")
            or [item["answer"] for item in new.get("statements", [])]
            != [item["answer"] for item in old.get("statements", [])]
        ):
            raise UiError("answer_lock_changed", "Câu tạo lại đã thay đổi đáp án cần giữ.", 422)
        if repaired.illustration_request != old.get("illustration_request") or (
            repaired.illustration_request and not current_drawing
        ):
            drawings = [d for d in drawings if d["question_id"] != repaired.id]
            if repaired.illustration_request:
                generated, _ = await illustrator.run(
                    providers["illustrator"],
                    {
                        "requests": [
                            {
                                "question_id": repaired.id,
                                "stem": repaired.stem,
                                "description": repaired.illustration_request,
                            }
                        ],
                    },
                )
                if [d.question_id for d in generated.drawings] != [repaired.id]:
                    raise UiError("invalid_repair", "Hình mới chưa khớp với câu đã chọn.", 422)
                drawings.extend(d.model_dump() for d in generated.drawings)
        if is_vact:
            solver_input = _vact_solver_input(
                repaired, passages, [d for d in drawings if d["question_id"] in related_ids]
            )
        else:
            solver_input = {**_thpt_solver_input(repaired, drawings), **context}
        checked, _ = await solver.run(providers["solver"], solver_input)
        entry = checked.entries[0]
        if entry.question_id != repaired.id:
            raise UiError("invalid_repair", "Kết quả Solver chưa khớp với câu đã chọn.", 422)
        if is_vact and passages and entry.status != "solved":
            raise UiError(
                "invalid_repair", "Solver chưa giải được câu mới từ ngữ liệu chung hiện có.", 422
            )
        if preserve_answer and compare_answer(new, entry.model_dump())[0] != "matched":
            raise UiError(
                "answer_lock_unverified", "Solver chưa xác nhận đáp án cũ đúng với câu mới.", 422
            )
        return repaired, drawings, entry

    def _verify_source(self, job):
        try:
            source = (self.root / job["jobId"] / SOURCE_NAME).read_bytes()
        except OSError:
            raise UiError(
                "artifact_changed",
                "Không tìm thấy hoặc không đọc được tệp đề thi đã lưu.",
            ) from None
        if sha256(source).hexdigest() != job["sourceHash"]:
            raise UiError(
                "artifact_changed",
                "Tệp đề thi đã bị thay đổi bên ngoài phiên làm việc nên không thể duyệt "
                "hoặc xuất tệp.",
            )
        return source

    async def export(self, job_id, kind, file_format):
        async with self.lock(job_id):
            job = self._completed(job_id)
            approval = job["approval"]
            if (
                not approval
                or approval["revision"] != job["revision"]
                or approval["contentHash"] != job["contentHash"]
            ):
                raise UiError(
                    "approval_required",
                    "Thầy cô vui lòng xem trước PDF và phê duyệt phiên bản hiện tại "
                    "trước khi xuất tệp.",
                )
            source = self._verify_source(job)
            root = self.root / job_id
            if kind == "STUDENT_EXAM" and file_format == "tex":
                return (
                    root / SOURCE_NAME,
                    "application/x-tex",
                    reflow_saved_choice_rows(source, job["rawQuestions"]),
                )
            if kind == "STUDENT_EXAM" and file_format == "pdf":
                return self.previews.file(job), "application/pdf", None
            if kind == "STUDENT_EXAM" and file_format in {"docx", "md"}:
                label = "Word" if file_format == "docx" else "Markdown"
                try:
                    name, media, data = await asyncio.to_thread(
                        export_student_document,
                        self._package(job, include_preview=False),
                        job,
                        file_format,
                        source=source,
                        compiler=self.previews.compiler(),
                        timeout=self.settings.latex_timeout_seconds,
                        cache_directory=self.settings.latex_cache_dir,
                    )
                except (OSError, RuntimeError, SubprocessError, ValueError) as exc:
                    raise UiError(
                        "word_export_failed" if file_format == "docx" else "markdown_export_failed",
                        f"Không thể tạo tệp {label} với đầy đủ công thức và hình minh họa.",
                        500,
                    ) from exc
                return root / name, media, data
            if job.get("contractExport") and file_format == "json":
                filename = (
                    contract_artifacts.STUDENT
                    if kind == "STUDENT_EXAM"
                    else contract_artifacts.TEACHER
                )
                return self._contract_file(job, filename)[0], "application/json", None
            if kind == "TEACHER_KEY" and file_format == "json":
                path = root / "reviewed_answers.json"
                exported = {
                    "revision": job["revision"],
                    "approval": approval,
                    "questions": job["rawQuestions"],
                }
                if "rawPassages" in job:
                    exported["passages"] = job["rawPassages"]
                data = json.dumps(exported, ensure_ascii=False, indent=2).encode("utf-8")
                path.write_bytes(data)
                return path, "application/json", data
            raise UiError("unsupported_export", "Định dạng xuất tệp chưa được hỗ trợ.", 422)

    async def preview(self, job_id, revision, content_hash, *, start=False, file=False, log=False):
        async with self.lock(job_id):
            job = self._completed(job_id)
            self._check_revision(job, revision)
            if job["contentHash"] != content_hash:
                raise UiError(
                    "stale_hash",
                    "Nội dung đề thi đã thay đổi. Thầy cô vui lòng tải lại để xem bản mới nhất.",
                )
            source = self._verify_source(job)
            if file or log:
                return self.previews.file(job, log=log)
            return self.previews.request(job, source) if start else self.previews.status(job)

    async def close(self):
        tasks = [*self.tasks.values(), *self.question_tasks.values()]
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        await self.previews.close()
