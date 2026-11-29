"""Reject changed contract snapshots while preserving intact historical approvals."""

import json

import pytest
from fastapi.testclient import TestClient

from exam_baseline.api.app import create_app
from exam_baseline.config import Settings
from exam_baseline.thpt.contract_artifacts import STUDENT, TEACHER, snapshot_path
from tests.api.test_ui_subjects import Replay, wait


def subject_app(tmp_path):
    return create_app(
        Settings.for_offline(),
        ui_output_root=tmp_path,
        pipeline_providers={role: Replay(role) for role in ("composer", "solver", "reviewer")},
    )


def approved_subject(client):
    response = client.post(
        "/api/exams/generate",
        json={
            "formatId": "thpt-chemistry",
            "subject": "Hóa Học",
            "grade": 12,
            "examType": "THPT_STANDARD",
            "durationMinutes": 50,
            "itemCount": 28,
        },
        headers={"Idempotency-Key": "issue46-integrity"},
    )
    job = response.json()["jobId"]
    status = wait(client, job)
    assert status["status"] == "completed", status
    url = f"/api/exams/{job}"
    package = client.get(url).json()
    approved = client.post(
        url + "/approve",
        json={
            "revision": package["revision"],
            "contentHash": package["contentHash"],
            "reviewer": "Synthetic teacher",
        },
    )
    assert approved.status_code == 200, approved.text
    return url, approved.json()


@pytest.mark.parametrize(
    "mutation",
    [
        "paper_body",
        "paper_schema",
        "paper_binding",
        "paper_private",
        "key_answer",
        "key_explanation",
        "key_schema",
        "key_binding",
        "key_json",
        "key_type",
    ],
)
def test_changed_snapshot_is_rejected_on_read_and_download(tmp_path, mutation):
    with TestClient(subject_app(tmp_path)) as client:
        url, package = approved_subject(client)
        directory = snapshot_path(
            tmp_path / package["examId"], package["revision"], package["contentHash"]
        )
        path = directory / (STUDENT if mutation.startswith("paper_") else TEACHER)
        saved = path.read_bytes()
        item = json.loads(saved)
        if mutation == "paper_body":
            item["title"] = "Changed synthetic title"
        elif mutation == "paper_schema":
            item.pop("sections")
        elif mutation == "paper_binding":
            item["revision"] += 1
        elif mutation == "paper_private":
            item["teacherKey"] = "Synthetic private data"
        elif mutation == "key_answer":
            item["entries"][0]["answer"] = "B"
        elif mutation == "key_explanation":
            item["entries"][0]["explanation"][0]["runs"][0]["text"] = "Changed explanation"
        elif mutation == "key_schema":
            item["entries"][0].pop("type")
        elif mutation == "key_binding":
            item["contentHash"] = "0" * 64
        elif mutation == "key_type":
            item = []
        path.write_text("{" if mutation == "key_json" else json.dumps(item), "utf-8")
        for route in (
            url,
            url + "/versions/1",
            *(
                url + "/export?type=" + kind + "&format=json"
                for kind in ("STUDENT_EXAM", "TEACHER_KEY")
            ),
            *(
                url + f"/export?type=STUDENT_EXAM&format={fmt}"
                for fmt in ("tex", "pdf", "docx", "md")
            ),
        ):
            response = client.get(route)
            assert response.status_code == 409, (route, response.text)
            assert response.json()["error"]["code"] == "artifact_changed"
        approval = client.post(
            url + "/approve",
            json={
                "revision": package["revision"],
                "contentHash": package["contentHash"],
                "reviewer": "Another synthetic teacher",
            },
        )
        assert approval.status_code == 409, approval.text
        assert approval.json()["error"]["code"] == "artifact_changed"
        path.write_bytes(saved)
        assert client.get(url).json() == package
        for kind in ("STUDENT_EXAM", "TEACHER_KEY"):
            response = client.get(url + f"/export?type={kind}&format=json")
            assert response.status_code == 200
            if kind == "STUDENT_EXAM":
                assert "PRIVATE_REPLAY_KEY" not in response.text


def test_intact_legacy_snapshot_and_approval_survive_restart(tmp_path):
    with TestClient(subject_app(tmp_path)) as client:
        url, package = approved_subject(client)
        exports = {
            kind: client.get(url + f"/export?type={kind}&format=json").json()
            for kind in ("STUDENT_EXAM", "TEACHER_KEY")
        }
    with TestClient(subject_app(tmp_path)) as client:
        assert client.get(url).json()["approval"] == package["approval"]
        assert client.get(url + "/versions/1").json()["approval"] == package["approval"]
        for kind, artifact in exports.items():
            response = client.get(url + f"/export?type={kind}&format=json")
            assert response.status_code == 200
            assert response.json() == artifact


@pytest.mark.parametrize("kind", ["STUDENT_EXAM", "TEACHER_KEY"])
def test_json_download_serves_the_validated_bytes(tmp_path, monkeypatch, kind):
    app = subject_app(tmp_path)
    with TestClient(app) as client:
        url, package = approved_subject(client)
        directory = snapshot_path(
            tmp_path / package["examId"], package["revision"], package["contentHash"]
        )
        filename = STUDENT if kind == "STUDENT_EXAM" else TEACHER
        expected = json.loads((directory / filename).read_text("utf-8"))
        export = app.state.ui_jobs.export

        async def change_after_validation(*args):
            path, media, data = await export(*args)
            path.write_text("{}", "utf-8")
            return path, media, data

        monkeypatch.setattr(app.state.ui_jobs, "export", change_after_validation)
        response = client.get(url + f"/export?type={kind}&format=json")
        assert response.status_code == 200, response.text
        assert response.json() == expected
        assert client.get(url).status_code == 409
