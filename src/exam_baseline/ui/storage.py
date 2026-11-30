"""Durable job receipts and atomic idempotency, without storing credentials."""

import json
import sqlite3
import unicodedata
from hashlib import sha256
from pathlib import Path
from typing import Literal
from uuid import uuid4

from exam_baseline.ui.errors import UiError
from exam_baseline.ui.exam_source import PENDING_NAME, SOURCE_NAME, publish_source, settle_source
from exam_baseline.ui.generation_state import ACTIVE, GenerationState
from exam_baseline.ui.timeline import workspace_change_messages


def _search_text(value: str) -> str:
    return " ".join(unicodedata.normalize("NFC", value.lower()).split())


def _fold_search_accents(value: str) -> str:
    decomposed = unicodedata.normalize("NFD", value.replace("đ", "d"))
    return "".join(char for char in decomposed if not unicodedata.category(char).startswith("M"))


EXAM_VERSION_FIELDS = (
    "rawQuestions",
    "rawPassages",
    "drawings",
    "solutions",
    "solverResultsVersion",
    "manualEdits",
    "questionApprovals",
    "approval",
    "sourceHash",
    "contentHash",
)


class JobConflict(ValueError):
    pass


ACTIVE_GENERATION = ACTIVE


class JobStore:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute(
                "CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, "
                "idem TEXT UNIQUE NOT NULL, request_hash TEXT NOT NULL, data TEXT NOT NULL)"
            )
            db.execute(
                "CREATE TABLE IF NOT EXISTS mas_results ("
                "job_id TEXT PRIMARY KEY REFERENCES jobs(id), result TEXT NOT NULL)"
            )
            db.execute(
                """CREATE TABLE IF NOT EXISTS workspaces (
                    id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
                    revision INTEGER NOT NULL,
                    draft TEXT NOT NULL,
                    job_id TEXT REFERENCES jobs(id),
                    archived INTEGER NOT NULL DEFAULT 0
                )"""
            )
            db.execute(
                """CREATE TABLE IF NOT EXISTS exam_versions (
                    job_id TEXT NOT NULL REFERENCES jobs(id),
                    revision INTEGER NOT NULL,
                    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
                    change TEXT NOT NULL,
                    question_id INTEGER,
                    restored_from INTEGER,
                    data TEXT NOT NULL,
                    source BLOB,
                    PRIMARY KEY (job_id, revision)
                )"""
            )
            db.execute(
                """CREATE TABLE IF NOT EXISTS workspace_jobs (
                    workspace_id TEXT NOT NULL REFERENCES workspaces(id),
                    job_id TEXT PRIMARY KEY REFERENCES jobs(id)
                )"""
            )
            db.execute(
                """CREATE TABLE IF NOT EXISTS exam_changes (
                    job_id TEXT NOT NULL REFERENCES jobs(id),
                    id TEXT NOT NULL,
                    fingerprint TEXT NOT NULL,
                    data TEXT NOT NULL,
                    PRIMARY KEY (job_id, id)
                )"""
            )
            db.execute(
                """CREATE TABLE IF NOT EXISTS workspace_forks (
                    id TEXT PRIMARY KEY REFERENCES workspaces(id),
                    parent_id TEXT NOT NULL REFERENCES workspaces(id),
                    fingerprint TEXT NOT NULL
                )"""
            )
            db.execute(
                """INSERT OR IGNORE INTO workspace_jobs
                   SELECT w.id, j.id FROM workspaces w JOIN jobs j ON w.job_id=j.id"""
            )
            db.execute(
                """INSERT OR IGNORE INTO workspace_jobs
                   SELECT w.id, j.id FROM workspaces w
                   JOIN jobs j ON w.id=json_extract(j.data, '$.workspaceId')"""
            )
            db.execute(
                """UPDATE workspaces SET job_id=(
                       SELECT j.id FROM workspace_jobs l JOIN jobs j ON j.id=l.job_id
                       WHERE l.workspace_id=workspaces.id
                         AND json_extract(j.data, '$.status')='completed'
                       ORDER BY json_extract(j.data, '$.createdAt') DESC, j.rowid DESC LIMIT 1
                   ) WHERE job_id IS NOT NULL AND NOT EXISTS (
                       SELECT 1 FROM jobs j WHERE j.id=workspaces.job_id
                       AND json_extract(j.data, '$.status')='completed'
                   )"""
            )
        self._seed_versions()

    def connect(self):
        return sqlite3.connect(self.path, timeout=15)

    def create(
        self, key: str, fingerprint: str, data: dict, workspace_id: str | None = None
    ) -> tuple[dict, bool]:
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT request_hash, data FROM jobs WHERE idem=?", (key,)).fetchone()
            if row:
                job = json.loads(row[1])
                if row[0] != fingerprint or job.get("workspaceId") != workspace_id:
                    raise JobConflict("Yêu cầu tạo đề bị trùng mã phiên với một nội dung khác.")
                return job, False
            if workspace_id is not None:
                current = db.execute(
                    "SELECT draft FROM workspaces WHERE id=? AND archived=0",
                    (workspace_id,),
                ).fetchone()
                if current is None:
                    raise UiError("workspace_not_found", "Không tìm thấy đề đã lưu.", 404)
                request = data.get("request", {})
                if request.get("prepareWithMas") and request.get("uploadedFiles"):
                    available = {
                        item["id"] for item in json.loads(current[0]).get("inputDocuments", [])
                    }
                    if not available.issuperset(request["uploadedFiles"]):
                        raise UiError(
                            "mas_document_not_in_workspace",
                            "Tài liệu đã chọn không gắn với đề này. Hãy chọn lại tệp.",
                            422,
                        )
                if resumed_from := data.get("resumedFrom"):
                    latest = db.execute(
                        "SELECT job_id FROM workspace_jobs WHERE workspace_id=? "
                        "ORDER BY rowid DESC LIMIT 1",
                        (workspace_id,),
                    ).fetchone()
                    if latest != (resumed_from,):
                        raise UiError("generation_inactive", "Phiên tạo đề hiện tại đã thay đổi.")
                if db.execute(
                    """SELECT 1 FROM workspace_jobs l JOIN jobs j ON j.id=l.job_id
                       WHERE l.workspace_id=? AND json_extract(j.data, '$.status') IN
                       ('queued', 'running', 'pausing', 'resuming', 'retrying') LIMIT 1""",
                    (workspace_id,),
                ).fetchone():
                    raise UiError("workspace_generating", "Đề này đang được soạn.")
                data = {**data, "workspaceId": workspace_id}
            data = {**data, "jobId": str(uuid4())}
            db.execute(
                "INSERT INTO jobs VALUES (?, ?, ?, ?)",
                (data["jobId"], key, fingerprint, json.dumps(data, ensure_ascii=False)),
            )
            if workspace_id is not None:
                db.execute(
                    "INSERT INTO workspace_jobs VALUES (?, ?)", (workspace_id, data["jobId"])
                )
            return data, True

    def list_workspaces(self) -> list[dict]:
        with self.connect() as db:
            rows = db.execute(
                """SELECT w.id, w.created_at, w.revision, w.draft, j.id,
                          json_extract(j.data, '$.status'), json_extract(j.data, '$.request'),
                          json_extract(j.data, '$.error'), g.id,
                          json_extract(g.data, '$.status'), json_extract(g.data, '$.error'),
                          json_extract(g.data, '$.progress'),
                          json_extract(g.data, '$.executionVersion'),
                          json_extract(g.data, '$.checkpointVersion'),
                          json_extract(g.data, '$.retry'),
                          json_extract(g.data, '$.retryNotBefore'),
                          (SELECT count(*) FROM json_each(g.data, '$.checkpoints'))
                   FROM workspaces w LEFT JOIN jobs g ON g.id=(
                       SELECT attempt.id FROM workspace_jobs l
                       JOIN jobs attempt ON attempt.id=l.job_id
                       WHERE l.workspace_id=w.id
                       ORDER BY attempt.rowid DESC LIMIT 1)
                   LEFT JOIN jobs j ON j.id=coalesce(
                       (SELECT id FROM jobs WHERE id=w.job_id
                        AND json_extract(data, '$.status')='completed'),
                       CASE WHEN json_extract(g.data, '$.status') <> 'cancelled' THEN g.id END)
                   WHERE w.archived=0 ORDER BY w.created_at DESC, w.id"""
            ).fetchall()
        return [
            {
                **json.loads(draft),
                "id": id_,
                "createdAt": created_at,
                "revision": revision,
                "jobId": job_id,
                "jobStatus": status,
                "jobMeta": self.workspace_job_meta(request) if request else None,
                "jobError": json.loads(error) if error else None,
                "generationId": attempt,
                "generationStatus": attempt_status,
                "generationError": json.loads(attempt_error) if attempt_error else None,
                "generationState": GenerationState.view(
                    {
                        "jobId": attempt,
                        "status": attempt_status,
                        "progress": json.loads(attempt_progress) if attempt_progress else {},
                        "executionVersion": attempt_version or 1,
                        "checkpointVersion": checkpoint_version,
                        "error": json.loads(attempt_error) if attempt_error else None,
                        "retry": json.loads(retry_data) if retry_data else None,
                        "retryNotBefore": retry_not_before or 0,
                        "completedOperations": completed_operations,
                    }
                )
                if attempt
                else None,
            }
            for (
                id_,
                created_at,
                revision,
                draft,
                job_id,
                status,
                request,
                error,
                attempt,
                attempt_status,
                attempt_error,
                attempt_progress,
                attempt_version,
                checkpoint_version,
                retry_data,
                retry_not_before,
                completed_operations,
            ) in rows
        ]

    @staticmethod
    def workspace_job_meta(raw: str) -> dict:
        request = json.loads(raw)
        return {key: request[key] for key in ("subject", "durationMinutes", "itemCount")}

    def search_workspaces(self, query: str) -> list[str]:
        term = _search_text(query)
        if not term:
            return []
        ignore_accents = term == _fold_search_accents(term)

        def matches(value: str) -> bool:
            normalized = _search_text(value)
            return term in (_fold_search_accents(normalized) if ignore_accents else normalized)

        with self.connect() as db:
            rows = db.execute(
                """SELECT w.id, w.draft, json_extract(j.data, '$.request.subject'),
                          json_extract(j.data, '$.rawQuestions'), (
                              SELECT json_group_array(json(c.data)) FROM workspace_jobs l
                              JOIN exam_changes c ON c.job_id=l.job_id WHERE l.workspace_id=w.id
                          )
                   FROM workspaces w LEFT JOIN jobs j ON j.id=w.job_id
                   AND json_extract(j.data, '$.status')='completed'
                   WHERE w.archived=0"""
            ).fetchall()
        found = []
        for workspace_id, draft, subject, questions, changes in rows:
            content = json.loads(draft)
            fields = [content["title"], subject or ""]
            fields.extend(
                message["content"]
                for message in content.get("messages", [])
                if message["role"] in ("user", "assistant")
            )
            for question in json.loads(questions or "[]"):
                fields.append(question["stem"])
                fields.extend(question.get("choices", {}).values())
                fields.extend(statement["text"] for statement in question.get("statements", []))
            if any(map(matches, fields)):
                found.append(workspace_id)
                continue
            recorded = workspace_change_messages(json.loads(changes))
            if any(matches(message["content"]) for message in recorded):
                found.append(workspace_id)
        return found

    def save_workspace(self, workspace_id: str, revision: int, draft: dict) -> int:
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT revision, draft, archived FROM workspaces WHERE id=?", (workspace_id,)
            ).fetchone()
            if row is None and revision == 0:
                self._validate_message_refs(db, workspace_id, draft, {})
                db.execute(
                    "INSERT INTO workspaces (id, revision, draft) VALUES (?, 1, ?)",
                    (workspace_id, json.dumps(draft, ensure_ascii=False)),
                )
                return 1
            if row is None or row[2]:
                raise UiError("workspace_not_found", "Đề này không còn trong tủ đề.", 404)
            current, saved, _ = row
            self._validate_message_refs(db, workspace_id, draft, json.loads(saved))
            encoded = json.dumps(draft, ensure_ascii=False)
            if saved == encoded:
                return current
            if current != revision:
                raise UiError("workspace_changed", "Bản nháp đã được lưu ở một cửa sổ khác.")
            db.execute(
                "UPDATE workspaces SET draft=?, revision=? WHERE id=?",
                (encoded, revision + 1, workspace_id),
            )
            return revision + 1

    @staticmethod
    def _validate_message_refs(db, workspace_id, draft, previous):
        saved = {message["id"]: message for message in previous.get("messages", [])}
        for message in draft["messages"]:
            existing = saved.get(message["id"])
            if existing is not None:
                if "examVersion" in existing:
                    message["examVersion"] = existing["examVersion"]
                else:
                    message.pop("examVersion", None)
                continue
            ref = message.get("examVersion")
            if (
                ref
                and not db.execute(
                    """SELECT 1 FROM workspace_jobs l JOIN exam_versions v ON v.job_id=l.job_id
                   WHERE l.workspace_id=? AND v.job_id=? AND v.revision=?""",
                    (workspace_id, ref["jobId"], ref["revision"]),
                ).fetchone()
            ):
                raise UiError(
                    "exam_version_not_found", "Không tìm thấy phiên bản gắn với tin nhắn.", 404
                )

    def archive_workspace(self, workspace_id: str) -> None:
        with self.connect() as db:
            db.execute(
                """INSERT INTO workspaces (id, revision, draft, archived) VALUES (?, 0, '{}', 1)
                   ON CONFLICT(id) DO UPDATE SET archived=1""",
                (workspace_id,),
            )

    def import_workspace(
        self, workspace_id: str, created_at: str, job_id: str | None, draft: dict
    ) -> Literal["imported", "existing"]:
        encoded = json.dumps(draft, ensure_ascii=False)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            existing = db.execute(
                "SELECT draft, job_id, archived FROM workspaces WHERE id=?", (workspace_id,)
            ).fetchone()
            if existing:
                saved, saved_job, archived = existing
                if not archived and saved_job == job_id and json.loads(saved) == draft:
                    return "existing"
                raise UiError(
                    "workspace_import_conflict",
                    "Bản lưu trên máy chủ khác với bản trên trình duyệt hoặc đã được lưu trữ.",
                )

            if job_id is not None:
                job = db.execute(
                    "SELECT json_extract(data, '$.status') FROM jobs WHERE id=?", (job_id,)
                ).fetchone()
                if job is None or (
                    job[0] == "completed"
                    and not (self.path.parent / job_id / "de_thi.tex").is_file()
                ):
                    raise UiError(
                        "workspace_import_missing_job",
                        "Không tìm thấy phiên tạo đề hoặc tệp đề thi trên máy chủ này.",
                    )
                if db.execute("SELECT 1 FROM workspace_jobs WHERE job_id=?", (job_id,)).fetchone():
                    raise UiError(
                        "workspace_import_conflict",
                        "Phiên tạo đề này đã thuộc một mục trong tủ đề.",
                    )

            for message in draft["messages"]:
                ref = message.get("examVersion")
                if ref and (
                    ref["jobId"] != job_id
                    or not db.execute(
                        "SELECT 1 FROM exam_versions WHERE job_id=? AND revision=?",
                        (job_id, ref["revision"]),
                    ).fetchone()
                ):
                    raise UiError(
                        "exam_version_not_found", "Không tìm thấy phiên bản tin nhắn.", 404
                    )

            db.execute(
                """INSERT INTO workspaces (id, created_at, revision, draft, job_id)
                   VALUES (?, ?, 1, ?, ?)""",
                (workspace_id, created_at, encoded, job_id),
            )
            if job_id is not None:
                db.execute("INSERT INTO workspace_jobs VALUES (?, ?)", (workspace_id, job_id))
            return "imported"

    def get(self, job_id: str) -> dict:
        with self.connect() as db:
            row = db.execute("SELECT data FROM jobs WHERE id=?", (job_id,)).fetchone()
        if row is None:
            raise KeyError(job_id)
        return json.loads(row[0])

    def save(self, data: dict) -> None:
        with self.connect() as db:
            db.execute(
                "UPDATE jobs SET data=? WHERE id=?",
                (json.dumps(data, ensure_ascii=False), data["jobId"]),
            )
            if data["status"] == "completed":
                db.execute(
                    "UPDATE exam_versions SET data=? WHERE job_id=? AND revision=?",
                    (self._snapshot(data), data["jobId"], data["revision"]),
                )

    def save_generation(self, data: dict) -> bool:
        return GenerationState(self).save(data)

    def stop_generation(self, job_id: str) -> bool:
        job = self.get(job_id)
        active = job["status"] in ACTIVE_GENERATION
        GenerationState(self).control(job_id, job.get("executionVersion", 1), "cancel")
        return active

    @staticmethod
    def _snapshot(job: dict) -> str:
        return json.dumps(
            {key: job[key] for key in EXAM_VERSION_FIELDS if key in job}, ensure_ascii=False
        )

    def _seed_versions(self) -> None:
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            for marker in self.path.parent.glob(f"*/{PENDING_NAME}"):
                row = db.execute(
                    "SELECT json_extract(data, '$.sourceHash') FROM jobs WHERE id=?",
                    (marker.parent.name,),
                ).fetchone()
                settle_source(marker.parent, row[0] if row else None)
            rows = db.execute(
                """SELECT j.data FROM jobs j
                   WHERE json_extract(j.data, '$.status')='completed'
                   AND NOT EXISTS (SELECT 1 FROM exam_versions v WHERE v.job_id=j.id)"""
            ).fetchall()
            for (raw,) in rows:
                job = json.loads(raw)
                path = self.path.parent / job["jobId"] / SOURCE_NAME
                source = path.read_bytes() if path.is_file() else None
                if source is not None and sha256(source).hexdigest() != job["sourceHash"]:
                    source = None
                db.execute(
                    """INSERT INTO exam_versions (job_id, revision, change, data, source)
                       VALUES (?, ?, 'baseline', ?, ?)""",
                    (job["jobId"], job["revision"], self._snapshot(job), source),
                )

    def save_version(
        self,
        job: dict,
        source: bytes,
        change: str,
        *,
        question_id: int | None = None,
        restored_from: int | None = None,
        promotion: tuple[str, str] | None = None,
        change_id: str | None = None,
        summary: str | None = None,
    ) -> None:
        job_id, revision = job["jobId"], job["revision"]
        root = self.path.parent / job_id
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT data FROM jobs WHERE id=?", (job_id,)).fetchone()
            previous = json.loads(row[0])
            if change == "generated":
                if previous["status"] not in ACTIVE_GENERATION:
                    raise UiError("generation_inactive", "Phiên tạo đề đã kết thúc.")
                if previous.get("executionOwner"):
                    GenerationState(self)._owned(
                        previous, job.get("executionVersion", 1), job.get("executionOwner")
                    )
                if previous.get("pauseRequested"):
                    from exam_baseline.core.checkpoints import GenerationPaused

                    raise GenerationPaused
                workspace_id = previous.get("workspaceId")
                if workspace_id is not None:
                    changed = db.execute(
                        """UPDATE workspaces SET job_id=? WHERE id=? AND archived=0
                           AND ?=(SELECT job_id FROM workspace_jobs WHERE workspace_id=?
                                  ORDER BY rowid DESC LIMIT 1)""",
                        (job_id, workspace_id, job_id, workspace_id),
                    )
                    if changed.rowcount != 1:
                        raise UiError("generation_inactive", "Phiên tạo đề hiện tại đã thay đổi.")
            elif previous.get("revision") != revision - 1:
                raise UiError("stale_revision", "Đề thi đã có bản cập nhật mới hơn.")
            if change_id is not None:
                active = db.execute(
                    """SELECT 1 FROM exam_changes WHERE job_id=? AND id=?
                       AND json_extract(data, '$.status')='pending'""",
                    (job_id, change_id),
                ).fetchone()
                if not active:
                    raise UiError("exam_change_inactive", "Thay đổi câu hỏi đã kết thúc.")
            committed_hash = previous.get("sourceHash")
            settle_source(root, committed_hash)
            try:
                if promotion is not None:
                    workspace_id, expected = promotion
                    changed = db.execute(
                        "UPDATE workspaces SET job_id=? WHERE id=? AND job_id=? AND archived=0",
                        (job_id, workspace_id, expected),
                    )
                    if changed.rowcount != 1:
                        raise UiError("stale_revision", "Đề đang dùng đã thay đổi.")
                db.execute(
                    """INSERT INTO exam_versions
                       (job_id, revision, change, question_id, restored_from, data, source)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (
                        job_id,
                        revision,
                        change,
                        question_id,
                        restored_from,
                        self._snapshot(job),
                        source,
                    ),
                )
                db.execute(
                    "UPDATE jobs SET data=? WHERE id=?",
                    (json.dumps(job, ensure_ascii=False), job_id),
                )
                if change_id is not None:
                    self._finish_change(db, job_id, change_id, "completed", revision, None, summary)
                publish_source(root, source)
                db.commit()
                committed_hash = job["sourceHash"]
            except Exception:
                db.rollback()
                raise
            finally:
                settle_source(root, committed_hash)

    def list_versions(self, job_id: str) -> list[dict]:
        with self.connect() as db:
            db.row_factory = sqlite3.Row
            rows = db.execute(
                """SELECT revision, created_at AS createdAt, change, question_id AS questionId,
                          restored_from AS restoredFrom, source IS NOT NULL AS restorable
                   FROM exam_versions WHERE job_id=? ORDER BY revision DESC""",
                (job_id,),
            ).fetchall()
        return [{**row, "restorable": bool(row["restorable"])} for row in rows]

    def workspace_job(self, workspace_id: str) -> str | None:
        with self.connect() as db:
            row = db.execute(
                "SELECT job_id FROM workspaces WHERE id=? AND archived=0", (workspace_id,)
            ).fetchone()
        if row is None:
            raise UiError("workspace_not_found", "Không tìm thấy đề đã lưu.", 404)
        return row[0]

    def workspace_content(self, workspace_id):
        with self.connect() as db:
            row = db.execute(
                """SELECT w.draft, j.id FROM workspaces w LEFT JOIN jobs j ON w.job_id=j.id
                   AND json_extract(j.data, '$.status')='completed'
                   WHERE w.id=? AND w.archived=0""",
                (workspace_id,),
            ).fetchone()
        if row is None:
            raise UiError("workspace_not_found", "Không tìm thấy đề đã lưu.", 404)
        return json.loads(row[0]), row[1]

    def workspace_milestones(self, workspace_id):
        with self.connect() as db:
            rows = db.execute(
                """SELECT v.job_id, v.revision, v.created_at, v.change,
                          json_array_length(v.data, '$.rawQuestions')
                   FROM workspace_jobs l JOIN exam_versions v ON l.job_id=v.job_id
                   WHERE l.workspace_id=? AND v.change IN ('generated', 'branched')""",
                (workspace_id,),
            ).fetchall()
        return [
            {
                "id": f"exam-ready:{job_id}",
                "role": "assistant",
                "timestamp": time,
                "content": (
                    f"Đã soạn xong {count} câu. Hãy kiểm tra bản xem trước PDF "
                    "và phê duyệt bản hiện tại trước khi xuất file."
                    if kind == "generated"
                    else "Đã tạo nhánh từ phiên bản đề đã lưu."
                ),
                "examVersion": {"jobId": job_id, "revision": revision},
                "recorded": True,
            }
            for job_id, revision, time, kind, count in rows
        ]

    def create_fork(self, parent_id, destination_id, signature, draft, job, source):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            existing = db.execute(
                "SELECT parent_id, fingerprint FROM workspace_forks WHERE id=?", (destination_id,)
            ).fetchone()
            if existing is not None:
                if existing != (parent_id, signature):
                    raise JobConflict("Mã tạo nhánh đã được dùng cho yêu cầu khác.")
                return
            if not db.execute(
                "SELECT 1 FROM workspaces WHERE id=? AND archived=0", (parent_id,)
            ).fetchone():
                raise UiError("workspace_not_found", "Không tìm thấy đề đã lưu.", 404)
            if db.execute("SELECT 1 FROM workspaces WHERE id=?", (destination_id,)).fetchone():
                raise JobConflict("Mã tạo nhánh đã được dùng cho yêu cầu khác.")
            job_id = job["jobId"] if job is not None else None
            db.execute(
                "INSERT INTO workspaces (id, revision, draft, job_id) VALUES (?, 1, ?, ?)",
                (destination_id, json.dumps(draft, ensure_ascii=False), job_id),
            )
            db.execute(
                "INSERT INTO workspace_forks VALUES (?, ?, ?)",
                (destination_id, parent_id, signature),
            )
            if job_id is None:
                return
            db.execute(
                "INSERT INTO jobs VALUES (?, ?, ?, ?)",
                (job_id, f"fork:{destination_id}", signature, json.dumps(job, ensure_ascii=False)),
            )
            db.execute("INSERT INTO workspace_jobs VALUES (?, ?)", (destination_id, job_id))
            db.execute(
                """INSERT INTO exam_versions (job_id, revision, change, data, source)
                   VALUES (?, 1, 'branched', ?, ?)""",
                (job_id, self._snapshot(job), source),
            )
            root = self.path.parent / job_id
            root.mkdir(exist_ok=bool(job.get("contractExport")))
            committed_hash = None
            try:
                publish_source(root, source)
                db.commit()
                committed_hash = job["sourceHash"]
            finally:
                if committed_hash is None:
                    db.rollback()
                settle_source(root, committed_hash)

    def fork_exists(self, parent_id, destination_id, signature):
        with self.connect() as db:
            existing = db.execute(
                "SELECT parent_id, fingerprint FROM workspace_forks WHERE id=?", (destination_id,)
            ).fetchone()
        if existing is not None and existing != (parent_id, signature):
            raise JobConflict("Mã tạo nhánh đã được dùng cho yêu cầu khác.")
        return existing is not None

    def begin_change(self, job_id: str, change_id: str, signature: str, data: dict):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT fingerprint, data FROM exam_changes WHERE job_id=? AND id=?",
                (job_id, change_id),
            ).fetchone()
            if row is not None:
                if row[0] != signature:
                    raise JobConflict("Mã yêu cầu chỉnh sửa đã được dùng cho nội dung khác.")
                return json.loads(row[1])
            if (
                "stage" in data
                and db.execute(
                    """SELECT 1 FROM exam_changes WHERE job_id=?
                   AND json_extract(data, '$.status')='pending'
                   AND json_extract(data, '$.stage') IS NOT NULL LIMIT 1""",
                    (job_id,),
                ).fetchone()
            ):
                raise UiError("exam_change_pending", "Đang tạo lại một câu hỏi trong đề.")
            db.execute(
                "INSERT INTO exam_changes VALUES (?, ?, ?, ?)",
                (job_id, change_id, signature, json.dumps(data, ensure_ascii=False)),
            )
        return None

    @staticmethod
    def _finish_change(db, job_id, change_id, status, revision, error, summary=None):
        changed = db.execute(
            """UPDATE exam_changes SET data=json_set(data, '$.status', ?, '$.afterRevision', ?,
                      '$.finishedAt', strftime('%Y-%m-%dT%H:%M:%fZ', 'now'),
                      '$.error', json(?), '$.summary', ?)
               WHERE job_id=? AND id=? AND json_extract(data, '$.status')='pending'""",
            (status, revision, json.dumps(error, ensure_ascii=False), summary, job_id, change_id),
        )
        return changed.rowcount == 1

    def fail_change(self, job_id, change_id, error):
        with self.connect() as db:
            self._finish_change(db, job_id, change_id, "failed", None, error)

    def cancel_regeneration(self, job_id, change_id):
        with self.connect() as db:
            return self._finish_change(db, job_id, change_id, "cancelled", None, None)

    def change_stage(self, job_id, change_id, stage):
        with self.connect() as db:
            changed = db.execute(
                """UPDATE exam_changes SET data=json_set(data, '$.stage', ?)
                   WHERE job_id=? AND id=? AND json_extract(data, '$.status')='pending'""",
                (stage, job_id, change_id),
            )
            return changed.rowcount == 1

    def get_change(self, job_id, change_id):
        with self.connect() as db:
            row = db.execute(
                "SELECT data FROM exam_changes WHERE job_id=? AND id=?", (job_id, change_id)
            ).fetchone()
        if row is None:
            raise UiError("exam_change_not_found", "Không tìm thấy thay đổi này.", 404)
        return json.loads(row[0])

    def change_was_undone(self, job_id, change_id):
        with self.connect() as db:
            return (
                db.execute(
                    """SELECT 1 FROM exam_changes WHERE job_id=?
                       AND json_extract(data, '$.undoOf')=?
                       AND json_extract(data, '$.status')='completed'""",
                    (job_id, change_id),
                ).fetchone()
                is not None
            )

    def workspace_changes(self, workspace_id):
        self.workspace_job(workspace_id)
        with self.connect() as db:
            rows = db.execute(
                """SELECT c.data FROM exam_changes c JOIN workspace_jobs l ON l.job_id=c.job_id
                   WHERE l.workspace_id=? ORDER BY c.rowid""",
                (workspace_id,),
            ).fetchall()
        return [json.loads(raw) for (raw,) in rows]

    def owns_job(self, workspace_id: str, job_id: str) -> bool:
        with self.connect() as db:
            return (
                db.execute(
                    "SELECT 1 FROM workspace_jobs WHERE workspace_id=? AND job_id=?",
                    (workspace_id, job_id),
                ).fetchone()
                is not None
            )

    def workspace_versions(self, workspace_id: str) -> list[dict]:
        with self.connect() as db:
            db.row_factory = sqlite3.Row
            rows = db.execute(
                """SELECT v.job_id AS jobId, v.revision, v.created_at AS createdAt, v.change,
                          v.question_id AS questionId, v.restored_from AS restoredFrom,
                          v.source IS NOT NULL AS restorable
                   FROM workspace_jobs l JOIN exam_versions v ON v.job_id=l.job_id
                   WHERE l.workspace_id=? ORDER BY v.created_at DESC, v.revision DESC""",
                (workspace_id,),
            ).fetchall()
        return [{**row, "restorable": bool(row["restorable"])} for row in rows]

    def get_version(self, job_id: str, revision: int) -> tuple[dict, bytes | None]:
        with self.connect() as db:
            row = db.execute(
                "SELECT data, source FROM exam_versions WHERE job_id=? AND revision=?",
                (job_id, revision),
            ).fetchone()
        if row is None:
            raise UiError("exam_version_not_found", "Không tìm thấy phiên bản đề này.", 404)
        return json.loads(row[0]), row[1]

    def interrupt_unfinished(self) -> None:
        with self.connect() as db:
            rows = db.execute(
                "SELECT job_id, id FROM exam_changes WHERE json_extract(data, '$.status')='pending'"
            ).fetchall()
            for job_id, change_id in rows:
                self._finish_change(
                    db,
                    job_id,
                    change_id,
                    "failed",
                    None,
                    {
                        "code": "server_restarted",
                        "message": "Thay đổi bị gián đoạn khi máy chủ khởi động lại.",
                    },
                )
        GenerationState(self).recover()
