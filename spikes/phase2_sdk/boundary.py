"""ASTRA-shaped fake admission/reservation/timeout/trace seam for model calls."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Literal, TypeVar
from uuid import uuid4

from .contracts import TaskData

T = TypeVar("T")
OutcomeKind = Literal["ok", "error", "timeout", "unknown", "cancelled", "lost_lease"]


class LeaseLost(Exception):
    pass


class PreSendFailure(Exception):
    pass


class RequestBudgetExceeded(Exception):
    pass


class ProviderStatusError(Exception):
    def __init__(self, status: int):
        super().__init__(f"simulated status {status}")
        self.status = status


@dataclass(frozen=True)
class Lease:
    task_id: str
    token: str


class FakeAdmission:
    """Only a test seam: production Admission is local-turn rate/replay admission."""

    def __init__(self) -> None:
        self.live: dict[str, str] = {}
        self.deny_next = False

    def acquire(self, task: TaskData) -> Lease:
        if self.deny_next or task.task_id in self.live:
            self.deny_next = False
            raise LeaseLost("task admission denied")
        lease = Lease(task.task_id, uuid4().hex)
        self.live[task.task_id] = lease.token
        return lease

    def valid(self, lease: Lease) -> bool:
        return self.live.get(lease.task_id) == lease.token

    def revoke(self, lease: Lease) -> None:
        if self.valid(lease):
            self.live.pop(lease.task_id, None)

    def release(self, lease: Lease) -> None:
        if self.valid(lease):
            self.live.pop(lease.task_id, None)


@dataclass
class Reservation:
    request_id: str
    task_id: str
    state: Literal["reserved", "settled", "released"] = "reserved"


class FakeReservations:
    """One bounded reservation per physical model request; no real billing."""

    def __init__(self) -> None:
        self.rows: list[Reservation] = []

    def reserve(self, task: TaskData, request_id: str) -> Reservation:
        used = sum(row.task_id == task.task_id for row in self.rows)
        if used >= task.limits.max_model_requests:
            raise RequestBudgetExceeded("physical request limit exhausted")
        row = Reservation(request_id, task.task_id)
        self.rows.append(row)
        return row

    @staticmethod
    def settle(row: Reservation) -> None:
        row.state = "settled"

    @staticmethod
    def release(row: Reservation) -> None:
        row.state = "released"


@dataclass
class RequestContext:
    request_id: str
    lease: Lease
    admission: FakeAdmission
    sent: bool = False

    def assert_lease(self) -> None:
        if not self.admission.valid(self.lease):
            raise LeaseLost("task lease was lost")

    def mark_sent(self) -> None:
        self.assert_lease()
        self.sent = True


@dataclass(frozen=True)
class Trace:
    request_id: str
    task_id: str
    stage: str
    outcome: OutcomeKind
    sent: bool
    reservation: str
    status_code: int | None = None
    error_code: str | None = None


@dataclass(frozen=True)
class RequestOutcome:
    kind: OutcomeKind
    request_id: str
    value: object | None = None
    status_code: int | None = None
    error_code: str | None = None


class FakeBoundary:
    """Every wrapped model attempt acquires a lease and reservation before send."""

    def __init__(self, admission=None, reservations=None) -> None:
        self.admission = admission or FakeAdmission()
        self.reservations = reservations or FakeReservations()
        self.trace: list[Trace] = []

    async def request(
        self,
        task: TaskData,
        stage: str,
        send: Callable[[RequestContext], Awaitable[T]],
    ) -> RequestOutcome:
        request_id = uuid4().hex
        reservation = None
        context = None
        lease = None
        outcome: OutcomeKind = "error"
        value = None
        status = None
        error_code = None
        try:
            lease = self.admission.acquire(task)
            reservation = self.reservations.reserve(task, request_id)
            context = RequestContext(request_id, lease, self.admission)
            try:
                async with asyncio.timeout(task.limits.request_timeout_ms / 1000):
                    value = await send(context)
                context.assert_lease()
                outcome = "ok"
                self.reservations.settle(reservation)
            except asyncio.CancelledError:
                outcome, error_code = "cancelled", "caller_cancelled"
                if not context.sent:
                    self.reservations.release(reservation)
                raise
            except TimeoutError:
                outcome = "unknown" if context.sent else "timeout"
                error_code = "ambiguous_timeout" if context.sent else "pre_send_timeout"
                if not context.sent:
                    self.reservations.release(reservation)
            except LeaseLost:
                outcome, error_code = "lost_lease", "lease_lost"
                if not context.sent:
                    self.reservations.release(reservation)
            except ProviderStatusError as exc:
                outcome, status, error_code = "error", exc.status, f"http_{exc.status}"
                if not context.sent or 400 <= exc.status < 500 and exc.status != 408:
                    self.reservations.release(reservation)
            except PreSendFailure:
                outcome = "unknown" if context.sent else "error"
                error_code = "failure_after_send" if context.sent else "pre_send_failure"
                if not context.sent:
                    self.reservations.release(reservation)
            except Exception:
                outcome = "unknown" if context.sent else "error"
                error_code = "unclassified_after_send" if context.sent else "unclassified_pre_send"
                if not context.sent:
                    self.reservations.release(reservation)
        except LeaseLost:
            outcome, error_code = "lost_lease", "lease_lost"
        except RequestBudgetExceeded:
            outcome, error_code = "error", "request_budget_exhausted"
        finally:
            if lease:
                self.admission.release(lease)
            self.trace.append(
                Trace(
                    request_id=request_id,
                    task_id=task.task_id,
                    stage=stage,
                    outcome=outcome,
                    sent=context.sent if context else False,
                    reservation=reservation.state if reservation else "not_reserved",
                    status_code=status,
                    error_code=error_code,
                )
            )
        return RequestOutcome(
            outcome, request_id, value if outcome == "ok" else None, status, error_code
        )
