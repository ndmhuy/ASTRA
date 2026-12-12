"""Exercise confirmed MAS intake and transactional plan reuse at the UI entry point."""

import asyncio
import csv
import json
import shutil
import sys
from pathlib import Path
from threading import Event
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from exam_baseline.core.checkpoints import GenerationPaused
from exam_baseline.core.contracts import Completion, ProviderError
from exam_baseline.thpt.rag import default_request
from tests.api.test_generation_recovery import until
from tests.api.test_input_documents import image_pdf
from tests.api.test_ui_jobs import PAYLOAD, fixture_app, retrieval, wait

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
        json={**PAYLOAD, **updates},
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


@pytest.mark.skipif(
    sys.implementation.name != "cpython" or sys.version_info[:2] != (3, 11),
    reason="The bundled MAS runtime targets CPython 3.11",
)
def test_real_mas_runtime_reaches_exam_package_through_api(tmp_path):
    from scripts.smoke_mas import MATRIX, fixture_complete

    app, providers = fixture_app(tmp_path)
    composer = providers["composer"]
    generate = composer.complete
    recipes = []

    async def complete(prompt):
        if not prompt.user.startswith("<<<DỮ LIỆU: exam_plan_data"):
            return await generate(prompt)
        envelope = json.loads(prompt.user.splitlines()[1])
        if "resolution_schema" in envelope:
            recipe = "PLAN_INPUT_RESOLUTION"
        elif "parts" in envelope:
            recipe = "PLAN_SYNTHESIS"
        else:
            recipe = "PLAN_PART_CONTENT"
        recipes.append(recipe)
        result = await fixture_complete(SimpleNamespace(recipe=recipe, user=prompt.user))
        return Completion(text=result, model="offline-mas-fixture")

    composer.complete = complete
    with TestClient(app) as client:
        matrix = upload(client, "ma-tran.csv", "matrix", MATRIX.encode("utf-8"))
        job = start(
            client,
            uploadedFiles=[matrix],
            inputSpec={"topics": ["Đạo hàm"], "requirements": ["Chỉ dùng kiến thức đạo hàm."]},
        )
        status = wait(client, job, timeout=60)
        assert status["status"] == "completed", status
        response = client.get(f"/api/exams/{job}")
        assert response.status_code == 200, response.text
        package = response.json()
        assert package["masPlan"]["state"] == "ready"
        assert package["masPlan"]["revision"] == status["masPlan"]["revision"]
        assert len(package["questions"]) == 22

    assert recipes[0] == "PLAN_INPUT_RESOLUTION"
    assert "PLAN_SYNTHESIS" in recipes
    assert composer.calls and providers["solver"].calls
    assert all(
        call["mas_context"]["plan_revision"] == package["masPlan"]["revision"]
        for call in composer.calls
    )
    assert all("mas_context" not in call for call in providers["solver"].calls)


@pytest.mark.skipif(
    sys.version_info[:2] != (3, 11) or not shutil.which("pdftoppm"),
    reason="Visual MAS needs CPython 3.11 and Poppler",
)
@pytest.mark.parametrize("case", ["csv", "scan", "mixed", "scan_with_reference", "partial_matrix"])
def test_pdf_examples_reach_real_mas_with_confirmed_role(tmp_path, case):
    from scripts.smoke_mas import fixture_complete

    examples = Path(__file__).resolve().parents[2] / "examples/thpt/verified-inputs"
    matrix_name = "ma-tran-toan-12-khao-sat-ham-so"
    raw_csv = (examples / f"{matrix_name}-doi-chieu.csv").read_text(encoding="utf-8")
    rows = list(csv.reader(raw_csv.splitlines()))
    if case == "partial_matrix":
        rows = rows[:2]
    table = "\n".join("\t".join(row) for row in rows)
    reference = "Trên khoảng (−1; 2): f′(x) < 0. Giả thiết: f(−1) = 5 và f(2) = −4."
    visual_reads = []
    visual_summaries = []
    summary_received_reference = []
    app, providers = fixture_app(tmp_path)
    original_complete = providers["composer"].complete

    async def complete(prompt):
        if prompt.images and "Return exactly one JSON object" in prompt.system:
            if "one object per supplied id" in prompt.system:
                visual_summaries.extend(prompt.images)
                payload = json.loads(prompt.user.splitlines()[1])
                response = {
                    "items": [
                        {
                            "id": item["id"],
                            "content": reference,
                            "read_complete": True,
                            "evidence_gaps": [],
                        }
                        for item in payload["items"]
                    ]
                }
            else:
                visual_reads.extend(prompt.images)
                response = {"content": table, "complete": True}
            return Completion(text=json.dumps(response), model="offline-visual-fixture")
        if not prompt.user.startswith("<<<DỮ LIỆU: exam_plan_data"):
            if reference in prompt.user:
                summary_received_reference.append(True)
                return Completion(text="{}", model="offline-summary-fixture")
            if prompt.user.startswith("<<<DỮ LIỆU") or "Return exactly" in prompt.system:
                return Completion(text="{}", model="offline-summary-fixture")
            return await original_complete(prompt)
        payload = json.loads(prompt.user.splitlines()[1])
        if "resolution_schema" in payload:
            recipe = "PLAN_INPUT_RESOLUTION"
        elif "parts" in payload:
            recipe = "PLAN_SYNTHESIS"
        elif "cells" in payload:
            recipe = "PLAN_PART_CONTENT"
        else:
            if reference in prompt.user:
                summary_received_reference.append(True)
            return Completion(text="{}", model="offline-summary-fixture")
        result = await fixture_complete(SimpleNamespace(recipe=recipe, user=prompt.user))
        return Completion(text=result, model="offline-plan-fixture")

    providers["composer"].complete = complete
    with TestClient(app) as client:
        if case == "partial_matrix":
            files = [upload(client, "incomplete.pdf", "matrix", image_pdf(table))]
        else:
            suffix = {"csv": "doi-chieu.csv", "mixed": "hon-hop.pdf"}.get(case, "scan.pdf")
            path = examples / f"{matrix_name}-{suffix}"
            files = [upload(client, path.name, "matrix", path.read_bytes())]
        if case == "scan_with_reference":
            path = examples / "ngu-lieu-toan-12-bang-xet-dau-hon-hop.pdf"
            files.append(upload(client, path.name, "supplementary", path.read_bytes()))

        job = start(
            client, uploadedFiles=files, prompt="Tạo đề Toán THPT theo đủ các ô của ma trận."
        )
        status = wait(client, job, timeout=60)
        assert bool(visual_reads) == (case != "csv")
        if case == "partial_matrix":
            assert status["error"]["code"] == "mas_matrix_unreadable"
            assert len(status["error"]["details"]["missingCells"]) == 33
            assert not providers["composer"].calls
            return

        assert status["status"] == "completed", status
        assert len(client.get(f"/api/exams/{job}").json()["questions"]) == 22
        manager = app.state.ui_jobs
        _, result = manager.generation_state.read_mas_result(manager.get(job))
        cells = {
            (
                cell["part_id"],
                f"II.{cell['idx']}{cell['sub']}" if cell["sub"] else f"C{cell['idx']}",
            ): cell
            for cell in result["plan"]["cells"]
        }
        assert len(cells) == 34
        for part, address, topic, level, _, requirement in rows[1:]:
            cell = cells[(part, address)]
            assert cell["source"] == "file"
            assert (cell["topic"], cell["level"], cell["requirement"]) == (
                topic,
                level,
                requirement,
            )
        if case == "scan_with_reference":
            assert visual_summaries
            assert summary_received_reference


def test_health_advertises_mas_only_when_the_runtime_can_load(tmp_path, monkeypatch):
    app, _ = fixture_app(tmp_path)
    app.state.settings = app.state.settings.model_copy(update={"provider": "chat_completions"})
    with TestClient(app) as client:
        monkeypatch.setitem(sys.modules, "astra_mas", None)
        health = client.get("/api/health").json()
        assert health["providerConfigured"] is True
        assert health["masPlanningAvailable"] is False

        fake_runtime(monkeypatch)
        assert client.get("/api/health").json()["masPlanningAvailable"] is True

        app.state.settings = app.state.settings.model_copy(update={"demo_mode": True})
        assert client.get("/api/health").json()["masPlanningAvailable"] is False


def test_confirmed_files_and_warnings_reach_native_thpt_requests(tmp_path, monkeypatch):
    captured, result = fake_runtime(monkeypatch)
    for cell in result["plan"]["cells"]:
        if (cell["part_id"], cell["idx"]) == ("P2", 1) and cell["sub"] in ("c", "d"):
            cell["level"] = {"c": "VD", "d": "VDC"}[cell["sub"]]
    app, providers = fixture_app(tmp_path)
    matrix = b"Part,Question,Topic\nP1,1,Derivative\n"
    material = b"Additional synthetic source for a practice paper."
    teacher = "Dùng đúng ma trận và kiểm tra đạo hàm."
    with TestClient(app) as client:
        selected = [
            upload(client, "confirmed.csv", "supplementary", matrix),
            upload(client, "confirmed.txt", "supplementary", material),
        ]
        upload(client, "unselected.txt", "supplementary", b"Unselected data.")
        input_spec = {"documents": [{"id": selected[0], "kind": "matrix"}]}
        job = start(client, uploadedFiles=selected, prompt=teacher, inputSpec=input_spec)
        status = wait(client, job)
        assert status["status"] == "completed", status
        assert status["masPlan"] == {"state": "ready", "revision": REVISION, "gaps": [GAP]}
        package = client.get(f"/api/exams/{job}")
        assert package.status_code == 200
        assert package.json()["masPlan"] == status["masPlan"]
        questions = package.json()["questions"]
        assert questions[12]["statementLevels"] == [
            "NHAN_BIET",
            "THONG_HIEU",
            "VAN_DUNG",
            "VAN_DUNG_CAO",
        ]
        assert "statementLevels" not in questions[0]
        assert start(client, uploadedFiles=selected, prompt=teacher, inputSpec=input_spec) == job
    (input_,) = captured
    assert input_.instruction.splitlines()[-1] == teacher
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


def test_pdf_matrix_reaches_mas_with_fixed_question_and_statement_addresses(tmp_path, monkeypatch):
    import csv
    from io import BytesIO, StringIO

    from reportlab.pdfgen import canvas

    captured, _ = fake_runtime(monkeypatch)
    app, _ = fixture_app(tmp_path)
    content = BytesIO()
    document = canvas.Canvas(content)
    for index, line in enumerate(
        (
            "| Part | Topic | Level | Count |",
            "| P1 | Dao ham | NB | 12 |",
            "| P2 | Cuc tri | TH | 4 |",
            "| P3 | Ham so | VD | 6 |",
        )
    ):
        document.drawString(40, 780 - 22 * index, line)
    document.save()
    with TestClient(app) as client:
        matrix = upload(client, "ma-tran.pdf", "matrix", content.getvalue())
        status = wait(client, start(client, uploadedFiles=[matrix]))
    assert status["status"] == "completed", status
    (mas_input,) = captured
    assert mas_input.matrix.filename == "ma-tran.pdf.csv"
    rows = list(csv.DictReader(StringIO(mas_input.matrix.data.decode())))
    assert len(rows) == 34
    assert [row["Câu"] for row in rows if row["Phần"] == "P2"] == [
        f"II.{index}{label}" for index in range(1, 5) for label in "abcd"
    ]
    assert {row["Chủ đề"] for row in rows} == {"Dao ham", "Cuc tri", "Ham so"}


def test_confirmed_structured_scope_reaches_mas_before_rag(tmp_path, monkeypatch):
    captured, _ = fake_runtime(monkeypatch)
    app, providers = fixture_app(tmp_path)

    def unexpected_rag_plan(*args, **kwargs):
        pytest.fail("MAS must receive the confirmed scope before RAG plans any slots")

    monkeypatch.setattr("exam_baseline.ui.jobs.plan_request_from_prompt", unexpected_rag_plan)
    with TestClient(app) as client:
        job = start(
            client,
            prompt="Soạn đề ôn tập.",
            inputSpec={
                "topics": ["Đạo hàm", "Hàm số"],
                "difficulty": "Trung bình",
                "requirements": ["Ưu tiên đồ thị."],
            },
        )
        status = wait(client, job)
        assert status["status"] == "completed", status

    (planned,) = captured
    assert planned.instruction.splitlines() == [
        "Cấu trúc cố định của mẫu ASTRA: P1: 12 câu (mcq), P2: 4 câu (true_false), "
        "P3: 6 câu (short_answer). Giữ nguyên số câu và dạng câu từng phần.",
        "Mỗi câu P2 có đúng bốn ý a, b, c, d.",
        "Soạn đề ôn tập.",
        "Chủ đề: Đạo hàm, Hàm số",
        "Độ khó: Trung bình",
        "Yêu cầu bổ sung:",
        "- Ưu tiên đồ thị.",
    ]
    assert "Ưu tiên đồ thị." in providers["composer"].calls[0]["requirements"]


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
        matrix = b"Part,Question,Topic\nP1,1,Derivative\n"
        attachment = upload(client, "confirmed.csv", "matrix", matrix)
        job_id = start(client, uploadedFiles=[attachment])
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
        edited = client.patch(f"/api/input-documents/{attachment}", json={"kind": "supplementary"})
        assert edited.status_code == 200
        assert start(client, uploadedFiles=[attachment]) == job_id
        response = client.post(url + "/resume", json={"executionVersion": 1})
        assert response.status_code == 202, response.json()
        final = wait(client, job_id)
        assert final["status"] == "completed", final
        assert final["masPlan"]["revision"] == REVISION
    assert [(call.matrix.filename, call.matrix.data) for call in captured] == [
        ("confirmed.csv", matrix),
        ("confirmed.csv", matrix),
    ]


@pytest.mark.parametrize("legacy_rejection", [False, True])
def test_large_plan_reaches_composer_without_replanning(tmp_path, monkeypatch, legacy_rejection):
    from exam_baseline.thpt.mas_context import MasPlanError, adapt_mas_result

    captured, result = fake_runtime(monkeypatch)
    disclosure = " ".join(["Thông tin tổng hợp."] * 4500)
    result["plan"]["disclosures"] = [disclosure]

    if legacy_rejection:

        def reject_on_old_version(*args, **kwargs):
            raise MasPlanError("mas_context_limit", "Giới hạn cũ.", {"maxBytes": 65536})

        monkeypatch.setattr("exam_baseline.ui.jobs.adapt_mas_result", reject_on_old_version)

    app, providers = fixture_app(tmp_path)
    with TestClient(app) as client:
        scope = {"prompt": "Soạn đề Toán chỉ gồm xác suất."} if legacy_rejection else {}
        job = start(client, **scope)
        state = wait(client, job)
        if legacy_rejection:
            assert state["error"]["code"] == "mas_context_limit"
            assert state["resumeAvailable"]
            monkeypatch.setattr("exam_baseline.ui.jobs.adapt_mas_result", adapt_mas_result)
            retry = client.post(f"/api/exams/{job}/retry", json={"executionVersion": 1})
            assert retry.status_code == 202, retry.text
            state = wait(client, job)

        assert state["status"] == "completed", state
        assert len(client.get(f"/api/exams/{job}").json()["questions"]) == 22

    assert len(captured) == 1
    assert providers["composer"].calls[0]["mas_context"]["disclosures"] == [disclosure]
    if legacy_rejection:
        first_call = providers["composer"].calls[0]
        assert first_call["mas_context"]["teacher_topic"] == "Xác suất"
        assert {slot["topic"] for slot in first_call["slots"]} == {"Xác suất"}


@pytest.mark.parametrize("planned", [True, False])
def test_only_planned_jobs_allow_curriculum_evidence_for_uncovered_levels(
    monkeypatch, tmp_path, planned
):
    fake_runtime(monkeypatch)
    seen = []

    def retriever(matrix):
        seen.append(matrix.get("allow_curriculum_only"))
        return retrieval(matrix)

    app, _ = fixture_app(tmp_path, retriever=retriever)
    with TestClient(app) as client:
        if planned:
            job = start(client)
        else:
            response = client.post(
                "/api/exams/generate", json=PAYLOAD, headers={"Idempotency-Key": "synthetic-direct"}
            )
            assert response.status_code == 202, response.json()
            job = response.json()["jobId"]
        assert wait(client, job, timeout=60)["status"] == "completed"
    assert seen == [True if planned else None]
