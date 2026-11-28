"""Issue #54 pre-G1 replay. Run with python -m spikes.phase2_issue54_solver.pilot."""

import json
import re
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal

from pydantic import ConfigDict, Field, TypeAdapter, ValidationError

from exam_baseline.core.models import Identifier, Model, Text
from exam_baseline.thpt.contract_artifacts import content_hash
from exam_baseline.thpt.models import Question, SingleQuestionSolutions, Solution
from exam_baseline.thpt.orchestrator import compare_answer
from exam_baseline.thpt.rendering import student_view
from exam_baseline.thpt.short_answers import MAX_ANSWER_CHARACTERS, NUMERIC_ANSWER_PATTERN


class Frozen(Model):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class Policy(Frozen):
    schema_version: Literal["issue54-policy-v1"] = "issue54-policy-v1"
    max_steps: int = Field(gt=0, le=10)
    max_tool_calls: int = Field(ge=0, le=3)
    max_integer_bits: int = Field(gt=0, le=64)


class Scope(Frozen):
    schema_version: Literal["issue54-scope-v1"] = "issue54-scope-v1"
    job_id: Identifier
    task_id: Identifier
    role: Literal["solver"] = "solver"
    question_id: Identifier
    revision: int = Field(ge=1)
    input_hash: str = Field(pattern="^[0-9a-f]{64}$")
    policy_hash: str = Field(pattern="^[0-9a-f]{64}$")
    scope_id: Literal["p3-text-offline"] = "p3-text-offline"


class Task(Frozen):
    schema_version: Literal["issue54-task-v1"] = "issue54-task-v1"
    scope: Scope
    policy: Policy
    student_json: Text  # Canonical immutable data, never the job object or history.
    unsupported: Literal["image_not_passed", "unsupported_scope"] | None = None


class Finish(Frozen):
    schema_version: Literal["issue54-terminal-v1"] = "issue54-terminal-v1"
    kind: Literal["finish"] = "finish"
    solution: Solution
    receipt_ids: tuple[str, ...] = ()


class Defer(Frozen):
    schema_version: Literal["issue54-terminal-v1"] = "issue54-terminal-v1"
    kind: Literal["defer"] = "defer"
    reason: Literal[
        "insufficient_information",
        "model_error",
        "invalid_terminal",
        "tool_unavailable",
        "limit",
        "receipt_rejected",
        "image_not_passed",
        "unsupported_scope",
    ]
    detail: Text
    receipt_ids: tuple[str, ...] = ()


TERMINAL = TypeAdapter(Annotated[Finish | Defer, Field(discriminator="kind")])


class CalculateRational(Frozen):
    schema_version: Literal["issue54-tool-v1"] = "issue54-tool-v1"
    kind: Literal["calculate_rational"]
    numerator: int
    denominator: int


class Receipt(Frozen):
    schema_version: Literal["issue54-receipt-v1"] = "issue54-receipt-v1"
    id: Identifier
    scope: Scope
    tool: Literal["calculate_rational"] = "calculate_rational"
    args_hash: str
    status: Literal["ok", "error"]
    value: Text


class RunResult(Frozen):
    schema_version: Literal["issue54-result-v1"] = "issue54-result-v1"
    scope: Scope
    terminal: Finish | Defer
    receipts: tuple[Receipt, ...] = ()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def fixtures():
    return json.loads(Path(__file__).with_name("fixtures.json").read_text(encoding="utf-8"))


def fixture_job(case):
    """Private synthetic envelope; sentinels make accidental context copying visible."""
    question = Question(
        id="P3-1",
        stem=case["stem"],
        answer=case["composer_key"],
        solution="COMPOSER_SOLUTION_PRIVATE_SENTINEL",
    )
    return {
        "jobId": "synthetic-" + case["id"],
        "revision": 1,
        "rawQuestions": [question.model_dump()],
        "questionProvenance": {
            question.id: {
                "source_ids": ["synthetic:issue54:" + case["id"]],
                "model": "fake-scripted-provider",
                "validation_status": "offline-fixture-only",
            }
        },
        "history": ["OTHER_JOB_HISTORY_SENTINEL"],
        "drawings": {"drawings": [{"question_id": "P3-2", "latex": "UNPASSED_IMAGE_SENTINEL"}]},
    }


def make_task(job, question_id, policy, *, task_id="offline-task-1"):
    raw = next(q for q in job["rawQuestions"] if q["id"] == question_id)
    question = Question.model_validate(raw)
    student = {"questions": student_view([question]), "drawings": {"drawings": []}}
    unsupported = None
    if not question_id.startswith("P3-"):
        unsupported = "unsupported_scope"
    elif question.illustration_request:
        unsupported = "image_not_passed"
    return Task(
        scope=Scope(
            job_id=job["jobId"],
            task_id=task_id,
            question_id=question_id,
            revision=job["revision"],
            input_hash=content_hash(student),
            policy_hash=content_hash(policy.model_dump()),
        ),
        policy=policy,
        student_json=canonical(student),
        unsupported=unsupported,
    )


class FakeModelError(Exception):
    pass


class FakeProvider:
    """Scripted decisions, including an observation-dependent next step; no transport."""

    def __init__(self, script):
        self.script = deepcopy(script)
        self.seen = []

    def step(self, task, observations):
        self.seen.append((task.student_json, tuple(observations)))
        if not self.script:
            raise FakeModelError("Synthetic script exhausted")
        action = self.script.pop(0)
        kind = action.get("kind") if isinstance(action, dict) else None
        if kind == "model_error":
            raise FakeModelError("Synthetic model failure")
        if kind == "finish_observation":
            if not observations or observations[-1].status != "ok":
                return Defer(reason="tool_unavailable", detail="No successful observation.")
            receipt = observations[-1]
            return Finish(
                solution=Solution(
                    question_id=task.scope.question_id,
                    reasoning="Synthetic tool observation.",
                    answer=receipt.value,
                    status="solved",
                ),
                receipt_ids=(receipt.id,),
            )
        if kind == "calculate_rational":
            return CalculateRational.model_validate(action)
        return TERMINAL.validate_python(action)


class FakeRunner:
    """One in-memory session per task, one receipt registry, bounded pure arithmetic."""

    def __init__(self, provider):
        self.provider = provider
        self.issued = {}
        self.used = False

    def run(self, task):
        if self.used:
            raise ValueError("Create a fresh fake session for each question")
        self.used = True

        def pack(terminal):
            return RunResult(
                scope=task.scope,
                terminal=terminal,
                receipts=tuple(self.issued.values()),
            )

        if task.unsupported:
            return pack(Defer(reason=task.unsupported, detail="Only P3 text is supported."))
        for _ in range(task.policy.max_steps):
            try:
                action = self.provider.step(task, tuple(self.issued.values()))
            except FakeModelError:
                return pack(Defer(reason="model_error", detail="Synthetic provider failed."))
            except ValidationError:
                return pack(Defer(reason="invalid_terminal", detail="Invalid scripted response."))
            if isinstance(action, (Finish, Defer)):
                return pack(action)
            if len(self.issued) >= task.policy.max_tool_calls:
                return pack(Defer(reason="limit", detail="Tool call limit reached."))
            values = (action.numerator, action.denominator)
            if any(abs(n).bit_length() > task.policy.max_integer_bits for n in values):
                return pack(Defer(reason="limit", detail="Arithmetic argument limit reached."))
            status, value = "error", "Non-terminating decimal or zero denominator."
            if action.denominator:
                number = Fraction(*values)
                denominator = number.denominator
                for prime in (2, 5):
                    while denominator % prime == 0:
                        denominator //= prime
                if denominator == 1:
                    # Integer long division avoids float rounding, including negative zero.
                    whole, remainder = divmod(abs(number.numerator), number.denominator)
                    digits = ""
                    while remainder:
                        digit, remainder = divmod(remainder * 10, number.denominator)
                        digits += str(digit)
                    value = ("-" if number < 0 else "") + str(whole)
                    value += "," + digits if digits else ""
                    status = "ok"
            receipt = Receipt(
                id=f"receipt-{len(self.issued) + 1}",
                scope=task.scope,
                args_hash=content_hash(action.model_dump()),
                status=status,
                value=value,
            )
            self.issued[receipt.id] = receipt
        return pack(Defer(reason="limit", detail="Step limit reached."))


def adapt(task, result, issued):
    """Fake authority boundary: validate code-issued receipts before accepting a Finish."""
    if result.scope != task.scope:
        return Defer(reason="receipt_rejected", detail="Foreign or stale result envelope.")
    terminal, receipts = result.terminal, result.receipts
    if isinstance(terminal, Defer):
        return terminal  # No Solution, key, verification or publication authority.
    ids = terminal.receipt_ids
    if (
        len(set(ids)) != len(ids)
        or set(ids) != set(issued)
        or tuple(r.id for r in receipts) != ids
        or any(r.scope != task.scope or issued.get(r.id) != r for r in receipts)
        or any(r.status != "ok" for r in receipts)
    ):
        return Defer(reason="receipt_rejected", detail="Missing, forged or foreign receipt.")
    solution = Solution.model_validate(terminal.solution.model_dump())
    invalid_answer = solution.status == "solved" and (
        not re.fullmatch(NUMERIC_ANSWER_PATTERN, solution.answer)
        or len(solution.answer) > MAX_ANSWER_CHARACTERS
    )
    if solution.question_id != task.scope.question_id or invalid_answer:
        return Defer(reason="invalid_terminal", detail="Wrong question or P3 answer format.")
    return SingleQuestionSolutions(entries=[solution])


class FakePublication:
    """Illustrative in-memory projection only; deliberately not a production job store."""

    def __init__(self, raw):
        self.raw = deepcopy(raw)
        self.revision = 1
        self.state = "PENDING"
        self.approval = None

    @property
    def paper(self):
        return {
            "schema_version": "issue54-simulated-paper-v1",
            "revision": self.revision,
            "questions": student_view([Question.model_validate(self.raw)]),
            "verification_status": self.state,
        }

    @property
    def binding(self):
        return self.revision, content_hash(self.paper)

    def apply(self, result):
        entry = None if isinstance(result, Defer) else result.entries[0].model_dump()
        check, _ = compare_answer(self.raw, entry)
        state = {"matched": "VERIFIED", "mismatched": "FLAGGED", "needs_recheck": "PENDING"}[check]
        if state != self.state:
            self.revision += 1
            self.state = state
            self.approval = None
        return check

    def teacher_approve(self):
        self.approval = self.binding

    def export_student(self):
        if self.approval != self.binding:
            raise ValueError("Teacher approval required for this revision and hash")
        return deepcopy(self.paper)


def run_suite():
    data = fixtures()
    policy = Policy.model_validate(data["policy"])
    rows = []
    for case in data["cases"]:
        job = fixture_job(case)
        task = make_task(job, "P3-1", policy)
        provider = FakeProvider(case["script"])
        runner = FakeRunner(provider)
        run_result = runner.run(task)
        result = adapt(task, run_result, runner.issued)
        publication = FakePublication(job["rawQuestions"][0])
        observed = {
            "terminal": "defer" if isinstance(result, Defer) else "finish",
            "status": None if isinstance(result, Defer) else result.entries[0].status,
            "check": publication.apply(result),
        }
        rows.append(
            {
                "case": case["id"],
                **observed,
                "matches_expected": observed == case["expected"],
                "fake_provider_turns": len(provider.seen),
                "fake_tool_receipts": len(run_result.receipts),
                "teacher_approved": publication.approval is not None,
            }
        )
    return {
        "schema_version": "issue54-report-v1",
        "offline_only": True,
        "live_requests": 0,
        "live_cost": None,
        "cases": rows,
    }


if __name__ == "__main__":
    report = run_suite()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if all(row["matches_expected"] for row in report["cases"]) else 1)
