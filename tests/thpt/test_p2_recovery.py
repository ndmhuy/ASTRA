"""Recover invalid independent evidence without inventing a verified answer."""

import asyncio
import json
from fractions import Fraction

import pytest
from pydantic import ValidationError

from exam_baseline.core.contracts import ProviderError
from exam_baseline.core.numerics import Calculation
from exam_baseline.thpt.agents import SectionSolverAgent
from exam_baseline.thpt.models import P2Solution
from exam_baseline.thpt.orchestrator import Orchestrator, compare_answer
from exam_baseline.thpt.rendering import student_view
from exam_baseline.thpt.runtime import ContractError, RecordingProvider
from tests.thpt.test_generation import p2_solve_fixture, question, request
from tests.thpt.test_repairs import pool
from tests.thpt.test_runtime import Responses


@pytest.mark.parametrize(
    "method",
    [
        "Đạo hàm từng hạng tử, thu được đúng biểu thức đã nêu.",
        "Có hai nghiệm, không phải đúng một tiếp tuyến.",
        "Kiểm tra sai số của phép đo bằng phân số.",
    ],
)
def test_ordinary_wording_does_not_invalidate_exact_evidence(method):
    entry = p2_solve_fixture("P2-1")
    entry["statement_solutions"][0]["method"] = method
    assert P2Solution.model_validate(entry).status == "solved"


@pytest.mark.parametrize(
    "expression,expected",
    [
        ("sqrt(9)", "3"),
        ("(9/16)**(1/2)", "3/4"),
        ("abs(-4/3)", "4/3"),
        ("(2*1-(-2)+2*3-6)/((2**2+(-1)**2+2**2)**(1/2))", "4/3"),
        ("sqrt(1.00080016)", "1.0004"),
    ],
)
def test_roots_and_absolute_values_are_exact(expression, expected):
    assert Calculation(expression=expression).exact() == Fraction(expected)


@pytest.mark.parametrize(
    "expression",
    [
        "2**(1/3)",
        "sin(2)",
        "sqrt(-1)",
        "sqrt(9, 4)",
        "abs(x=1)",
        "__import__('os')",
        "round(sqrt(9), 2)",
    ],
)
def test_new_operations_never_approximate_or_allow_arbitrary_calls(expression):
    with pytest.raises(ValidationError):
        Calculation(expression=expression)


def invalid_packet():
    entries = [p2_solve_fixture(f"P2-{i}") for i in (1, 2)]
    entries[0]["statement_solutions"][0]["checks"][0]["lhs"]["expression"] = "2**(1/3)"
    entries[0]["statement_solutions"][1]["conclusion"] = False
    return {"entries": entries}


def run_packet(packet, tmp_path, *, allow_soft_recovery=False, solver_repair=False):
    text = packet if isinstance(packet, str) else json.dumps(packet)
    provider = Responses([text, text])
    calls = []
    questions = student_view([question(s) for s in request().slots[12:14]])

    def check_solutions(solutions):
        if [entry.question_id for entry in solutions.entries] != [q["id"] for q in questions]:
            raise ValueError("Solver must cover P2 in matrix order")

    invocation = SectionSolverAgent(allow_soft_recovery=allow_soft_recovery).run(
        RecordingProvider(provider, "solver", 1, calls, tmp_path),
        {"questions": questions, **({"solver_repair": True} if solver_repair else {})},
        validate=check_solutions,
    )
    return invocation, calls, provider


def test_only_invalid_statements_become_unverified_with_raw_failure_preserved(tmp_path):
    invocation, calls, provider = run_packet(invalid_packet(), tmp_path)
    result, _ = asyncio.run(invocation)
    first, second = result.entries
    assert first.status == "ambiguous" and second.status == "solved"
    assert [s.conclusion for s in first.statement_solutions] == [None, None, True, True]
    assert "Unsupported arithmetic operation" in first.reasoning
    assert "contradicts exact" in first.reasoning
    assert (
        compare_answer(question(request().slots[12]).model_dump(), first.model_dump())[0]
        == "needs_recheck"
    )
    assert [c["status"] for c in calls] == ["invalid_contract", "invalid_contract"]
    assert calls[-1]["recovery"] == "unverified_p2_evidence"
    assert len(provider.requests) == 2
    assert json.loads((tmp_path / "call_02_solver_r1.txt").read_text()) == invalid_packet()
    assert type(result).model_validate_json(result.model_dump_json()) == result


@pytest.mark.parametrize("fault", ["truncated", "id", "labels", "extra"])
def test_unbound_or_malformed_packets_are_not_silently_recovered(fault, tmp_path):
    packet = invalid_packet()
    if fault == "truncated":
        packet = '{"entries": ['
    elif fault == "id":
        packet["entries"][0]["question_id"] = "P2-2"
    elif fault == "labels":
        packet["entries"][0]["statement_solutions"][0]["label"] = "b"
    else:
        packet["entries"][0]["invented_field"] = True
    invocation, calls, _ = run_packet(packet, tmp_path)
    with pytest.raises(ContractError):
        asyncio.run(invocation)
    assert len(calls) == 2


def test_soft_recovery_discards_duplicate_question_evidence(tmp_path):
    first = p2_solve_fixture("P2-1")
    packet = {"entries": [first, first]}
    invocation, _, _ = run_packet(packet, tmp_path, allow_soft_recovery=True)
    result, _ = asyncio.run(invocation)
    assert [entry.status for entry in result.entries] == ["ambiguous", "ambiguous"]
    assert all(
        statement.conclusion is None
        for entry in result.entries
        for statement in entry.statement_solutions
    )


@pytest.mark.parametrize("label", ["b", ["b"]])
def test_soft_recovery_skips_ambiguous_or_malformed_labels(label, tmp_path):
    first = p2_solve_fixture("P2-1")
    first["statement_solutions"][0]["label"] = label
    packet = {"entries": [first, p2_solve_fixture("P2-2")]}
    invocation, _, _ = run_packet(packet, tmp_path, allow_soft_recovery=True)
    result, _ = asyncio.run(invocation)
    assert result.entries[0].status == "ambiguous"
    assert [s.conclusion for s in result.entries[0].statement_solutions] == [
        None,
        None if label == "b" else True,
        True,
        True,
    ]
    assert result.entries[1].status == "solved"


def test_soft_recovery_warning_names_all_unverified_statements(tmp_path):
    packet = invalid_packet()
    unknown = packet["entries"][0]["statement_solutions"][2]
    unknown.update(checks=[], conclusion=None)
    invocation, calls, _ = run_packet(packet, tmp_path, allow_soft_recovery=True)
    result, _ = asyncio.run(invocation)
    assert [s.conclusion for s in result.entries[0].statement_solutions] == [None, None, None, True]
    assert "ý a, b, c " in calls[-1]["recovery_warnings"][0]["message"]


def test_solver_repair_cannot_replace_prior_evidence_with_soft_recovery(tmp_path):
    invocation, calls, _ = run_packet(
        invalid_packet(), tmp_path, allow_soft_recovery=True, solver_repair=True
    )
    with pytest.raises(ContractError):
        asyncio.run(invocation)
    assert all("recovery" not in call for call in calls)


def test_auth_failure_is_never_reported_as_unverified_success(tmp_path):
    provider = Responses([ProviderError("provider_auth_error", "Unauthorized", http_status=401)])
    data = {"questions": [{"id": "P2-1"}]}
    with pytest.raises(ProviderError):
        asyncio.run(SectionSolverAgent().run(provider, data))
    assert len(provider.requests) == 1


def test_generation_continues_with_flag_and_unchanged_writer(tmp_path):
    providers = pool(positive_only=True)
    solve = providers["solver"].complete

    async def broken_solver(prompt):
        completion = await solve(prompt)
        packet = json.loads(completion.text)
        for entry in packet["entries"]:
            if entry["question_id"] == "P2-1":
                entry["statement_solutions"][0]["conclusion"] = False
        return type(completion)(json.dumps(packet), completion.model)

    providers["solver"].complete = broken_solver
    report = asyncio.run(Orchestrator(providers).run(request(), tmp_path / "exam"))
    assert report["execution_status"] == "completed"
    repair = next(r for r in report["question_repairs"]["questions"] if r["question_id"] == "P2-1")
    assert repair["status"] == "needs_review" and repair["repair_target"] == "solver"
    assert repair["before"] == repair["after"]
    assert repair["after_solver"]["status"] == "ambiguous"


@pytest.mark.parametrize("field,value", [("answer", "a: Sai"), ("status", "unsolvable")])
def test_valid_checks_do_not_excuse_inconsistent_summary(field, value, tmp_path):
    packet = {"entries": [p2_solve_fixture("P2-1"), p2_solve_fixture("P2-2")]}
    packet["entries"][0][field] = value
    invocation, _, _ = run_packet(packet, tmp_path)
    result, _ = asyncio.run(invocation)
    assert result.entries[0].status == "ambiguous"
    assert all(s.conclusion is None for s in result.entries[0].statement_solutions)
    assert result.entries[1].status == "solved"


@pytest.mark.parametrize("allow_soft_recovery", [False, True])
def test_recovery_handles_out_of_order_entries_with_conflicting_summary(
    tmp_path, allow_soft_recovery
):
    first = p2_solve_fixture("P2-1")
    first["status"] = "unsolvable"
    packet = {"entries": [p2_solve_fixture("P2-2"), first]}
    invocation, calls, _ = run_packet(packet, tmp_path, allow_soft_recovery=allow_soft_recovery)

    result, _ = asyncio.run(invocation)

    assert [entry.question_id for entry in result.entries] == ["P2-1", "P2-2"]
    assert result.entries[0].status == "ambiguous"
    assert all(s.conclusion is None for s in result.entries[0].statement_solutions)
    assert result.entries[1].status == "solved"
    assert calls[-1]["recovery"] == "unverified_p2_evidence"


@pytest.mark.parametrize(
    "answer,stem,expression,accepted",
    [
        ("27,27%", "Biểu diễn dưới dạng phần trăm, làm tròn đến hàng phần trăm.", "300/11", True),
        ("27,27 %", "Tính theo phần trăm, làm tròn đến hàng phần trăm.", "300/11", True),
        ("27,28%", "Biểu diễn dưới dạng phần trăm, làm tròn đến hàng phần trăm.", "300/11", False),
        ("27,27%", "Tính xác suất, làm tròn đến hàng phần trăm.", "3/11", False),
        ("27,27%", "Biểu diễn dưới dạng phần trăm, làm tròn đến hàng phần trăm.", "3/11", False),
    ],
)
def test_percent_suffix_requires_explicit_unit_and_exact_final_check(
    answer, stem, expression, accepted
):
    from exam_baseline.thpt.models import SingleAnswerSolution

    entry = dict(
        question_id="P3-6",
        answer=answer,
        reasoning="Giữ 300/11 đến bước cuối.",
        status="solved",
        calculation=dict(expression=expression),
    )
    context = {"questions": [{"id": "P3-6", "stem": stem}]}
    if accepted:
        result = SingleAnswerSolution.model_validate(entry, context=context)
        assert result.answer == "27,27"
        assert result.calculation.exact() == Fraction(300, 11)
    else:
        with pytest.raises(ValidationError):
            SingleAnswerSolution.model_validate(entry, context=context)
