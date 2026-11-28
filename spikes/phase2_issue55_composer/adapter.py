"""Pre-G1 offline adapter. Receipts and semantic findings are synthetic, never approvals."""

import json
from copy import deepcopy
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from pathlib import Path
from typing import Literal

from pydantic import Field, ValidationError

from exam_baseline.core.models import Model
from exam_baseline.core.text import normalized_text
from exam_baseline.thpt.models import Question, RagPassage, Section, Slot

FIXTURE = Path(__file__).with_name("fixtures.json")
Code = Literal[
    "schema",
    "binding",
    "duplicate",
    "missing_condition",
    "work_given",
    "unsupported",
    "valid",
    "math_disagreement",
    "math_agreed",
]


def digest(value) -> str:
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


class Policy(Model):
    schema_version: Literal["composer-policy-v1"]
    max_actions: int = Field(gt=0, le=20, strict=True)
    max_candidates: int = Field(gt=0, le=10, strict=True)
    duplicate_policy: Literal["reject_normalized_question_replays_and_outside_stem_matches"]


class Arithmetic(Model):
    initial: Decimal
    inflow: Decimal
    outflow: Decimal
    target: Decimal
    capacity: Decimal


class Fixture(Model):
    schema_version: Literal["composer-fixture-v1"]
    slot: Slot
    evidence: RagPassage
    required_student_work: list[str]
    policy: Policy
    arithmetic: Arithmetic
    stems: dict[Literal["missing_condition", "gives_model", "valid"], str]
    scripted_findings: dict[str, Code]
    questions: list[Question]


class Candidate(Model):
    schema_version: Literal["composer-candidate-spike-v1"] = "composer-candidate-spike-v1"
    slot: Slot
    evidence_sha256: str
    required_student_work: list[str]
    objective_evidence: str = Field(min_length=1, max_length=240)
    question: Question
    composer_history: list[str] = Field(default_factory=list)


class Observation(Model):
    schema_version: Literal["composer-observation-spike-v1"] = "composer-observation-spike-v1"
    code: Code
    detail: str


class Receipt(Model):
    schema_version: Literal["composer-fake-receipt-v1"] = "composer-fake-receipt-v1"
    fake: Literal[True] = True
    issuer: Literal["offline-scripted-code"] = "offline-scripted-code"
    action: Literal["validate", "check_math"]
    candidate_sha256: str
    plan_sha256: str
    evidence_sha256: str
    observation: Observation


def next_action(code: Code) -> str:
    return {
        "missing_condition": "repair_conditions",
        "work_given": "repair_student_work",
        "valid": "check_math",
        "math_agreed": "prepare_for_teacher",
    }.get(code, "defer_to_teacher")


class OfflineAdapter:
    def __init__(self, data: dict | None = None):
        fixture = Fixture.model_validate(
            data if data is not None else json.loads(FIXTURE.read_text(encoding="utf-8"))
        )
        # Store an immutable snapshot; callers receive fresh objects, never its mutable children.
        self._snapshot = fixture.model_dump_json()
        ids = [q.id for q in fixture.questions]
        if len(ids) != len(set(ids)) or fixture.slot.id not in ids:
            raise ValueError("fixture question IDs must be unique and include the target")
        self.seen: set[str] = set()
        self._issued: list[str] = []
        self.actions = 0
        self.candidates = 0

    @property
    def fixture(self) -> Fixture:
        return Fixture.model_validate_json(self._snapshot)

    @property
    def plan_hash(self) -> str:
        f = self.fixture
        return digest(
            {"slot": f.slot.model_dump(), "required_student_work": f.required_student_work}
        )

    @property
    def evidence_hash(self) -> str:
        return digest(self.fixture.evidence.model_dump())

    @property
    def receipts(self) -> list[Receipt]:
        return [Receipt.model_validate_json(value) for value in self._issued]

    def candidate(self, variant="missing_condition") -> dict:
        f = self.fixture
        q = next(q for q in f.questions if q.id == f.slot.id)
        q.stem = f.stems[variant]
        return Candidate(
            slot=f.slot,
            evidence_sha256=self.evidence_hash,
            required_student_work=f.required_student_work,
            objective_evidence="Keep both rates; students derive the model and solve for time.",
            question=q,
            composer_history=["COMPOSER_PRIVATE_HISTORY_CANARY"],
        ).model_dump(mode="json")

    def consume(self, *, candidate=False):
        p = self.fixture.policy
        if self.actions >= p.max_actions or (candidate and self.candidates >= p.max_candidates):
            raise ValueError("offline budget exhausted")
        self.actions += 1
        self.candidates += int(candidate)

    def _issue(self, action, raw, code: Code, detail: str) -> Receipt:
        receipt = Receipt(
            action=action,
            candidate_sha256=digest(raw),
            plan_sha256=self.plan_hash,
            evidence_sha256=self.evidence_hash,
            observation=Observation(code=code, detail=detail),
        )
        self._issued.append(receipt.model_dump_json())
        return receipt

    def require_receipt(self, receipt: Receipt, raw: dict, code: Code):
        if (
            receipt not in self.receipts
            or receipt.candidate_sha256 != digest(raw)
            or receipt.plan_sha256 != self.plan_hash
            or receipt.evidence_sha256 != self.evidence_hash
            or receipt.observation.code != code
        ):
            raise ValueError("missing, forged, stale or unsuccessful fake receipt")

    def validate(self, raw: dict) -> Receipt:
        self.consume(candidate=True)
        try:
            c = Candidate.model_validate(raw)
        except ValidationError as exc:
            return self._issue(
                "validate", raw, "schema", str(exc.errors(include_input=False)[0]["loc"])
            )
        f, q = self.fixture, c.question
        original = next(q for q in f.questions if q.id == f.slot.id)
        if (
            c.slot != f.slot
            or c.required_student_work != f.required_student_work
            or c.evidence_sha256 != self.evidence_hash
            or q.id != f.slot.id
            or q.answer != original.answer
            or q.choices[q.answer] != original.choices[original.answer]
            or q.solution != original.solution
            or q.illustration_request != original.illustration_request
        ):
            return self._issue(
                "validate", raw, "binding", "Frozen objective/work/level/IDs/key/evidence changed."
            )
        identity = q.model_dump()
        identity["stem"] = normalized_text(q.stem)
        identity["choices"] = {k: normalized_text(v) for k, v in q.choices.items()}
        fingerprint = digest(identity)
        outside = [x for x in f.questions if x.id != q.id]
        if fingerprint in self.seen or any(
            normalized_text(x.stem) == identity["stem"] for x in outside
        ):
            return self._issue(
                "validate", raw, "duplicate", "Normalized replay or outside-scope stem match."
            )
        self.seen.add(fingerprint)
        variant = next(
            (k for k, v in f.stems.items() if normalized_text(v) == identity["stem"]), None
        )
        code = f.scripted_findings.get(variant, "unsupported")
        return self._issue(
            "validate", raw, code, f"Scripted fixture finding: {variant or 'unknown stem'}."
        )

    def check_math(self, raw: dict, validation: Receipt) -> Receipt:
        self.require_receipt(validation, raw, "valid")
        self.consume()
        c, a = Candidate.model_validate(raw), self.fixture.arithmetic
        # This oracle checks known synthetic givens; it does not interpret arbitrary prose.
        feasible = a.inflow > a.outflow and 0 <= a.initial < a.target <= a.capacity
        expected = (a.target - a.initial) / (a.inflow - a.outflow) if feasible else None
        try:
            values = {key: Decimal(text.strip("$")) for key, text in c.question.choices.items()}
        except InvalidOperation:
            return self._issue(
                "check_math", raw, "unsupported", "Only numeric toy distractors are supported."
            )
        if not all(value.is_finite() for value in values.values()):
            return self._issue("check_math", raw, "unsupported", "Toy distractors must be finite.")
        matches = [key for key, value in values.items() if value == expected]
        agreed = (
            feasible and matches == [c.question.answer] and len(set(values.values())) == len(values)
        )
        return self._issue(
            "check_math",
            raw,
            "math_agreed" if agreed else "math_disagreement",
            f"Toy oracle: feasible={feasible}; matching labels={matches}; key remains locked.",
        )

    def patch(self, replacements: dict[str, dict], raw: dict, receipt: Receipt) -> dict:
        self.require_receipt(receipt, raw, "math_agreed")
        c = Candidate.model_validate(raw)
        if replacements != {self.fixture.slot.id: c.question.model_dump(mode="json")}:
            raise ValueError("patch must contain exactly the receipted target ID and content")
        before = {q.id: q.model_dump(mode="json") for q in self.fixture.questions}
        after = deepcopy(before)
        after.update(replacements)
        Section.model_validate({"questions": list(after.values())})
        outside = before.keys() - replacements.keys()
        if any(digest(before[qid]) != digest(after[qid]) for qid in outside):
            raise ValueError("outside-scope digest changed")
        return {
            "questions": after,
            "outside_before": {k: digest(before[k]) for k in sorted(outside)},
            "outside_after": {k: digest(after[k]) for k in sorted(outside)},
        }


def run(adapter: OfflineAdapter | None = None) -> dict:
    adapter = adapter or OfflineAdapter()
    candidate = adapter.candidate()
    action, receipt, events = "validate", None, []
    status, artifacts = "deferred_to_teacher", None
    while adapter.actions < adapter.fixture.policy.max_actions:
        if action == "validate":
            if adapter.candidates >= adapter.fixture.policy.max_candidates:
                break
            receipt = adapter.validate(candidate)
        elif action in {"repair_conditions", "repair_student_work"}:
            adapter.consume()
            variant = "gives_model" if action == "repair_conditions" else "valid"
            candidate["question"]["stem"] = adapter.fixture.stems[variant]
            events.append({"action": action, "candidate_sha256": digest(candidate)})
            action = "validate"
            continue
        elif action == "check_math":
            receipt = adapter.check_math(candidate, receipt)
        else:
            break
        events.append(
            {
                "action": action,
                "observation": receipt.observation.model_dump(),
                "candidate_sha256": digest(candidate),
            }
        )
        action = next_action(receipt.observation.code)
        if action == "prepare_for_teacher":
            artifacts = adapter.patch(
                {candidate["question"]["id"]: candidate["question"]}, candidate, receipt
            )
            status = "prepared_for_teacher"
            break
    return {
        "schema_version": "composer-run-spike-v1",
        "stage": "pre-G1-offline-only",
        "status": status,
        "human_review_required": True,
        "exported": False,
        "plan_sha256": adapter.plan_hash,
        "evidence_sha256": adapter.evidence_hash,
        "actions": adapter.actions,
        "candidates": adapter.candidates,
        "events": events,
        "receipts": [r.model_dump(mode="json") for r in adapter.receipts],
        "artifacts": artifacts,
    }
