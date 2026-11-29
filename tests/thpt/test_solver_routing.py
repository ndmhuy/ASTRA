"""P2 conclusions come from exact evidence; Solver faults cannot rewrite Writer content."""

import asyncio
import json

import pytest
from pydantic import ValidationError

from exam_baseline.core.contracts import Completion
from exam_baseline.thpt.models import Illustrations, P2Solution, Review, Solution, Solutions
from exam_baseline.thpt.orchestrator import Orchestrator, compare_answer
from exam_baseline.thpt.p2 import PolynomialComparison
from exam_baseline.thpt.repairs import repair_flagged
from tests.thpt.test_generation import p2_solve_fixture, question, request


def test_p2_rejects_claim_that_disagrees_with_exact_check():
    entry = p2_solve_fixture("P2-1")
    entry["statement_solutions"][0]["conclusion"] = False
    with pytest.raises(ValidationError, match="contradicts exact"):
        P2Solution.model_validate(entry)


def test_p2_rejects_redundant_wrong_final_answer_and_free_verdict_in_method():
    entry = p2_solve_fixture("P2-1")
    with pytest.raises(ValidationError, match="answer contradicts"):
        P2Solution.model_validate({**entry, "answer": "a: Sai; b: Đúng; c: Đúng; d: Đúng"})
    entry["statement_solutions"][0]["method"] = "Phép tính cho thấy khẳng định sai."
    with pytest.raises(ValidationError, match="truth verdict only"):
        P2Solution.model_validate(entry)


def test_p2_conclusions_and_rendered_reasoning_survive_checkpoint_roundtrip():
    solved = P2Solution.model_validate(p2_solve_fixture("P2-1"))
    assert solved.answer == "a: Đúng; b: Đúng; c: Đúng; d: Đúng"
    assert "Kết luận a: Đúng" in solved.reasoning
    assert P2Solution.model_validate_json(solved.model_dump_json()) == solved


@pytest.mark.parametrize("labels", [["a", "b", "c", "c"], ["b", "a", "c", "d"]])
def test_p2_rejects_missing_or_reordered_statement_ids(labels):
    entry = p2_solve_fixture("P2-1")
    for item, label in zip(entry["statement_solutions"], labels, strict=True):
        item["label"] = label
    with pytest.raises(ValidationError, match="once in order"):
        P2Solution.model_validate(entry)


@pytest.mark.parametrize("unresolved", [False, True])
def test_solver_only_repair_preserves_writer_and_blindness_and_is_bounded(unresolved):
    payload = request()
    questions = [question(s) for s in payload.slots]
    questions[12].solution = "PRIVATE_WRITER_KEY_NEVER_VISIBLE"
    original = [q.model_dump() for q in questions]
    entries = []
    for q in questions:
        answer = (
            "a: Sai; b: Đúng; c: Đúng; d: Đúng"
            if q.id == "P2-1"
            else ("a: Đúng; b: Đúng; c: Đúng; d: Đúng" if q.id.startswith("P2-") else q.answer)
        )
        entries.append(
            Solution(question_id=q.id, answer=answer, reasoning="Own prior solve.", status="solved")
        )
    solutions = Solutions(entries=entries)
    review = Review(
        decision="needs_revision",
        checked_ids=[q.id for q in questions],
        issues=["PRIVATE_REVIEWER_ANSWER_NEVER_VISIBLE"],
        question_issues=[
            dict(
                question_id="P2-1",
                kind="solution",
                target="solver",
                message="PRIVATE_REVIEWER_ANSWER_NEVER_VISIBLE",
            )
        ],
    )
    calls = []

    class Provider:
        async def complete(self, prompt):
            assert "PRIVATE_WRITER_KEY_NEVER_VISIBLE" not in prompt.user
            assert "PRIVATE_REVIEWER_ANSWER_NEVER_VISIBLE" not in prompt.user
            data = json.loads(prompt.user)
            assert all(
                not ({"answer", "solution", "calculation"} & set(q)) for q in data["questions"]
            )
            assert [q["id"] for q in data["questions"]] == ["P2-1"]
            entry = p2_solve_fixture("P2-1")
            if unresolved:
                entry["statement_solutions"][0]["conclusion"] = False
            return Completion(json.dumps({"entries": [entry]}), "synthetic-solver-route")

    async def call(agent, data, revision, validate=None, *, part=None):
        calls.append(agent.role)
        assert agent.role == "solver" and revision == 2
        response, _ = await agent.run(Provider(), data)
        validate(response)
        return response

    result = asyncio.run(
        repair_flagged(
            Orchestrator({}), call, payload, questions, Illustrations(), solutions, review, 2
        )
    )
    updated, _, solved, report = result
    assert [q.model_dump() for q in updated] == original
    assert calls == ["solver"]
    item = report.questions[0]
    assert item.repair_target == "solver" and item.changed_fields == []
    assert item.status == ("needs_review" if unresolved else "unchanged_matched")
    if unresolved:
        assert item.before_solver == item.after_solver and item.failure
    else:
        assert (
            compare_answer(updated[12].model_dump(), solved.entries[12].model_dump())[0]
            == "matched"
        )


def test_polynomial_identity_compares_all_exact_coefficients():
    check = PolynomialComparison(
        lhs_coefficients=["1.0004", "2/3"],
        rhs_coefficients=["2501/2500", "4/6", "0"],
        relation="eq",
    )
    assert check.result() is True
    changed = check.model_copy(update={"rhs_coefficients": ["1", "2/3"]})
    assert changed.result() is False  # no intermediate rounding of 1.0004
    same_at_zero = PolynomialComparison(
        lhs_coefficients=["5", "6"], rhs_coefficients=["5", "4"], relation="eq"
    )
    assert same_at_zero.result() is False


def test_false_statement_uses_failed_original_equality_and_derived_summary():
    entry = p2_solve_fixture("P2-1")
    statement = entry["statement_solutions"][0]
    statement["checks"] = [
        dict(
            kind="polynomial",
            lhs_coefficients=["5", "6"],
            rhs_coefficients=["5", "4"],
            relation="eq",
        )
    ]
    statement["conclusion"] = False
    solved = P2Solution.model_validate(entry)
    assert solved.answer.startswith("a: Sai;")
    assert "Kết luận a: Sai" in solved.reasoning
    statement["checks"][0]["relation"] = "ne"
    with pytest.raises(ValidationError, match="contradicts exact"):
        P2Solution.model_validate(entry)


def test_p2_feedback_reports_every_contradicting_statement_with_exact_operands():
    entry = p2_solve_fixture("P2-1")
    for index in (0, 3):
        entry["statement_solutions"][index]["conclusion"] = False
    with pytest.raises(ValidationError) as error:
        P2Solution.model_validate(entry)
    messages = str(error.value)
    assert "P2 a:" in messages and "P2 d:" in messages
    assert "eq" in messages
