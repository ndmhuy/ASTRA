"""Exercise confirmed MAS intake and transactional plan reuse at the UI entry point."""

import asyncio
import json
import sys
from threading import Event
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from exam_baseline.core.checkpoints import GenerationPaused
from exam_baseline.core.contracts import Completion, ProviderError
from exam_baseline.thpt.rag import default_request
from exam_baseline.ui.contracts import format_catalog
from tests.api.test_generation_recovery import until
from tests.api.test_ui_jobs import PAYLOAD, fixture_app, wait

REVISION = "a" * 64
GAP = {
    "code": "reference_unassigned",
    "message": "Cần chỉ rõ phạm vi của nguồn tổng hợp.",
    "document_id": "synthetic-source",
    "address": {"part_id": "P2", "idx": 1, "sub": "b"},
}


def make_plan(state="ready"):
    cells = [
        dict(
            part_id=slot.part,
            idx=int(slot.id.split("-")[1]),
            sub=sub,
            topic="Đạo hàm",
            requirement=f"Phân tích đạo hàm tại {slot.id} {sub or ''}".rstrip(),
            level=slot.statement_levels[i] if sub else slot.level,
            assessment=f"Hướng dẫn tổng hợp {slot.id} {sub or ''}".rstrip(),
        )
        for slot in default_request().slots
        for i, sub in enumerate("abcd" if slot.part == "P2" else (None,))
    ]
    return {
        "schema_version": "astra-mas-plan-v1",
        "state": state,
        "gaps": [GAP],
        "plan": {
            "version": 2,
            "plan_revision": REVISION,
            "scope": {"units": [{"id": "test", "title": "Đạo hàm"}]},
            "cells": cells,
        },
    }


def fake_runtime(monkeypatch, state="ready"):
    captured = []
    result = make_plan(state)

    async def prepare(value, _complete):
        captured.append(value)
        return result

    monkeypatch.setitem(
        sys.modules,
        "astra_mas",
        SimpleNamespace(
            MasInput=SimpleNamespace,
            MasFile=SimpleNamespace,
            MasError=ValueError,
            prepare_plan=prepare,
        ),
    )
    return captured, result


def start(client, **updates):
    response = client.post(
        "/api/exams/generate?prepare_with_mas=true",
        json={**PAYLOAD, "confirmed": True, **updates},
        headers={"Idempotency-Key": "synthetic-mas"},
    )
    assert response.status_code == 202, response.json()
    return response.json()["jobId"]


def upload(client, filename, kind, data):
    response = client.post(
        "/api/input-documents", params={"filename": filename, "kind": kind}, content=data
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_confirmed_files_and_warnings_reach_native_thpt_requests(tmp_path, monkeypatch):
    captured, result = fake_runtime(monkeypatch)
    app, providers = fixture_app(tmp_path)
    matrix = b"Part,Question,Topic\nP1,1,Derivative\n"
    material = b"Additional synthetic source for a practice paper."
    teacher = "Dùng đúng ma trận và kiểm tra đạo hàm."
    with TestClient(app) as client:
        selected = [
            upload(client, "confirmed.csv", "matrix", matrix),
            upload(client, "confirmed.txt", "supplementary", material),
        ]
        upload(client, "unselected.txt", "supplementary", b"Unselected data.")
        job = start(client, uploadedFiles=selected, prompt=teacher)
        status = wait(client, job)
        assert status["status"] == "completed", status
        assert status["masPlan"] == {"state": "ready", "revision": REVISION, "gaps": [GAP]}
        assert start(client, uploadedFiles=selected, prompt=teacher) == job
    (input_,) = captured
    assert input_.instruction == teacher
    assert (input_.matrix.filename, input_.matrix.data) == ("confirmed.csv", matrix)
    assert [(doc.filename, doc.data) for doc in input_.materials] == [("confirmed.txt", material)]
    assert teacher in providers["composer"].calls[0]["requirements"]
    p2 = next(call for call in providers["composer"].calls if call["part"] == "P2")
    assert p2["mas_context"]["cells"]["P2-1"][1]["assessment"] == "Hướng dẫn tổng hợp P2-1 b"
    assert providers["reviewer"].calls[0]["mas_context"]["plan_revision"] == REVISION
    assert all("mas_context" not in call for call in providers["solver"].calls)
    with app.state.ui_jobs.store.connect() as db:
        row = db.execute("SELECT result FROM mas_results WHERE job_id=?", (job,)).fetchone()
    assert json.loads(row[0]) == result


def test_blocked_never_starts_generation_and_retry_preserves_details(tmp_path, monkeypatch):
    captured, _ = fake_runtime(monkeypatch, "blocked")
    app, providers = fixture_app(tmp_path)
    with TestClient(app) as client:
        job = start(client)
        status = wait(client, job)
        assert status["status"] == "failed"
        assert status["error"]["code"] == "mas_plan_blocked"
        assert status["error"]["details"] == {"gaps": [GAP], "revision": REVISION}
        assert status["masPlan"]["state"] == "blocked"
        assert status["resumeAvailable"] is False
        response = client.post(f"/api/exams/{job}/retry", json={"executionVersion": 1})
        assert response.status_code == 422
        assert response.json()["error"] == status["error"]
        assert not (tmp_path / job / "_generation").exists()
    assert len(captured) == 1
    assert not any(provider.calls for provider in providers.values())


@pytest.mark.parametrize(
    "format_id, subject",
    [
        ("thpt-math", "Toán"),
        ("thpt-physics", "Vật lí"),
        ("thpt-chemistry", "Hoá học"),
        ("thpt-biology", "Sinh học"),
        ("thpt-history", "Lịch sử"),
        ("thpt-geography", "Địa lí"),
        ("thpt-english", "Tiếng Anh"),
    ],
)
def test_confirmed_catalog_mapping_uses_no_unselected_uploads(
    tmp_path, monkeypatch, format_id, subject
):
    captured, _ = fake_runtime(monkeypatch, "blocked")
    app, _ = fixture_app(tmp_path)
    preset = next(item for item in format_catalog() if item["id"] == format_id)
    instruction = "Chủ đề: Nội dung tổng hợp\nĐộ khó: Vừa phải\nYêu cầu bổ sung: Giữ ký hiệu x²."
    with TestClient(app) as client:
        upload(client, "unused.txt", "supplementary", b"Unselected.")
        job = start(
            client,
            formatId=format_id,
            subject=preset["subjects"][0],
            prompt=instruction,
            durationMinutes=preset["durationMinutes"],
            itemCount=preset["totalQuestions"],
        )
        assert wait(client, job)["error"]["code"] == "mas_plan_blocked"
    (value,) = captured
    assert (value.exam_type, value.subject, value.grade) == ("THPTQG", subject, 12)
    assert (value.instruction, value.matrix, value.materials) == (instruction, None, ())


@pytest.mark.parametrize(
    "case, code",
    [
        ("two-matrices", "mas_matrix_conflict"),
        ("missing-original", "mas_document_original_missing"),
        ("wrong-part", "mas_matrix_incompatible"),
    ],
)
def test_bad_selected_matrix_stops_before_planner(tmp_path, monkeypatch, case, code):
    captured, _ = fake_runtime(monkeypatch)
    app, providers = fixture_app(tmp_path)
    row = b"P1,100" if case == "wrong-part" else b"P1,1"
    with TestClient(app) as client:
        files = [upload(client, "matrix.csv", "matrix", b"Part,Question\n" + row)]
        if case == "two-matrices":
            files.append(upload(client, "second.csv", "matrix", b"Part,Question\nP1,1"))
        if case == "missing-original":
            (tmp_path / "input-documents" / f"{files[0]}.bin").unlink()
        status = wait(client, start(client, uploadedFiles=files))
        assert status["error"]["code"] == code
        assert status["resumeAvailable"] is False
    assert not captured
    assert not any(provider.calls for provider in providers.values())


@pytest.mark.parametrize(
    "updates, code",
    [
        ({"confirmed": None}, "mas_confirmation_required"),
        ({"prompt": "Yêu cầu bổ sung: Bỏ phần II."}, "mas_structure_conflict"),
        ({"prompt": "Yêu cầu bổ sung: Thời lượng 50 phút."}, "mas_structure_conflict"),
        (
            {"uploadedFiles": ["83fbe67d-5e7a-4608-85a9-2aa3314b809f"]},
            "document_not_found",
        ),
    ],
)
def test_invalid_confirmed_payload_is_rejected_before_queueing(tmp_path, updates, code):
    app, _ = fixture_app(tmp_path)
    with TestClient(app) as client:
        response = client.post(
            "/api/exams/generate?prepare_with_mas=true",
            json={**PAYLOAD, "confirmed": True, **updates},
            headers={"Idempotency-Key": "rejected-mas"},
        )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == code


def test_existing_upload_must_belong_to_the_linked_workspace(tmp_path):
    app, _ = fixture_app(tmp_path)
    workspace = uuid4()
    with TestClient(app) as client:
        saved = client.put(
            f"/api/workspaces/{workspace}",
            json={
                "mode": "custom",
                "title": "Synthetic",
                "draft": "",
                "messages": [],
                "revision": 0,
            },
        )
        assert saved.is_success
        foreign = upload(client, "foreign.txt", "supplementary", b"Another workspace.")
        rejected = client.post(
            f"/api/exams/generate?prepare_with_mas=true&workspace_id={workspace}",
            json={**PAYLOAD, "confirmed": True, "uploadedFiles": [foreign]},
            headers={"Idempotency-Key": "outside-workspace"},
        )
    assert rejected.status_code == 422
    assert rejected.json()["error"]["code"] == "mas_document_not_in_workspace"


@pytest.mark.parametrize("operation", ["resume", "retry"])
@pytest.mark.parametrize("tamper", [False, True])
def test_recovery_keeps_exact_plan_and_rejects_mismatched_revision(
    tmp_path, monkeypatch, operation, tamper
):
    captured, _ = fake_runtime(monkeypatch)
    app, providers = fixture_app(tmp_path)
    composer = providers["composer"]
    complete = composer.complete
    stopped = False

    async def fail_once(prompt):
        nonlocal stopped
        if json.loads(prompt.user)["part"] == "P2" and not stopped:
            stopped = True
            raise ProviderError("provider_timeout", "Interrupted fixture.")
        return await complete(prompt)

    composer.complete = fail_once
    with TestClient(app) as client:
        job_id = start(client)
        interrupted = until(client, job_id, "interrupted")
        assert interrupted["masPlan"]["revision"] == REVISION
        assert len(composer.calls) == 1
    if tamper:
        saved = app.state.ui_jobs.store.get(job_id)
        saved["masPlan"]["revision"] = "b" * 64
        app.state.ui_jobs.store.save(saved)

    restarted, resumed_providers = fixture_app(tmp_path)
    with TestClient(restarted) as client:
        response = client.post(f"/api/exams/{job_id}/{operation}", json={"executionVersion": 1})
        assert response.status_code == 202, response.json()
        final = wait(client, job_id)
    assert len(captured) == 1
    if tamper:
        assert final["error"]["code"] == "checkpoint_incompatible"
        assert not any(provider.calls for provider in resumed_providers.values())
    else:
        assert final["status"] == "completed", final
        assert final["masPlan"]["revision"] == REVISION
        assert [data["part"] for data in resumed_providers["composer"].calls] == ["P2", "P3"]
        assert all(
            data["mas_context"]["plan_revision"] == REVISION
            for data in resumed_providers["composer"].calls
        )


def test_pause_during_planning_resumes_without_an_uncommitted_plan(tmp_path, monkeypatch):
    captured, result = fake_runtime(monkeypatch)
    runtime = sys.modules["astra_mas"]
    app, providers = fixture_app(tmp_path)
    entered, release = Event(), Event()

    class CallbackError(ValueError):
        code = "mas_llm_failed"

    async def plan(value, complete):
        captured.append(value)
        prompt = SimpleNamespace(system="Plan fixture", user="Planning callback", images=())
        try:
            await complete(prompt)
            await complete(prompt)
        except GenerationPaused as exc:
            raise CallbackError from exc
        return result

    runtime.MasError = CallbackError
    runtime.prepare_plan = plan
    composer = providers["composer"]
    generate = composer.complete

    async def complete(prompt):
        if prompt.user == "Planning callback":
            entered.set()
            while not release.is_set():
                await asyncio.sleep(0.01)
            return Completion(text="{}", model="offline-fixture")
        return await generate(prompt)

    composer.complete = complete
    with TestClient(app) as client:
        job_id = start(client)
        url = f"/api/exams/{job_id}"
        try:
            assert entered.wait(5)
            response = client.post(url + "/pause", json={"executionVersion": 1})
            assert response.status_code == 202
        finally:
            release.set()
        paused = until(client, job_id, "paused")
        assert "masPlan" not in paused
        assert not (tmp_path / job_id / "_generation").exists()
        response = client.post(url + "/resume", json={"executionVersion": 1})
        assert response.status_code == 202, response.json()
        final = wait(client, job_id)
        assert final["status"] == "completed", final
        assert final["masPlan"]["revision"] == REVISION
    assert len(captured) == 2
