"""A blocked stage is named accurately in the teacher-facing error."""

import pytest
from fastapi.testclient import TestClient

from exam_baseline.thpt.runtime import ContractError
from tests.api.test_ui_jobs import PAYLOAD, fixture_app, wait


@pytest.mark.parametrize(
    "stage,label",
    [
        ("solver", "giải độc lập"),
        ("composer", "soạn câu hỏi"),
        ("illustrator", "vẽ hình"),
        ("reviewer", "kiểm tra đề"),
    ],
)
def test_contract_failure_names_the_actual_stage(stage, label, tmp_path):
    app, providers = fixture_app(tmp_path)

    async def failed(_):
        raise ContractError(stage, [{"type": "synthetic_failure", "message": "Invalid evidence"}])

    providers["composer"].complete = failed
    with TestClient(app) as client:
        job = client.post(
            "/api/exams/generate", json=PAYLOAD, headers={"Idempotency-Key": stage}
        ).json()["jobId"]
        result = wait(client, job)
    assert result["status"] == "failed"
    assert result["error"]["code"] == "invalid_contract"
    assert f"Bước {label}" in result["error"]["message"]
    assert result["error"]["details"]["stage"] == stage
