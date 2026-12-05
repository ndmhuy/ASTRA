"""Unit tests for grounded multi-agent thinking steps emitted during generation."""

from exam_baseline.config import Settings
from exam_baseline.ui.generation_state import POLICY
from exam_baseline.ui.jobs import MAX_THINKING_STEPS, JobManager, _build_thinking_step


def _seed_job(manager: JobManager, *, uploaded_files=None) -> str:
    data, _ = manager.store.create(
        "thinking-test-key",
        "thinking-test-hash",
        {
            "request": {
                "subject": "Toán Học",
                "itemCount": 22,
                "durationMinutes": 90,
                "uploadedFiles": uploaded_files or [],
            },
            "status": "running",
            "executionVersion": 1,
            "checkpointVersion": POLICY["checkpointVersion"],
            "executionLeaseUntil": manager.generation_state.clock() + POLICY["leaseSeconds"],
            "progress": {
                "stage": 0,
                "stageName": "queued",
                "percent": 0,
                "estimatedSecondsLeft": 0,
                "completedItems": 0,
                "totalItems": 22,
                "statusMessage": "Đã xếp hàng tạo đề",
            },
            "approval": None,
        },
    )
    return data["jobId"]


def test_build_thinking_step_uses_real_job_parameters():
    job = {
        "request": {
            "subject": "Toán Học",
            "itemCount": 22,
            "durationMinutes": 90,
            "uploadedFiles": ["doc-1"],
        },
        "progress": {"completedItems": 12, "totalItems": 22},
    }

    rag_label, rag_detail = _build_thinking_step("rag", None, 1, job)
    assert rag_label == "Phân tích & Tài liệu"
    assert "Toán Học" in rag_detail
    assert "22 câu" in rag_detail
    assert "90 phút" in rag_detail
    assert "1 tài liệu" in rag_detail

    comp_label, comp_detail = _build_thinking_step("composer", "P1", 1, job)
    assert comp_label == "Soạn đề"
    assert "Phần I (Trắc nghiệm)" in comp_detail
    assert "12/22 câu" in comp_detail

    _, rev_detail = _build_thinking_step("composer", "P2", 2, job)
    assert "Phần II (Đúng/Sai)" in rev_detail
    assert "rà soát" in rev_detail

    ill_label, ill_detail = _build_thinking_step("illustrator", "P1", 1, job)
    assert ill_label == "Minh họa"
    assert "minh họa" in ill_detail

    sol_label, sol_detail = _build_thinking_step("solver", "P3", 2, job)
    assert sol_label == "Giải độc lập"
    assert "Phần III (Trả lời ngắn)" in sol_detail
    assert "lượt 2" in sol_detail

    rev_label, reviewer_detail = _build_thinking_step("reviewer", None, 1, job)
    assert rev_label == "Rà soát"
    assert "22 câu" in reviewer_detail
    assert "90 phút" in reviewer_detail


def test_job_manager_progress_transitions_deduplicates_and_caps_thinking_steps(tmp_path):
    manager = JobManager(
        Settings(_env_file=None, demo_mode=True, ui_output_root=tmp_path), root=tmp_path
    )
    job_id = _seed_job(manager, uploaded_files=["f1"])

    manager.progress(job_id, "rag")
    manager.progress(job_id, "composer", "P1", 1)
    # Consecutive identical (role, part, revision) updates active step rather than duplicating.
    manager.progress(job_id, "composer", "P1", 1)
    manager.progress(job_id, "solver", "P1", 1)

    view = manager.status(job_id)
    thinking = view["thinking"]
    assert [step["role"] for step in thinking] == ["rag", "composer", "solver"]
    assert [step["status"] for step in thinking] == ["done", "done", "active"]
    assert thinking[0]["id"] == "rag::1"
    assert thinking[1]["id"] == "composer:P1:1"
    assert thinking[2]["id"] == "solver:P1:1"

    # Cap at MAX_THINKING_STEPS
    for idx in range(MAX_THINKING_STEPS + 10):
        role = "composer" if idx % 2 == 0 else "solver"
        manager.progress(job_id, role, f"step_{idx}", idx + 2)

    capped = manager.status(job_id)["thinking"]
    assert len(capped) == MAX_THINKING_STEPS
    assert sum(1 for step in capped if step["status"] == "active") == 1
    assert capped[-1]["status"] == "active"


def test_repair_pass_keeps_stage_monotonic_and_preserves_thinking_steps(tmp_path):
    manager = JobManager(
        Settings(_env_file=None, demo_mode=True, ui_output_root=tmp_path), root=tmp_path
    )
    job_id = _seed_job(manager)

    manager.progress(job_id, "solver", "P1", 1)
    assert manager.status(job_id)["stage"] == 4
    assert manager.status(job_id)["percent"] == 65

    # Looping back to composer for revision 2 must never regress stage/percent
    manager.progress(job_id, "composer", "P1", 2)
    view = manager.status(job_id)
    assert view["stage"] == 4
    assert view["percent"] == 65
    assert [step["id"] for step in view["thinking"]] == ["solver:P1:1", "composer:P1:2"]
    assert [step["status"] for step in view["thinking"]] == ["done", "active"]
