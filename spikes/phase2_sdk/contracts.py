"""Strict immutable task, action, observation, and receipt contracts."""

from __future__ import annotations

import hashlib
import json
import secrets
from dataclasses import dataclass
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class Limits(Contract):
    max_argument_chars: int = Field(default=240, ge=1, le=1024)
    max_ast_nodes: int = Field(default=64, ge=1, le=256)
    max_ast_depth: int = Field(default=16, ge=1, le=32)
    max_integer_bits: int = Field(default=256, ge=8, le=4096)
    max_exponent: int = Field(default=12, ge=1, le=64)
    max_evaluation_ms: int = Field(default=50, ge=1, le=1000)
    request_timeout_ms: int = Field(default=250, ge=1, le=5000)
    max_model_requests: int = Field(default=4, ge=1, le=12)


Expression = Annotated[str, StringConstraints(min_length=1, max_length=240)]


class TaskInput(Contract):
    expression: Expression


class TaskData(Contract):
    schema_version: Literal["astra-offline-task-v1"]
    job_id: str
    task_id: str
    request_id: str
    role: Literal["Solver"]
    revision: int = Field(ge=1)
    input: TaskInput
    scope: Literal["rational-expression-v1"]
    policy: Literal["synthetic-input-only"]
    allowlist: tuple[Literal["calculate_rational", "check_candidate_root"], ...]
    limits: Limits
    task_receipt_id: str


class Finish(Contract):
    action: Literal["finish"]
    answer: Annotated[str, StringConstraints(min_length=1, max_length=512)]
    receipt_id: str


class Defer(Contract):
    action: Literal["defer"]
    reason: Annotated[str, StringConstraints(min_length=1, max_length=160)]
    receipt_id: str


class ToolObservation(Contract):
    status: Literal["ok", "error", "timeout", "unknown"]
    value: str | None = None
    is_root: bool | None = None
    code: str | None = None
    receipt_id: str


@dataclass(frozen=True)
class Receipt:
    receipt_id: str
    job_id: str
    task_id: str
    role: str
    task_sha256: str
    operation: str
    observation_sha256: str
    observation_json: str


def task_fingerprint(task: TaskData) -> str:
    body = task.model_dump(mode="json", exclude={"task_receipt_id"})
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


class ReceiptBook:
    """In-memory code-issued capabilities; model-provided IDs are only references."""

    def __init__(self) -> None:
        self._receipts: dict[str, Receipt] = {}

    def issue(self, task: TaskData, operation: str, observation: object) -> str:
        encoded = json.dumps(observation, sort_keys=True, separators=(",", ":")).encode()
        receipt_id = secrets.token_urlsafe(24)
        self._receipts[receipt_id] = Receipt(
            receipt_id=receipt_id,
            job_id=task.job_id,
            task_id=task.task_id,
            role=task.role,
            task_sha256=task_fingerprint(task),
            operation=operation,
            observation_sha256=hashlib.sha256(encoded).hexdigest(),
            observation_json=encoded.decode(),
        )
        return receipt_id

    def validate(
        self, task: TaskData, receipt_id: str, *, allowed_operations: set[str] | None = None
    ) -> Receipt:
        receipt = self._receipts.get(receipt_id)
        if receipt is None:
            raise ValueError("receipt was not issued by this task")
        if (receipt.job_id, receipt.task_id, receipt.role) != (
            task.job_id,
            task.task_id,
            task.role,
        ):
            raise ValueError("receipt belongs to another task")
        if allowed_operations is not None and receipt.operation not in allowed_operations:
            raise ValueError("receipt does not support this action")
        if receipt.task_sha256 != task_fingerprint(task):
            raise ValueError("receipt belongs to another task revision or input")
        return receipt


def issue_task(
    expression: str, *, revision: int = 1, limits: Limits | None = None
) -> tuple[TaskData, ReceiptBook]:
    """Issue immutable server-side task data and its initial task receipt."""
    book = ReceiptBook()
    job_id = secrets.token_hex(12)
    task_id = secrets.token_hex(12)
    receipt_seed = {"job_id": job_id, "task_id": task_id, "revision": revision}
    # Build once with a placeholder to bind the initial receipt to the issued task IDs.
    task = TaskData(
        schema_version="astra-offline-task-v1",
        job_id=job_id,
        task_id=task_id,
        request_id=secrets.token_hex(12),
        role="Solver",
        revision=revision,
        input=TaskInput(expression=expression),
        scope="rational-expression-v1",
        policy="synthetic-input-only",
        allowlist=("calculate_rational", "check_candidate_root"),
        limits=limits or Limits(),
        task_receipt_id="pending",
    )
    receipt_id = book.issue(task, "task-issued", receipt_seed)
    return task.model_copy(update={"task_receipt_id": receipt_id}), book
