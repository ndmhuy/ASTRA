"""Synthetic offline evidence for the optional SDK and the explicitly fake seam."""

import asyncio
import socket
from dataclasses import replace

import pytest
from pydantic import TypeAdapter, ValidationError
from pydantic_ai.exceptions import UnexpectedModelBehavior, UsageLimitExceeded
from pydantic_ai.messages import ModelResponse, ToolCallPart

from . import math_tools, runner
from .boundary import FakeBoundary, PreSendFailure, ProviderStatusError
from .contracts import Defer, Finish, Limits, TaskData, ToolObservation, issue_task
from .math_tools import calculate_rational, check_candidate_root
from .runner import ScriptedFakeModel, make_agent, run_sdk, validate_action


@pytest.fixture(autouse=True)
def deny_network(monkeypatch):
    original_pair, original_connect = socket.socketpair, socket.socket.connect
    creating_pair = False

    def local_pair(*args, **kwargs):
        # Windows asyncio uses a loopback socket pair for its internal wakeup pipe.
        nonlocal creating_pair
        creating_pair = True
        try:
            return original_pair(*args, **kwargs)
        finally:
            creating_pair = False

    def denied(sock, address):
        if creating_pair and address[0] == "127.0.0.1":
            return original_connect(sock, address)
        raise AssertionError("offline spike attempted a network connection")

    monkeypatch.setattr(socket.socket, "connect", denied)
    monkeypatch.setattr(socket, "socketpair", local_pair)


def test_task_and_nested_limits_are_frozen_and_unknown_fields_are_rejected():
    task, _ = issue_task("14")
    for instance, field, value in [(task, "revision", 2), (task.limits, "max_ast_nodes", 2)]:
        with pytest.raises(ValidationError, match="frozen"):
            setattr(instance, field, value)
    for model in [TaskData, Finish, Defer, ToolObservation, Limits]:
        with pytest.raises(ValidationError, match="extra_forbidden"):
            model.model_validate({"unissued_field": "value"})
    action = TypeAdapter(Finish | Defer)
    with pytest.raises(ValidationError):
        action.validate_python({"action": "export", "receipt_id": task.task_receipt_id})
    with pytest.raises(ValidationError):
        action.validate_python({"action": "finish", "answer": 14, "receipt_id": "fake"})


def test_receipts_reject_forgery_foreign_task_and_changed_server_data():
    task, book = issue_task("14")
    foreign, _ = issue_task("14")
    foreign_receipt = book.issue(foreign, "task-issued", {})
    with pytest.raises(ValueError, match="not issued"):
        book.validate(task, "forged")
    with pytest.raises(ValueError, match="another task"):
        book.validate(task, foreign_receipt)
    for changes in [
        {"revision": 2},
        {"input": task.input.model_copy(update={"expression": "15"})},
        {"allowlist": ()},
        {"limits": Limits(max_ast_nodes=2)},
        {"request_id": "changed"},
    ]:
        with pytest.raises(ValueError, match="revision or input"):
            book.validate(task.model_copy(update=changes), task.task_receipt_id)
    receipt = book.validate(task, task.task_receipt_id)
    assert receipt.observation_sha256 and receipt.task_sha256


@pytest.mark.parametrize("expression,value", [("1/3+1/6", "1/2"), ("-(2**3)/4", "-2")])
def test_rational_positive_controls(expression, value):
    task, book = issue_task(expression)
    observation = calculate_rational(task, book, expression)
    assert observation.status == "ok" and observation.value == value
    assert book.validate(task, observation.receipt_id).operation == "calculate_rational"


def test_root_tool_evaluates_polynomial_at_candidate():
    task, book = issue_task("4")
    good = check_candidate_root(task, book, "x*x-4", "2")
    bad = check_candidate_root(task, book, "x*x-4", "3")
    assert good.is_root is True and good.value == "0"
    assert bad.is_root is False and bad.value == "5"
    assert book.validate(task, good.receipt_id).operation == "check_candidate_root"


@pytest.mark.parametrize(
    "expression,code",
    [
        ("__import__('os').system('whoami')", "syntax_not_allowed"),
        ("[1,2][0]", "syntax_not_allowed"),
        ("True", "syntax_not_allowed"),
        ("1.5", "syntax_not_allowed"),
        ("x", "syntax_not_allowed"),
        ("1/0", "division_by_zero"),
        ("1+", "invalid_expression"),
        ("2**13", "exponent_out_of_range"),
        ("1" * 241, "argument_too_large"),
    ],
)
def test_unsafe_or_oversized_math_returns_typed_error(expression, code):
    task, book = issue_task("14")
    observation = calculate_rational(task, book, expression)
    assert observation.status == "error" and observation.code == code


@pytest.mark.parametrize(
    "limits,expression,code",
    [
        (Limits(max_ast_nodes=2), "1+2", "expression_too_complex"),
        (Limits(max_ast_depth=2), "1+2", "expression_too_complex"),
        (Limits(max_integer_bits=8), "255+1", "integer_limit"),
        (Limits(max_argument_chars=2), "123", "argument_too_large"),
        (Limits(max_exponent=2), "2**3", "exponent_out_of_range"),
    ],
)
def test_configurable_math_caps(limits, expression, code):
    task, book = issue_task("14", limits=limits)
    assert calculate_rational(task, book, expression).code == code


def test_math_timeout_and_allowlist_are_enforced(monkeypatch):
    task, book = issue_task("14")
    ticks = iter([0, 1])
    monkeypatch.setattr(math_tools.time, "monotonic", lambda: next(ticks))
    observation = calculate_rational(task, book, "14")
    assert observation.status == "timeout" and observation.code == "evaluation_timeout"
    with pytest.raises(ValueError, match="allowlisted"):
        calculate_rational(task.model_copy(update={"allowlist": ()}), book, "14")


@pytest.mark.parametrize(
    "expression,mode,kind,actions",
    [
        ("14", "direct", Finish, ["Finish"]),
        ("2+3*4", "observe", Finish, ["calculate_rational", "check_candidate_root", "Finish"]),
        ("2+3*5", "observe", Defer, ["calculate_rational", "Defer"]),
        ("1/0", "observe", Defer, ["calculate_rational", "Defer"]),
    ],
)
def test_real_sdk_selects_typed_actions_and_accounts_for_each_request(
    expression, mode, kind, actions
):
    task, book = issue_task(expression)
    output, model, boundary = asyncio.run(run_sdk(task, book, mode=mode))
    assert isinstance(output, kind) and model.actions == actions
    assert model.physical_requests == len(actions) == len(boundary.trace)
    assert all(row.outcome == "ok" and row.reservation == "settled" for row in boundary.trace)
    assert len({row.request_id for row in boundary.trace}) == len(actions)
    assert not boundary.admission.live


def test_same_task_different_observation_changes_next_action(monkeypatch):
    task, book = issue_task("2+3*4")
    normal, _, _ = asyncio.run(run_sdk(task, book))

    def alternate(task, book, expression):
        body = {"status": "ok", "value": "17"}
        return ToolObservation(**body, receipt_id=book.issue(task, "calculate_rational", body))

    monkeypatch.setattr(runner, "calculate_rational", alternate)
    changed, model, _ = asyncio.run(run_sdk(task, book))
    assert isinstance(normal, Finish) and isinstance(changed, Defer)
    assert model.actions == ["calculate_rational", "Defer"]


@pytest.mark.parametrize(
    "reply",
    [
        ToolCallPart("calculate_rational", {"expression": "1" * 241}),
        ToolCallPart("calculate_rational", {"expression": "14", "shell": "whoami"}),
        ToolCallPart("not_allowlisted", {}),
        ToolCallPart(
            "final_result_Finish",
            {"action": "finish", "answer": "14", "receipt_id": "fake", "extra": "bad"},
        ),
    ],
)
def test_sdk_rejects_invalid_tools_and_outputs_without_hidden_repair(reply):
    task, book = issue_task("14")
    boundary = FakeBoundary()

    class InvalidModel(ScriptedFakeModel):
        def respond(self, messages, info):
            return ModelResponse(parts=[reply])

    model = InvalidModel(task, boundary)
    with pytest.raises(UnexpectedModelBehavior):
        asyncio.run(make_agent(task, book, model).run(task.model_dump_json()))
    assert model.physical_requests == len(boundary.trace) == 1


def test_strict_finish_receipt_validation_after_real_sdk():
    task, book = issue_task("14")
    boundary = FakeBoundary()

    class ForgedModel(ScriptedFakeModel):
        def respond(self, messages, info):
            return ModelResponse(
                parts=[
                    ToolCallPart(
                        "final_result_Finish",
                        {
                            "action": "finish",
                            "answer": "14",
                            "receipt_id": "forged",
                        },
                    )
                ]
            )

    result = asyncio.run(make_agent(task, book, ForgedModel(task, boundary)).run("synthetic"))
    with pytest.raises(ValueError, match="not issued"):
        validate_action(task, book, result.output)
    failed_check = check_candidate_root(task, book, "x*x-4", "3")
    with pytest.raises(ValueError, match="successful root"):
        validate_action(
            task, book, Finish(action="finish", answer="3", receipt_id=failed_check.receipt_id)
        )


@pytest.mark.parametrize(
    "failure,kind,state,sent",
    [
        ("429", "error", "released", True),
        ("503", "error", "reserved", True),
        ("pre_send", "error", "released", False),
        ("before_timeout", "timeout", "released", False),
        ("after_timeout", "unknown", "reserved", True),
        ("lost_lease", "lost_lease", "reserved", True),
        ("cancel", "cancelled", "reserved", True),
        ("cancel_before", "cancelled", "released", False),
    ],
)
def test_faults_cross_real_sdk_boundary_without_automatic_retries(failure, kind, state, sent):
    task, book = issue_task("14", limits=Limits(request_timeout_ms=10))

    class FaultBoundary(FakeBoundary):
        async def request(self, task, stage, send):
            async def failing(context):
                if failure == "pre_send":
                    raise PreSendFailure()
                if failure not in {"before_timeout", "cancel_before"}:
                    context.mark_sent()
                if failure in {"429", "503"}:
                    raise ProviderStatusError(int(failure))
                if failure in {"before_timeout", "after_timeout"}:
                    await asyncio.Event().wait()
                if failure == "lost_lease":
                    context.admission.revoke(context.lease)
                if failure.startswith("cancel"):
                    raise asyncio.CancelledError()
                return await send(context)

            return await super().request(task, stage, failing)

    boundary = FaultBoundary()
    expected = asyncio.CancelledError if failure.startswith("cancel") else RuntimeError
    with pytest.raises(expected):
        asyncio.run(run_sdk(task, book, boundary=boundary))
    (row,) = boundary.trace
    assert (row.outcome, row.reservation, row.sent) == (kind, state, sent)
    assert not boundary.admission.live


def test_explicit_retry_uses_new_admission_reservation_and_trace():
    task, _ = issue_task("14")
    boundary = FakeBoundary()

    async def scenario():
        async def rate_limited(context):
            context.mark_sent()
            raise ProviderStatusError(429)

        async def success(context):
            context.mark_sent()
            return "ok"

        first = await boundary.request(task, "attempt_1", rate_limited)
        second = await boundary.request(task, "explicit_retry", success)
        assert first.status_code == 429 and second.kind == "ok"

    asyncio.run(scenario())
    assert len(boundary.trace) == len(boundary.reservations.rows) == 2
    assert boundary.trace[0].request_id != boundary.trace[1].request_id


def test_admission_denial_and_request_cap_leave_evidence_without_send():
    task, _ = issue_task("14", limits=Limits(max_model_requests=1))
    boundary = FakeBoundary()

    async def scenario():
        async def success(context):
            context.mark_sent()
            return "ok"

        boundary.admission.deny_next = True
        denied = await boundary.request(task, "denied", success)
        assert denied.kind == "lost_lease"
        assert (await boundary.request(task, "allowed", success)).kind == "ok"
        capped = await boundary.request(task, "capped", success)
        assert capped.error_code == "request_budget_exhausted"

    asyncio.run(scenario())
    assert [row.sent for row in boundary.trace] == [False, True, False]
    assert [row.reservation for row in boundary.trace] == [
        "not_reserved",
        "settled",
        "not_reserved",
    ]
    assert not boundary.admission.live


def test_release_does_not_delete_replacement_lease():
    task, _ = issue_task("14")
    boundary = FakeBoundary()
    lease = boundary.admission.acquire(task)
    boundary.admission.live[task.task_id] = replace(lease, token="new-owner").token
    boundary.admission.release(lease)
    assert boundary.admission.live[task.task_id] == "new-owner"


def test_sdk_request_limit_stops_multi_turn_before_third_request():
    task, book = issue_task("2+3*4", limits=Limits(max_model_requests=2))
    boundary = FakeBoundary()
    with pytest.raises(UsageLimitExceeded):
        asyncio.run(run_sdk(task, book, boundary=boundary))
    assert len(boundary.trace) == len(boundary.reservations.rows) == 2
    assert not boundary.admission.live


def test_caller_cancellation_releases_lease_and_retains_uncertain_cost():
    task, _ = issue_task("14")
    boundary = FakeBoundary()

    async def scenario():
        started = asyncio.Event()

        async def waiting(context):
            context.mark_sent()
            started.set()
            await asyncio.Event().wait()

        pending = asyncio.create_task(boundary.request(task, "caller_cancel", waiting))
        await started.wait()
        pending.cancel()
        with pytest.raises(asyncio.CancelledError):
            await pending

    asyncio.run(scenario())
    (row,) = boundary.trace
    assert row.outcome == "cancelled" and row.reservation == "reserved"
    assert not boundary.admission.live


def test_response_after_lease_loss_is_discarded_and_sent_failure_stays_reserved():
    task, _ = issue_task("14")
    boundary = FakeBoundary()

    async def scenario():
        async def stale(context):
            context.mark_sent()
            context.admission.revoke(context.lease)
            return "must not escape"

        async def misclassified(context):
            context.mark_sent()
            raise PreSendFailure()

        lost = await boundary.request(task, "stale", stale)
        assert lost.kind == "lost_lease" and lost.value is None
        uncertain = await boundary.request(task, "sent_failure", misclassified)
        assert uncertain.kind == "unknown"

    asyncio.run(scenario())
    assert all(row.reservation == "reserved" for row in boundary.trace)
