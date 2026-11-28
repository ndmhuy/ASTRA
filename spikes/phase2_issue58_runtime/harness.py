"""Isolated contract fixture, not an ASTRA executor or production recovery implementation."""

import json
import os
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from threading import RLock

VERSION = "issue58-checkpoint-v1"
FIXTURE = json.loads(Path(__file__).with_name("fixture.json").read_text(encoding="utf-8"))
PENDING = {"in_flight", "response_received"}


def digest(value):
    return sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


class Rejected(ValueError):
    """A deterministic admission, binding, or ownership rejection."""


class InjectedCrash(RuntimeError):
    pass


class FakeCheckpoint:
    """Whole-snapshot fake, serialized within one process; reopen to simulate restart.

    os.replace makes each snapshot atomic. This is not a multi-process DB/lease test.
    """

    def __init__(self, path, config=FIXTURE):
        self.path, self.config, self.lock = Path(path), deepcopy(config), RLock()
        if not self.path.exists():
            self._write(
                dict(schema_version=VERSION, config=digest(config), jobs={}, latest={}, ledger={})
            )

    def _read(self):
        try:
            state = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            raise Rejected("checkpoint_corrupt") from error
        if (
            not isinstance(state, dict)
            or state.get("schema_version") != VERSION
            or state.get("config") != digest(self.config)
        ):
            raise Rejected("checkpoint_incompatible")
        return state

    def _write(self, state):
        temporary = self.path.with_suffix(".pending")
        with temporary.open("w", encoding="utf-8") as handle:
            json.dump(state, handle, sort_keys=True)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, self.path)

    @contextmanager
    def transaction(self):
        with self.lock:
            state = self._read()
            yield state
            self._write(state)

    def snapshot(self):
        with self.lock:
            return self._read()


@dataclass(frozen=True)
class Ticket:
    job: str
    task: str
    attempt: str
    kind: str
    version: int
    owner: str


def response(ticket):
    return dict(
        schema_version="fake-result-v1",
        job=ticket.job,
        task=ticket.task,
        attempt=ticket.attempt,
        kind=ticket.kind,
        value=f"synthetic/{ticket.job}/{ticket.task}",
    )


class FakeRunner:
    def __init__(self, checkpoint, clock):
        self.checkpoint, self.clock = checkpoint, clock
        self.config = checkpoint.config

    @staticmethod
    def event(job, event, **fields):
        job["trace"].append(
            dict(schema_version="issue58-trace-v1", job=job["id"], event=event, **fields)
        )

    def owned(self, job, version, owner):
        if (
            job["version"] != version
            or job["owner"] != owner
            or job["lease"] <= self.clock()
            or job["status"] not in {"running", "pausing"}
        ):
            raise Rejected("execution_lost")

    def create(self, job_id, workspace, owner, budget, identity=None):
        with self.checkpoint.transaction() as state:
            if job_id in state["jobs"] or not owner:
                raise Rejected("duplicate_job_or_missing_owner")
            if budget not in self.config["budgets"]:
                raise Rejected("unknown_budget")
            state["jobs"][job_id] = dict(
                id=job_id,
                workspace=workspace,
                identity=deepcopy(identity or self.config["identity"]),
                budget=budget,
                version=1,
                owner=owner,
                lease=self.clock() + self.config["limits"]["lease_ticks"],
                status="running",
                attempts={},
                receipts={},
                trace=[],
                deferred={},
            )
            state["latest"][workspace] = job_id
        return 1

    def start(self, job_id, version, owner, task, kind="model", *, correction=False):
        with self.checkpoint.transaction() as state:
            job = state["jobs"][job_id]
            self.owned(job, version, owner)
            if job["status"] != "running":
                raise Rejected("paused_no_send")
            if kind not in self.config["reserve_units"]:
                raise Rejected("unsupported_tool_or_model")
            prior = [a for a in job["attempts"].values() if a["task"] == task]
            if task in job["receipts"] or any(a["status"] in PENDING for a in prior):
                raise Rejected("task_already_done_or_inflight")
            if prior and prior[-1]["kind"] != kind:
                raise Rejected("task_kind_changed")
            if correction and (not prior or prior[-1]["status"] != "invalid_contract"):
                raise Rejected("correction_without_invalid_result")
            if prior and prior[-1]["status"] == "invalid_contract" and not correction:
                raise Rejected("correction_required")
            limits = self.config["limits"]
            if (
                len(prior) >= limits["task_attempts"]
                or len(job["attempts"]) >= limits["job_attempts"]
            ):
                raise Rejected("attempt_cap")

            def active(j):
                return sum(
                    a["status"] in PENDING
                    or (
                        a["status"] in {"cancelled_uncertain", "interrupted_uncertain"}
                        and a["capacity_until"] > self.clock()
                    )
                    for a in j["attempts"].values()
                )

            if (
                active(job) >= limits["job_inflight"]
                or sum(active(j) for j in state["jobs"].values()) >= limits["global_inflight"]
            ):
                raise Rejected("inflight_cap")
            units = self.config["reserve_units"][kind]
            used = sum(r["units"] for r in state["ledger"].values() if r["budget"] == job["budget"])
            if used + units > self.config["budgets"][job["budget"]]:
                raise Rejected("budget_cap")
            attempt = f"{job_id}:v{version}:{task}:a{len(prior) + 1}"
            ticket = Ticket(job_id, task, attempt, kind, version, owner)
            # Reservation and attempted-send record precede the fake external operation.
            state["ledger"][attempt] = dict(
                job=job_id, budget=job["budget"], units=units, state="reserved"
            )
            job["attempts"][attempt] = dict(
                task=task,
                kind=kind,
                correction=correction,
                status="in_flight",
                version=version,
                owner=owner,
                capacity_until=self.clock() + limits["lease_ticks"],
            )
            self.event(
                job,
                "attempt",
                attempt=attempt,
                task=task,
                kind=kind,
                version=version,
                owner=owner,
                budget=job["budget"],
                correction=correction,
            )
        return ticket

    def _ticket(self, state, ticket):
        job = state["jobs"][ticket.job]
        self.owned(job, ticket.version, ticket.owner)
        attempt = job["attempts"][ticket.attempt]
        if (
            attempt["status"] not in PENDING
            or attempt["task"] != ticket.task
            or attempt["kind"] != ticket.kind
            or attempt["version"] != ticket.version
            or attempt["owner"] != ticket.owner
        ):
            raise Rejected("attempt_binding")
        return job, attempt

    @staticmethod
    def _settle_pause(job):
        if job["status"] == "pausing" and not any(
            a["status"] in PENDING for a in job["attempts"].values()
        ):
            job.update(status="paused", owner=None, lease=0)

    def receive(self, ticket, value, *, fault=None, before_commit=None):
        # Separate response observation from the durable receipt boundary.
        with self.checkpoint.transaction() as state:
            job, attempt = self._ticket(state, ticket)
            attempt["status"] = "response_received"
            self.event(job, "response", attempt=ticket.attempt, task=ticket.task)
        if fault == "before_receipt":
            raise InjectedCrash(fault)
        if before_commit:
            before_commit()
        with self.checkpoint.transaction() as state:
            job, attempt = self._ticket(state, ticket)
            if value != response(ticket):
                attempt["status"] = "invalid_contract"
                self.event(job, "invalid_contract", attempt=ticket.attempt, task=ticket.task)
                count = sum(a["task"] == ticket.task for a in job["attempts"].values())
                if count >= self.config["limits"]["task_attempts"]:
                    job["deferred"][ticket.task] = "attempt_cap_requires_teacher"
                    self.event(
                        job, "defer", task=ticket.task, reason="attempt_cap_requires_teacher"
                    )
                self._settle_pause(job)
                return None
            receipt = dict(
                schema_version="issue58-receipt-v1",
                job=ticket.job,
                task=ticket.task,
                attempt=ticket.attempt,
                version=ticket.version,
                owner=ticket.owner,
                value=value,
                sha256=digest(value),
            )
            job["receipts"][ticket.task] = receipt
            attempt["status"] = "committed"
            state["ledger"][ticket.attempt]["state"] = "reported"
            self.event(
                job,
                "receipt",
                attempt=ticket.attempt,
                task=ticket.task,
                sha256=receipt["sha256"],
                version=ticket.version,
                owner=ticket.owner,
            )
            self._settle_pause(job)
        if fault == "after_receipt":
            raise InjectedCrash(fault)
        return receipt

    def control(self, job_id, version, owner, operation):
        with self.checkpoint.transaction() as state:
            job = state["jobs"][job_id]
            self.owned(job, version, owner)
            if operation == "pause":
                job["status"] = "pausing"
                self._settle_pause(job)
            elif operation == "stop":
                job.update(status="cancelled", owner=None, lease=0)
                for attempt in job["attempts"].values():
                    if attempt["status"] in PENDING:
                        attempt["status"] = "cancelled_uncertain"
            else:
                raise Rejected("unsupported_control")
            self.event(job, operation, version=version)

    def recover(self):
        with self.checkpoint.transaction() as state:
            for job in state["jobs"].values():
                if job["status"] in {"running", "pausing"} and job["lease"] <= self.clock():
                    job.update(status="interrupted", owner=None, lease=0)
                    for attempt in job["attempts"].values():
                        if attempt["status"] in PENDING:
                            attempt["status"] = "interrupted_uncertain"
                    self.event(job, "interrupted", version=job["version"])

    def resume(self, job_id, version, owner, identity, workspace, budget):
        with self.checkpoint.transaction() as state:
            job = state["jobs"][job_id]
            if (
                job["identity"] != identity
                or job["workspace"] != workspace
                or state["latest"][workspace] != job_id
                or job["budget"] != budget
                or not owner
            ):
                raise Rejected("resume_identity_or_workspace")
            if job.get("resumed_from") == version and job["owner"] == owner:
                self.owned(job, job["version"], owner)
                return job["version"]
            if job["version"] != version or job["status"] not in {
                "paused",
                "interrupted",
                "cancelled",
            }:
                raise Rejected("resume_version_or_owner")
            job.update(
                version=version + 1,
                resumed_from=version,
                owner=owner,
                status="running",
                lease=self.clock() + self.config["limits"]["lease_ticks"],
            )
            self.event(job, "resume", version=version + 1)
        return version + 1

    def run_task(self, job_id, version, owner, task, kind="model"):
        with self.checkpoint.transaction() as state:
            job = state["jobs"][job_id]
            self.owned(job, version, owner)
            receipt = job["receipts"].get(task)
            if receipt:
                source = job["attempts"].get(receipt["attempt"], {})
                expected = response(
                    Ticket(job_id, task, receipt["attempt"], kind, receipt["version"], "unused")
                )
                if (
                    receipt["schema_version"] != "issue58-receipt-v1"
                    or receipt["job"] != job_id
                    or receipt["task"] != task
                    or receipt["value"] != expected
                    or source.get("status") != "committed"
                    or source.get("version") != receipt["version"]
                    or source.get("owner") != receipt["owner"]
                    or receipt["sha256"] != digest(receipt["value"])
                ):
                    raise Rejected("receipt_corrupt_or_foreign")
                self.event(job, "reuse", task=task, attempt=receipt["attempt"])
                return receipt
        ticket = self.start(job_id, version, owner, task, kind)
        return self.receive(ticket, response(ticket))
