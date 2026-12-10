"""Exercise the real THPT agents with explicit replay providers, never paid models."""

import json
import subprocess
import time
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from exam_baseline.api.app import create_app
from exam_baseline.config import Settings
from exam_baseline.core.contracts import Completion, ProviderError
from exam_baseline.thpt.rag import DEFAULT_CORPUS_REF
from exam_baseline.ui.exam_source import publish_source
from rag_workflow import retrieve_exam_context
from tests.paths import ROOT
from tests.thpt.test_generation import Scripted

PAYLOAD = {
    "formatId": "thpt-math",
    "formatVersion": "1",
    "subject": "Toán Học",
    "grade": 12,
    "examType": "THPT_STANDARD",
    "durationMinutes": 90,
    "itemCount": 22,
    "prompt": "Đề luyện tập",
    "uploadedFiles": [],
}


def retrieval(matrix):
    def evidence(question):
        return f"PRIVATE_BANK_KEY question_id={question['question_id']} |"

    return {
        "status": "success",
        "gaps": [],
        "release_info": {"corpus_snapshot": "test-fixture"},
        "question_contexts": [
            {
                "question_id": q["question_id"],
                "status": "ready_with_warnings",
                "requested": {
                    **q,
                    "statement_levels": q.get("statement_levels"),
                },
                "curriculum_knowledge": [
                    {"unit_id": uid} for uid in q.get("curriculum_unit_ids", [])
                ],
                "reference_material_text": evidence(q),
                "warnings": [
                    {"code": "teacher_review_pending", "message": "Synthetic test evidence"}
                ],
            }
            for q in matrix["questions"]
        ],
        "mas_intake_rag": [
            {
                "id": f"rag-{q['question_id']}",
                "question_id": q["question_id"],
                "subject": "Toán",
                "locator": "synthetic-fixture",
                "role": "content_support",
                "source_version": "test-fixture",
                "topic_ids": ["test-fixture-topic"],
                "text": evidence(q),
            }
            for q in matrix["questions"]
        ],
    }


def fixture_app(root, **kwargs):
    providers = {
        role: Scripted(role, False) for role in ("composer", "illustrator", "solver", "reviewer")
    }
    app = create_app(
        Settings.for_offline().model_copy(update={"latex_cache_dir": Path(root) / "_tex-cache"}),
        pipeline_providers=providers,
        ui_output_root=root,
        rag_retriever=kwargs.get("retriever", retrieval),
        agent_interpreter=kwargs.get("agent_interpreter"),
    )
    return app, providers


def wait(client, job, timeout=30):
    deadline = time.monotonic() + timeout
    status = None
    while time.monotonic() < deadline:
        status = client.get(f"/api/exams/{job}/status").json()
        if status["status"] in {"completed", "failed"}:
            return status
        time.sleep(0.05)
    raise AssertionError(f"Job did not reach a terminal state: {status}")


def test_workspaces_share_drafts_link_existing_jobs_and_reject_stale_saves(tmp_path):
    app, _ = fixture_app(tmp_path)
    workspace_url = f"/api/workspaces/{uuid4()}"
    workspace_id = workspace_url.rsplit("/", 1)[-1]
    draft = {
        "schema_version": 1,
        "revision": 0,
        "mode": "custom",
        "title": "Đề nháp",
        "draft": "  Nội dung nháp\n",
        "messages": [
            {"id": "one", "role": "user", "content": "Toán", "timestamp": "2026-11-27T09:00:00Z"}
        ],
    }
    with TestClient(app) as client:
        assert client.put(workspace_url, json=draft).json() == {"revision": 1}
        assert client.put(workspace_url, json=draft).json() == {"revision": 1}
        saved = client.get("/api/workspaces").json()["workspaces"][0]
        assert saved["draft"] == draft["draft"] and saved["messages"] == draft["messages"]
        assert saved["jobId"] is None

        update = {**draft, "revision": 1, "draft": "Draft from a second browser"}
        assert client.put(workspace_url, json=update).json() == {"revision": 2}
        conflict = client.put(workspace_url, json={**draft, "revision": 1, "draft": "Stale update"})
        assert conflict.status_code == 409

        url = f"/api/exams/generate?workspace_id={workspace_id}"
        headers = {"Idempotency-Key": "workspace-job"}
        started = client.post(url, json=PAYLOAD, headers=headers)
        assert started.status_code == 202
        job = started.json()["jobId"]
        assert client.post(url, json=PAYLOAD, headers=headers).json()["jobId"] == job
        assert wait(client, job)["status"] == "completed"

    restarted, _ = fixture_app(tmp_path)
    with TestClient(restarted) as client:
        (saved,) = client.get("/api/workspaces").json()["workspaces"]
        assert saved["id"] == workspace_id and saved["jobId"] == job
        assert saved["jobStatus"] == "completed" and saved["draft"] == update["draft"]
        current = client.get(f"/api/exams/{job}").json()
        assert current["questions"]
        assert (
            client.post(
                f"/api/exams/{job}/approve",
                json={
                    "revision": current["revision"],
                    "contentHash": current["contentHash"],
                    "reviewer": "teacher",
                },
            ).status_code
            == 200
        )
        export_url = f"/api/exams/{job}/export?type=STUDENT_EXAM&format=tex"
        store = restarted.state.ui_jobs.store
        attempt, _ = store.create(
            "attempt", "attempt", {"status": "queued", "request": PAYLOAD}, workspace_id
        )
        (during,) = client.get("/api/workspaces").json()["workspaces"]
        assert during["jobId"] == job and during["generationId"] == attempt["jobId"]
        assert client.get(export_url).status_code == 200
        store.save({**attempt, "status": "failed", "error": {"code": "test_failure"}})
        (failed,) = client.get("/api/workspaces").json()["workspaces"]
        assert failed["jobId"] == job and failed["generationStatus"] == "failed"
        assert client.get(export_url).status_code == 200
        replaced = client.post(
            f"/api/exams/generate?workspace_id={workspace_id}",
            json=PAYLOAD,
            headers={"Idempotency-Key": "workspace-second-success"},
        ).json()["jobId"]
        assert wait(client, replaced)["status"] == "completed"
        history = client.get(f"{workspace_url}/versions").json()
        assert history["currentJobId"] == replaced
        stale_job = client.put(
            f"/api/exams/{job}/questions/1?workspace_id={workspace_id}",
            json={"revision": current["revision"], "question": {"stem": "Yêu cầu đã cũ."}},
        )
        assert stale_job.status_code == 409
        assert {entry["jobId"] for entry in history["versions"]} == {job, replaced}
        previous = next(entry["revision"] for entry in history["versions"] if entry["jobId"] == job)
        restored = client.post(
            f"{workspace_url}/versions/restore",
            json={
                "revision": history["currentRevision"],
                "jobId": replaced,
                "targetJobId": job,
                "targetRevision": previous,
            },
        ).json()
        assert restored["examId"] == job and not restored["approved"]
        revision = restored["revision"]
        edit_url = f"/api/exams/{job}/questions/1"
        key = {"Idempotency-Key": str(uuid4())}
        edit = {"revision": revision, "question": {"stem": "Sửa trong tủ đề."}}
        assert client.put(edit_url, json=edit, headers=key).status_code == 200
        assert client.put(edit_url, json=edit, headers=key).json()["revision"] == revision + 1
        assert client.put(edit_url, json=edit).status_code == 409
        messages = client.get(f"{workspace_url}/changes").json()["messages"][-4:]
        assert len(messages) == 4
        assert messages[1]["examVersion"]["revision"] == revision + 1
        assert messages[1]["changeId"] == key["Idempotency-Key"]
        assert messages[1]["content"] == "[Phần I, câu 1] Đã cập nhật đề bài."
        assert "cập nhật mới hơn" in messages[3]["content"]
        assert client.get(f"/api/exams/{job}").json()["revision"] == revision + 1
        second_key = str(uuid4())
        second = client.put(
            f"/api/exams/{job}/questions/2",
            headers={"Idempotency-Key": second_key},
            json={"revision": revision + 1, "question": {"stem": "Sửa câu thứ hai."}},
        ).json()
        undo_url = f"{workspace_url}/changes/{job}/{key['Idempotency-Key']}/undo"
        undo_key = {"Idempotency-Key": str(uuid4())}
        undone = client.post(
            undo_url, json={"revision": second["revision"]}, headers=undo_key
        ).json()
        assert undone["questions"][0]["stem"] == restored["questions"][0]["stem"]
        assert undone["questions"][1]["stem"] == "Sửa câu thứ hai."
        assert not undone["approved"] and undone["revision"] == second["revision"] + 1
        assert (
            client.post(undo_url, json={"revision": second["revision"]}, headers=undo_key).json()
            == undone
        )
        later = client.put(
            f"/api/exams/{job}/questions/2",
            json={"revision": undone["revision"], "question": {"stem": "Sửa câu hai lần nữa."}},
        ).json()
        conflict = client.post(
            f"{workspace_url}/changes/{job}/{second_key}/undo",
            json={"revision": later["revision"]},
        )
        assert conflict.status_code == 409
        assert conflict.json()["error"]["details"]["current"] == "Sửa câu hai lần nữa."
        assert client.get(f"/api/exams/{job}").json() == later
        assert client.delete(workspace_url).status_code == 204
        assert client.get("/api/workspaces").json()["workspaces"] == []
        assert client.put(workspace_url, json=draft).status_code == 404
        assert client.get(f"/api/exams/{job}").status_code == 200


def test_saved_workspace_search_matches_current_exam_and_chat(tmp_path):
    app, _ = fixture_app(tmp_path)
    exam_id, chat_id = str(uuid4()), str(uuid4())
    draft = {"revision": 0, "mode": "custom", "title": "Bộ đề", "draft": "", "messages": []}
    chat = {
        **draft,
        "title": "Lịch sử",
        "messages": [
            {
                "id": "one",
                "role": "user",
                "content": "Động lực của toàn bộ hệ",
                "timestamp": "2026-11-27T09:00:00Z",
            },
            {
                "id": "two",
                "role": "system",
                "content": "Ẩn khỏi tìm kiếm",
                "timestamp": "2026-11-27T09:00:00Z",
            },
        ],
    }
    with TestClient(app) as client:

        def search(q):
            response = client.get("/api/workspaces/search", params={"q": q})
            assert response.status_code == 200
            return response.json()["workspaceIds"]

        assert client.put(f"/api/workspaces/{exam_id}", json=draft).status_code == 200
        assert client.put(f"/api/workspaces/{chat_id}", json=chat).status_code == 200
        assert search("   LICH  SU ") == [chat_id]
        assert search("dong luc") == [chat_id]
        assert search("toàn") == [chat_id]
        assert search("toán") == []
        assert search("toan") == [chat_id]
        assert search("an khoi tim kiem") == []
        assert search("   ") == []

        generation = client.post(
            f"/api/exams/generate?workspace_id={exam_id}",
            json=PAYLOAD,
            headers={"Idempotency-Key": "search-current-exam"},
        )
        job = generation.json()["jobId"]
        assert wait(client, job)["status"] == "completed"
        assert search("toan hoc") == [exam_id]
        assert search("TOÁN") == [exam_id]
        assert search("toa\u0301n") == [exam_id]
        assert set(search("toan")) == {chat_id, exam_id}
        assert search("(p1-1)") == [exam_id]
        exam = client.get(f"/api/exams/{job}").json()
        edited = client.put(
            f"/api/exams/{job}/questions/1",
            json={"revision": exam["revision"], "question": {"stem": "Tính đạo hàm tại một điểm."}},
        )
        assert edited.status_code == 200
        assert search("tinh dao ham") == [exam_id]
        assert search("(p1-1)") == []
        assert client.delete(f"/api/workspaces/{chat_id}").status_code == 204
        assert search("dong luc") == []


def test_browser_import_preserves_drafts_and_reconnects_existing_artifacts(tmp_path):
    app, _ = fixture_app(tmp_path)
    draft_id, exam_id, missing_id = (str(uuid4()) for _ in range(3))
    legacy = {
        "schema_version": 1,
        "mode": "custom",
        "title": "Đề cũ",
        "draft": "  Nháp chưa gửi\n",
        "messages": [
            {"id": "one", "role": "user", "content": "Toán", "timestamp": "2026-11-26T09:00:00Z"}
        ],
        "createdAt": "2026-11-26T16:00:00.000+07:00",
        "jobId": None,
    }
    with TestClient(app) as client:
        draft_url = f"/api/workspaces/{draft_id}/import"
        assert client.post(draft_url, json=legacy).json() == {"status": "imported"}
        assert client.post(draft_url, json=legacy).json() == {"status": "existing"}
        clash = client.post(draft_url, json={**legacy, "draft": "A different browser draft"})
        assert clash.status_code == 409
        assert clash.json()["error"]["code"] == "workspace_import_conflict"

        missing = client.post(
            f"/api/workspaces/{missing_id}/import",
            json={
                **legacy,
                "jobId": str(uuid4()),
            },
        )
        assert missing.status_code == 409
        assert missing.json()["error"]["code"] == "workspace_import_missing_job"

        started = client.post(
            "/api/exams/generate", json=PAYLOAD, headers={"Idempotency-Key": "legacy-browser"}
        )
        job_id = started.json()["jobId"]
        assert wait(client, job_id)["status"] == "completed"
        job_before = client.get(f"/api/exams/{job_id}").json()
        source = tmp_path / job_id / "de_thi.tex"
        source_before = source.read_bytes()
        exam_url = f"/api/workspaces/{exam_id}/import"
        assert client.post(exam_url, json={**legacy, "jobId": job_id}).json() == {
            "status": "imported"
        }
        assert client.get(f"/api/exams/{job_id}").json() == job_before
        assert source.read_bytes() == source_before

        workspaces = {
            item["id"]: item for item in client.get("/api/workspaces").json()["workspaces"]
        }
        assert set(workspaces) == {draft_id, exam_id}
        assert workspaces[draft_id]["createdAt"] == "2026-11-26T09:00:00.000Z"
        assert workspaces[draft_id]["draft"] == legacy["draft"]
        assert workspaces[draft_id]["messages"] == legacy["messages"]
        assert workspaces[draft_id]["jobId"] is None
        assert workspaces[exam_id]["jobId"] == job_id
        assert workspaces[exam_id]["jobStatus"] == "completed"
        assert client.delete(f"/api/workspaces/{draft_id}").status_code == 204
        assert client.post(draft_url, json=legacy).status_code == 409


def test_exam_version_persists_legacy_baseline_and_recovers_interrupted_source(tmp_path):
    app, _ = fixture_app(tmp_path)
    with TestClient(app) as client:
        job = client.post(
            "/api/exams/generate", json=PAYLOAD, headers={"Idempotency-Key": "version-baseline"}
        ).json()["jobId"]
        assert wait(client, job)["status"] == "completed"
        store = app.state.ui_jobs.store
        revision = client.get(f"/api/exams/{job}").json()["revision"]
        initial, source = store.get_version(job, revision)
        assert store.list_versions(job)[0]["change"] == "generated"
        path = tmp_path / job / "de_thi.tex"
        assert source == path.read_bytes()
        # Simulate the database and disk just before this feature was installed.
        with store.connect() as db:
            db.execute("DELETE FROM exam_versions WHERE job_id=?", (job,))
        publish_source(path.parent, b"new source from an uncommitted revision")

    restarted, _ = fixture_app(tmp_path)
    with TestClient(restarted) as client:
        store = restarted.state.ui_jobs.store
        assert path.read_bytes() == source
        assert store.get_version(job, revision) == (initial, source)
        assert store.list_versions(job)[0]["change"] == "baseline"
        edited = client.put(
            f"/api/exams/{job}/questions/1",
            json={"revision": revision, "question": {"stem": "Tính $1+1$ (đã chỉnh sửa)."}},
        )
        assert edited.status_code == 200
        latest, latest_source = store.get_version(job, revision + 1)
        assert latest["rawQuestions"][0] != initial["rawQuestions"][0]
        assert latest_source == path.read_bytes() and latest_source != source
        assert store.get_version(job, revision) == (initial, source)
        assert store.list_versions(job)[0]["change"] == "edited"


def test_restore_returns_previous_exam_as_new_unapproved_revision(tmp_path):
    app, _ = fixture_app(tmp_path)
    with TestClient(app) as client:
        job = client.post(
            "/api/exams/generate", json=PAYLOAD, headers={"Idempotency-Key": "restorable-exam"}
        ).json()["jobId"]
        assert wait(client, job)["status"] == "completed"
        exam_url = f"/api/exams/{job}"
        version_url = f"{exam_url}/versions"
        original = client.get(exam_url).json()
        initial = original["revision"]
        source_path = tmp_path / job / "de_thi.tex"
        source_before = source_path.read_bytes()
        approval = {
            "revision": initial,
            "contentHash": original["contentHash"],
            "reviewer": "teacher",
        }
        assert client.post(f"{exam_url}/approve", json=approval).status_code == 200
        edited = client.put(
            f"{exam_url}/questions/1",
            json={"revision": initial, "question": {"stem": "Tính $2+2$ (đã chỉnh sửa)."}},
        ).json()
        last_edit = edited["revision"]

        history = client.get(version_url).json()
        assert history["currentRevision"] == last_edit
        assert [version["revision"] for version in history["versions"]] == [last_edit, initial]
        saved = client.get(f"{version_url}/{initial}").json()
        assert saved["questions"] == original["questions"]
        assert saved["approved"] and "preview" not in saved
        assert (
            client.post(f"{version_url}/{initial}/restore", json={"revision": initial}).status_code
            == 409
        )
        assert client.get(f"{version_url}/{last_edit + 10}").status_code == 404

        restored = client.post(f"{version_url}/{initial}/restore", json={"revision": last_edit})
        assert restored.status_code == 200
        restored = restored.json()
        assert restored["examId"] == job and restored["revision"] == last_edit + 1
        assert restored["contentHash"] == original["contentHash"]
        assert restored["questions"][0]["stem"] == original["questions"][0]["stem"]
        assert restored["approval"] is None and not restored["approved"]
        assert source_path.read_bytes() == source_before
        assert client.get(f"{exam_url}/export?type=STUDENT_EXAM&format=tex").status_code == 409
        history = client.get(version_url).json()
        assert history["versions"][0]["restoredFrom"] == initial
        assert client.get(f"{version_url}/{last_edit}").json()["questions"] == edited["questions"]
        assert (
            client.post(
                f"{exam_url}/approve", json={**approval, "revision": restored["revision"]}
            ).status_code
            == 200
        )
        assert (
            client.get(f"{exam_url}/export?type=STUDENT_EXAM&format=tex").content == source_before
        )


def test_branch_uses_the_exam_version_at_the_selected_message(tmp_path):
    app, _ = fixture_app(tmp_path)
    workspace_id = str(uuid4())
    url = f"/api/workspaces/{workspace_id}"
    message = {"role": "user", "content": "Xin soạn một đề.", "timestamp": "2020-01-01T09:00:00Z"}
    draft = {
        "revision": 0,
        "mode": "custom",
        "title": "Đề gốc",
        "draft": "",
        "messages": [
            {**message, "id": "legacy"},
            {**message, "id": "before-exam", "examVersion": None},
        ],
    }
    with TestClient(app) as client:
        assert client.put(url, json=draft).status_code == 200
        job_id = client.post(
            f"/api/exams/generate?workspace_id={workspace_id}",
            json=PAYLOAD,
            headers={"Idempotency-Key": "branch-history"},
        ).json()["jobId"]
        assert wait(client, job_id)["status"] == "completed"
        original = client.get(f"/api/exams/{job_id}").json()
        edit = client.put(
            f"/api/exams/{job_id}/questions/1",
            json={"revision": original["revision"], "question": {"stem": "Đã sửa ở đề gốc."}},
        )
        assert edit.status_code == 200
        timeline = client.get(f"{url}/changes").json()
        before_change = timeline["messages"][0]["id"]
        destination = str(uuid4())
        payload = {"destinationId": destination, "messageId": before_change}
        assert client.post(f"{url}/branch", json=payload).json()["workspaceId"] == destination
        assert client.post(f"{url}/branch", json=payload).json()["workspaceId"] == destination
        workspaces = client.get("/api/workspaces").json()["workspaces"]
        assert len(workspaces) == 2
        branch = next(item for item in workspaces if item["id"] == destination)
        assert branch["jobId"] != job_id
        assert [item["id"] for item in branch["messages"]][-1] == before_change
        fork = client.get(f"/api/exams/{branch['jobId']}").json()
        assert fork["contentHash"] == original["contentHash"] and not fork["approved"]
        assert (tmp_path / branch["jobId"] / "de_thi.tex").read_bytes() == (
            app.state.ui_jobs.store.get_version(job_id, original["revision"])[1]
        )
        assert client.get(f"/api/exams/{job_id}").json() == edit.json()
        chat_only = str(uuid4())
        assert (
            client.post(
                f"{url}/branch",
                json={
                    "destinationId": chat_only,
                    "messageId": "before-exam",
                },
            ).status_code
            == 200
        )
        assert (
            next(
                item
                for item in client.get("/api/workspaces").json()["workspaces"]
                if item["id"] == chat_only
            )["jobId"]
            is None
        )
        fallback = {"destinationId": str(uuid4()), "messageId": "legacy"}
        bad = client.post(f"{url}/branch", json=fallback)
        assert bad.json()["error"]["code"] == "branch_version_unknown"
        assert (
            client.post(f"{url}/branch", json={**fallback, "copyCurrent": True}).status_code == 200
        )


def test_retrieval_agents_teacher_approval_export_edit_and_reconnect(tmp_path):
    app, providers = fixture_app(tmp_path)
    with TestClient(app) as client:
        catalog = client.get("/api/exam-formats").json()["formats"][0]
        assert [s["count"] for s in catalog["sections"]] == [12, 4, 6]
        assert client.post("/api/exam-formats/evaluate", json=PAYLOAD).status_code == 200
        started = client.post(
            "/api/exams/generate", json=PAYLOAD, headers={"Idempotency-Key": "first"}
        )
        assert started.status_code == 202
        job = started.json()["jobId"]
        repeated = client.post(
            "/api/exams/generate", json=PAYLOAD, headers={"Idempotency-Key": "first"}
        )
        assert repeated.json()["jobId"] == job
        assert wait(client, job)["status"] == "completed"
        package = client.get(f"/api/exams/{job}").json()
        assert len(package["questions"]) == 22
        assert package["questions"][12]["questionType"] == "true_false"
        assert package["questions"][16]["questionType"] == "short_answer"
        assert package["questions"][0]["answerCheck"] == "matched"
        assert package["questions"][12]["answerCheck"] == "needs_recheck"
        assert package["warnings"] and package["provenance"]["corpus_snapshot"] == "test-fixture"
        assert not package["approved"]
        assert len(providers["reviewer"].calls) == 1
        assert all("PRIVATE_BANK_KEY" not in json.dumps(call) for call in providers["solver"].calls)
        for call in providers["composer"].calls:
            assert call["reference_material"] == [
                f"PRIVATE_BANK_KEY question_id={slot['id']} |" for slot in call["slots"]
            ]
        export_url = f"/api/exams/{job}/export?type=STUDENT_EXAM&format=tex"
        assert client.get(export_url).status_code == 409
        approval = {
            "revision": package["revision"],
            "contentHash": package["contentHash"],
            "reviewer": "fixture-teacher",
        }
        assert client.post(f"/api/exams/{job}/approve", json=approval).status_code == 200
        student = client.get(export_url)
        assert student.status_code == 200 and "Cộng trực tiếp" not in student.text
        assert student.text.count(r"\textbf{Câu ") == 22
        invalid_edit = client.put(
            f"/api/exams/{job}/questions/1",
            json={"revision": package["revision"], "question": {"choices": {"A": "Một lựa chọn"}}},
        )
        assert invalid_edit.status_code == 422
        assert invalid_edit.json()["error"]["code"] == "invalid_question_edit"
        unchanged = client.get(f"/api/exams/{job}").json()
        assert unchanged["revision"] == package["revision"]
        assert unchanged["approved"] is True

        revised = client.put(
            f"/api/exams/{job}/questions/1",
            json={
                "revision": package["revision"],
                "question": {"stem": "Tính $1+1$ (đã sửa).", "key": "B"},
            },
        )
        assert revised.status_code == 200
        new_package = revised.json()
        assert not new_package["approved"]
        first, second = new_package["questions"][:2]
        assert first["stableId"] == "P1-1"
        assert first["answerCheck"] == "needs_recheck"
        assert first["solverKey"] is None
        assert second["answerCheck"] == "matched"
        assert len(providers["solver"].calls) == 5
        assert client.get(export_url).status_code == 409
        assert client.post(f"/api/exams/{job}/approve", json=approval).status_code == 409
        assert (
            client.put(
                f"/api/exams/{job}/questions/1",
                json={"revision": package["revision"], "question": {"stem": "Stale edit"}},
            ).status_code
            == 409
        )
        approved = client.post(
            f"/api/exams/{job}/approve",
            json={
                **approval,
                "revision": new_package["revision"],
                "contentHash": new_package["contentHash"],
            },
        )
        assert approved.status_code == 200
        assert approved.json()["questions"][0]["answerCheck"] == "needs_recheck"

        verify_url = f"/api/exams/{job}/questions/1/verify"
        assert client.post(verify_url, json={"revision": package["revision"]}).status_code == 409
        checked = client.post(verify_url, json={"revision": new_package["revision"]})
        assert checked.status_code == 200, checked.text
        verified_package = checked.json()
        assert verified_package["revision"] == new_package["revision"]
        assert verified_package["approved"]
        assert verified_package["questions"][0]["answerCheck"] == "mismatched"
        assert verified_package["questions"][0]["status"] == "FLAGGED"
        assert verified_package["questions"][0]["solverKey"] == "A"
        assert verified_package["questions"][0]["writerKey"] == "B"
        assert verified_package["questions"][1] == second
        assert len(providers["solver"].calls) == 6 and len(providers["reviewer"].calls) == 1
        solver_input = providers["solver"].calls[-1]["questions"]
        assert len(solver_input) == 1 and solver_input[0]["id"] == "P1-1"
        assert solver_input[0]["stem"] == first["stem"]
    # A new app process recovers the exact job and current revision without regeneration.
    restarted, _ = fixture_app(tmp_path)
    with TestClient(restarted) as client:
        loaded = client.get(f"/api/exams/{job}").json()
        assert loaded["revision"] == package["revision"] + 1
        assert loaded["questions"][0]["answerCheck"] == "mismatched"
        assert '"status": "completed"' in client.get(f"/api/exams/{job}/events").text


def test_legacy_edits_ignore_old_solver_answers(tmp_path):
    app, _ = fixture_app(tmp_path)
    with TestClient(app) as client:
        job = client.post(
            "/api/exams/generate", json=PAYLOAD, headers={"Idempotency-Key": "legacy-edits"}
        ).json()["jobId"]
        assert wait(client, job)["status"] == "completed"
        raw = app.state.ui_jobs.get(job)
        raw.pop("solverResultsVersion")
        raw["manualEdits"] = ["P1-1", "P1-2"]
        app.state.ui_jobs.store.save(raw)

        package = client.get(f"/api/exams/{job}").json()
        assert [q["solverKey"] for q in package["questions"][:3]] == [None, None, "A"]
        checked = client.post(
            f"/api/exams/{job}/questions/1/verify", json={"revision": package["revision"]}
        )
        assert checked.status_code == 200, checked.text
        questions = checked.json()["questions"]
        assert [q["answerCheck"] for q in questions[:3]] == ["matched", "needs_recheck", "matched"]
        assert questions[1]["solverKey"] is None


def test_topic_prompt_uses_pinned_slot_evidence_in_web_job(tmp_path, monkeypatch):
    if subprocess.run(
        ["git", "cat-file", "-e", DEFAULT_CORPUS_REF], cwd=ROOT, capture_output=True
    ).returncode:
        pytest.skip("Fetch the pinned corpus to run the web integration test")
    monkeypatch.chdir(ROOT)
    app, providers = fixture_app(
        tmp_path,
        retriever=lambda matrix: retrieve_exam_context(
            matrix, ref=DEFAULT_CORPUS_REF, repo=ROOT
        ).to_dict(),
    )
    scoped = {**PAYLOAD, "prompt": "Tạo đề Toán THPT\nChuyên đề: đạo hàm và tích phân lớp 11-12"}
    with TestClient(app) as client:
        preview = client.post("/api/exam-formats/evaluate", json=scoped)
        assert preview.status_code == 200, preview.text
        spec = preview.json()["retrievalMatrix"]
        assert len(spec["questions"]) == 22
        assert all(slot["curriculum_unit_ids"] for slot in spec["questions"])

        response = client.post(
            "/api/exams/generate", json=scoped, headers={"Idempotency-Key": "scoped"}
        )
        assert response.status_code == 202
        job_id = response.json()["jobId"]
        assert (status := wait(client, job_id))["status"] == "completed", status
        package = client.get(f"/api/exams/{job_id}").json()
        assert len(package["questions"]) == 22
        assert package["provenance"]["corpus_snapshot"] == DEFAULT_CORPUS_REF
        for call in providers["composer"].calls:
            assert call["reference_exam"] == ""
            assert len(call["reference_material"]) == len(call["slots"])
            for slot, evidence in zip(call["slots"], call["reference_material"], strict=True):
                assert f"question_id={slot['id']} |" in evidence
        assert len(providers["reviewer"].calls) == 1

        outside = {**PAYLOAD, "prompt": "Chuyên đề: số phức lớp 12"}
        rejected = client.post(
            "/api/exams/generate", json=outside, headers={"Idempotency-Key": "outside"}
        )
        assert rejected.status_code == 422
        assert rejected.json()["error"]["code"] == "retrieval_gap"


def test_invalid_scope_idempotency_conflict_and_retrieval_gaps(tmp_path):
    app, providers = fixture_app(
        tmp_path,
        retriever=lambda matrix: {
            "status": "gap",
            "gaps": [{"code": "missing_topic", "message": "No source"}],
            "question_contexts": [],
            "mas_intake_rag": [],
        },
    )
    with TestClient(app) as client:
        assert (
            client.post(
                "/api/exams/generate",
                json={**PAYLOAD, "itemCount": 40},
                headers={"Idempotency-Key": "bad"},
            ).status_code
            == 422
        )
        assert (
            client.post(
                "/api/exams/generate",
                json={**PAYLOAD, "uploadedFiles": ["file.pdf"]},
                headers={"Idempotency-Key": "file"},
            ).status_code
            == 422
        )
        job = client.post(
            "/api/exams/generate", json=PAYLOAD, headers={"Idempotency-Key": "gap"}
        ).json()["jobId"]
        assert wait(client, job)["status"] == "failed"
        assert not any(provider.calls for provider in providers.values())
        conflict = client.post(
            "/api/exams/generate",
            json={**PAYLOAD, "prompt": "different"},
            headers={"Idempotency-Key": "gap"},
        )
        assert conflict.status_code == 409
        assert client.get("/api/exams/not-a-uuid/status").status_code == 422


@pytest.mark.parametrize(
    "code,message,expected",
    [
        ("spend_limit_exceeded", "ASTRA đã đạt trần 5 USD.", "5 USD"),
        ("provider_output_limit", "Anthropic output limit.", "EXAM_MAX_OUTPUT_TOKENS"),
    ],
)
def test_provider_limits_reach_the_teacher_without_http_unknown(tmp_path, code, message, expected):
    app, providers = fixture_app(tmp_path)

    async def exhausted(_):
        raise ProviderError(code, message)

    providers["composer"].complete = exhausted
    with TestClient(app) as client:
        job = client.post(
            "/api/exams/generate",
            json=PAYLOAD,
            headers={"Idempotency-Key": "budget"},
        ).json()["jobId"]
        result = wait(client, job)
        assert result["status"] == "failed"
        assert result["error"]["code"] == code
        assert expected in result["error"]["message"]
        assert "unknown" not in result["error"]["message"]


def test_tampered_student_artifact_cannot_be_approved(tmp_path):
    app, _ = fixture_app(tmp_path)
    with TestClient(app) as client:
        job = client.post(
            "/api/exams/generate", json=PAYLOAD, headers={"Idempotency-Key": "tamper"}
        ).json()["jobId"]
        assert wait(client, job)["status"] == "completed"
        pkg = client.get(f"/api/exams/{job}").json()
        (Path(tmp_path) / job / "de_thi.tex").write_text("changed", encoding="utf-8")
        response = client.post(
            f"/api/exams/{job}/approve",
            json={
                "revision": pkg["revision"],
                "contentHash": pkg["contentHash"],
                "reviewer": "teacher",
            },
        )
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "artifact_changed"


def test_targeted_regeneration_keeps_ids_invalidates_approval_and_has_no_second_reviewer(tmp_path):
    app, providers = fixture_app(tmp_path)
    composer = providers["composer"]
    original_complete = composer.complete

    async def complete(prompt):
        data = json.loads(prompt.user)
        if "question" not in data:
            return await original_complete(prompt)
        composer.calls.append(data)
        question = {**data["question"], "stem": "Tính $2+2$ (tạo lại)."}
        if data["teacher_instruction"].startswith("Đổi đáp án"):
            question["answer"] = "B"
        if question["id"].startswith("P3-"):
            question.update(answer="1,25", calculation=None)
        return Completion(text=json.dumps(question, ensure_ascii=False), model=composer.model)

    composer.complete = complete
    with TestClient(app) as client:
        job = client.post(
            "/api/exams/generate", json=PAYLOAD, headers={"Idempotency-Key": "repair"}
        ).json()["jobId"]
        assert wait(client, job)["status"] == "completed"
        package = client.get(f"/api/exams/{job}").json()
        # Old stored jobs may contain a missing figure, rejected by the new validator.
        # Regeneration must replace the bad target before validating the other questions.
        raw = app.state.ui_jobs.get(job)
        raw["rawQuestions"][0]["stem"] = "Dựa vào bảng biến thiên như sau."
        raw["solutions"]["entries"] = [
            entry for entry in raw["solutions"]["entries"] if entry["question_id"] != "P1-2"
        ]
        previous = {s["question_id"]: s for s in raw["solutions"]["entries"]}
        app.state.ui_jobs.store.save(raw)
        url = f"/api/exams/{job}/questions/1/regenerate"
        blank = client.post(url, json={"revision": package["revision"], "instruction": "   "})
        assert blank.status_code == 422

        locked = client.post(
            url,
            json={
                "revision": package["revision"],
                "instruction": "  Đổi đáp án  ",
                "preserveAnswer": True,
            },
        )
        assert locked.status_code == 422
        assert locked.json()["error"]["code"] == "answer_lock_changed"
        assert composer.calls[-1]["teacher_instruction"].startswith("Đổi đáp án\n")

        precision = client.post(
            f"/api/exams/{job}/questions/17/regenerate",
            json={"revision": package["revision"], "instruction": "Thay số liệu"},
        )
        assert precision.status_code == 422, precision.text
        assert precision.json()["error"]["code"] == "invalid_repair"
        assert "rounding place" in precision.json()["error"]["details"]["fields"][0]["message"]
        assert app.state.ui_jobs.get(job)["revision"] == package["revision"]

        solver = providers["solver"]
        solve = solver.complete

        async def disagree(prompt):
            result = await solve(prompt)
            payload = json.loads(result.text)
            payload["entries"][0]["answer"] = "B"
            return Completion(text=json.dumps(payload), model=solver.model)

        solver.complete = disagree
        unverified = client.post(
            url, json={"revision": package["revision"], "preserveAnswer": True}
        )
        assert unverified.status_code == 422, unverified.text
        assert unverified.json()["error"]["code"] == "answer_lock_unverified"
        assert app.state.ui_jobs.get(job)["revision"] == package["revision"]
        solver.complete = solve

        result = client.post(
            url,
            json={
                "revision": package["revision"],
                "instruction": "Tạo lại câu này",
                "preserveAnswer": True,
            },
        )
        assert result.status_code == 200, result.text
        revised = result.json()
        assert revised["questions"][0]["stableId"] == "P1-1"
        assert revised["questions"][0]["stem"] != package["questions"][0]["stem"]
        assert revised["questions"][1]["answerCheck"] == "needs_recheck"
        saved = app.state.ui_jobs.get(job)["solutions"]["entries"]
        assert {s["question_id"]: s for s in saved if s["question_id"] != "P1-1"} == {
            key: value for key, value in previous.items() if key != "P1-1"
        }
        last_solve = providers["solver"].calls[-1]
        assert [q["id"] for q in last_solve["questions"]] == ["P1-1"]
        assert last_solve["questions"][0]["stem"] == revised["questions"][0]["stem"]
        assert revised["revision"] == package["revision"] + 1
        assert not revised["approved"]
        versions = app.state.ui_jobs.store.list_versions(job)
        assert [entry["change"] for entry in versions] == ["regenerated", "generated"]
        assert versions[0]["questionId"] == 1
        rejected = client.post(
            f"/api/exams/{job}/questions/1/regenerate", json={"revision": package["revision"]}
        )
        assert rejected.status_code == 409
        assert app.state.ui_jobs.store.list_versions(job) == versions
        assert client.get(f"/api/exams/{job}").json() == revised
        assert len(providers["reviewer"].calls) == 1
        assert len(providers["solver"].calls) == 7
        assert all("PRIVATE_BANK_KEY" not in json.dumps(call) for call in providers["solver"].calls)
