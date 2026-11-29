"""Offline G2 assessment of the real adapter, ledger and outer retry boundary."""

import asyncio
import json

import httpx
import pytest

from exam_baseline.config import Settings
from exam_baseline.core.contracts import CompletionRequest, ProviderError
from exam_baseline.core.recovery import OPERATION, POLICY
from exam_baseline.providers.budget import SpendLedger
from exam_baseline.providers.chat_completions import ChatCompletionsProvider
from exam_baseline.thpt.agents import ComposerAgent
from exam_baseline.thpt.runtime import RecordingProvider
from tests.providers.test_chat_completions import envelope
from tests.thpt.test_generation import question
from tests.thpt.test_generation import request as exam_request


def gateway_settings(tmp_path, **overrides):
    return Settings(
        _env_file=None,
        provider="chat_completions",
        model="exam-model-fixture",
        api_key="fixture-direct-key",
        use_ai_gateway=True,
        gateway_account_id="a" * 32,
        gateway_id="astra-fixture",
        gateway_token="fixture-only-run-token",
        gateway_byok_alias="stored",
        spend_limit_usd=1,
        input_price_per_million=1,
        output_price_per_million=1,
        spend_ledger=tmp_path / "spend.sqlite3",
    ).model_copy(update=overrides)


def spend_rows(settings):
    with SpendLedger(settings).connect() as db:
        return db.execute("SELECT id,state,micro_usd FROM provider_spend ORDER BY rowid").fetchall()


def recording(settings, client, records, tmp_path):
    return RecordingProvider(
        ChatCompletionsProvider(settings, client),
        "composer",
        1,
        records,
        tmp_path / "responses",
        retries=10,  # The versioned recovery policy, not this caller, caps retries.
        operation_id="synthetic-operation",
    )


def test_each_outer_retry_is_a_single_gateway_attempt_and_ledger_entry(tmp_path, monkeypatch):
    requests = []

    def transport(request):
        requests.append(request)
        assert request.headers["cf-aig-max-attempts"] == "1"
        assert request.headers["cf-aig-collect-log"] == "false"
        assert request.headers["cf-aig-collect-log-payload"] == "false"
        assert "authorization" not in request.headers
        assert b"fixture-direct-key" not in request.content
        if len(requests) == 1:
            return httpx.Response(503, json={"error": {"message": "synthetic outage"}})
        return httpx.Response(
            200,
            json={
                "id": "synthetic-response",
                "model": "exam-model-fixture",
                "choices": [{"message": {"content": "{}"}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 100, "completion_tokens": 20},
            },
        )

    settings = gateway_settings(tmp_path)
    monkeypatch.setattr("exam_baseline.thpt.runtime.delay", lambda *_args, **_kwargs: 0)
    records = []

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(transport)) as client:
            provider = RecordingProvider(
                ChatCompletionsProvider(settings, client),
                "composer",
                1,
                records,
                tmp_path / "responses",
                retries=1,
                operation_id="synthetic-operation",
            )
            completion = await provider.complete(CompletionRequest("system", "user", {}))
            assert completion.text == "{}"

    asyncio.run(run())

    assert len(requests) == 2
    assert [record["status"] for record in records] == ["failed", "response_received"]
    assert len({record["attempt_id"] for record in records}) == 2
    assert {record["operation_id"] for record in records} == {"synthetic-operation"}
    spend = SpendLedger(settings).snapshot()
    assert spend["reservedUsd"] > 0  # The 503 outcome is ambiguous for billing.
    assert spend["reportedUsd"] > 0  # The successful retry is settled from usage.


@pytest.mark.parametrize(
    "failure,attempts,code,category,state",
    [
        ("503", 2, "provider_unavailable", "temporary_provider", "reserved"),
        ("rate_limit", 2, "provider_rate_limited", "rate_limit", "unbilled"),
        ("quota", 1, "provider_quota_exhausted", "quota_exhausted", "unbilled"),
        ("unknown_429", 1, "provider_rate_limited", "rate_limit", "unbilled"),
        ("connect", 2, "provider_connection_failed", "connection", "reserved"),
        ("connect_timeout", 2, "provider_connect_timeout", "connection", "reserved"),
        ("read_timeout", 1, "provider_timeout", "uncertain_transport", "reserved"),
        ("protocol", 1, "provider_protocol_error", "unclassified_response", "reserved"),
    ],
)
def test_real_boundary_faults_and_reservations(
    tmp_path, monkeypatch, failure, attempts, code, category, state
):
    settings = gateway_settings(tmp_path)
    records, observed, waits = [], [], []

    def no_wait(attempt, retry_after, _policy):
        waits.append(retry_after)
        return 0

    monkeypatch.setattr("exam_baseline.thpt.runtime.delay", no_wait)

    def transport(request):
        observed.append(OPERATION.get())
        rows = spend_rows(settings)
        assert len(rows) == len(observed) == len(records)
        assert rows[-1][1] == "reserved"  # Durable reservation precedes every handoff.
        assert observed[-1] == ("synthetic-operation", records[-1]["attempt_id"])
        assert request.headers["cf-aig-max-attempts"] == "1"
        if len(observed) > 1:
            return httpx.Response(200, json=envelope())
        if failure == "503":
            return httpx.Response(503)
        if failure in {"rate_limit", "quota", "unknown_429"}:
            error = {"rate_limit": "rate_limit_exceeded", "quota": "insufficient_quota"}
            return httpx.Response(
                429,
                headers={"Retry-After": "1"} if failure == "rate_limit" else {},
                json={"error": {"code": error.get(failure)}},
            )
        if failure == "protocol":
            return httpx.Response(200, json={})
        exception = {
            "connect": httpx.ConnectError,
            "connect_timeout": httpx.ConnectTimeout,
            "read_timeout": httpx.ReadTimeout,
        }[failure]
        raise exception("synthetic transport failure", request=request)

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(transport)) as client:
            provider = recording(settings, client, records, tmp_path)
            if attempts == 2:
                completion = await provider.complete(CompletionRequest("system", "user", {}))
                assert completion.model == "resolved-model"
                assert completion.response_id == "remote-id"
            else:
                with pytest.raises(ProviderError) as caught:
                    await provider.complete(CompletionRequest("system", "user", {}))
                assert caught.value.code == code

    asyncio.run(run())
    rows = spend_rows(settings)
    assert len(rows) == len(records) == len(observed) == attempts
    assert len({row[0] for row in rows}) == len({item[1] for item in observed}) == attempts
    assert records[0]["error"] == code and records[0]["failure_category"] == category
    assert rows[0][1] == state
    assert (rows[0][2] == 0) == (state == "unbilled")
    assert records[0]["outcome_uncertain"] == (failure == "read_timeout")
    if attempts == 2:
        assert rows[1][1:] == ("reported", 19)  # Fixture usage: 12 input + 7 output.
        assert records[1]["status"] == "response_received"
        assert waits == ([1] if failure == "rate_limit" else [None])
    else:
        assert waits == []
    assert OPERATION.get() is None


def test_repeated_503_stops_at_policy_limit(tmp_path, monkeypatch):
    settings = gateway_settings(tmp_path)
    records, requests = [], []
    monkeypatch.setattr("exam_baseline.thpt.runtime.delay", lambda *_args: 0)

    def transport(request):
        requests.append(request)
        return httpx.Response(503)

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(transport)) as client:
            with pytest.raises(ProviderError, match="HTTP 503"):
                await recording(settings, client, records, tmp_path).complete(
                    CompletionRequest("system", "user", {})
                )

    asyncio.run(run())
    assert (
        len(requests) == len(records) == len(spend_rows(settings)) == POLICY["mas"]["maxAttempts"]
    )
    assert all(row[1] == "reserved" for row in spend_rows(settings))


def test_budget_denial_records_no_transport_handoff(tmp_path):
    settings = gateway_settings(tmp_path, spend_limit_usd=0.000001)
    records = []

    def transport(_request):
        pytest.fail("budget denial must happen before HTTP")

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(transport)) as client:
            with pytest.raises(ProviderError) as caught:
                await recording(settings, client, records, tmp_path).complete(
                    CompletionRequest("system", "user", {})
                )
            assert caught.value.code == "spend_limit_exceeded"

    asyncio.run(run())
    assert spend_rows(settings) == []
    assert len(records) == 1 and records[0]["failure_category"] == "quota_exhausted"


def test_caller_cancellation_keeps_uncertain_reservation(tmp_path):
    settings = gateway_settings(tmp_path)
    records = []

    async def run():
        entered = asyncio.Event()

        async def transport(_request):
            assert spend_rows(settings)[0][1] == "reserved"
            entered.set()
            await asyncio.Event().wait()

        async with httpx.AsyncClient(transport=httpx.MockTransport(transport)) as client:
            pending = asyncio.create_task(
                recording(settings, client, records, tmp_path).complete(
                    CompletionRequest("system", "user", {})
                )
            )
            await asyncio.wait_for(entered.wait(), timeout=2)
            pending.cancel()
            with pytest.raises(asyncio.CancelledError):
                await pending

    asyncio.run(run())
    assert len(records) == 1 and records[0]["status"] == "cancelled"
    assert len(spend_rows(settings)) == 1 and spend_rows(settings)[0][1] == "reserved"


def test_operation_deadline_retains_reservation_without_replay(tmp_path, monkeypatch):
    settings = gateway_settings(tmp_path)
    records, requests = [], []
    monkeypatch.setitem(POLICY["mas"], "deadlineSeconds", 0.05)

    async def transport(request):
        requests.append(request)
        await asyncio.Event().wait()

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(transport)) as client:
            with pytest.raises(ProviderError) as caught:
                await recording(settings, client, records, tmp_path).complete(
                    CompletionRequest("system", "user", {})
                )
            assert caught.value.code == "provider_timeout"
            assert caught.value.outcome_uncertain

    asyncio.run(run())
    assert len(requests) == len(records) == len(spend_rows(settings)) == 1
    assert records[0]["status"] == "failed" and records[0]["outcome_uncertain"]
    assert spend_rows(settings)[0][1] == "reserved"


def test_contract_repair_crosses_real_transport_and_spend_boundary(tmp_path):
    settings = gateway_settings(tmp_path)
    records, payloads = [], []
    packet = {"questions": [question(exam_request().slots[0]).model_dump()]}

    def transport(request):
        payloads.append(json.loads(request.content))
        assert len(spend_rows(settings)) == len(payloads)
        content = '{"questions": [' if len(payloads) == 1 else json.dumps(packet)
        body = envelope(choices=[{"message": {"content": content}, "finish_reason": "stop"}])
        return httpx.Response(200, json=body)

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(transport)) as client:
            result, _ = await ComposerAgent().run(
                recording(settings, client, records, tmp_path), {}
            )
            assert result.questions[0].id == "P1-1"

    asyncio.run(run())
    assert [record["status"] for record in records] == ["invalid_contract", "validated"]
    assert len({record["attempt_id"] for record in records}) == 2
    assert [row[1:] for row in spend_rows(settings)] == [("reported", 19), ("reported", 19)]
    repair_input = json.loads(payloads[1]["messages"][1]["content"])
    assert "contract_feedback" in repair_input
