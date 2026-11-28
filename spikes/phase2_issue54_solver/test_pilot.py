"""Offline behavioral controls for the issue #54 prototype; no production integration."""

import json
import socket
import subprocess

import httpx
import pytest
from pydantic import ValidationError

from exam_baseline.thpt.models import SingleQuestionSolutions
from spikes.phase2_issue54_solver.pilot import (
    TERMINAL,
    Defer,
    FakeProvider,
    FakePublication,
    FakeRunner,
    Finish,
    Policy,
    adapt,
    fixture_job,
    fixtures,
    make_task,
    run_suite,
)

DATA = fixtures()
CASES = {case["id"]: case for case in DATA["cases"]}
POLICY = Policy.model_validate(DATA["policy"])


def exercise(name="valid_hard", *, script=None, policy=POLICY):
    case = CASES[name]
    job = fixture_job(case)
    task = make_task(job, "P3-1", policy)
    provider = FakeProvider(case["script"] if script is None else script)
    runner = FakeRunner(provider)
    outcome = runner.run(task)
    return job, task, provider, runner, outcome


@pytest.mark.parametrize("case", DATA["cases"], ids=lambda c: c["id"])
def test_fixture_outcomes_and_teacher_gate(case):
    job, task, _, runner, outcome = exercise(case["id"])
    result = adapt(task, outcome, runner.issued)
    publication = FakePublication(job["rawQuestions"][0])
    assert publication.apply(result) == case["expected"]["check"]
    if isinstance(result, Defer):
        assert case["expected"]["terminal"] == "defer"
        assert not hasattr(result, "answer")
    else:
        assert isinstance(result, SingleQuestionSolutions)
        assert result.entries[0].status == case["expected"]["status"]
    assert publication.raw["answer"] == case["composer_key"]
    with pytest.raises(ValueError, match="Teacher approval"):
        publication.export_student()


def test_blind_view_is_allowlisted_and_independent_of_private_context():
    job = fixture_job(CASES["valid_easy"])
    original = make_task(job, "P3-1", POLICY)
    job["rawQuestions"][0].update(answer="999", solution="REPLACED_PRIVATE_SOLUTION")
    other = {**job["rawQuestions"][0], "id": "P3-2", "stem": "OTHER_QUESTION_SENTINEL"}
    job["rawQuestions"].append(other)
    job["history"].append("MORE_OTHER_HISTORY")
    job["drawings"]["drawings"].append({"question_id": "P3-1", "bytes": "UNPASSED_IMAGE"})
    task = make_task(job, "P3-1", POLICY)
    assert task == original
    student = json.loads(task.student_json)
    assert student == {
        "questions": [
            {"id": "P3-1", "stem": CASES["valid_easy"]["stem"], "choices": {}, "statements": []}
        ],
        "drawings": {"drawings": []},
    }
    provider = FakeProvider(CASES["valid_easy"]["script"])
    FakeRunner(provider).run(task)
    assert provider.seen == [(task.student_json, ())]
    wire = task.model_dump_json()
    for forbidden in ("999", "SOLUTION", "HISTORY", "IMAGE", "OTHER_QUESTION", '"answer"'):
        assert forbidden not in wire
    with pytest.raises(ValidationError, match="frozen"):
        task.scope.revision = 2


def test_image_and_p1_requests_defer_before_any_fake_provider_turn():
    job = fixture_job(CASES["valid_easy"])
    job["rawQuestions"][0]["illustration_request"] = "Draw synthetic axes through the origin."
    task = make_task(job, "P3-1", POLICY)
    provider = FakeProvider([])
    assert FakeRunner(provider).run(task).terminal.reason == "image_not_passed"
    assert "synthetic axes" not in task.student_json
    job["rawQuestions"][0].update(
        id="P1-1",
        choices={"A": "1", "B": "2", "C": "3", "D": "4"},
        answer="A",
        illustration_request=None,
    )
    task = make_task(job, "P1-1", POLICY)
    assert FakeRunner(provider).run(task).terminal.reason == "unsupported_scope"
    assert provider.seen == []


def test_direct_finish_and_tool_observation_change_the_next_action():
    _, task, provider, runner, outcome = exercise()
    assert [len(observations) for _, observations in provider.seen] == [0, 1]
    assert adapt(task, outcome, runner.issued).entries[0].answer == "26,25"
    assert len(runner.issued) == 1
    # Change the observation to a genuine arithmetic failure, keeping the script's next step.
    script = [
        {"kind": "calculate_rational", "numerator": 210, "denominator": 0},
        {"kind": "finish_observation"},
    ]
    _, task, _, runner, outcome = exercise(script=script)
    assert outcome.receipts[0].status == "error"
    assert adapt(task, outcome, runner.issued).reason == "tool_unavailable"
    _, task, provider, runner, outcome = exercise("valid_easy")
    assert len(provider.seen) == 1 and not outcome.receipts
    assert adapt(task, outcome, runner.issued).entries[0].answer == "5"
    with pytest.raises(ValueError, match="fresh fake session"):
        runner.run(task)


@pytest.mark.parametrize(
    "field,value",
    [
        ("job_id", "foreign-job"),
        ("task_id", "foreign-task"),
        ("role", "composer"),
        ("question_id", "P3-2"),
        ("revision", 2),
        ("input_hash", "0" * 64),
        ("policy_hash", "0" * 64),
        ("scope_id", "p1-text-offline"),
    ],
)
def test_wrong_scope_receipt_is_rejected_even_if_present_in_fake_registry(field, value):
    _, task, _, runner, outcome = exercise()
    receipt = outcome.receipts[0]
    foreign = receipt.model_copy(update={"scope": receipt.scope.model_copy(update={field: value})})
    bad = outcome.model_copy(update={"receipts": (foreign,)})
    result = adapt(task, bad, {foreign.id: foreign})
    assert isinstance(result, Defer) and result.reason == "receipt_rejected"
    assert adapt(task, outcome, runner.issued).entries[0].answer == "26,25"


def test_forged_missing_duplicate_and_foreign_result_controls():
    _, task, _, runner, outcome = exercise()
    receipt = outcome.receipts[0]
    forged = receipt.model_copy(update={"value": "999"})
    variants = [
        outcome.model_copy(update={"receipts": (forged,)}),
        outcome.model_copy(update={"receipts": ()}),
        outcome.model_copy(
            update={
                "terminal": outcome.terminal.model_copy(
                    update={"receipt_ids": (receipt.id, receipt.id)}
                )
            }
        ),
    ]
    for bad in variants:
        assert adapt(task, bad, runner.issued).reason == "receipt_rejected"
    _, _, _, _, direct = exercise("valid_easy")
    assert adapt(task, direct, {}).reason == "receipt_rejected"
    _, _, _, _, deferred = exercise("model_error")
    assert adapt(task, deferred, {}).reason == "receipt_rejected"


@pytest.mark.parametrize(
    "changes",
    [
        {"answer": "1.25"},
        {"answer": "123456"},
        {"answer": "5 cm"},
        {"question_id": "P3-2"},
    ],
)
def test_bad_p3_finish_cannot_become_solution(changes):
    _, task, _, runner, outcome = exercise("valid_easy")
    solution = outcome.terminal.solution.model_copy(update=changes)
    bad = outcome.model_copy(update={"terminal": Finish(solution=solution)})
    assert adapt(task, bad, runner.issued).reason == "invalid_terminal"


def test_typed_terminal_roundtrip_unknown_fields_and_bounds():
    for name in ("valid_easy", "explicit_defer"):
        *_, outcome = exercise(name)
        assert TERMINAL.validate_json(outcome.terminal.model_dump_json()) == outcome.terminal
    unknown = {**CASES["valid_easy"]["script"][0], "publish": True}
    *_, outcome = exercise(script=[unknown])
    assert outcome.terminal.reason == "invalid_terminal"
    bad_tool = {"kind": "calculate_rational", "numerator": True, "denominator": 1}
    *_, outcome = exercise(script=[bad_tool])
    assert outcome.terminal.reason == "invalid_terminal"
    large_tool = {"kind": "calculate_rational", "numerator": 2**33, "denominator": 1}
    *_, runner, outcome = exercise(script=[large_tool])
    assert outcome.terminal.reason == "limit" and not runner.issued
    tool = CASES["valid_hard"]["script"][0]
    *_, runner, outcome = exercise(script=[tool, tool])
    assert outcome.terminal.reason == "limit" and len(runner.issued) == 1
    *_, outcome = exercise(policy=POLICY.model_copy(update={"max_steps": 1}))
    assert outcome.terminal.reason == "limit"


@pytest.mark.parametrize(
    "numerator,denominator,expected",
    [
        (1, 8, "0,125"),
        (-5, 4, "-1,25"),
        (0, 1, "0"),
        (1, 3, None),
    ],
)
def test_exact_arithmetic_and_nonterminating_result(numerator, denominator, expected):
    script = [
        {"kind": "calculate_rational", "numerator": numerator, "denominator": denominator},
        {"kind": "finish_observation"},
    ]
    _, task, _, runner, outcome = exercise(script=script)
    result = adapt(task, outcome, runner.issued)
    if expected is None:
        assert result.reason == "tool_unavailable"
    else:
        assert result.entries[0].answer == expected


def test_stale_direct_result_and_malformed_provider_data_defer():
    job, _, _, runner, outcome = exercise("valid_easy")
    job["revision"] += 1
    current = make_task(job, "P3-1", POLICY)
    assert adapt(current, outcome, runner.issued).reason == "receipt_rejected"
    for script in ([{}], [None], [{"kind": "unknown_tool"}]):
        *_, malformed = exercise(script=script)
        assert malformed.terminal.reason == "invalid_terminal"


def test_simulated_publication_hash_approval_and_idempotency_preserve_composer_key():
    job, task, _, runner, outcome = exercise("valid_easy")
    publication = FakePublication(job["rawQuestions"][0])
    publication.teacher_approve()
    pending = publication.binding
    solution = adapt(task, outcome, runner.issued)
    assert publication.apply(solution) == "matched"
    assert publication.binding != pending and publication.approval is None
    publication.teacher_approve()
    verified = publication.binding
    exported = publication.export_student()
    assert "answer" not in json.dumps(exported) and "solution" not in json.dumps(exported)
    publication.apply(solution)
    assert publication.binding == verified and publication.approval == verified
    # A same-question contradictory solve changes the projection and cancels approval.
    wrong = solution.model_copy(deep=True)
    wrong.entries[0].answer = "6"
    assert publication.apply(wrong) == "mismatched"
    assert publication.binding != verified and publication.approval is None
    assert publication.raw["answer"] == "5" and exported["verification_status"] == "VERIFIED"
    with pytest.raises(ValueError, match="Teacher approval"):
        publication.export_student()


def test_entire_suite_has_no_network_subprocess_or_implicit_approval(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("Offline pilot attempted external execution")

    for owner, attribute in (
        (socket.socket, "connect"),
        (socket, "create_connection"),
        (httpx.Client, "send"),
        (httpx.AsyncClient, "send"),
        (subprocess, "Popen"),
    ):
        monkeypatch.setattr(owner, attribute, forbidden)
    report = run_suite()
    assert all(row["matches_expected"] for row in report["cases"])
    assert not any(row["teacher_approved"] for row in report["cases"])
    assert report["live_requests"] == 0 and report["live_cost"] is None
