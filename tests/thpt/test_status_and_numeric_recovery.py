"""A bounded correction must repair the actual schema/evidence without inventing values."""

import asyncio
import json

import pytest
from pydantic import ValidationError

from exam_baseline.core.contracts import Completion
from exam_baseline.core.numerics import Calculation
from exam_baseline.thpt.agents import ComposerAgent, SectionSolverAgent
from exam_baseline.thpt.models import Review, SingleAnswerSolution
from exam_baseline.thpt.rendering import student_view
from exam_baseline.thpt.runtime import ContractError
from tests.thpt.test_generation import question, request


@pytest.mark.parametrize("corrected", [True, False])
def test_solver_reasks_for_per_entry_status_without_defaulting_a_batch_status(corrected):
    questions = [question(slot) for slot in request().slots[:3]]
    data = {"questions": student_view(questions), "drawings": {"drawings": []}}
    independent_statuses = ["solved", "ambiguous", "unsolvable"]

    class Provider:
        calls = []

        async def complete(self, prompt):
            payload = json.loads(prompt.user)
            self.calls.append(payload)
            if len(self.calls) == 2:
                feedback = payload["contract_feedback"]
                assert feedback["required_question_ids"] == [q.id for q in questions]
                assert feedback["entry_status_schema"]["enum"] == independent_statuses
                assert "Every entries[i]" in feedback["instruction"]
                assert "never a root status" in feedback["instruction"]
                assert all(
                    "status" not in row
                    for row in json.loads(feedback["previous_response"])["entries"]
                )
            entries = [
                dict(question_id=q.id, answer="A", reasoning="Independent reasoning.")
                for q in questions
            ]
            output = dict(entries=entries, status="solved")
            if corrected and len(self.calls) == 2:
                del output["status"]
                for entry, status in zip(entries, independent_statuses, strict=True):
                    entry["status"] = status
            return Completion(json.dumps(output), "synthetic-status-recovery")

    provider = Provider()
    if corrected:
        response, _ = asyncio.run(SectionSolverAgent().run(provider, data))
        assert [entry.status for entry in response.entries] == independent_statuses
    else:
        with pytest.raises(ContractError) as error:
            asyncio.run(SectionSolverAgent().run(provider, data))
        assert any(f["location"] == ["entries", 0, "status"] for f in error.value.fields)
    assert len(provider.calls) == 2
    assert all("answer" not in q and "calculation" not in q for q in data["questions"])


def mean_receipt(claimed_integral="18", claimed_average="9"):
    return dict(
        inputs={"a": "0", "b": "2", "factor": "1/2"},
        steps=[
            dict(
                name="integral",
                expression="(3*b**2+3*b)-(3*a**2+3*a)",
                claimed_exact=claimed_integral,
            ),
            dict(name="average", expression="factor*integral", claimed_exact=claimed_average),
        ],
        expression="average",
    )


def test_invalid_trace_reports_every_dependent_exact_value_but_is_still_rejected():
    raw = mean_receipt("14", "7")
    with pytest.raises(ValidationError) as error:
        Calculation.model_validate(raw)
    message = str(error.value)
    assert "evaluates exactly to 18, not claimed 14" in message
    assert "evaluates exactly to 9, not claimed 7" in message
    assert "Final expression 'average' evaluates exactly to 9 before any final rounding" in message
    assert "answer and written solution" in message
    assert raw["steps"][0]["claimed_exact"] == "14"  # no tool-side rewrite
    assert Calculation.model_validate(mean_receipt()).exact() == 9


@pytest.mark.parametrize("bad_trace", [True, False])
@pytest.mark.parametrize("stale_answer", [True, False])
def test_targeted_p3_correction_updates_trace_and_answer_together(bad_trace, stale_answer):
    req = request()
    rows = [question(slot).model_dump() for slot in req.slots if slot.part == "P3"]
    rows[2].update(
        stem="Cho $f(x)=6x+3$ trên $[0;2]$. Tính giá trị trung bình của hàm số. "
        "Ghi kết quả chính xác, không làm tròn.",
        answer="7",
        solution="Tính tích phân rồi chia độ dài đoạn.",
        calculation=mean_receipt("14", "7") if bad_trace else mean_receipt(),
    )
    original_stem = rows[2]["stem"]

    class Provider:
        calls = []

        async def complete(self, prompt):
            payload = json.loads(prompt.user)
            self.calls.append(payload)
            if len(self.calls) == 1:
                return Completion(json.dumps(dict(questions=rows)), "synthetic-stale-answer")
            feedback = payload["contract_feedback"]
            assert [q["id"] for q in feedback["previous_questions"]] == ["P3-3"]
            assert [s["id"] for s in payload["slots"]] == ["P3-3"]
            assert feedback["previous_questions"][0]["stem"] == original_stem
            message = feedback["fields"][0]["message"]
            assert ("evaluates exactly to 9" if bad_trace else "required answer='9'") in message
            assert "answer field" in prompt.system and "written solution together" in prompt.system
            correction = {
                **rows[2],
                "calculation": mean_receipt(),
                "answer": "7" if stale_answer else "9",
                "solution": "Tích phân bằng $18$; giá trị trung bình bằng $18/2=9$.",
            }
            return Completion(json.dumps(dict(questions=[correction])), "synthetic-stale-answer")

    provider = Provider()
    data = ComposerAgent().data(req, "P3", "", None)
    if stale_answer:
        with pytest.raises(ContractError) as error:
            asyncio.run(ComposerAgent().run(provider, data))
        assert "required answer='9'" in str(error.value.fields)
    else:
        response, _ = asyncio.run(ComposerAgent().run(provider, data))
        assert response.questions[2].answer == "9"
        assert response.questions[2].stem == original_stem
        assert response.questions[2].calculation.exact() == 9
        assert all(q.model_dump() == rows[i] for i, q in enumerate(response.questions) if i != 2)
    assert len(provider.calls) == 2


@pytest.mark.parametrize("index", [0, -1])
def test_p1_p3_wire_schema_does_not_advertise_p2_fields(index):
    data = {"questions": student_view([question(request().slots[index])])}
    schema = SectionSolverAgent().contract(data).model_json_schema()
    encoded = json.dumps(schema)
    assert "statement_solutions" not in encoded
    assert "P2StatementSolve" not in encoded
    assert "PolynomialComparison" not in encoded
    with pytest.raises(ValidationError):
        SingleAnswerSolution(
            question_id=data["questions"][0]["id"],
            answer="1",
            reasoning="Independent.",
            status="solved",
            label="a",
        )
    solved = SingleAnswerSolution.model_validate(
        dict(
            question_id=data["questions"][0]["id"],
            answer="1",
            reasoning="Independent.",
            status="solved",
            statement_solutions=[],
        )
    )
    assert "statement_solutions" not in solved.model_dump()


def test_symbolic_numeric_step_names_are_reported_without_arbitrary_substitution():
    with pytest.raises(ValidationError, match="Unbound calculation variable 't'"):
        Calculation(steps=[dict(name="primitive", expression="4*t**2+t")], expression="39")
    correct = Calculation(
        inputs={"a": "0", "b": "3"},
        steps=[dict(name="distance", expression="(4*b**2+b)-(4*a**2+a)", claimed_exact="39")],
        expression="distance",
    )
    assert correct.exact() == 39


def test_reviewer_bound_issues_are_actionable_without_a_duplicate_summary():
    raw = dict(
        decision="needs_revision",
        checked_ids=[slot.id for slot in request().slots],
        question_issues=[
            dict(
                question_id="P2-1",
                kind="solution",
                target="solver",
                message="Check the independent conclusion against its evidence.",
            )
        ],
    )
    review = Review.model_validate(raw)
    assert review.issues == [] and review.question_issues[0].target == "solver"
    with pytest.raises(ValidationError):
        Review.model_validate({**raw, "decision": "approved"})
    with pytest.raises(ValidationError):
        Review.model_validate({**raw, "question_issues": []})
    with pytest.raises(ValidationError):
        Review.model_validate(
            {
                **raw,
                "question_issues": [
                    dict(
                        question_id="P2-99", kind="solution", message="Unbound ID remains invalid."
                    )
                ],
            }
        )
