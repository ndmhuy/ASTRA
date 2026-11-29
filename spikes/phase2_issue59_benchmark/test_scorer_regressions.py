"""Standalone synthetic regressions adopted from the 2026-11-29 read-only audit.

No other worktree, environment opt-in, frozen snapshot, or expected failures.
"""

import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scorer import DIMENSIONS, HERE, METRICS, Invalid, load_protocol, planned_ids, score


class ScorerRegressions(unittest.TestCase):
    def setUp(self):
        (HERE / "artifacts").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=HERE / "artifacts")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "rubric.md").write_bytes((HERE / "rubric.md").read_bytes())
        self.protocol_path = self.root / "protocol.json"
        self.template, _ = load_protocol(HERE / "protocol.json")

    def configuration(self, sizes=(1, 9)):
        config = copy.deepcopy(self.template)
        config["repeats"] = 1
        config["cases"] = []
        for index, size in enumerate(sizes):
            case = copy.deepcopy(self.template["cases"][-1])
            case.update(
                case_id=f"case-{index}",
                family_id=f"family-{index}",
                source_id=f"source-{index}",
                matrix_id=f"matrix-{index}",
                items=[{"item_id": f"q{i}", "unit_ids": [f"q{i}"]} for i in range(size)],
            )
            config["cases"].append(case)
        return config

    def prepare(self, config):
        self.protocol_path.write_text(json.dumps(config), encoding="utf-8")
        protocol, digest = load_protocol(self.protocol_path)
        rows = []
        for case in protocol["cases"]:
            for repeat in range(1, protocol["repeats"] + 1):
                for arm in protocol["arms"]:
                    assessments = [
                        {
                            "item_id": item["item_id"],
                            "present": True,
                            **dict.fromkeys(DIMENSIONS, "pass"),
                            "unit_keys": dict.fromkeys(item["unit_ids"], "pass"),
                            "verifier_accepted": True,
                        }
                        for item in case["items"]
                    ]
                    rows.append(
                        {
                            "schema_version": 1,
                            "case_id": case["case_id"],
                            "repeat": repeat,
                            "arm": arm,
                            "protocol_sha256": digest,
                            "build_sha": arm.lower() * 40,
                            "effective_mode": "synthetic_stub",
                            "status": "complete",
                            "planned_ids": planned_ids(case),
                            "item_assessments": assessments,
                            "metrics": dict.fromkeys(METRICS),
                        }
                    )
        return rows

    def evaluate(self, rows):
        ledger = self.root / "ledger.jsonl"
        ledger.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        return score(self.protocol_path, ledger)

    def test_full_unit_assessment_requires_each_non_key_dimension(self):
        config = self.configuration((1,))
        config["cases"][0]["items"][0]["unit_ids"] = ["a", "b", "c", "d"]
        for dimension in DIMENSIONS:
            if dimension == "key":
                continue
            with self.subTest(dimension=dimension):
                rows = self.prepare(config)
                for row in rows:
                    row["item_assessments"][0][dimension] = "unassessed"
                result = self.evaluate(rows)
                item = result["runs"][0]["item_assessments"][0]
                self.assertIsNone(item["strict_score"])
                self.assertTrue(all(value is None for value in item["unit_scores"].values()))
                a = result["cohorts"]["short"]["arms"]["A"]
                self.assertEqual(a["strict_yield"], 0)
                self.assertEqual(a["answer_unit_yield"], 0)
                self.assertEqual(a["assessment_coverage"], 0)
                self.assertEqual(a["answer_unit_assessment_coverage"], 0)
                self.assertEqual(a["answer_unit_key_coverage"], 1)

    def test_failed_key_rollup_does_not_hide_unassessed_unit_keys(self):
        config = self.configuration((1,))
        config["cases"][0]["items"][0]["unit_ids"] = ["a", "b", "c", "d"]
        rows = self.prepare(config)
        item = rows[0]["item_assessments"][0]
        item.update(key="fail", unit_keys=dict(a="fail", b="pass", c="unassessed", d="unassessed"))
        result = self.evaluate(rows)
        item = result["runs"][0]["item_assessments"][0]
        self.assertIs(item["strict_score"], False)
        self.assertEqual(item["unit_scores"], dict(a=False, b=True, c=None, d=None))
        a = result["cohorts"]["short"]["arms"]["A"]
        self.assertEqual(a["assessment_coverage"], 0)
        self.assertEqual(a["answer_unit_assessment_coverage"], 0.5)
        self.assertEqual(a["answer_unit_key_coverage"], 0.5)
        self.assertEqual(a["counts"]["assessed_units"], 2)
        self.assertEqual(a["false_verification_rate"], 1)

    def test_primary_arm_rates_match_paired_weights_despite_pooled_sign_reversal(self):
        config = self.configuration()
        config["cases"][0]["items"][0]["unit_ids"] = ["a", "b", "c", "d"]
        rows = self.prepare(config)
        for row in rows:
            for index, item in enumerate(row["item_assessments"]):
                usable = (row["arm"] == "B" and row["case_id"] == "case-0") or (
                    row["arm"] == "A" and row["case_id"] == "case-1" and index < 4
                )
                if not usable:
                    item["validity"] = "fail"
        result = self.evaluate(rows)
        self.assertEqual(result["schema_version"], 2)
        cohort = result["cohorts"]["short"]
        a, b = (cohort["arms"][arm] for arm in ("A", "B"))
        for name in ("strict_yield", "answer_unit_yield"):
            with self.subTest(rate=name):
                self.assertAlmostEqual(a[name], 2 / 9)
                self.assertAlmostEqual(b[name], 0.5)
                self.assertAlmostEqual(cohort["paired"][name]["mean_delta"], b[name] - a[name])
                self.assertAlmostEqual(cohort["paired"][name]["mean_delta"], 5 / 18)
                self.assertEqual(cohort["paired"][name]["weighting"], a["rate_weighting"])
                self.assertEqual(cohort["paired"][name]["contrast"], "B_minus_A")
        self.assertAlmostEqual(a["pooled_rates"]["strict_yield"], 0.4)
        self.assertAlmostEqual(b["pooled_rates"]["strict_yield"], 0.1)
        self.assertAlmostEqual(a["pooled_rates"]["answer_unit_yield"], 4 / 13)
        self.assertAlmostEqual(b["pooled_rates"]["answer_unit_yield"], 4 / 13)
        self.assertAlmostEqual(a["false_verification_rate"], 7 / 9)
        self.assertAlmostEqual(b["false_verification_rate"], 0.5)
        self.assertAlmostEqual(cohort["paired"]["false_verification_rate"]["mean_delta"], -5 / 18)
        self.assertAlmostEqual(a["pooled_rates"]["false_verification_rate"], 0.6)
        self.assertAlmostEqual(b["pooled_rates"]["false_verification_rate"], 0.9)
        self.assertEqual(a["rate_weighting"], "equal_case_after_equal_repeat")

    def test_primary_undefined_rate_keeps_null_instead_of_selecting_known_cases(self):
        rows = self.prepare(self.configuration())
        rows[0]["item_assessments"][0]["verifier_accepted"] = False
        cohort = self.evaluate(rows)["cohorts"]["short"]
        a = cohort["arms"]["A"]
        self.assertIsNone(a["false_verification_rate"])
        self.assertEqual(a["pooled_rates"]["false_verification_rate"], 0)
        self.assertIsNone(cohort["paired"]["false_verification_rate"]["mean_delta"])
        self.assertIsNone(cohort["paired"]["false_verification_rate"]["ci95"])
        self.assertEqual(cohort["paired"]["false_verification_rate"]["n_known_pairs"], 1)

    def test_counts_are_json_integers_for_single_pass_fail_and_absent_item(self):
        for state in ("pass", "fail", "absent"):
            with self.subTest(state=state):
                rows = self.prepare(self.configuration((1,)))
                if state == "fail":
                    rows[0]["item_assessments"][0]["validity"] = "fail"
                elif state == "absent":
                    rows[0].update(status="defer", item_assessments=[])
                result = json.loads(json.dumps(self.evaluate(rows), allow_nan=False))
                summaries = [run["scores"] for run in result["runs"]]
                summaries.extend(result["cohorts"]["short"]["arms"].values())
                for summary in summaries:
                    self.assertTrue(all(type(value) is int for value in summary["counts"].values()))
                    self.assertTrue(
                        all(type(value) is int for value in summary["status_counts"].values())
                    )

    def test_source_family_cannot_be_split_across_matrix_clusters(self):
        config = self.configuration((2, 2))
        for case in config["cases"]:
            case.update(source_id="shared-source", family_id="shared-family")
        with self.assertRaisesRegex(Invalid, "source/family component crosses matrix clusters"):
            self.prepare(config)
        config["cases"][1]["matrix_id"] = config["cases"][0]["matrix_id"]
        paired = self.evaluate(self.prepare(config))["cohorts"]["short"]["paired"]["strict_yield"]
        self.assertEqual(paired["n_matrix_clusters"], 1)
        self.assertIsNone(paired["ci95"])

    def test_registered_weighting_and_cluster_policy_are_validated(self):
        for field in ("weighting", "cluster_policy"):
            with self.subTest(field=field):
                config = self.configuration()
                config["analysis"][field] = "unregistered"
                with self.assertRaises(Invalid):
                    self.prepare(config)

    def test_protocol_binds_exact_source_bytes(self):
        for name, field in (("scorer.py", "scorer_sha256"), ("rubric.md", "rubric_sha256")):
            with self.subTest(file=name):
                self.assertEqual(
                    hashlib.sha256((HERE / name).read_bytes()).hexdigest(), self.template[field]
                )


if __name__ == "__main__":
    unittest.main()
