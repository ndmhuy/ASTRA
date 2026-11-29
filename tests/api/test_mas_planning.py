"""Run the real exam endpoint and planner handoff with synthetic data only."""

import asyncio
import sys
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from exam_baseline.core.contracts import Completion, ProviderError
from exam_baseline.thpt.rag import default_request
from exam_baseline.thpt.subjects import subject_request
from exam_baseline.ui.errors import UiError
from exam_baseline.ui.input_documents import save_document
from exam_baseline.ui.mas_planning import prepare_thpt_plan
from tests.api.test_ui_jobs import fixture_app, wait

PROMPT = "Ưu tiên chủ đề dao động; dùng ma trận đã gửi."
PHYSICS = {
    "formatId": "thpt-physics",
    "subject": "Vật Lý",
    "grade": 12,
    "examType": "THPT_STANDARD",
    "itemCount": 28,
    "durationMinutes": 50,
    "prompt": PROMPT,
}


def planner(monkeypatch, prepare):
    class MasError(Exception):
        code = "mas_llm_failed"

    monkeypatch.setitem(
        sys.modules,
        "astra_mas",
        SimpleNamespace(
            MasError=MasError,
            MasInput=SimpleNamespace,
            MasFile=SimpleNamespace,
            prepare_plan=prepare,
        ),
    )
    return MasError


def ready(slots):
    return {
        "schema_version": "astra-mas-plan-v1",
        "state": "ready",
        "gaps": [{"code": "fixture_warning", "message": "A synthetic warning"}],
        "plan": {
            "plan_revision": "fixture-revision",
            "cells": [
                {
                    "part_id": slot.part,
                    "idx": int(slot.id.split("-")[1]),
                    "sub": sub,
                    "topic": "Dao động",
                    "requirement": "Nhận biết đặc điểm",
                    "level": "NB",
                }
                for slot in slots
                for sub in (tuple("abcd") if slot.part == "P2" else (None,))
            ],
        },
    }


def test_confirmed_request_passes_original_input_and_reuses_ready_plan(tmp_path, monkeypatch):
    app, providers = fixture_app(tmp_path)
    payloads = []
    runs = []
    matrix = b"topic,level\nOscillation,NB"
    material = b"Synthetic science material"

    async def model(request):
        assert (request.system, request.user) == ("fixture system", "fixture planning")
        assert request.output_schema == {"type": "object"}
        assert request.images[0].data == b"fixture image"
        return Completion('{"fixture": true}', "offline-fixture")

    providers["composer"].complete = model

    async def prepare(input_, complete):
        payloads.append(input_)
        assert (input_.exam_type, input_.subject, input_.grade) == ("THPTQG", "Vật lí", 12)
        assert input_.instruction == PROMPT
        assert (input_.matrix.filename, input_.matrix.data) == ("matrix.csv", matrix)
        assert [(f.filename, f.data) for f in input_.materials] == [("notes.txt", material)]
        reply = await complete(
            SimpleNamespace(
                system="fixture system", user="fixture planning", images=(b"fixture image",)
            )
        )
        assert reply == '{"fixture": true}'
        return ready(subject.slots)

    async def runner(request, _output, _progress):
        runs.append(request)
        assert len(request.slots) == 28 and request.slots[0].topic == "Dao động"
        assert request.requirements == [PROMPT]
        assert next(s for s in request.slots if s.part == "P2").statement_levels == ["NB"] * 4
        raise UiError("fixture_finished", "Stop before subagents compose any questions.")

    subject = subject_request("thpt-physics", "")
    planner(monkeypatch, prepare)
    with TestClient(app) as client:
        jobs = app.state.ui_jobs
        jobs.runner = runner
        ids = [
            client.post(
                "/api/input-documents", params={"filename": name, "kind": kind}, content=data
            ).json()["id"]
            for name, kind, data in (
                ("matrix.csv", "matrix", matrix),
                ("notes.txt", "supplementary", material),
            )
        ]
        assert not payloads
        response = client.post(
            "/api/exams/generate?prepare_with_mas=true",
            headers={"Idempotency-Key": "mas-plan-fixture"},
            json={**PHYSICS, "uploadedFiles": ids},
        )
        assert response.status_code == 202, response.text
        job_id = response.json()["jobId"]
        result = wait(client, job_id)
        assert result["error"]["code"] == "fixture_finished", result
        assert jobs.get(job_id)["masPlan"] == {
            "revision": "fixture-revision",
            "gaps": [{"code": "fixture_warning"}],
        }
        retry = client.post(f"/api/exams/{job_id}/retry", json={"executionVersion": 1})
        assert retry.status_code == 202, retry.text
        assert wait(client, job_id)["executionVersion"] == 2
        assert len(payloads) == 1 and len(runs) == 2


@pytest.mark.parametrize(
    "state,code",
    [
        ("blocked", "mas_plan_blocked"),
        ("bad_cells", "mas_plan_incompatible"),
        ("legacy_file", "mas_document_original_missing"),
    ],
)
def test_planning_failure_preserves_draft_and_explains_why_it_cannot_retry(
    tmp_path, monkeypatch, state, code
):
    calls = []

    async def prepare(_input, _complete):
        calls.append("plan")
        return {**ready(()), "state": "blocked" if state == "blocked" else "ready"}

    app, _ = fixture_app(tmp_path)
    planner(monkeypatch, prepare)

    async def unexpected_runner(*_args):
        pytest.fail("A missing or incompatible plan must not reach the exam runner")

    ids = []
    if state == "legacy_file":
        document = save_document(tmp_path, "legacy.txt", "supplementary", b"synthetic")
        ids.append(document["id"])
        (tmp_path / "input-documents" / f"{document['id']}.bin").unlink()
    with TestClient(app) as client:
        app.state.ui_jobs.runner = unexpected_runner
        response = client.post(
            "/api/exams/generate?prepare_with_mas=true",
            headers={"Idempotency-Key": "mas-blocked-fixture"},
            json={**PHYSICS, "uploadedFiles": ids},
        )
        assert response.status_code == 202, response.text
        job_id = response.json()["jobId"]
        result = wait(client, job_id)
        assert result["error"]["code"] == code, result
        assert result["resumeAvailable"] is False
        override = client.post(f"/api/exams/{job_id}/retry", json={"executionVersion": 1})
        assert override.status_code == 422
        assert len(calls) == (0 if state == "legacy_file" else 1)


def test_provider_failure_keeps_existing_error_classification(tmp_path, monkeypatch):
    async def fail(_request):
        raise ProviderError(
            "provider_rate_limited", "Simulated quota response", retry_after_seconds=73
        )

    async def prepare(_input, complete):
        try:
            await complete(SimpleNamespace(system="system", user="user", images=()))
        except ProviderError:
            raise mas_error("Wrapped failure") from None

    mas_error = planner(monkeypatch, prepare)
    with pytest.raises(ProviderError) as saved:
        asyncio.run(
            prepare_thpt_plan(
                tmp_path,
                {**PHYSICS, "uploadedFiles": []},
                default_request(),
                SimpleNamespace(complete=fail),
            )
        )
    assert saved.value.code == "provider_rate_limited"
    assert saved.value.retry_after_seconds == 73
