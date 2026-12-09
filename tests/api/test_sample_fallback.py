"""Verify explicit sample_fallback exam generation while preserving scope gate rules."""

import time
from pathlib import Path
from uuid import uuid4

import httpx
from fastapi.testclient import TestClient

from exam_baseline.api.app import create_app
from exam_baseline.config import Settings
from exam_baseline.connection import SharedConnection

THPT_PAYLOAD = {
    "formatId": "thpt-math",
    "formatVersion": "1",
    "subject": "Toán Học",
    "grade": 12,
    "examType": "THPT_STANDARD",
    "durationMinutes": 90,
    "itemCount": 22,
    "prompt": "Tạo đề thi THPT môn Toán về Đa thức",
    "uploadedFiles": [],
}

VACT_PAYLOAD = {
    "formatId": "vact",
    "formatVersion": "1",
    "subject": "Tổng hợp",
    "grade": 12,
    "examType": "DGNL_DHQG",
    "durationMinutes": 150,
    "itemCount": 120,
    "prompt": "",
    "uploadedFiles": [],
}


def _gap_retriever(matrix):
    return {
        "status": "failed",
        "gaps": [
            {
                "question_id": matrix["questions"][0]["question_id"],
                "code": "retrieval_gap",
                "message": "Thiếu ngữ liệu phù hợp",
            }
        ],
        "release_info": {},
        "question_contexts": [],
        "mas_intake_rag": [],
    }


def _build_client(tmp_path: Path) -> TestClient:
    settings = Settings.for_offline().model_copy(
        update={
            "demo_mode": False,
            "latex_cache_dir": tmp_path / "_tex-cache",
        }
    )
    app = create_app(
        settings,
        pipeline_providers=None,
        ui_output_root=tmp_path,
        rag_retriever=_gap_retriever,
    )
    return TestClient(app)


def _wait_terminal(client: TestClient, job_id: str, timeout: float = 15.0) -> dict:
    deadline = time.time() + timeout
    while time.time() < deadline:
        status = client.get(f"/api/exams/{job_id}/status").json()
        if status["status"] in {"completed", "failed", "cancelled"}:
            return status
        time.sleep(0.03)
    raise AssertionError(f"Job {job_id} did not finish in time")


def test_normal_generation_still_rejects_retrieval_gap(tmp_path: Path):
    with _build_client(tmp_path) as client:
        started = client.post(
            "/api/exams/generate",
            headers={"Idempotency-Key": str(uuid4())},
            json=THPT_PAYLOAD,
        )
        assert started.status_code == 202
        job_id = started.json()["jobId"]

        final_status = _wait_terminal(client, job_id)
        assert final_status["status"] == "failed"
        assert final_status["error"]["code"] == "retrieval_gap"


def test_sample_fallback_generates_thpt_exam_when_demo_mode_is_off(tmp_path: Path):
    with _build_client(tmp_path) as client:
        started = client.post(
            "/api/exams/generate?sample_fallback=true",
            headers={"Idempotency-Key": str(uuid4())},
            json=THPT_PAYLOAD,
        )
        assert started.status_code == 202
        job_id = started.json()["jobId"]

        final_status = _wait_terminal(client, job_id)
        assert final_status["status"] == "completed"
        assert final_status["percent"] == 100
        assert final_status["thinking"]
        assert all(step["status"] == "done" for step in final_status["thinking"])

        package = client.get(f"/api/exams/{job_id}").json()
        assert len(package["questions"]) == 22
        assert package["isDemo"] is True
        assert not any(
            warning.get("code") == "sample_fallback"
            for warning in package.get("warnings", [])
        )


def test_sample_fallback_generates_vact_exam_when_demo_mode_is_off(tmp_path: Path):
    with _build_client(tmp_path) as client:
        started = client.post(
            "/api/exams/generate?sample_fallback=true",
            headers={"Idempotency-Key": str(uuid4())},
            json=VACT_PAYLOAD,
        )
        assert started.status_code == 202
        job_id = started.json()["jobId"]

        final_status = _wait_terminal(client, job_id)
        assert final_status["status"] == "completed"

        package = client.get(f"/api/exams/{job_id}").json()
        assert len(package["questions"]) == 120
        assert package["isDemo"] is True
        assert not any(
            warning.get("code") == "sample_fallback"
            for warning in package.get("warnings", [])
        )


def test_unconfigured_connection_blocks_normal_generate_but_allows_sample_fallback(tmp_path: Path):
    env_file = tmp_path / ".env"
    connection = SharedConnection(
        env_file,
        transport=httpx.MockTransport(lambda req: httpx.Response(500)),
    )
    app = create_app(connection=connection, ui_output_root=tmp_path / "ui")
    with TestClient(app, base_url="http://127.0.0.1", client=("127.0.0.1", 50000)) as client:
        blocked = client.post(
            "/api/exams/generate",
            headers={"Idempotency-Key": str(uuid4())},
            json=THPT_PAYLOAD,
        )
        assert blocked.status_code == 503
        assert blocked.json()["error"]["code"] == "provider_not_configured"

        fallback = client.post(
            "/api/exams/generate?sample_fallback=true",
            headers={"Idempotency-Key": str(uuid4())},
            json=THPT_PAYLOAD,
        )
        assert fallback.status_code == 202
        job_id = fallback.json()["jobId"]

        final_status = _wait_terminal(client, job_id)
        assert final_status["status"] == "completed"

        package = client.get(f"/api/exams/{job_id}").json()
        assert len(package["questions"]) == 22
        assert package["isDemo"] is True
