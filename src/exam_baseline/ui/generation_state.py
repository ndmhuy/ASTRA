"""Transactional lifecycle and execution fencing in the existing job SQLite store."""

import asyncio
import json
import time
from contextlib import closing

from exam_baseline.core.checkpoints import CheckpointError, GenerationPaused, atomic_json, digest
from exam_baseline.core.recovery import POLICY
from exam_baseline.ui.errors import UiError

ACTIVE = frozenset({"queued", "running", "pausing", "resuming", "retrying"})
RESTING = frozenset({"paused", "interrupted", "cancelled", "failed"})


_MAS_INPUT_ERRORS = {
    "duplicate_document",
    "document_not_found",
    "invalid_document",
    "mas_matrix_conflict",
    "mas_matrix_format",
    "mas_matrix_unreadable",
    "mas_documents_required",
    "mas_document_original_missing",
    "mas_plan_blocked",
    "mas_plan_incompatible",
    "mas_instruction_limit",
    "mas_file_count_limit",
    "mas_file_bytes_limit",
    "mas_total_bytes_limit",
    "mas_plan_bytes_limit",
}


def _mas_input_error(job):
    error = job.get("error") or {}
    if job.get("request", {}).get("prepareWithMas") and error.get("code") in _MAS_INPUT_ERRORS:
        return error
    return None


def _mas_request_hash(job):
    if "masDocumentRoles" in job:
        return digest((job["request"], job["masDocumentRoles"]))
    return digest(job["request"])


def _mas_native_hash(job):
    # Math binds independently validated RAG evidence after the plan is committed.
    return digest(
        (
            {key: value for key, value in job["nativeRequest"].items() if key != "rag_evidence"},
            job["matrix"],
        )
    )


def _mas_revision(result):
    plan = result.get("plan") if isinstance(result, dict) else None
    return plan.get("plan_revision") if isinstance(plan, dict) else None


def public_mas_plan(job):
    receipt = job.get("masPlan")
    if receipt:
        return {"masPlan": {key: receipt.get(key) for key in ("state", "revision", "gaps")}}
    return {}


class ExecutionLost(asyncio.CancelledError):
    pass


class GenerationState:
    def __init__(self, store, *, clock=time.time):
        self.store, self.clock = store, clock

    @staticmethod
    def view(job):
        return {
            **job.get("progress", {}),
            "jobId": job["jobId"],
            "status": job["status"],
            "error": job.get("error"),
            "executionVersion": job.get("executionVersion", 1),
            "checkpointVersion": job.get("checkpointVersion"),
            "completedOperations": job.get("completedOperations", len(job.get("checkpoints", {}))),
            "resumeAvailable": job["status"] in RESTING
            and job.get("checkpointVersion") == POLICY["checkpointVersion"]
            and (job.get("error") or {}).get("code") != "checkpoint_incompatible"
            and _mas_input_error(job) is None,
            **public_mas_plan(job),
            "retry": job.get("retry"),
            "retryNotBefore": job.get("retryNotBefore", 0),
        }

    @staticmethod
    def _get(db, job_id):
        row = db.execute("SELECT data FROM jobs WHERE id=?", (job_id,)).fetchone()
        if row is None:
            raise KeyError(job_id)
        return json.loads(row[0])

    @staticmethod
    def _put(db, job):
        db.execute(
            "UPDATE jobs SET data=? WHERE id=?",
            (json.dumps(job, ensure_ascii=False), job["jobId"]),
        )

    def _owned(self, job, version, owner):
        if (
            job.get("executionVersion", 1) != version
            or job.get("executionOwner") != owner
            or job["status"] not in ACTIVE
            or job.get("executionLeaseUntil", 0) <= self.clock()
        ):
            raise ExecutionLost

    def claim(self, job_id, version, owner):
        with self.store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            job = self._get(db, job_id)
            if job.get("executionVersion", 1) != version or job["status"] not in {
                "queued",
                "resuming",
            }:
                return False
            if job.get("executionOwner") and job.get("executionLeaseUntil", 0) > self.clock():
                return False
            job.update(
                executionOwner=owner,
                executionLeaseUntil=self.clock() + POLICY["leaseSeconds"],
            )
            self._put(db, job)
            return True

    def heartbeat(self, job_id, version, owner):
        with self.store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            job = self._get(db, job_id)
            self._owned(job, version, owner)
            job["executionLeaseUntil"] = self.clock() + POLICY["leaseSeconds"]
            self._put(db, job)

    def check(self, job_id, version, owner, *, pause=True):
        job = self.store.get(job_id)
        self._owned(job, version, owner)
        if pause and job.get("pauseRequested"):
            raise GenerationPaused
        return job

    def save(self, data):
        with self.store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            current = self._get(db, data["jobId"])
            if current["status"] not in ACTIVE:
                return False
            if current.get("executionOwner"):
                try:
                    self._owned(
                        current, data.get("executionVersion", 1), data.get("executionOwner")
                    )
                except ExecutionLost:
                    return False
            if data.get("executionVersion", 1) != current.get("executionVersion", 1):
                return False
            data = {**data, "executionLeaseUntil": current.get("executionLeaseUntil", 0)}
            if current.get("pauseRequested"):
                data.update(status="pausing", pauseRequested=True)
            self._put(db, data)
            return True

    def read_mas_result(self, job):
        with closing(self.store.connect()) as db:
            row = db.execute(
                "SELECT result FROM mas_results WHERE job_id=?", (job["jobId"],)
            ).fetchone()
        receipt = job.get("masPlan")
        if receipt is None and row is None:
            if job["nativeRequest"].get("mas_context") is None:
                return None, None
            raise CheckpointError("The MAS context has no stored result")
        try:
            result = json.loads(row[0])
            state, error = receipt["state"], receipt["error"]
            ready = (
                state == "ready"
                and error is None
                and isinstance(result, dict)
                and result.get("state") == "ready"
                and job["nativeRequest"]["mas_context"]["plan_revision"] == receipt["revision"]
            )
            rejected = state in {"blocked", "rejected"} and isinstance(error, dict)
            if (
                (ready or rejected)
                and receipt["jobId"] == job["jobId"]
                and receipt["requestHash"] == _mas_request_hash(job)
                and receipt["nativeHash"] == _mas_native_hash(job)
                and receipt["resultHash"] == digest(result)
                and receipt["revision"] == _mas_revision(result)
            ):
                return receipt, result
        except (KeyError, TypeError, ValueError):
            pass
        raise CheckpointError("The stored MAS result does not match this job or revision")

    def commit_mas_result(self, job_id, version, owner, result, updates, gaps, error):
        with closing(self.store.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            current = self._get(db, job_id)
            self._owned(current, version, owner)
            previous_error = (current.get("masPlan") or {}).get("error") or {}
            current.update(updates)
            current["masPlan"] = {
                "jobId": job_id,
                "requestHash": _mas_request_hash(current),
                "nativeHash": _mas_native_hash(current),
                "resultHash": digest(result),
                "revision": _mas_revision(result),
                "state": "ready"
                if error is None
                else ("blocked" if error.code == "mas_plan_blocked" else "rejected"),
                "gaps": gaps,
                "error": error.payload() if error else None,
            }
            if previous_error.get("code") != "mas_context_limit":
                db.execute(
                    "INSERT INTO mas_results (job_id, result) VALUES (?, ?)",
                    (job_id, json.dumps(result, ensure_ascii=False)),
                )
            self._put(db, current)
            return current

    def control(self, job_id, version, operation):
        with self.store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            job = self._get(db, job_id)
            if operation in {"resume", "retry"} and job.get("workspaceId"):
                latest = db.execute(
                    "SELECT job_id FROM workspace_jobs WHERE workspace_id=? "
                    "ORDER BY rowid DESC LIMIT 1",
                    (job["workspaceId"],),
                ).fetchone()
                if latest != (job_id,):
                    raise UiError(
                        "stale_generation", "Không thể tiếp tục phiên cũ của workspace.", 409
                    )
            current = job.get("executionVersion", 1)
            if current != version:
                if operation in {"resume", "retry"} and job.get("resumedVersion") == version:
                    return job, False
                raise UiError(
                    "stale_generation", "Phiên chạy đã thay đổi. Hãy tải lại trạng thái.", 409
                )
            if operation == "pause":
                if job["status"] in {"paused", "pausing"}:
                    return job, False
                if job["status"] not in ACTIVE:
                    raise UiError(
                        "generation_inactive", "Không có phiên đang chạy để tạm dừng.", 409
                    )
                busy = bool(job.get("executionOwner")) and job["status"] not in {
                    "queued",
                    "resuming",
                }
                job.update(pauseRequested=True, status="pausing" if busy else "paused")
                if not busy:
                    job.update(executionOwner=None, executionLeaseUntil=0)
                job["progress"]["statusMessage"] = (
                    "Đang chờ kết quả đang gọi để lưu và tạm dừng"
                    if job["status"] == "pausing"
                    else "Đã tạm dừng, kết quả hợp lệ được giữ lại"
                )
            elif operation == "cancel":
                if job["status"] not in ACTIVE:
                    return job, False
                job.update(status="cancelled", executionOwner=None, executionLeaseUntil=0)
                job["progress"].update(
                    stageName="cancelled", statusMessage="Đã dừng tạo đề", estimatedSecondsLeft=0
                )
            elif operation in {"resume", "retry"}:
                if job["status"] not in RESTING:
                    return job, False
                if error := _mas_input_error(job):
                    raise UiError(error["code"], error["message"], 422, error.get("details"))
                original_hash = db.execute(
                    "SELECT request_hash FROM jobs WHERE id=?", (job_id,)
                ).fetchone()[0]
                if "request" in job and digest(job["request"]) != original_hash:
                    raise UiError(
                        "checkpoint_incompatible", "Cấu hình tạo đề ban đầu đã thay đổi.", 409
                    )
                if job.get("checkpointVersion") != POLICY["checkpointVersion"]:
                    raise UiError(
                        "checkpoint_incompatible",
                        "Checkpoint cũ không tương thích. Không có yêu cầu AI nào được gửi.",
                        409,
                    )
                remaining = job.get("retryNotBefore", 0) - self.clock()
                if remaining > 0:
                    raise UiError(
                        "generation_retry_later",
                        "Dịch vụ yêu cầu chờ trước khi thử lại.",
                        429,
                        {"retryAfterSeconds": remaining},
                    )
                if operation == "retry" and job["status"] not in {
                    "failed",
                    "paused",
                    "interrupted",
                }:
                    raise UiError(
                        "generation_not_retryable",
                        "Phiên này cần tiếp tục, không phải thử lại.",
                        409,
                    )
                job.update(
                    status="resuming",
                    executionVersion=current + 1,
                    resumedVersion=current,
                    executionOwner=None,
                    executionLeaseUntil=self.clock() + POLICY["leaseSeconds"],
                    pauseRequested=False,
                    error=None,
                    retry=None,
                    retryNotBefore=0,
                )
                job["progress"]["statusMessage"] = "Đang chuẩn bị tiếp tục từ kết quả đã lưu"
            else:
                raise ValueError("Unknown generation control operation")
            self._put(db, job)
            return job, operation in {"resume", "retry"}

    def settle(self, job_id, version, owner, status, *, error=None):
        with self.store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            job = self._get(db, job_id)
            try:
                self._owned(job, version, owner)
            except ExecutionLost:
                return False
            job.update(
                status=status,
                error=error,
                executionOwner=None,
                executionLeaseUntil=0,
                pauseRequested=status == "paused",
                manualResumeRequired=status in RESTING,
            )
            job["progress"].update(
                statusMessage={
                    "paused": "Đã tạm dừng. Kết quả hợp lệ đã được lưu; thầy cô có thể tiếp tục.",
                    "interrupted": "Phiên bị gián đoạn. Kết quả đã lưu được giữ; cần bấm tiếp tục.",
                    "failed": "Chưa hoàn tất. Kiểm tra nguyên nhân và cấu hình trước khi thử lại.",
                }.get(status, status),
                estimatedSecondsLeft=0,
            )
            self._put(db, job)
            return True

    def persist(self, job_id, version, owner, path, data):
        """Fence file writes and checkpoint index updates with the same DB write lock."""
        path = path.resolve()
        root = (self.store.path.parent / job_id / "_generation").resolve()
        if not path.resolve().is_relative_to(root):
            raise ValueError("Checkpoint path escaped its generation directory")
        with self.store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            job = self._get(db, job_id)
            self._owned(job, version, owner)
            atomic_json(path, data)
            if path.parent.name == "checkpoints":
                operation = data["operation"]
                index = job.setdefault("checkpoints", {})
                index[operation] = {
                    "file": str(path.relative_to(root)),
                    "sha256": data["sha256"],
                    "stage": data.get("stage"),
                    "revision": data.get("revision"),
                    "questionIds": [q["id"] for q in data["response"].get("questions", [])],
                }
                latest = max((item.get("revision") or 1 for item in index.values()), default=1)
                ids = {
                    qid
                    for item in index.values()
                    if item.get("revision") == latest and item.get("stage") == "composer"
                    for qid in item["questionIds"]
                }
                job["progress"]["completedItems"] = len(ids)
                self._put(db, job)

    def recover(self, job_id=None):
        with self.store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            rows = db.execute(
                "SELECT data FROM jobs" + (" WHERE id=?" if job_id else ""),
                (job_id,) if job_id else (),
            ).fetchall()
            for (raw,) in rows:
                job = json.loads(raw)
                if job["status"] in ACTIVE and job.get("executionLeaseUntil", 0) <= self.clock():
                    job.update(
                        status="interrupted",
                        executionOwner=None,
                        executionLeaseUntil=0,
                        manualResumeRequired=True,
                        error={
                            "code": "server_restarted",
                            "message": (
                                "Phiên chạy đã gián đoạn. Có thể tiếp tục từ checkpoint; "
                                "chưa có inference nào tự khởi động."
                            ),
                        },
                    )
                    job.setdefault("progress", {})["statusMessage"] = (
                        "Bị gián đoạn; cần tiếp tục thủ công"
                    )
                    self._put(db, job)
