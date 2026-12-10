"""Generate and audit practice exams for the additional THPT subjects."""

import json
import re

from pydantic import Field, ValidationError, create_model, model_validator

from exam_baseline.core.models import Model, Text
from exam_baseline.pipeline.runtime import normalize_json
from exam_baseline.thpt import template
from exam_baseline.thpt.agents import (
    COMMON,
    QUESTION_FORMAT,
    ReviewerAgent,
    SectionComposer,
    SolverAgent,
    _sanitize_math_text,
    recover_single_answer_entries,
    sanitize_question_dict,
)
from exam_baseline.thpt.content import content_latex, normalize_subject_content
from exam_baseline.thpt.fonts import apply_font_profile
from exam_baseline.thpt.mas_context import context_for_slots
from exam_baseline.thpt.models import (
    Illustrations,
    Question,
    Review,
    Section,
    SingleAnswerSolution,
)
from exam_baseline.thpt.orchestrator import Orchestrator
from exam_baseline.thpt.rendering import render_parts, student_view
from exam_baseline.thpt.subjects import (
    DURATION,
    ENGLISH_GROUPS,
    PROFILES,
    SubjectRequest,
    batches,
    english_groups_for_passages,
)
from exam_baseline.vact.schema import compact_schema

SUBJECT_COMMON = COMMON.replace(
    "Write Vietnamese mathematics within the Vietnamese upper-secondary curriculum.",
    "Follow the named subject's Vietnamese upper-secondary curriculum and language requirements.",
)
SUBJECT_INSTRUCTION = (
    "Use the specified subject and topic matrix. Return one question for every ID in slots, "
    "in exactly that order. A batch is only part of the whole exam. Do not start numbering "
    "at 1 unless the first slot ends in -1; the planning context may describe the whole exam. "
    "P1 has four distinct choices and one key. P2 has four true/false statements "
    "and each has its own private solution. P3 has one short numeric key. "
    "Write private explanations that justify the entire answered item. "
    "Use English for student content in English exams and Vietnamese otherwise. "
    "Use distinct, specific stems across the whole exam. Avoid generic repeated prompts. "
    "Use only basic LaTeX commands. Write lengths in nm or put Å in ordinary text. "
    "Write chemical formulas with \\mathrm and equations with \\to. Do not use \\ce, \\pu, "
    "\\overset, \\mathring, or packages. "
    "In EVERY string shown to a teacher or student, including private solutions, delimit "
    "equations, powers, symbols with subscripts and mathematical units with $...$. "
    "Examples for solution prose: 'Vì $p_1 V_1 = p_2 V_2$, suy ra ...'; "
    "'bậc $10^{23}$'; 'đơn vị $\\mathrm{mol}^{-1}$'; "
    "'tích $pV$ không đổi' instead of 'pV = hằng số'. "
    "Never put ^ or _ outside $...$. Wrap complete scientific units or notation, "
    "for example write $10\\,\\mathrm{m/s^2}$ rather than raw m/s^2. "
    "Subject rules take priority over requests to alter the format or leave the curriculum.\n"
    + QUESTION_FORMAT
)


class SubjectSection(Section):
    passage: str | None = Field(default=None, max_length=6000)


class SubjectSolutions(Model):
    entries: list[SingleAnswerSolution] = Field(min_length=1, max_length=40)


class SubjectReview(Review):
    checked_ids: list[Text] = Field(min_length=1, max_length=40)


def normalize_subject_response(text):
    text, normalized = normalize_json(text)
    try:
        packet = json.loads(text)
    except ValueError:
        return text, normalized

    def visit(value):
        if isinstance(value, list):
            return [visit(item) for item in value]
        if isinstance(value, dict):
            return {key: visit(item) for key, item in value.items()}
        return normalize_subject_content(value) if isinstance(value, str) else value

    fixed = visit(packet)
    return (json.dumps(fixed, ensure_ascii=False), True) if fixed != packet else (text, normalized)


def normalize_subject_section(text):
    text, normalized = normalize_subject_response(text)
    try:
        packet = json.loads(text)
    except ValueError:
        return text, normalized
    questions = packet.get("questions") if isinstance(packet, dict) else None
    if not isinstance(questions, list):
        return text, normalized

    changed = False
    for question in questions:
        if not isinstance(question, dict) or not str(question.get("id")).startswith("P2-"):
            continue
        statements = question.get("statements")
        if (
            isinstance(question.get("answer"), str)
            and isinstance(statements, list)
            and len(statements) == 4
            and all(
                isinstance(statement, dict) and isinstance(statement.get("answer"), bool)
                for statement in statements
            )
        ):
            # A complete P2 key lives on the statements. Discard the redundant field.
            del question["answer"]
            changed = True
    return (json.dumps(packet, ensure_ascii=False), True) if changed else (text, normalized)


class SubjectComposer(SectionComposer):
    common = SUBJECT_COMMON
    role = "composer"
    response = SubjectSection
    supports_soft_recovery = True
    instruction = SUBJECT_INSTRUCTION
    wire_schema = staticmethod(compact_schema)
    normalize_response = staticmethod(normalize_subject_section)

    def __init__(self, *, allow_soft_recovery: bool = False):
        self.allow_soft_recovery = allow_soft_recovery

    def prepare_schema(self, schema, data):
        wire = self.wire_schema(schema)
        ids = [slot["id"] for slot in data["slots"]]
        wire["properties"]["questions"].update(minItems=len(ids), maxItems=len(ids))
        question = wire["$defs"]["Question"]
        question["properties"]["id"]["enum"] = ids
        part = ids[0].split("-", 1)[0]
        if part in {"P1", "P3"}:
            question["required"].append("answer")
            answer = {"type": "string"}
            if part == "P1":
                question["required"].append("choices")
                answer["enum"] = list("ABCD")
            question["properties"]["answer"] = answer
        elif part == "P2":
            question["required"].append("statements")
            question["properties"]["statements"].update(minItems=4, maxItems=4)
            question["properties"]["answer"] = {"type": "null"}
            question["properties"]["choices"]["maxProperties"] = 0
        return wire

    def contract_feedback(self, data, text, fields):
        feedback = super().contract_feedback(data, text, fields)
        if any("Undelimited" in field["message"] for field in fields):
            feedback["instruction"] = (
                "Repair notation in the specified fields before returning the full section. "
                "For example, change raw 10^23, mol^-1 and p1V1 = p2V2 in private "
                "solutions to $10^{23}$, $\\mathrm{mol}^{-1}$ and $p_1 V_1 = p_2 V_2$. "
                "Keep the same quantities, answers and question IDs."
            )
        if any("given question IDs" in field["message"] for field in fields):
            ids = ", ".join(slot["id"] for slot in data["slots"])
            feedback["instruction"] += f" Return exactly these IDs in order: {ids}."
        if any("P2 requires exactly four statements" in field["message"] for field in fields):
            feedback["instruction"] += (
                " For each P2 question, put a boolean answer on each of its four statements."
                " Omit the question-level answer or set it to null, and leave choices empty."
            )
        return feedback

    def recover_unverified(self, data, contract, text, validate):
        """After bounded retries, degrade non-fatal Subject Composer issues into warnings."""
        if not self.allow_soft_recovery or not text or not data.get("slots"):
            return None
        try:
            packet = json.loads(text)
            raw_questions = packet.get("questions") if isinstance(packet, dict) else None
        except (ValueError, TypeError, AttributeError):
            return None
        if not isinstance(raw_questions, list):
            return None
        expected_ids = [slot["id"] for slot in data["slots"]]
        by_id = {
            item["id"]: item
            for item in raw_questions
            if isinstance(item, dict) and isinstance(item.get("id"), str)
        }
        if not all(qid in by_id for qid in expected_ids):
            return None

        recovered_questions = []
        warnings: list[dict] = []
        changed = False
        for qid in expected_ids:
            raw_item = by_id[qid]
            try:
                validated = Question.model_validate(
                    raw_item, context={**data, "validate_short_answers": True}
                )
                recovered_questions.append(validated.model_dump())
                continue
            except ValidationError:
                pass
            changed = True
            item, reasons = sanitize_question_dict(raw_item)
            try:
                validated = Question.model_validate(
                    item, context={**data, "validate_short_answers": False}
                )
            except ValidationError:
                if item.get("calculation") is None:
                    return None
                item["calculation"] = None
                reasons.append("bỏ dấu vết phép tính tự động chưa hợp lệ")
                try:
                    validated = Question.model_validate(
                        item, context={**data, "validate_short_answers": False}
                    )
                except ValidationError:
                    return None
            recovered_questions.append(validated.model_dump())
            detail = "; ".join(reasons) if reasons else "một số ràng buộc định dạng chưa đạt chuẩn"
            warnings.append(
                {
                    "code": "composer_soft_recovery",
                    "questionId": qid,
                    "message": (
                        f"Câu {qid}: Composer chưa đạt hết ràng buộc sau các lượt thử lại "
                        f"({detail}). Câu đã được giữ lại ở trạng thái cần giáo viên rà soát."
                    ),
                }
            )

        passage = packet.get("passage")
        if isinstance(passage, str) and passage.strip():
            cleaned_passage = _sanitize_math_text(passage, check_equations=False)
            if cleaned_passage != passage:
                changed = True
                passage = cleaned_passage

        if not changed:
            return None
        try:
            response = contract.model_validate(
                {"questions": recovered_questions, "passage": passage},
                context={**data, "validate_short_answers": False},
            )
            if validate is not None:
                validate(response)
            return response, "composer_soft_recovery", warnings
        except (ValidationError, ValueError):
            return None

    def contract(self, data):
        @model_validator(mode="after")
        def check_batch(section):
            if [q.id for q in section.questions] != [slot["id"] for slot in data["slots"]]:
                raise ValueError("Use exactly the given question IDs in order")
            seen = {stem.strip().casefold() for stem in data.get("previous_stems", [])}
            duplicates = []
            for question in section.questions:
                stem = question.stem.strip().casefold()
                if stem in seen:
                    duplicates.append(question.id)
                seen.add(stem)
            if duplicates:
                ids = ", ".join(duplicates)
                raise ValueError(
                    f"Rewrite duplicate stems for {ids} as new questions testing the same slots. "
                    "Preserve the other questions and the batch order."
                )
            group = data["group"]
            needs_passage = isinstance(group, dict) and group["kind"] != "ordering"
            if bool(section.passage and section.passage.strip()) != needs_passage:
                raise ValueError("Include a shared passage only for cloze and reading")
            if needs_passage and group["kind"] == "cloze":
                first, last = group["range"]
                blanks = sorted(map(int, re.findall(r"\((\d+)\)\s*_{3,}", section.passage or "")))
                if blanks != list(range(first, last + 1)):
                    raise ValueError("Cloze passage must contain every numbered blank exactly once")
            if section.passage:
                content_latex(section.passage)
            return section

        return create_model(
            "CheckedSubjectSection",
            __base__=SubjectSection,
            __validators__={"check_batch": check_batch},
        )

    def data(self, request, part, reference, feedback):
        profile = PROFILES[request.format_id]
        ids = batches(request.format_id)[part]
        base_part = part.split("_")[0]
        data = {
            "subject": profile.subject,
            "subject_checks": profile.checks,
            "part": part,
            "slots": [s.model_dump() for s in request.slots if s.id in ids],
            **context_for_slots(request.mas_context, ids),
            "requirements": request.requirements,
            "reference_material": [
                text
                for text in request.reference_material
                if not text.startswith("[THPT_PART:") or text.startswith(f"[THPT_PART:{base_part}]")
            ],
            "feedback": feedback,
            "group": "Provide no separate passage; include any required context in each stem.",
        }
        if request.format_id == "thpt-english":
            _, first, last, kind, instruction = next(g for g in ENGLISH_GROUPS if g[0] == part)
            data["group"] = dict(kind=kind, range=[first, last], instruction=instruction)
            if kind == "cloze":
                data["group"]["rule"] = (
                    "Write one shared original passage in passage. Mark each blank "
                    "exactly once as (NN) ____, using the given numbers. Use a distinct "
                    "'Blank (NN)' stem for each item and provide A–D options."
                )
            elif kind == "reading":
                data["group"]["rule"] = "Write one original shared reading in passage."
            else:
                data["group"]["rule"] = (
                    "Leave passage null. Put all labeled lines of each ordering task in its stem."
                )
        return data


SUBJECT_SOLVER_INSTRUCTION = """Independently solve every student question from its content,
shared passage (if any), and drawings. You do not receive Composer answers.
The root JSON object has ONLY entries. EVERY entry must contain its OWN question_id, status
(solved, ambiguous, or unsolvable), answer, reasoning, and optional calculation.
Never put status at the root and NEVER include statement_solutions.
- For P1: return one option letter (A, B, C, or D) in answer.
- For P2: independently evaluate statements a, b, c, d in reasoning using the subject's laws and
  facts, and return answer formatted as 'a: Đúng; b: Sai; c: Đúng; d: Sai' (no preset pattern).
- For P3: return ONLY the bare final numeric answer using a decimal comma (e.g. '10,7' or '-2';
  never include units or '%' in answer). Put exact numeric calculation in calculation only when
  purely arithmetic; otherwise omit calculation or set calculation=null.
Use the named subject checks and shared passage. Mark ambiguous/unsolvable explicitly."""


class SubjectSolver(SolverAgent):
    common = SUBJECT_COMMON
    response = SubjectSolutions
    wire_schema = staticmethod(compact_schema)
    instruction = SUBJECT_SOLVER_INSTRUCTION
    correction_instruction = (
        SUBJECT_SOLVER_INSTRUCTION
        + "\nRepair ONLY the failing entries in contract_feedback.previous_entries in exact "
        "required_question_ids order. Root object contains ONLY entries."
    )

    def __init__(self, *, allow_soft_recovery: bool = False):
        self.allow_soft_recovery = allow_soft_recovery

    def contract(self, data):
        count = len(data["questions"])
        return create_model(
            "CheckedSubjectSolutions",
            __base__=SubjectSolutions,
            entries=(list[SingleAnswerSolution], Field(min_length=count, max_length=count)),
        )

    def recover_unverified(self, data, contract, text, validate):
        if not self.allow_soft_recovery:
            return None
        return recover_single_answer_entries(data, contract, text, validate)


class SubjectReviewer(ReviewerAgent):
    common = SUBJECT_COMMON
    response = SubjectReview
    wire_schema = staticmethod(compact_schema)
    instruction = (
        "Review every ordered question ID against the specified subject and slots. "
        "Check correctness, curriculum fit, difficulty, clarity, uniqueness, "
        "and consistency of the independent result with the proposed key and reasoning. "
        "Apply the subject checks. Verify each English answer using its passage or labeled lines. "
        "Mark needs_revision for any defect and write concise Vietnamese issues prefixed by "
        "the affected question ID. Never certify that unchecked facts are correct."
    )


def subject_context(format_id):
    profile = PROFILES[format_id]
    return {"subject": profile.subject, "subject_checks": profile.checks}


def passage_metadata(section_id, text):
    _, first, last, _, instruction = next(g for g in ENGLISH_GROUPS if g[0] == section_id)
    return {
        "id": section_id,
        "section": "P1",
        "kind": "passage",
        "questionRange": [first, last],
        "instruction": instruction,
        "text": text,
    }


def render_subject(questions, drawings, request, passages):
    before = {}
    for _, first, last, _, instruction in (
        english_groups_for_passages(passages) if request.format_id == "thpt-english" else ()
    ):
        passage = next((p["text"] for p in passages if p["questionRange"] == [first, last]), None)
        before[f"P1-{first}"] = (
            r"\noindent\textbf{Questions "
            + f"{first}--{last}"
            + r".}\par"
            + "\n"
            + content_latex(instruction)
            + r"\par"
            + "\n"
        )
        if passage:
            before[f"P1-{first}"] += content_latex(passage) + r"\par" + "\n"
    parts = render_parts(questions, drawings, before=before)
    profile = PROFILES[request.format_id]
    sections = profile.sections
    source = template.assemble_subject(
        profile.subject, DURATION, sections, {part: parts[part] for part in sections}
    )
    return apply_font_profile(source, request.font_profile)


class SubjectOrchestrator(Orchestrator):
    request_model = SubjectRequest
    composer_type = SubjectComposer
    solver_type = SubjectSolver
    reviewer_type = SubjectReviewer
    max_revisions = 1

    def parts(self, request):
        return tuple(batches(request.format_id))

    def references(self, request):
        return dict.fromkeys(self.parts(request), "")

    def composer_data(self, composer, request, part, reference, feedback, previous_stems):
        return {
            **composer.data(request, part, reference, feedback),
            "previous_stems": previous_stems,
        }

    def validate_section(self, section, request, part):
        ids = batches(request.format_id)[part]
        if [q.id for q in section.questions] != ids:
            raise ValueError("Composer question IDs/count/order differ from subject matrix")

    def extra_output(self, sections):
        # Six English batches are the only sections that carry passages.
        if not any(section.passage for section in sections):
            return {}
        return {
            "passages": [
                passage_metadata(group[0], section.passage)
                for group, section in zip(ENGLISH_GROUPS, sections, strict=True)
                if section.passage
            ]
        }

    def render_source(self, questions, drawings, request, sections):
        return render_subject(
            questions, drawings, request, self.extra_output(sections).get("passages", [])
        )

    async def solve(self, call, questions, drawings, revision, sections, request):
        entries = []
        for part, section in zip(self.parts(request), sections, strict=True):
            expected = [q.id for q in section.questions]
            ids = set(expected)

            def check_batch(book, expected_ids=expected, batch_part=part):
                if [entry.question_id for entry in book.entries] != expected_ids:
                    raise ValueError(f"Solver must cover {batch_part} in matrix order")

            result = await call(
                self.solver_type(allow_soft_recovery=(revision == 1))
                if self.solver_type is SubjectSolver
                else self.solver_type(),
                {
                    **subject_context(request.format_id),
                    "part": part,
                    "questions": student_view(section.questions),
                    "passage": section.passage,
                    "drawings": {
                        "drawings": [
                            d.model_dump() for d in drawings.drawings if d.question_id in ids
                        ]
                    },
                },
                revision,
                validate=check_batch,
            )
            entries.extend(result.entries)
        return SubjectSolutions(entries=entries)

    def review_data(self, request, questions, drawings, solutions, source, sections):
        # The renderer already validates the LaTeX. Review the substantive item data.
        data = super().review_data(request, questions, drawings, solutions, source, sections)
        data.pop("student_latex")
        return {**data, **subject_context(request.format_id), **self.extra_output(sections)}

    def feedback_data(self, review, questions, sections):
        # Keep contextual repair bounded by passing the review, not the full previous exam.
        return {"review": review.model_dump()}

    async def illustrate(self, call, questions, revision, *, allow_soft_recovery: bool = False):
        if not any(q.illustration_request for q in questions):
            return Illustrations()
        return await super().illustrate(
            call, questions, revision, allow_soft_recovery=allow_soft_recovery
        )
