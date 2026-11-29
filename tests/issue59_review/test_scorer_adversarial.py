"""Offline review of pinned issue-59 bytes; expected failures document open defects.

Set ASTRA_ISSUE59_SOURCE to the reviewed spike directory. All execution and scratch
files use a private copy inside this worktree; the source is only read.
"""

import copy
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PINNED = {
    "scorer.py": "19a3be2195661858db68e0cddc56ee615aad037e197e66d8cd8d4b615b48c352",
    "protocol.json": "29ce65653ef1bf84ab64ba758febc4b007e3088e0c80fa8072bc761064ad733c",
    "rubric.md": "b54d5288c3662d5273db5cce7c0312666a00ae8bf4e4389ab30c4fa4af3c059d",
    "test_scorer.py": "72adeb9a5ad8675c37b5137a1e3cb8029cb6b2e1fa39523be85633fe3643934b",
    "demo.py": "f06a6170f5da375dab78c212511e781997c03d30376c26873bc02d0c041523ca",
}


class IndependentScorerReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = os.environ.get("ASTRA_ISSUE59_SOURCE")
        if not source:
            raise unittest.SkipTest("Set ASTRA_ISSUE59_SOURCE to the pinned offline spike")
        blobs = {name: (Path(source) / name).read_bytes() for name in PINNED}
        for name, data in blobs.items():
            if hashlib.sha256(data).hexdigest() != PINNED[name]:
                raise AssertionError(f"Reviewed input changed: {name}; re-audit before repinning")
        artifacts = Path(__file__).resolve().parent / "artifacts"
        artifacts.mkdir(exist_ok=True)
        cls.scratch = tempfile.TemporaryDirectory(prefix="review-", dir=artifacts)
        cls.addClassCleanup(cls.scratch.cleanup)
        cls.root = Path(cls.scratch.name)
        cls.snapshot = cls.root / "snapshot"
        cls.snapshot.mkdir()
        for name, data in blobs.items():
            (cls.snapshot / name).write_bytes(data)
        spec = importlib.util.spec_from_file_location(
            "issue59_snapshot", cls.snapshot / "scorer.py"
        )
        cls.scorer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.scorer)
        cls.protocol, _ = cls.scorer.load_protocol(cls.snapshot / "protocol.json")

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=self.root)
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        (self.directory / "rubric.md").write_bytes((self.snapshot / "rubric.md").read_bytes())

    def configuration(self, sizes=(1, 9)):
        config = copy.deepcopy(self.protocol)
        template = config["cases"][-1]
        config["repeats"] = 1
        config["cases"] = []
        for index, size in enumerate(sizes):
            case = copy.deepcopy(template)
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
        protocol_path = self.directory / "protocol.json"
        protocol_path.write_text(json.dumps(config), encoding="utf-8")
        validated, digest = self.scorer.load_protocol(protocol_path)
        rows = []
        for case in validated["cases"]:
            for repeat in range(1, validated["repeats"] + 1):
                for arm in validated["arms"]:
                    assessments = []
                    for item in case["items"]:
                        assessment = self.scorer.blank_assessment(item)
                        assessment.update(
                            present=True,
                            **dict.fromkeys(self.scorer.DIMENSIONS, "pass"),
                            unit_keys=dict.fromkeys(item["unit_ids"], "pass"),
                            verifier_accepted=True,
                        )
                        assessments.append(assessment)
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
                            "planned_ids": self.scorer.planned_ids(case),
                            "item_assessments": assessments,
                            "metrics": dict.fromkeys(self.scorer.METRICS),
                        }
                    )
        return rows

    def evaluate(self, rows):
        ledger = self.directory / "ledger.jsonl"
        ledger.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        return self.scorer.score(self.directory / "protocol.json", ledger)

    def test_original_suite_on_private_snapshot(self):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        run = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(self.snapshot), "-v"],
            cwd=Path(__file__).resolve().parents[2],
            env=env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("Ran 12 tests", run.stderr)

    def test_schedule_and_integrity_positive_controls(self):
        rows = self.prepare(self.configuration())
        self.assertEqual(len(self.evaluate(rows)["runs"]), 4)
        variations = [rows[1:], rows[2:], rows + [rows[0]]]
        for field, value in (
            ("case_id", "extra"),
            ("protocol_sha256", "0" * 64),
            ("planned_ids", {}),
            ("build_sha", "c" * 40),
            ("effective_mode", "fallback"),
        ):
            changed = copy.deepcopy(rows)
            changed[0][field] = value
            variations.append(changed)
        for changed in variations:
            with self.subTest(rows=changed), self.assertRaises(self.scorer.Invalid):
                self.evaluate(changed)

    def test_unknowns_and_failures_remain_in_itt(self):
        config = self.configuration((2,))
        config["repeats"] = 5
        rows = self.prepare(config)
        for row, status in zip(rows[1::2], sorted(self.scorer.STATUSES), strict=True):
            row.update(status=status, item_assessments=[])
        result = self.evaluate(rows)
        b = result["cohorts"]["short"]["arms"]["B"]
        self.assertEqual(b["counts"]["planned_items"], 10)
        self.assertEqual(b["strict_yield"], 0)
        self.assertEqual(set(b["status_counts"].values()), {1})
        self.assertIsNone(b["metrics"]["cost_usd"]["total"])
        self.assertIsNone(result["cohorts"]["short"]["paired"]["teacher_minutes"]["mean_delta"])
        absent = next(row for row in result["runs"] if row["arm"] == "B")["item_assessments"]
        self.assertTrue(all(item["strict_score"] is None for item in absent))

    def test_thpt_four_keys_have_distinct_item_and_unit_denominators(self):
        config = copy.deepcopy(self.protocol)
        config.update(cases=config["cases"][:1], repeats=1)
        rows = self.prepare(config)
        item = rows[1]["item_assessments"][12]
        item["key"] = "fail"
        item["unit_keys"][next(iter(item["unit_keys"]))] = "fail"
        b = self.evaluate(rows)["cohorts"]["thpt_34"]["arms"]["B"]
        self.assertAlmostEqual(b["strict_yield"], 21 / 22)
        self.assertAlmostEqual(b["answer_unit_yield"], 33 / 34)
        self.assertEqual(b["counts"]["false_verified"], 1)

    def test_repeat_averaging_pairing_and_cluster_limit(self):
        config = self.configuration((2, 2))
        config["repeats"] = 2
        rows = self.prepare(config)
        rows[1]["item_assessments"] = []
        result = self.evaluate(rows)
        self.assertEqual(result, self.evaluate(list(reversed(rows))))
        paired = result["cohorts"]["short"]["paired"]["strict_yield"]
        self.assertEqual(paired["mean_delta"], -0.25)
        one = self.scorer.clustered({"x": 0}, {"x": {"matrix_id": "m"}}, config["analysis"])
        self.assertIsNone(one["ci95"])

    @unittest.expectedFailure
    def test_full_unit_assessment_coverage_requires_non_key_dimensions(self):
        rows = self.prepare(self.configuration((2,)))
        for row in rows:
            for item in row["item_assessments"]:
                for dimension in self.scorer.DIMENSIONS:
                    if dimension != "key":
                        item[dimension] = "unassessed"
        result = self.evaluate(rows)
        self.assertTrue(
            all(i["strict_score"] is None for i in result["runs"][0]["item_assessments"])
        )
        self.assertEqual(result["cohorts"]["short"]["arms"]["A"]["assessment_coverage"], 0)
        self.assertEqual(
            result["cohorts"]["short"]["arms"]["A"]["answer_unit_assessment_coverage"], 0
        )  # Actual: 1.0, even though no unit has a full rubric assessment.

    @unittest.expectedFailure
    def test_primary_arm_yields_use_the_registered_paired_case_weights(self):
        rows = self.prepare(self.configuration())
        for row in rows:
            for index, item in enumerate(row["item_assessments"]):
                usable = (row["arm"] == "B" and row["case_id"] == "case-0") or (
                    row["arm"] == "A" and row["case_id"] == "case-1" and index < 4
                )
                if not usable:
                    item["validity"] = "fail"
        cohort = self.evaluate(rows)["cohorts"]["short"]
        self.assertAlmostEqual(cohort["paired"]["strict_yield"]["mean_delta"], 5 / 18)
        arm_delta = cohort["arms"]["B"]["strict_yield"] - cohort["arms"]["A"]["strict_yield"]
        self.assertAlmostEqual(arm_delta, 5 / 18)  # Actual: -0.3 (unlabelled pooled weights).

    @unittest.expectedFailure
    def test_count_fields_are_integers_even_for_one_item(self):
        rows = self.prepare(self.configuration((1,)))
        counts = self.evaluate(rows)["runs"][0]["scores"]["counts"]
        self.assertTrue(all(type(value) is int for value in counts.values()), counts)

    def test_declared_limit_arm_wide_rebuild_is_not_a_freeze(self):
        rows = self.prepare(self.configuration())
        for row in rows:
            if row["arm"] == "B":
                row["build_sha"] = "c" * 40
        result = self.evaluate(rows)
        self.assertEqual(
            {row["build_sha"] for row in result["runs"] if row["arm"] == "B"}, {"c" * 40}
        )

    def test_dependency_warning_matrix_labels_can_split_the_same_source_family(self):
        config = self.configuration((2, 2))
        for case in config["cases"]:
            case.update(source_id="shared-source", family_id="shared-family")
        rows = self.prepare(config)
        paired = self.evaluate(rows)["cohorts"]["short"]["paired"]["strict_yield"]
        self.assertEqual(paired["n_matrix_clusters"], 2)
        self.assertIsNotNone(paired["ci95"])


if __name__ == "__main__":
    unittest.main()
