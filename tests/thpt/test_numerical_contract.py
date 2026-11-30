"""Exact arithmetic receipts are checked by code, independently of agent agreement."""

import asyncio
import json
from fractions import Fraction

import pytest
from pydantic import ValidationError

from exam_baseline.core.contracts import Completion
from exam_baseline.core.numerics import Calculation, finalize, verify_final
from exam_baseline.thpt.agents import ComposerAgent, SectionSolverAgent
from exam_baseline.thpt.orchestrator import Orchestrator
from exam_baseline.thpt.rendering import student_view
from exam_baseline.ui.jobs import _question_verification
from tests.thpt.test_generation import question, request
from tests.thpt.test_repairs import pool

STEM = "Cho $A=1{,}0004$, $B=1{,}0004$. Tính $A+B$, làm tròn đến số thập phân thứ 3."


def receipt():
    return Calculation(inputs={"A": "1.0004", "B": "1.0004"}, expression="A+B")


def test_sum_keeps_exact_givens_and_rounds_only_the_final_result():
    calculation = receipt()
    assert calculation.exact() == Fraction("2.0008")
    assert finalize(calculation.exact(), 3) == "2,001"
    verify_final(calculation, STEM, "2,001")
    verify_final(calculation, "Không làm tròn trung gian. " + STEM, "2,001")
    with pytest.raises(ValueError, match="final step"):
        verify_final(calculation, STEM, "2,000")
    with pytest.raises(ValueError, match="convention"):
        verify_final(calculation, "Làm tròn đến hàng đơn vị theo half-even.", "2")


def test_teacher_status_requires_both_exact_receipts_even_after_manual_resolve():
    raw = question(request().slots[-1]).model_dump()
    solved = dict(
        question_id=raw["id"], answer=raw["answer"], status="solved", calculation=raw["calculation"]
    )
    assert (
        _question_verification(raw, solved, False, require_calculation=True)["answerCheck"]
        == "matched"
    )
    solved["calculation"] = None
    assert (
        _question_verification(raw, solved, False, require_calculation=True)["answerCheck"]
        == "needs_recheck"
    )


@pytest.mark.parametrize("expression", ["round(A, 3)+B", "__import__('os')", "A//B", "A**101"])
def test_tools_cannot_round_or_execute_code_in_intermediate_steps(expression):
    with pytest.raises(ValidationError):
        Calculation(inputs={"A": "1.0004", "B": "1.0004"}, expression=expression)


def test_rounded_intermediate_claims_and_overwrites_are_rejected():
    for step in (
        dict(name="first", expression="A", claimed_exact="1.000"),
        dict(name="A", expression="1"),
    ):
        with pytest.raises(ValidationError):
            Calculation(inputs={"A": "1.0004"}, steps=[step], expression="A")
    calculation = Calculation(
        inputs={"A": "1/3"},
        steps=[dict(name="B", expression="A*3", claimed_exact="1")],
        expression="B",
    )
    assert calculation.exact() == 1


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("2*2^4/4", "8"),
        ("2*2**4/4", "8"),
        ("2^3^2", "512"),
        ("-2^2", "-4"),
        ("2^-2", "1/4"),
        ("2^3+1", "9"),
    ],
)
def test_mathematical_power_alias_preserves_exact_precedence(expression, expected):
    assert Calculation(expression=expression).exact() == Fraction(expected)


@pytest.mark.parametrize("expression", ["2^101", "2^(1/3)", "True^2", "2^^3"])
def test_power_alias_does_not_bypass_exact_arithmetic_limits(expression):
    with pytest.raises(ValidationError):
        Calculation(expression=expression)


def test_seed101_intermediate_mismatch_is_rejected_with_actionable_exact_feedback():
    with pytest.raises(ValidationError) as exc:
        Calculation(
            steps=[dict(name="term1", expression="2*2*2*2/4", claimed_exact="8")],
            expression="term1",
        )
    message = str(exc.value)
    assert "term1" in message and "evaluates exactly to 4, not claimed 8" in message
    correct = Calculation(
        steps=[dict(name="term1", expression="2*2^4/4", claimed_exact="8")], expression="term1"
    )
    assert correct.exact() == 8


def test_agent_receives_exact_mismatch_and_recomputes_without_rounding():
    item = question(request().slots[-1]).model_dump()
    item.update(stem="Tính $2\\cdot 2\\cdot 2\\cdot 2/4$. Ghi kết quả chính xác, không làm tròn.")

    class Responses:
        calls = []

        async def complete(self, prompt):
            data = json.loads(prompt.user)
            self.calls.append(data)
            value = "8" if len(self.calls) == 1 else "4"
            if len(self.calls) == 2:
                assert (
                    "evaluates exactly to 4, not claimed 8"
                    in data["contract_feedback"]["fields"][0]["message"]
                )
            calculation = dict(
                expression="term1",
                steps=[dict(name="term1", expression="2*2*2*2/4", claimed_exact=value)],
            )
            return Completion(
                json.dumps({"questions": [{**item, "answer": value, "calculation": calculation}]}),
                "synthetic-power-repair",
            )

    provider = Responses()
    output, _ = asyncio.run(ComposerAgent().run(provider, {}))
    assert output.questions[0].answer == "4" and len(provider.calls) == 2


@pytest.mark.parametrize(
    ("value", "digits", "expected"),
    [
        ("2.675", 2, "2,68"),
        ("-2.675", 2, "-2,68"),
        ("1.2345", 3, "1,235"),
        ("150", -2, "200"),
        ("-150", -2, "-200"),
        ("1/3", 3, "0,333"),
        ("1.25", None, "1,25"),
    ],
)
def test_final_rounding_has_no_binary_float_or_intermediate_quantization(value, digits, expected):
    assert finalize(Fraction(value), digits) == expected


@pytest.mark.parametrize("expression", ["1/0", "sin(1)", "sqrt(-2)", "1e9999"])
def test_unsupported_arithmetic_is_not_fabricated(expression):
    with pytest.raises(ValidationError):
        Calculation(expression=expression)
    with pytest.raises(ValueError, match="nonterminating"):
        finalize(Fraction(1, 3), None)
    with pytest.raises(ValueError, match="nonterminating"):
        finalize(Calculation(expression="sqrt(2)").exact(), None)


def test_certified_square_root_intervals_verify_p3_rounding_and_reject_fake_claims():
    from exam_baseline.thpt.p2 import ExactComparison

    # Real cases from runs 449d786d (P3-3) and ba59147b (P3-2, P3-3)
    assert finalize(Calculation(expression="sqrt(162)").exact(), 2) == "12,73"
    assert finalize(Calculation(expression="15/sqrt(34)").exact(), 2) == "2,57"
    assert finalize(Calculation(expression="12*sqrt(10)/13").exact(), 1) == "2,9"
    assert finalize(Calculation(expression="2^(1/2)").exact(), 2) == "1,41"
    verify_final(
        Calculation(
            steps=[dict(name="d", expression="15/sqrt(34)")],
            expression="d",
        ),
        "Tính khoảng cách. Làm tròn kết quả đến hàng phần trăm.",
        "2,57",
    )
    # Wrong rounding on an irrational radical is still rejected.
    with pytest.raises(ValueError, match="final step"):
        verify_final(
            Calculation(expression="15/sqrt(34)"),
            "Tính khoảng cách. Làm tròn kết quả đến hàng phần trăm.",
            "2,58",
        )
    # Rounded claimed_exact on a radical step is rejected (no intermediate rounding).
    with pytest.raises(ValidationError, match="omit claimed_exact"):
        Calculation(
            steps=[dict(name="d", expression="15/sqrt(34)", claimed_exact="2.57")],
            expression="d",
        )
    # Disjoint radical inequality is certified; overlapping radical equality requires squaring.
    assert ExactComparison(
        lhs=Calculation(expression="sqrt(173)/3"),
        relation="gt",
        rhs=Calculation(expression="4"),
    ).result()
    with pytest.raises(ValueError, match="square both sides"):
        ExactComparison(
            lhs=Calculation(expression="sqrt(8)"),
            relation="eq",
            rhs=Calculation(expression="2*sqrt(2)"),
        ).result()


@pytest.mark.parametrize("role", ["composer", "solver"])
def test_agent_rejects_wrong_final_rounding_then_accepts_corrected_answer(role):
    item = question(request().slots[-1]).model_dump()
    item.update(stem=STEM, answer="2,001", calculation=receipt().model_dump())

    class Responses:
        calls = []

        async def complete(self, prompt):
            self.calls.append(json.loads(prompt.user))
            answer = "2,000" if len(self.calls) == 1 else "2,001"
            if role == "composer":
                data = {"questions": [{**item, "answer": answer}]}
            else:
                data = {
                    "entries": [
                        dict(
                            question_id=item["id"],
                            answer=answer,
                            reasoning="Exact sum first, final rounding last.",
                            status="solved",
                            calculation=receipt().model_dump(),
                        )
                    ]
                }
            return Completion(json.dumps(data), "synthetic-numerical-contract")

    provider = Responses()
    agent = ComposerAgent() if role == "composer" else SectionSolverAgent()
    data = (
        {}
        if role == "composer"
        else {"questions": student_view([type(question(request().slots[-1])).model_validate(item)])}
    )
    asyncio.run(agent.run(provider, data))
    assert len(provider.calls) == 2
    if role == "solver":
        assert "calculation" not in provider.calls[0]["questions"][0]
        assert "answer" not in provider.calls[0]["questions"][0]


@pytest.mark.parametrize("repair_provides_evidence", [False, True])
def test_missing_evidence_stays_flagged_until_exact_receipts_are_supplied(
    tmp_path, repair_provides_evidence
):
    providers = pool(positive_only=True)
    compose, solve = providers["composer"].complete, providers["solver"].complete
    solves = 0

    async def composer(prompt):
        response = await compose(prompt)
        data = json.loads(response.text)
        if not json.loads(prompt.user).get("feedback") or not repair_provides_evidence:
            for q in data["questions"]:
                if q["id"].startswith("P3-"):
                    q["calculation"] = None
        return Completion(json.dumps(data), response.model)

    async def solver(prompt):
        nonlocal solves
        response = await solve(prompt)
        data = json.loads(response.text)
        if data["entries"][0]["question_id"].startswith("P3-"):
            solves += 1
            if solves == 1 or not repair_provides_evidence:
                for s in data["entries"]:
                    s["calculation"] = None
        return Completion(json.dumps(data), response.model)

    providers["composer"].complete, providers["solver"].complete = composer, solver
    report = asyncio.run(Orchestrator(providers).run(request(), tmp_path / "exam"))
    entries = report["question_repairs"]["questions"]
    assert {e["question_id"] for e in entries} == {f"P3-{i}" for i in range(1, 7)}
    assert all(e["after_check"] == "matched" for e in entries)
    assert all(
        e["status"] == ("changed_matched" if repair_provides_evidence else "needs_review")
        for e in entries
    )
