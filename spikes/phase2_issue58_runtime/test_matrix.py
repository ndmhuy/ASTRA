"""Fault matrix and negative controls; all operations, budgets, and identities are fake."""

import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from threading import Barrier
from unittest.mock import Mock

from spikes.phase2_issue58_runtime.harness import (
    FIXTURE,
    FakeCheckpoint,
    FakeRunner,
    InjectedCrash,
    Rejected,
    digest,
    response,
)
from spikes.phase2_issue58_runtime.parity import compare_contracts, dispatch, fixed_contract


class RuntimeMatrix(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="issue58-", dir=Path(__file__).parent)
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.path = self.root / "checkpoint.json"
        self.now = 100
        self.checkpoint = FakeCheckpoint(self.path)
        self.runner = FakeRunner(self.checkpoint, lambda: self.now)

    def job(self, name, *, budget="mas-alpha", workspace=None):
        self.runner.create(name, workspace or f"w-{name}", f"owner-{name}", budget)
        return name, 1, f"owner-{name}"

    def saved(self, name):
        return self.checkpoint.snapshot()["jobs"][name]

    def resume(self, name, *, owner="replacement", **changes):
        arguments = dict(
            job_id=name,
            version=1,
            owner=owner,
            identity=FIXTURE["identity"],
            workspace=f"w-{name}",
            budget=self.saved(name)["budget"],
        )
        arguments.update(changes)
        return self.runner.resume(**arguments)

    def reopen(self):
        self.checkpoint = FakeCheckpoint(self.path)
        self.runner = FakeRunner(self.checkpoint, lambda: self.now)

    def assert_correlated(self):
        state = self.checkpoint.snapshot()
        all_attempts = set()
        for job_id, job in state["jobs"].items():
            trace = job["trace"]
            attempts = {event["attempt"] for event in trace if event["event"] == "attempt"}
            self.assertEqual(attempts, set(job["attempts"]))
            self.assertTrue(all(event["job"] == job_id for event in trace))
            self.assertFalse(all_attempts & attempts)
            all_attempts |= attempts
            for receipt in job["receipts"].values():
                self.assertEqual(receipt["job"], job_id)
                self.assertEqual(receipt["sha256"], digest(receipt["value"]))
                self.assertEqual(job["attempts"][receipt["attempt"]]["status"], "committed")
                events = [e for e in trace if e.get("attempt") == receipt["attempt"]]
                self.assertEqual(
                    [e["event"] for e in events[:3]], ["attempt", "response", "receipt"]
                )
        self.assertEqual(all_attempts, set(state["ledger"]))
        for attempt_id, reservation in state["ledger"].items():
            self.assertIn(attempt_id, state["jobs"][reservation["job"]]["attempts"])

    def test_pause_drains_model_and_tool_but_sends_no_new_work(self):
        token = self.job("drain-two")
        model = self.runner.start(*token, "solve")
        tool = self.runner.start(*token, "inspect", "tool")
        self.runner.control(*token, "pause")
        before = self.checkpoint.snapshot()
        with self.assertRaisesRegex(Rejected, "paused_no_send"):
            self.runner.start(*token, "forbidden")
        self.assertEqual(before, self.checkpoint.snapshot())
        self.assertIsNotNone(self.runner.receive(tool, response(tool)))
        self.assertEqual(self.saved(token[0])["status"], "pausing")
        self.assertIsNotNone(self.runner.receive(model, response(model)))
        self.assertEqual(self.saved(token[0])["status"], "paused")
        self.assertEqual(len(self.saved(token[0])["attempts"]), 2)
        self.assert_correlated()

    def test_pause_invalid_drain_does_not_start_a_correction(self):
        for kind in ("model", "tool"):
            with self.subTest(kind=kind):
                token = self.job(f"invalid-drain-{kind}")
                ticket = self.runner.start(*token, "task", kind)
                self.runner.control(*token, "pause")
                self.assertIsNone(self.runner.receive(ticket, {"invalid": True}))
                job = self.saved(token[0])
                self.assertEqual(job["status"], "paused")
                self.assertFalse(job["receipts"])
                with self.assertRaises(Rejected):
                    self.runner.start(*token, "task", kind, correction=True)
                self.assertEqual(len(self.saved(token[0])["attempts"]), 1)
        self.assert_correlated()

    def test_correction_is_distinct_bounded_and_is_not_a_receipt_until_valid(self):
        token = self.job("correction-success")
        with self.assertRaisesRegex(Rejected, "correction_without"):
            self.runner.start(*token, "solve", correction=True)
        first = self.runner.start(*token, "solve")
        self.assertIsNone(self.runner.receive(first, {"wrong": "schema"}))
        with self.assertRaisesRegex(Rejected, "correction_required"):
            self.runner.start(*token, "solve")
        second = self.runner.start(*token, "solve", correction=True)
        receipt = self.runner.receive(second, response(second))
        self.assertNotEqual(first.attempt, second.attempt)
        self.assertEqual(receipt["attempt"], second.attempt)
        failed = self.job("correction-exhausted", budget="mas-beta")
        for correction in (False, True):
            ticket = self.runner.start(*failed, "solve", correction=correction)
            self.assertIsNone(self.runner.receive(ticket, {}))
        before = self.checkpoint.snapshot()
        with self.assertRaisesRegex(Rejected, "attempt_cap"):
            self.runner.start(*failed, "solve", correction=True)
        self.assertEqual(before, self.checkpoint.snapshot())
        self.assertFalse(self.saved(failed[0])["receipts"])
        self.assertEqual(self.saved(failed[0])["deferred"]["solve"], "attempt_cap_requires_teacher")
        self.assert_correlated()

    def test_pause_during_correction_drains_only_the_already_started_attempt(self):
        token = self.job("correction-inflight")
        first = self.runner.start(*token, "solve")
        self.runner.receive(first, {})
        correction = self.runner.start(*token, "solve", correction=True)
        self.runner.control(*token, "pause")
        self.runner.receive(correction, response(correction))
        self.assertEqual(self.saved(token[0])["status"], "paused")
        self.assertEqual(list(self.saved(token[0])["receipts"]), ["solve"])
        self.assert_correlated()

    def test_stop_fences_late_model_and_tool_results_and_preserves_other_job(self):
        stopped, other = self.job("stopped"), self.job("unrelated", budget="mas-beta")
        tickets = [
            self.runner.start(*stopped, "solve"),
            self.runner.start(*stopped, "inspect", "tool"),
        ]
        self.runner.control(*stopped, "stop")
        for ticket in tickets:
            with self.assertRaisesRegex(Rejected, "execution_lost"):
                self.runner.receive(ticket, response(ticket))
        with self.assertRaisesRegex(Rejected, "inflight_cap"):
            self.runner.start(*other, "solve")
        self.now += FIXTURE["limits"]["lease_ticks"]
        self.runner.recover()
        version = self.resume(other[0], owner="other-replacement")
        self.runner.run_task(other[0], version, "other-replacement", "solve")
        self.assertEqual(self.saved(stopped[0])["status"], "cancelled")
        self.assertFalse(self.saved(stopped[0])["receipts"])
        ledger = self.checkpoint.snapshot()["ledger"]
        self.assertTrue(all(ledger[t.attempt]["state"] == "reserved" for t in tickets))
        self.assert_correlated()

    def test_crash_before_and_after_receipt_reopens_at_task_boundary(self):
        for kind in ("model", "tool"):
            for fault in ("before_receipt", "after_receipt"):
                with self.subTest(kind=kind, fault=fault):
                    name = f"crash-{kind}-{fault}"
                    token = self.job(name, budget="mas-alpha" if kind == "model" else "mas-beta")
                    finished = self.runner.run_task(*token, "finished")
                    ticket = self.runner.start(*token, "interrupted", kind)
                    with self.assertRaisesRegex(InjectedCrash, fault):
                        self.runner.receive(ticket, response(ticket), fault=fault)
                    self.reopen()
                    self.runner.recover()
                    self.assertEqual(self.saved(name)["status"], "running")
                    with self.assertRaises(Rejected):
                        self.resume(name)
                    self.now += FIXTURE["limits"]["lease_ticks"]
                    self.runner.recover()
                    self.assertEqual(self.saved(name)["status"], "interrupted")
                    self.assertEqual(self.resume(name), 2)
                    recovered = self.runner.run_task(name, 2, "replacement", "interrupted", kind)
                    reused = self.runner.run_task(name, 2, "replacement", "finished")
                    self.assertEqual(reused, finished)
                    job = self.saved(name)
                    repeated = fault == "before_receipt"
                    self.assertEqual(len(job["attempts"]), 3 if repeated else 2)
                    self.assertEqual(recovered["attempt"] == ticket.attempt, not repeated)
                    self.assertEqual(
                        self.checkpoint.snapshot()["ledger"][ticket.attempt]["state"],
                        "reserved" if repeated else "reported",
                    )
        self.assert_correlated()

    def test_expired_lease_blocks_late_commit_before_and_after_new_owner(self):
        token = self.job("lost-lease")
        ticket = self.runner.start(*token, "solve")
        self.now += FIXTURE["limits"]["lease_ticks"]
        with self.assertRaisesRegex(Rejected, "execution_lost"):
            self.runner.receive(ticket, response(ticket))
        self.runner.recover()
        self.assertEqual(self.resume(token[0]), 2)
        before = self.checkpoint.snapshot()
        with self.assertRaisesRegex(Rejected, "execution_lost"):
            self.runner.receive(ticket, response(ticket))
        self.assertEqual(before, self.checkpoint.snapshot())
        self.runner.run_task(token[0], 2, "replacement", "solve")
        self.assert_correlated()

    def test_stop_or_lost_lease_between_response_and_commit_is_fenced(self):
        for fault in ("stop", "lease"):
            with self.subTest(fault=fault):
                token = self.job(f"commit-window-{fault}")
                ticket = self.runner.start(*token, "solve")

                def inject(fault=fault, token=token):
                    if fault == "stop":
                        self.runner.control(*token, "stop")
                    else:
                        self.now += FIXTURE["limits"]["lease_ticks"]
                        self.runner.recover()
                        self.resume(token[0])

                with self.assertRaisesRegex(Rejected, "execution_lost"):
                    self.runner.receive(ticket, response(ticket), before_commit=inject)
                saved = self.saved(token[0])
                self.assertFalse(saved["receipts"])
                self.assertEqual([e["event"] for e in saved["trace"][:2]], ["attempt", "response"])
                self.assertEqual(
                    self.checkpoint.snapshot()["ledger"][ticket.attempt]["state"], "reserved"
                )
        self.assert_correlated()

    def test_restart_does_not_reset_exhausted_correction_cap(self):
        token = self.job("crashed-correction")
        first = self.runner.start(*token, "solve")
        self.runner.receive(first, {})
        correction = self.runner.start(*token, "solve", correction=True)
        with self.assertRaises(InjectedCrash):
            self.runner.receive(correction, response(correction), fault="before_receipt")
        self.now += FIXTURE["limits"]["lease_ticks"]
        self.reopen()
        self.runner.recover()
        self.resume(token[0])
        before = self.checkpoint.snapshot()
        with self.assertRaisesRegex(Rejected, "attempt_cap"):
            self.runner.run_task(token[0], 2, "replacement", "solve")
        self.assertEqual(before, self.checkpoint.snapshot())
        self.assert_correlated()

    def test_resume_checks_all_identity_fields_version_budget_and_owner(self):
        token = self.job("identity")
        self.runner.control(*token, "pause")
        before = self.checkpoint.snapshot()
        for key in FIXTURE["identity"]:
            with self.subTest(key=key):
                changed = {**FIXTURE["identity"], key: "incompatible"}
                with self.assertRaisesRegex(Rejected, "resume_identity"):
                    self.resume(token[0], identity=changed)
        for change in ({"workspace": "foreign"}, {"budget": "chat"}, {"owner": ""}):
            with self.assertRaises(Rejected):
                self.resume(token[0], **change)
        self.assertEqual(before, self.checkpoint.snapshot())
        self.assertEqual(self.resume(token[0]), 2)
        after = self.checkpoint.snapshot()
        self.assertEqual(self.resume(token[0]), 2)  # Same-owner duplicate is idempotent.
        self.assertEqual(after, self.checkpoint.snapshot())
        with self.assertRaisesRegex(Rejected, "resume_version_or_owner"):
            self.resume(token[0], owner="intruder")
        with self.assertRaises(Rejected):
            self.runner.start(*token, "stale")
        self.assertFalse(self.saved(token[0])["attempts"])

    def test_replacement_workspace_job_blocks_old_resume_without_calls(self):
        token = self.job("old")
        self.runner.control(*token, "pause")
        replacement = self.job("new", workspace="w-old")
        with self.assertRaisesRegex(Rejected, "resume_identity_or_workspace"):
            self.resume("old")
        self.assertFalse(self.saved("old")["attempts"])
        self.assertEqual(self.saved(replacement[0])["status"], "running")

    def test_threaded_global_cap_and_distinct_job_trace_isolation(self):
        tokens = [self.job(f"concurrent-{i}") for i in range(3)]
        barrier = Barrier(len(tokens))

        def attempt(token):
            barrier.wait(timeout=5)
            try:
                return self.runner.start(*token, "same-task-id")
            except Rejected as error:
                self.assertEqual(str(error), "inflight_cap")
                return None

        with ThreadPoolExecutor(max_workers=len(tokens)) as executor:
            tickets = list(executor.map(attempt, tokens))
        admitted = [ticket for ticket in tickets if ticket]
        self.assertEqual(len(admitted), FIXTURE["limits"]["global_inflight"])
        for ticket in reversed(admitted):
            self.runner.receive(ticket, response(ticket))
        self.assertEqual(len(self.checkpoint.snapshot()["ledger"]), 2)
        self.assert_correlated()

    def test_per_job_inflight_and_total_attempt_caps_reject_before_reservation(self):
        config = deepcopy(FIXTURE)
        config["limits"].update(global_inflight=3, job_inflight=1)
        store = FakeCheckpoint(self.root / "caps.json", config)
        runner = FakeRunner(store, lambda: self.now)
        runner.create("capped", "w", "owner", "mas-alpha")
        first = runner.start("capped", 1, "owner", "task-0")
        before = store.snapshot()
        with self.assertRaisesRegex(Rejected, "inflight_cap"):
            runner.start("capped", 1, "owner", "task-1")
        self.assertEqual(before, store.snapshot())
        runner.receive(first, response(first))
        for index in range(1, config["limits"]["job_attempts"]):
            runner.run_task("capped", 1, "owner", f"task-{index}")
        before = store.snapshot()
        with self.assertRaisesRegex(Rejected, "attempt_cap"):
            runner.start("capped", 1, "owner", "task-over-cap")
        self.assertEqual(before, store.snapshot())

    def test_budget_exhaustion_is_shared_by_id_isolated_from_other_budgets_and_durable(self):
        first = self.job("chat-uncertain", budget="chat")
        second = self.job("chat-blocked", budget="chat")
        mas = self.job("mas-independent")
        ticket = self.runner.start(*first, "solve")
        self.runner.control(*first, "stop")
        self.reopen()
        before = self.checkpoint.snapshot()
        with self.assertRaisesRegex(Rejected, "budget_cap"):
            self.runner.start(*second, "solve")
        self.assertEqual(before, self.checkpoint.snapshot())
        self.runner.run_task(*mas, "solve")
        after = self.checkpoint.snapshot()
        self.assertEqual(before["ledger"][ticket.attempt], after["ledger"][ticket.attempt])
        self.assertFalse(after["jobs"][second[0]]["attempts"])
        self.assert_correlated()

    def test_foreign_response_ticket_and_checkpoint_cannot_cross_jobs(self):
        alpha, beta = self.job("alpha"), self.job("beta", budget="mas-beta")
        a = self.runner.start(*alpha, "solve")
        b = self.runner.start(*beta, "solve")
        with self.assertRaisesRegex(Rejected, "attempt_binding"):
            self.runner.receive(replace(a, kind="tool"), response(a))
        self.assertIsNone(self.runner.receive(a, response(b)))
        receipt = self.runner.receive(b, response(b))
        with self.checkpoint.transaction() as state:
            state["jobs"][alpha[0]]["receipts"]["solve"] = receipt
        before = self.checkpoint.snapshot()
        with self.assertRaisesRegex(Rejected, "receipt_corrupt_or_foreign"):
            self.runner.run_task(*alpha, "solve")
        self.assertEqual(before, self.checkpoint.snapshot())

    def test_corrupt_receipt_and_incompatible_checkpoint_fail_without_new_send(self):
        token = self.job("tamper")
        self.runner.run_task(*token, "solve")
        with self.checkpoint.transaction() as state:
            state["jobs"][token[0]]["receipts"]["solve"]["value"]["value"] = "changed"
        before = self.checkpoint.snapshot()
        with self.assertRaisesRegex(Rejected, "receipt_corrupt"):
            self.runner.run_task(*token, "solve")
        self.assertEqual(before, self.checkpoint.snapshot())
        changed = deepcopy(FIXTURE)
        changed["identity"]["prompt"] = "new"
        with self.assertRaisesRegex(Rejected, "checkpoint_incompatible"):
            FakeCheckpoint(self.path, changed).snapshot()
        self.path.write_text("{incomplete", encoding="utf-8")
        with self.assertRaisesRegex(Rejected, "checkpoint_corrupt"):
            self.reopen()
            self.checkpoint.snapshot()


class ParityMatrix(unittest.TestCase):
    def test_selected_fixture_path_reaches_agentic_callback_as_positive_control(self):
        fixed = Mock()
        agentic = Mock(return_value={"effective_mode": "agentic_fixture"})
        result = dispatch(
            b_enabled=True, path="synthetic-thpt-p3-no-image", fixed=fixed, agentic=agentic
        )
        self.assertEqual(result["effective_mode"], "agentic_fixture")
        agentic.assert_called_once_with()
        fixed.assert_not_called()

    def test_flag_off_matches_full_fixed_contract_and_never_calls_agentic(self):
        fixed, agentic = (
            Mock(side_effect=fixed_contract),
            Mock(side_effect=AssertionError("B called")),
        )
        candidate = dispatch(b_enabled=False, path="any-path", fixed=fixed, agentic=agentic)
        self.assertEqual(compare_contracts(fixed_contract(), candidate), fixed_contract())
        fixed.assert_called_once_with()
        agentic.assert_not_called()

    def test_comparison_detects_answer_artifact_approval_mode_and_schema_drift(self):
        reference = fixed_contract()
        for key in reference:
            with self.subTest(key=key):
                candidate = deepcopy(reference)
                candidate[key] = "mutated"
                with self.assertRaisesRegex(Rejected, "flag_off_contract_drift"):
                    compare_contracts(reference, candidate)
        with self.assertRaises(Rejected):
            compare_contracts(reference, {**reference, "unexpected": True})

    def test_unsupported_enabled_path_reports_effective_mode_without_fallback(self):
        fixed, agentic = Mock(), Mock()
        result = dispatch(b_enabled=True, path="vact-with-image", fixed=fixed, agentic=agentic)
        self.assertEqual(result["effective_mode"], "unsupported")
        self.assertFalse(result["export_allowed"])
        fixed.assert_not_called()
        agentic.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
