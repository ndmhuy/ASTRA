"""Exercise the generation route and persistent repair report exposed to the teacher."""

from fastapi.testclient import TestClient

from exam_baseline.api.app import create_app
from exam_baseline.config import Settings
from tests.api.test_ui_jobs import PAYLOAD, retrieval, wait
from tests.thpt.test_repairs import pool


def test_generation_api_reports_repaired_question_after_reload_and_marks_old_report(tmp_path):
    providers = pool()
    app = create_app(
        Settings.for_offline(),
        pipeline_providers=providers,
        provider=providers["composer"],
        ui_output_root=tmp_path,
        rag_retriever=retrieval,
    )
    with TestClient(app) as client:
        response = client.post(
            "/api/exams/generate", json=PAYLOAD, headers={"Idempotency-Key": "repair"}
        )
        assert response.status_code == 202
        job = response.json()["jobId"]
        assert wait(client, job)["status"] == "completed"
        package = client.get(f"/api/exams/{job}").json()
        first = package["questions"][0]
        assert first["answerCheck"] == "matched"
        assert first["repair"]["status"] == "changed_matched" and first["repair"]["isCurrent"]
        assert first["repair"]["repairTarget"] == "composer"
        assert first["repair"]["before"]["answer"] == "B"
        assert first["repair"]["after"]["answer"] == "A"
        assert not package["approved"]
        assert "repair" not in package["questions"][1]
    # A new application loads the same persisted receipt, without new provider calls.
    counts = {role: len(p.calls) for role, p in providers.items()}
    with TestClient(app) as client:
        reloaded = client.get(f"/api/exams/{job}").json()
        assert reloaded["questions"][0]["repair"] == first["repair"]
        edited = client.put(
            f"/api/exams/{job}/questions/1",
            json={
                "revision": reloaded["revision"],
                "question": {"stem": "Tính $2+3$ (đã đổi)."},
            },
        )
        assert edited.status_code == 200
        current = edited.json()["questions"][0]
        assert not current["repair"]["isCurrent"]
        assert current["answerCheck"] == "needs_recheck"
    assert counts == {role: len(p.calls) for role, p in providers.items()}
