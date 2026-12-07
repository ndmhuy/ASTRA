"""An explicit per-question blueprint; cognitive levels are not inferred from difficulty."""

import re
from typing import ClassVar, Literal

from pydantic import (
    Field,
    JsonValue,
    ValidationInfo,
    field_validator,
    model_serializer,
    model_validator,
)

from exam_baseline.core.models import Identifier, Model, Text
from exam_baseline.core.numerics import LIMITS, Calculation, verify_final
from exam_baseline.thpt.content import choice_latex, content_latex
from exam_baseline.thpt.fonts import DEFAULT_FONT_PROFILE, FontProfile
from exam_baseline.thpt.p2 import P2StatementSolve, assemble_p2
from exam_baseline.thpt.short_answers import (
    MAX_ANSWER_CHARACTERS,
    NUMERIC_ANSWER_PATTERN,
    numeric_answer,
    validate_short_answer_precision,
)
from exam_baseline.thpt.visuals import validate_table_source, visual_issues

Level = Literal["NB", "TH", "VD", "VDC"]
Part = Literal["P1", "P2", "P3"]
COUNTS = {"P1": 12, "P2": 4, "P3": 6}


class Slot(Model):
    id: str = Field(pattern=r"^P[123]-[1-9][0-9]?$")
    part: Part
    topic: Text
    objective: Text
    level: Level
    statement_levels: list[Level] = Field(default_factory=list)
    curriculum_unit_ids: list[Identifier] = Field(default_factory=list)


class RagPassage(Model):
    text: Text
    source_ids: list[str] = Field(min_length=1)
    source_locator: Text
    source_version: Text
    curriculum_unit_ids: list[Identifier] = Field(default_factory=list)
    warnings: list[dict[str, str]] = Field(default_factory=list)


class Request(Model):
    template_id: Literal["thpt_math_v2"] = "thpt_math_v2"
    font_profile: FontProfile = DEFAULT_FONT_PROFILE
    composer_concurrency: int = Field(default=1, ge=1, le=3, strict=True)
    slots: list[Slot] = Field(min_length=22, max_length=22)
    reference_material: list[Text] = Field(default_factory=list, max_length=20)
    requirements: list[Text] = Field(default_factory=list, max_length=30)
    rag_evidence: dict[str, RagPassage] = Field(default_factory=dict)
    mas_context: dict[str, JsonValue] | None = None

    @field_validator("mas_context")
    @classmethod
    def bounded_mas_context(cls, value):
        if value is not None:
            from exam_baseline.thpt.mas_context import validate_context_size

            if not isinstance(value.get("cells"), dict):
                raise ValueError("MAS context requires cells keyed by slot ID")
            validate_context_size(value)
        return value

    @model_serializer(mode="wrap")
    def serialize_request(self, handler):
        result = handler(self)
        if self.mas_context is None:
            result.pop("mas_context", None)
        return result

    @model_validator(mode="after")
    def valid_matrix(self):
        expected = [f"{part}-{i}" for part, count in COUNTS.items() for i in range(1, count + 1)]
        if [s.id for s in self.slots] != expected:
            raise ValueError("slots must be ordered P1-1..12, P2-1..4, P3-1..6")
        if self.rag_evidence and self.rag_evidence.keys() != set(expected):
            raise ValueError("RAG evidence must cover each THPT slot exactly once")
        for slot in self.slots:
            if not slot.id.startswith(slot.part + "-"):
                raise ValueError("slot part mismatch")
            if len(slot.statement_levels) != (4 if slot.part == "P2" else 0):
                raise ValueError("P2 requires four statement_levels; other parts require none")
        return self


class Statement(Model):
    text: Text
    solution: Text
    answer: bool = Field(strict=True)

    @field_validator("text", "solution")
    @classmethod
    def validate_math_text(cls, value, info):
        content_latex(value, check_equations=info.field_name != "solution")
        return value


class Question(Model):
    id: str
    stem: Text
    choices: dict[str, Text] = Field(default_factory=dict)
    statements: list[Statement] = Field(default_factory=list)
    solution: Text
    answer: str | None = None
    illustration_request: str | None = None
    calculation: Calculation | None = None

    @field_validator("answer", mode="before")
    @classmethod
    def answer_without_unit(cls, value, info):
        if str(info.data.get("id", "")).startswith("P3-"):
            return numeric_answer(value)
        return value

    @field_validator("stem", "solution")
    @classmethod
    def validate_math_text(cls, value, info):
        if info.field_name == "stem":
            validate_table_source(value)
        content_latex(value, check_equations=info.field_name != "solution")
        return value

    @model_validator(mode="after")
    def shape(self, info: ValidationInfo):
        if issues := visual_issues(self.stem, self.illustration_request):
            raise ValueError("; ".join(issues))
        for choice in self.choices.values():
            choice_latex(choice)
        if self.id.startswith("P1-"):
            if set(self.choices) != set("ABCD") or self.answer not in self.choices:
                raise ValueError("P1 requires A/B/C/D and a valid answer")
            if len(set(self.choices.values())) != 4 or self.statements:
                raise ValueError("P1 requires distinct choices and no statements")
        elif self.id.startswith("P2-"):
            if len(self.statements) != 4 or self.choices or self.answer is not None:
                raise ValueError("P2 requires exactly four statements and per-statement answers")
        elif self.id.startswith("P3-"):
            if (
                self.choices
                or self.statements
                or not re.fullmatch(NUMERIC_ANSWER_PATTERN, self.answer or "")
            ):
                raise ValueError("P3 requires a numeric answer using a decimal comma")
            if len(self.answer) > MAX_ANSWER_CHARACTERS:
                raise ValueError(f"P3 answer must fit {MAX_ANSWER_CHARACTERS} characters")
            if info.context and info.context.get("validate_short_answers"):
                validate_short_answer_precision(self.stem, self.answer)
            if self.calculation is not None:
                verify_final(self.calculation, self.stem, self.answer)
        else:
            raise ValueError("unknown question ID")
        return self


class Section(Model):
    questions: list[Question] = Field(min_length=1, max_length=12)


class MultipleChoiceQuestion(Question):
    choices: dict[str, Text] = Field(min_length=4, max_length=4)
    solution: Text
    answer: Literal["A", "B", "C", "D"]


class TrueFalseQuestion(Question):
    statements: list[Statement] = Field(min_length=4, max_length=4)


class ShortAnswerQuestion(Question):
    solution: Text
    answer: str = Field(
        min_length=1, max_length=MAX_ANSWER_CHARACTERS, pattern=NUMERIC_ANSWER_PATTERN
    )

    @field_validator("answer", mode="before")
    @classmethod
    def clear_short_answer_error(cls, value):
        if isinstance(value, str):
            stripped = numeric_answer(value).strip()
            if "/" in stripped:
                raise ValueError(
                    f"P3 answer {value!r} cannot be a fraction; write a decimal/integer using "
                    f"a comma (at most {MAX_ANSWER_CHARACTERS} characters, e.g. '0,09'). "
                    "If the exact fraction is nonterminating, add a rounding place in the stem "
                    "(e.g. 'Làm tròn kết quả đến hàng phần trăm.') or adjust the givens."
                )
            if len(stripped) > MAX_ANSWER_CHARACTERS:
                raise ValueError(
                    f"P3 answer {value!r} exceeds {MAX_ANSWER_CHARACTERS} characters (including "
                    "minus sign and decimal comma). Adjust the rounding place, requested unit, or "
                    "givens in the stem and recompute so the final answer fits at most "
                    f"{MAX_ANSWER_CHARACTERS} characters."
                )
            if not re.fullmatch(NUMERIC_ANSWER_PATTERN, stripped):
                raise ValueError(
                    f"P3 answer {value!r} must be a bare decimal/integer using a comma with no "
                    "units, '%' sign, or fractions (e.g. '-1,25' or '27,27')."
                )
            return stripped
        return value


class MultipleChoiceSection(Model):
    questions: list[MultipleChoiceQuestion] = Field(min_length=12, max_length=12)


class TrueFalseSection(Model):
    questions: list[TrueFalseQuestion] = Field(min_length=4, max_length=4)


class ShortAnswerSection(Model):
    questions: list[ShortAnswerQuestion] = Field(min_length=6, max_length=6)


class Drawing(Model):
    question_id: str
    latex: Text


class Illustrations(Model):
    drawings: list[Drawing] = Field(default_factory=list, max_length=22)


class Solution(Model):
    question_id: str
    reasoning: Text
    answer: Text
    status: Literal["solved", "ambiguous", "unsolvable"] = Field(
        description="Required inside EACH entry, never at the root. Assess this question "
        "independently; use ambiguous/unsolvable when a checked solution is unavailable."
    )
    calculation: Calculation | None = None
    statement_solutions: list[P2StatementSolve] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def consistent_p2_summary(cls, value):
        return assemble_p2(value)

    @field_validator("answer", mode="before")
    @classmethod
    def answer_without_unit(cls, value, info):
        if str(info.data.get("question_id", "")).startswith("P3-"):
            return numeric_answer(value)
        return value

    @model_validator(mode="after")
    def final_rounding(self, info: ValidationInfo):
        if self.calculation is not None and self.status == "solved" and info.context:
            question = next(
                (q for q in info.context.get("questions", []) if q["id"] == self.question_id), None
            )
            if question and self.question_id.startswith("P3-"):
                verify_final(self.calculation, question["stem"], self.answer)
        return self


class SingleAnswerSolution(Solution):
    # Hide the inherited P2-only field from native P1/P3 schemas, retaining shared validators.
    statement_solutions: ClassVar[list[P2StatementSolve]] = []

    @model_validator(mode="before")
    @classmethod
    def legacy_empty_statements(cls, value):
        if isinstance(value, dict) and value.get("statement_solutions") == []:
            return {name: item for name, item in value.items() if name != "statement_solutions"}
        return value


class P2Solution(Solution):
    answer: Text = Field(
        default="", description="Server-derived: omit; do not generate a separate answer"
    )
    reasoning: Text = Field(default="", description="Server-derived: omit the aggregate reasoning")
    statement_solutions: list[P2StatementSolve] = Field(
        min_length=LIMITS["p2_statements"], max_length=LIMITS["p2_statements"]
    )


class Solutions(Model):
    entries: list[Solution] = Field(min_length=22, max_length=22)


class SingleQuestionSolutions(Solutions):
    entries: list[Solution] = Field(min_length=1, max_length=1)


class QuestionReviewIssue(Model):
    question_id: Identifier
    kind: Literal["answer", "options", "ambiguity", "solution", "scope", "precision"]
    message: Text
    target: Literal["composer", "solver", "unknown"] = "unknown"


class Review(Model):
    decision: Literal["approved", "needs_revision"]
    checked_ids: list[str] = Field(min_length=22, max_length=22)
    issues: list[Text] = Field(default_factory=list)
    question_issues: list[QuestionReviewIssue] = Field(default_factory=list)

    @model_validator(mode="after")
    def consistent(self):
        if (self.decision == "needs_revision") != bool(self.issues or self.question_issues):
            raise ValueError("needs_revision requires actionable issues; approved requires none")
        if self.question_issues and self.decision != "needs_revision":
            raise ValueError("Question issues require needs_revision")
        if any(issue.question_id not in self.checked_ids for issue in self.question_issues):
            raise ValueError("Question issues must reference checked IDs")
        return self


class QuestionRepair(Model):
    question_id: Identifier
    before: Question
    after: Question
    before_check: Literal["matched", "mismatched", "needs_recheck"]
    after_check: Literal["matched", "mismatched", "needs_recheck"]
    before_solver: Solution | None
    after_solver: Solution | None
    changed_fields: list[str]
    reason: Text
    status: Literal["changed_matched", "unchanged_matched", "needs_review"]
    failure: str | None = None
    repair_target: Literal["composer", "solver"] = "composer"

    @model_validator(mode="after")
    def bound_snapshots(self):
        if any(q.id != self.question_id for q in (self.before, self.after)) or any(
            s is not None and s.question_id != self.question_id
            for s in (self.before_solver, self.after_solver)
        ):
            raise ValueError("Repair evidence must belong to the same question")
        return self


class RepairReport(Model):
    schema_version: Literal["1.0"] = "1.0"
    questions: list[QuestionRepair] = Field(default_factory=list)
