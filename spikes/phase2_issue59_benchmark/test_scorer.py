"""Synthetic positive controls, integrity failures and real CLI checks."""

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from demo import demo_rows
from scorer import (
    DIMENSIONS,
    HERE,
    Invalid,
    blank_assessment,
    clustered,
    load_protocol,
    parse_json,
    score,
)


class ScorerTests(unittest.TestCase):
    def setUp(self):
        (HERE / "artifacts").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=HERE / "artifacts")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.protocol = self.root / "protocol.json"
        self.protocol.write_bytes((HERE / "protocol.json").read_bytes())
        (self.root / "rubric.md").write_bytes((HERE / "rubric.md").read_bytes())
        self.config, self.sha = load_protocol(self.protocol)
        self.rows = demo_rows(self.config, self.sha)
        self.ledger = self.root / "ledger.jsonl"

    def write(self, rows=None):
        rows = self.rows if rows is None else rows
        self.ledger.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")

    def result(self):
        self.write()
        return score(self.protocol, self.ledger)

    def test_itt_all_statuses_and_distinct_34_unit_denominator(self):
        result = self.result()
        self.assertEqual(len(result["runs"]), 16)
        cohort = result["cohorts"]["thpt_34"]
        a, b = cohort["arms"]["A"], cohort["arms"]["B"]
        self.assertEqual(a["counts"]["planned_items"], 132)
        self.assertEqual(a["counts"]["planned_units"], 204)
        self.assertAlmostEqual(a["strict_yield"], 120 / 132)
        self.assertAlmostEqual(a["answer_unit_yield"], 192 / 204)
        self.assertAlmostEqual(b["strict_yield"], 45 / 132)
        self.assertAlmostEqual(b["answer_unit_yield"], 69 / 204)
        self.assertEqual(
            b["status_counts"],
            {
                "complete": 2,
                "fail": 1,
                "defer": 1,
                "timeout": 1,
                "unsupported": 1,
            },
        )
        self.assertEqual(cohort["paired"]["strict_yield"]["n_pairs"], 6)
        self.assertEqual(result["cohorts"]["short"]["arms"]["B"]["counts"]["planned_items"], 4)

    def test_missing_output_is_null_quality_and_retains_denominator(self):
        row = next(row for row in self.result()["runs"] if row["status"] == "defer")
        self.assertEqual(row["scores"]["strict_yield"], 0)
        self.assertEqual(row["scores"]["assessment_coverage"], 0)
        self.assertEqual(len(row["item_assessments"]), 22)
        for item in row["item_assessments"]:
            self.assertFalse(item["present"])
            self.assertIsNone(item["strict_score"])
            self.assertTrue(all(value is None for value in item["unit_scores"].values()))
            self.assertTrue(all(item[d] == "unassessed" for d in DIMENSIONS))

    def test_false_verification_and_unresolved_acceptance(self):
        result = self.result()["cohorts"]["thpt_34"]["arms"]["A"]
        self.assertEqual(result["counts"]["false_verified"], 12)
        self.assertAlmostEqual(result["false_verification_rate"], 12 / 132)
        item = self.rows[0]["item_assessments"][0]
        item["validity"] = "unassessed"
        item["key"] = "unassessed"
        item["unit_keys"] = dict.fromkeys(item["unit_keys"], "unassessed")
        row = next(
            row
            for row in self.result()["runs"]
            if (row["case_id"], row["repeat"], row["arm"]) == ("synth-thpt-1", 1, "A")
        )
        self.assertIsNone(row["item_assessments"][0]["strict_score"])
        self.assertIsNone(row["scores"]["false_verification_rate"])
        self.assertEqual(row["scores"]["counts"]["acceptance_unassessed"], 1)
        item["format"] = "fail"  # Known defect remains false verification despite unknown key.
        self.assertEqual(
            self.result()["cohorts"]["thpt_34"]["arms"]["A"]["counts"]["false_verified"], 12
        )

    def test_unknown_usage_cost_and_teacher_time_stay_null(self):
        cohort = self.result()["cohorts"]["thpt_34"]
        for arm in ("A", "B"):
            for name in ("cost_usd", "input_tokens", "output_tokens"):
                self.assertIsNone(cohort["arms"][arm]["metrics"][name]["mean"])
                self.assertIsNone(cohort["arms"][arm]["metrics"][name]["total"])
                self.assertEqual(cohort["arms"][arm]["metrics"][name]["n_known"], 0)
        self.assertIsNone(cohort["paired"]["teacher_minutes"]["mean_delta"])
        self.assertIsNone(cohort["paired"]["teacher_minutes"]["ci95"])
        self.assertEqual(cohort["paired"]["teacher_minutes"]["n_known_pairs"], 2)
        self.assertAlmostEqual(cohort["paired"]["attempts"]["mean_delta"], -1 / 6)
        for row in self.rows:
            row["metrics"]["cost_usd"] = 0  # Observed zero is different from unknown.
        cohort = self.result()["cohorts"]["thpt_34"]
        self.assertEqual(cohort["arms"]["B"]["metrics"]["cost_usd"]["mean"], 0)
        self.assertEqual(cohort["paired"]["cost_usd"]["mean_delta"], 0)
        self.assertEqual(cohort["arms"]["B"]["metrics"]["cost_usd"]["total"], 0)
        self.assertEqual(cohort["arms"]["B"]["metrics"]["attempts"]["total"], 5)

    def test_unknown_acceptance_and_explicit_absence(self):
        self.rows[0]["item_assessments"][0]["verifier_accepted"] = None
        result = self.result()["cohorts"]["thpt_34"]["arms"]["A"]
        self.assertIsNone(result["false_verification_rate"])
        self.assertEqual(result["counts"]["acceptance_unknown"], 1)
        self.assertEqual(result["counts"]["acceptance_recorded"], 131)
        item = self.config["cases"][0]["items"][0]
        self.rows[0]["item_assessments"][0] = blank_assessment(item)
        result = self.result()["cohorts"]["thpt_34"]["arms"]["A"]
        self.assertEqual(result["counts"]["present_items"], 131)
        self.assertEqual(result["counts"]["assessed_items"], 131)

    def test_case_repeat_pairing_matrix_bootstrap_and_small_cluster_limit(self):
        result = self.result()
        paired = result["cohorts"]["thpt_34"]["paired"]["strict_yield"]
        self.assertEqual((paired["n_cases"], paired["n_matrix_clusters"]), (3, 2))
        self.assertAlmostEqual(paired["mean_delta"], -25 / 44)
        self.assertAlmostEqual(paired["ci95"][0], -10 / 11)
        self.assertAlmostEqual(paired["ci95"][1], -35 / 88)
        self.assertIsNone(result["cohorts"]["short"]["paired"]["strict_yield"]["ci95"])
        self.rows.reverse()  # Pair by IDs, never by incoming row order.
        self.assertEqual(result, self.result())
        cases = {"x": {"matrix_id": "m1"}, "y": {"matrix_id": "m1"}, "z": {"matrix_id": "m2"}}
        clustered_result = clustered({"x": 0, "y": 0, "z": 1}, cases, self.config["analysis"])
        self.assertAlmostEqual(clustered_result["mean_delta"], 1 / 3)
        self.assertEqual(clustered_result["ci95"], [0, 1])

    def test_reject_missing_duplicate_extra_and_missing_both_arms(self):
        variations = [self.rows[1:], self.rows + [self.rows[0]], self.rows[2:]]
        extra = copy.deepcopy(self.rows)
        extra[0]["case_id"] = "unplanned"
        variations.append(extra)
        for rows in variations:
            with self.subTest(rows=len(rows)), self.assertRaises(Invalid):
                self.write(rows)
                score(self.protocol, self.ledger)

    def test_reject_hash_build_mode_and_planned_id_mismatches(self):
        changes = [
            ("protocol_sha256", "0" * 64),
            ("build_sha", "short"),
            ("build_sha", "c" * 40),
            ("effective_mode", "fallback"),
            ("repeat", True),
            ("repeat", 3),
            ("arm", "C"),
            ("schema_version", True),
            ("status", "success"),
            ("planned_ids", {"items": [], "answer_units": []}),
        ]
        for key, value in changes:
            with self.subTest(key=key, value=value), self.assertRaises(Invalid):
                rows = copy.deepcopy(self.rows)
                rows[0][key] = value
                self.write(rows)
                score(self.protocol, self.ledger)
        rows = copy.deepcopy(self.rows)
        rows[0]["planned_ids"]["answer_units"].reverse()
        self.write(rows)
        with self.assertRaisesRegex(Invalid, "ID mismatch"):
            score(self.protocol, self.ledger)

    def test_reject_malformed_rows_assessments_and_metrics(self):
        changes = [
            lambda r: r.pop("metrics"),
            lambda r: r.update(unregistered_field=1),
            lambda r: r["metrics"].pop("cost_usd"),
            lambda r: r["metrics"].update(cost_usd=-1),
            lambda r: r["metrics"].update(cost_usd=float("inf")),
            lambda r: r["metrics"].update(attempts=1.5),
            lambda r: r["metrics"].update(input_tokens=True),
            lambda r: r["metrics"].update(latency_seconds="3"),
            lambda r: r.update(item_assessments={}),
            lambda r: r["item_assessments"].append(r["item_assessments"][0]),
            lambda r: r["item_assessments"][0].update(item_id="unknown"),
            lambda r: r["item_assessments"][0].update(present=False),
            lambda r: r["item_assessments"][0].update(validity="maybe"),
            lambda r: r["item_assessments"][0].update(validity=[]),
            lambda r: r["item_assessments"][0].update(key="pass"),
            lambda r: r["item_assessments"][0].update(verifier_accepted=1),
            lambda r: r["item_assessments"][0]["unit_keys"].clear(),
        ]
        for index, change in enumerate(changes):
            with self.subTest(index=index), self.assertRaises(Invalid):
                rows = copy.deepcopy(self.rows)
                change(rows[0])
                self.write(rows)
                score(self.protocol, self.ledger)
        for text in ('{"a":1,"a":2}', '{"a":NaN}', '{"a":Infinity}', "{", "", "[]"):
            with self.subTest(text=text), self.assertRaises(Invalid):
                self.ledger.write_text(text + "\n", encoding="utf-8")
                score(self.protocol, self.ledger)
        self.write()
        with self.ledger.open("a", encoding="utf-8") as stream:
            stream.write("\n")
        with self.assertRaisesRegex(Invalid, "blank ledger"):
            score(self.protocol, self.ledger)

    def test_protocol_amendments_and_rubric_tampering_require_new_hash(self):
        self.write()
        self.protocol.write_bytes(self.protocol.read_bytes() + b"\n")
        with self.assertRaisesRegex(Invalid, "protocol hash mismatch"):
            score(self.protocol, self.ledger)
        (self.root / "rubric.md").write_text("amended rubric", encoding="utf-8")
        with self.assertRaisesRegex(Invalid, "rubric hash mismatch"):
            load_protocol(self.protocol)

    def test_reject_invalid_protocols(self):
        changes = [
            lambda p: p.update(owner_approval="approved"),
            lambda p: p.update(synthetic_only=False),
            lambda p: p.update(repeats=True),
            lambda p: p.update(repeats=1001),
            lambda p: p.update(scorer_sha256="0" * 64),
            lambda p: p.update(effective_modes={"A": "live", "B": "live"}),
            lambda p: p["analysis"].update(bootstrap_resamples=0),
            lambda p: p["cases"].append(p["cases"][0]),
            lambda p: p["cases"][0].update(split="holdout"),
            lambda p: p["cases"][0]["items"].pop(),
            lambda p: p["cases"][0]["items"][1].update(unit_ids=["mc1"]),
            lambda p: p["cases"][1].update(source_id="different-source"),
        ]
        for index, change in enumerate(changes):
            with self.subTest(index=index), self.assertRaises(Invalid):
                protocol = copy.deepcopy(self.config)
                change(protocol)
                self.protocol.write_text(json.dumps(protocol), encoding="utf-8")
                load_protocol(self.protocol)

    def test_cli_demo_scorer_and_invalid_exit_without_partial_stdout(self):
        demo = subprocess.run(
            [sys.executable, str(HERE / "demo.py"), "--output", str(self.ledger)],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(parse_json(demo.stdout)["rows"], 16)
        original = self.ledger.read_bytes()
        duplicate = subprocess.run(
            [sys.executable, str(HERE / "demo.py"), "--output", str(self.ledger)],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(duplicate.returncode, 0)
        self.assertEqual(self.ledger.read_bytes(), original)
        command = [sys.executable, str(HERE / "scorer.py"), str(self.ledger)]
        valid = subprocess.run(command, capture_output=True, text=True, check=True)
        self.assertEqual(len(parse_json(valid.stdout)["runs"]), 16)
        report = self.root / "report.json"
        written = subprocess.run(
            command + ["--output", str(report)], capture_output=True, text=True
        )
        self.assertEqual(written.returncode, 0)
        self.assertEqual(written.stdout, "")
        self.assertEqual(parse_json(report.read_text("utf-8")), parse_json(valid.stdout))
        previous = report.read_bytes()
        duplicate = subprocess.run(
            command + ["--output", str(report)], capture_output=True, text=True
        )
        self.assertEqual(duplicate.returncode, 2)
        self.assertEqual(report.read_bytes(), previous)
        self.ledger.write_text('{"bad":true}\n', encoding="utf-8")
        invalid = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(invalid.returncode, 2)
        self.assertEqual(invalid.stdout, "")
        self.assertIn("Invalid benchmark input:", invalid.stderr)


if __name__ == "__main__":
    unittest.main()
