"""Adversarial synthetic source-OR-family dependence and manifest controls."""

import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from demo import demo_rows
from scorer import HERE, Invalid, load_protocol, score


class ClusteringTests(unittest.TestCase):
    def setUp(self):
        (HERE / "artifacts").mkdir(exist_ok=True)
        temporary = tempfile.TemporaryDirectory(dir=HERE / "artifacts")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.protocol_path = self.root / "protocol.json"
        (self.root / "rubric.md").write_bytes((HERE / "rubric.md").read_bytes())
        self.template, _ = load_protocol(HERE / "protocol.json")

    def configuration(self, groups, repeats=2):
        config = copy.deepcopy(self.template)
        config.update(repeats=repeats, cases=[])
        for index, (source, family, matrix) in enumerate(groups):
            config["cases"].append(
                {
                    "case_id": f"case-{index}",
                    "cohort": "overlap",
                    "family_id": family,
                    "source_id": source,
                    "matrix_id": matrix,
                    "split": "development",
                    "items": [{"item_id": "q", "unit_ids": ["q"]}],
                }
            )
        return config

    def prepare(self, config):
        self.protocol_path.write_text(json.dumps(config), encoding="utf-8")
        protocol, digest = load_protocol(self.protocol_path)
        return demo_rows(protocol, digest)

    def evaluate(self, rows):
        ledger = self.root / "ledger.jsonl"
        ledger.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        return score(self.protocol_path, ledger)

    def test_source_only_family_only_and_transitive_splits_fail_closed(self):
        groups = [
            [("s1", "f1", "m1"), ("s1", "f2", "m2")],
            [("s1", "f1", "m1"), ("s2", "f1", "m2")],
            [("s1", "f1", "m1"), ("s1", "f2", "m2"), ("s2", "f2", "m3")],
            [("s1", "f1", "m1"), ("s1", "f2", "m1"), ("s2", "f2", "m2")],
        ]
        for group in groups:
            with (
                self.subTest(group=group),
                self.assertRaisesRegex(Invalid, "source/family component crosses matrix clusters"),
            ):
                self.prepare(self.configuration(group))

    def test_alternating_chain_is_one_block_and_suppresses_interval(self):
        config = self.configuration(
            [("s1", "f1", "m"), ("s1", "f2", "m"), ("s2", "f2", "m")], repeats=3
        )
        cohort = self.evaluate(self.prepare(config))["cohorts"]["overlap"]
        paired = cohort["paired"]["strict_yield"]
        self.assertEqual((paired["n_cases"], paired["n_pairs"]), (3, 9))
        self.assertEqual((paired["n_known_pairs"], paired["n_matrix_clusters"]), (9, 1))
        self.assertEqual(paired["mean_delta"], 1)
        self.assertIsNone(paired["ci95"])
        self.assertEqual(cohort["matrix_clusters"], {"m": ["case-0", "case-1", "case-2"]})
        self.assertEqual(cohort["dependency_components"], [["case-0", "case-1", "case-2"]])

    def test_connected_block_plus_independent_block_preserves_case_repeat_weights(self):
        config = self.configuration(
            [
                ("s1", "f1", "linked"),
                ("s1", "f2", "linked"),
                ("s2", "f2", "linked"),
                ("s3", "f3", "free"),
            ]
        )
        rows = self.prepare(config)
        repeat_deltas = {"case-0": (0, 2), "case-1": (3, 5), "case-2": (6, 8), "case-3": (10, 12)}
        for row in rows:
            row["metrics"]["teacher_minutes"] = (
                0 if row["arm"] == "A" else repeat_deltas[row["case_id"]][row["repeat"] - 1]
            )
        result = self.evaluate(rows)
        cohort = result["cohorts"]["overlap"]
        paired = cohort["paired"]["teacher_minutes"]
        # Case means 1, 4, 7, 11; two blocks yield resample means 4, 23/4, 11.
        self.assertEqual((paired["n_cases"], paired["n_pairs"]), (4, 8))
        self.assertEqual(paired["n_matrix_clusters"], 2)
        self.assertEqual(paired["mean_delta"], 23 / 4)
        self.assertEqual(paired["ci95"], [4, 11])
        a, b = (cohort["arms"][arm]["metrics"]["teacher_minutes"]["mean"] for arm in ("A", "B"))
        self.assertEqual(b - a, paired["mean_delta"])
        self.assertEqual(
            cohort["matrix_clusters"],
            {"free": ["case-3"], "linked": ["case-0", "case-1", "case-2"]},
        )
        self.assertEqual(
            cohort["dependency_components"], [["case-0", "case-1", "case-2"], ["case-3"]]
        )
        self.assertEqual(result, self.evaluate(list(reversed(rows))))
        # Process a bridge last, after its two sides have already been encountered.
        config["cases"] = [config["cases"][i] for i in (0, 3, 2, 1)]
        reordered = self.prepare(config)
        by_id = {(row["case_id"], row["repeat"], row["arm"]): row for row in rows}
        for row in reordered:
            row["metrics"] = by_id[row["case_id"], row["repeat"], row["arm"]]["metrics"]
        self.assertEqual(cohort, self.evaluate(reordered)["cohorts"]["overlap"])

    def test_explicit_matrix_can_join_disconnected_components(self):
        config = self.configuration([("s1", "f1", "m"), ("s2", "f2", "m")])
        cohort = self.evaluate(self.prepare(config))["cohorts"]["overlap"]
        paired = cohort["paired"]["strict_yield"]
        self.assertEqual(paired["n_matrix_clusters"], 1)
        self.assertIsNone(paired["ci95"])
        self.assertEqual(cohort["dependency_components"], [["case-0"], ["case-1"]])

    def test_source_and_family_identifiers_use_separate_namespaces(self):
        config = self.configuration([("shared", "f1", "m1"), ("s2", "shared", "m2")])
        paired = self.evaluate(self.prepare(config))["cohorts"]["overlap"]["paired"]["strict_yield"]
        self.assertEqual(paired["n_matrix_clusters"], 2)
        self.assertEqual(paired["ci95"], [1, 1])

    def test_shared_labels_across_cohorts_do_not_pool_pairs_or_clusters(self):
        config = self.configuration(
            [("s1", "f1", "m1"), ("s2", "f2", "m2"), ("s1", "f1", "m3"), ("s2", "f2", "m4")]
        )
        for case in config["cases"][2:]:
            case["cohort"] = "other"
        rows = self.prepare(config)
        for row in rows:
            row["metrics"]["teacher_minutes"] = (
                0 if row["arm"] == "A" else (1 if row["case_id"] in {"case-0", "case-1"} else 9)
            )
        cohorts = self.evaluate(rows)["cohorts"]
        self.assertEqual(set(cohorts), {"overlap", "other"})
        for name, delta in (("overlap", 1), ("other", 9)):
            paired = cohorts[name]["paired"]["teacher_minutes"]
            self.assertEqual((paired["n_cases"], paired["n_pairs"]), (2, 4))
            self.assertEqual(paired["n_matrix_clusters"], 2)
            self.assertEqual(paired["mean_delta"], delta)
            self.assertEqual(paired["ci95"], [delta, delta])
        config["cases"][2]["matrix_id"] = "m1"
        with self.assertRaisesRegex(Invalid, "matrix cluster crosses cohort"):
            self.prepare(config)

    def test_null_repeat_in_connected_block_keeps_all_pairs_and_suppresses_inference(self):
        config = self.configuration([("s1", "f1", "m1"), ("s1", "f2", "m1"), ("s2", "f3", "m2")])
        rows = self.prepare(config)
        rows[1]["metrics"]["teacher_minutes"] = None
        cohort = self.evaluate(rows)["cohorts"]["overlap"]
        paired = cohort["paired"]["teacher_minutes"]
        self.assertEqual((paired["n_pairs"], paired["n_known_pairs"]), (6, 5))
        self.assertEqual((paired["n_cases"], paired["n_known_cases"]), (3, 2))
        self.assertEqual(paired["n_matrix_clusters"], 2)
        self.assertIsNone(paired["mean_delta"])
        self.assertIsNone(paired["ci95"])
        self.assertIsNone(cohort["arms"]["B"]["metrics"]["teacher_minutes"]["mean"])
        self.assertIsNone(cohort["arms"]["B"]["metrics"]["cost_usd"]["total"])
        for broken in (rows[1:], rows[2:], rows + [rows[0]]):
            with self.subTest(n_rows=len(broken)), self.assertRaises(Invalid):
                self.evaluate(broken)

    def test_legacy_triple_policy_is_rejected(self):
        config = self.configuration([("s1", "f1", "m1")])
        config["analysis"]["cluster_policy"] = "source_family_within_matrix"
        with self.assertRaisesRegex(Invalid, "unsupported cluster policy"):
            self.prepare(config)

    def test_split_component_cli_rejects_without_partial_report(self):
        config = self.configuration([("s1", "f1", "m1"), ("s1", "f2", "m2"), ("s2", "f2", "m3")])
        raw = json.dumps(config).encode("utf-8")
        self.protocol_path.write_bytes(raw)
        rows = demo_rows(config, hashlib.sha256(raw).hexdigest())
        ledger = self.root / "ledger.jsonl"
        ledger.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        report = self.root / "report.json"
        result = subprocess.run(
            [
                sys.executable,
                str(HERE / "scorer.py"),
                str(ledger),
                "--protocol",
                str(self.protocol_path),
                "--output",
                str(report),
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("source/family component crosses matrix clusters", result.stderr)
        self.assertFalse(report.exists())


if __name__ == "__main__":
    unittest.main()
