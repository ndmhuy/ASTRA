"""Tests for OFAT RAG metrics, continuous sweeps, and matrix retrieval benchmark."""

import json
import subprocess
import unittest

from rag_workflow.demo import demo_documents
from rag_workflow.eval import (
    DEFAULT_DEMO_GOLD,
    DEFAULT_EXISTING_GOLD_V2,
    DEFAULT_MATRIX_BENCHMARK,
    evaluate_all_modes,
    evaluate_mode,
    load_gold_queries,
    verify_gold_queries,
)
from rag_workflow.eval_ofat import evaluate_continuous_sweeps, evaluate_matrix_benchmark
from rag_workflow.existing_corpus import load_existing_corpus
from rag_workflow.models import CONFIG, SourceDocument
from rag_workflow.profile_pack import load_profile_release
from rag_workflow.results import collection_fingerprint
from rag_workflow.search_index import PassageIndex
from tests.paths import ROOT
from tests.test_rag_workflow import record


def _has_staging_rag() -> bool:
    return (
        subprocess.run(
            ["git", "rev-parse", "--verify", "origin/staging/rag^{commit}"],
            cwd=ROOT,
            capture_output=True,
            check=False,
        ).returncode
        == 0
    )


class RagBenchmarkMetricsTests(unittest.TestCase):
    def test_precision_contamination_leak_full_recall_and_ndcg(self):
        docs = [
            SourceDocument(
                **record(
                    "math-1",
                    subject="toan",
                    title="Đạo hàm hàm số",
                    content="Tính đơn điệu và cực trị của hàm số bậc ba.",
                    source_locator="toan#1",
                )
            ),
            SourceDocument(
                **record(
                    "math-2",
                    subject="toan",
                    title="Bảng biến thiên",
                    content="Khảo sát cực trị hàm số bậc ba.",
                    source_locator="toan#2",
                )
            ),
            SourceDocument(
                **record(
                    "phys-leak",
                    subject="vat-li",
                    title="Đạo hàm trong cơ học",
                    content="Cực trị vận tốc tức thời theo hàm số bậc ba.",
                    source_locator="vat-li#1",
                )
            ),
        ]
        rows = [
            {
                "id": "q-1",
                "split": "dev",
                "category": "cross_subject_trap",
                "query_text": "cực trị hàm số bậc ba",
                "expected_status": "success",
                "expected_subjects": ["toan"],
                "forbidden_subjects": ["vat-li"],
                "relevant_primary": ["toan#1"],
                "relevant_secondary": ["toan#2"],
                "relevant": ["toan#1", "toan#2"],
            },
            {
                "id": "q-gap",
                "split": "heldout",
                "category": "guardrail",
                "query_text": "quaternion octonion",
                "expected_status": "gap",
                "expected_gap": "no_relevant_match",
            },
        ]
        res = evaluate_mode(
            rows,
            docs,
            collection_fingerprint(docs),
            mode="hybrid",
            k=3,
        )
        ov = res["overall"]
        self.assertGreater(ov["precision_at_k"], 0.0)
        self.assertLess(ov["precision_at_k"], 1.0)
        self.assertAlmostEqual(ov["precision_at_k"] + ov["contamination_rate_at_k"], 1.0, places=4)
        self.assertGreater(ov["cross_subject_leak_at_k"], 0.0)
        self.assertEqual(ov["full_recall_at_k"], 1.0)
        self.assertGreater(ov["ndcg_at_k"], 0.5)
        self.assertGreater(ov["map_at_k"], 0.5)
        self.assertGreater(ov["f1_at_k"], 0.5)
        self.assertEqual(ov["gap_accuracy"], 1.0)
        self.assertEqual(ov["fpar"], 0.0)

    def test_lexical_unigram_and_parameter_overrides_do_not_mutate_config(self):
        before = json.dumps(CONFIG, sort_keys=True)
        docs = [
            SourceDocument(
                **record(
                    "d1",
                    subject="vat-li",
                    title="Mạch điện",
                    content="Hiệu điện thế U và cường độ dòng điện.",
                    source_locator="d1",
                )
            ),
            SourceDocument(
                **record(
                    "d2",
                    subject="vat-li",
                    title="Ghi chú chung",
                    content="Hiệu quả kinh tế và dòng chảy.",
                    source_locator="d2",
                )
            ),
        ]
        idx = PassageIndex(docs)
        uni = idx.ranked_detailed(("hieu", "dien", "the"), mode="lexical_unigram")
        self.assertTrue(uni)
        emb = idx.ranked_detailed(("voltage", "current"), mode="embedding")
        hyb_a0 = idx.ranked_detailed(
            ("hieu", "dien", "the"),
            mode="hybrid",
            hybrid_alpha=0.0,
            weighted_rrf=True,
        )
        hyb_a1 = idx.ranked_detailed(
            ("hieu", "dien", "the"),
            mode="hybrid",
            hybrid_alpha=1.0,
            weighted_rrf=True,
        )
        self.assertTrue(emb and hyb_a0 and hyb_a1)
        filtered = idx.ranked_detailed(
            ("hieu", "dien", "the"),
            mode="hybrid",
            min_relevance_score=0.9999,
        )
        self.assertEqual(filtered, [])
        self.assertEqual(before, json.dumps(CONFIG, sort_keys=True))

    def test_continuous_sweeps_on_demo_corpus(self):
        docs = demo_documents()
        rows = load_gold_queries(DEFAULT_DEMO_GOLD)
        report = evaluate_continuous_sweeps(
            rows, docs, collection_fingerprint(docs), sweep="all", k=5
        )
        self.assertEqual(len(report["sweeps"]["hybrid_alpha"]["points"]), 21)
        self.assertEqual(len(report["sweeps"]["min_relevance_score"]["points"]), 20)
        self.assertEqual(len(report["sweeps"]["bm25_b"]["points"]), 11)
        self.assertEqual(len(report["sweeps"]["top_k"]["points"]), 6)

    def test_v2_gold_and_matrix_benchmark_verify_against_staging_corpus(self):
        if not _has_staging_rag():
            self.skipTest("origin/staging/rag not present locally")
        docs, info = load_existing_corpus(repo=ROOT)
        rows = load_gold_queries(DEFAULT_EXISTING_GOLD_V2)
        summary = verify_gold_queries(rows, docs)
        self.assertEqual(summary["status"], "verified")
        self.assertGreaterEqual(summary["total_queries"], 60)

        rep = evaluate_all_modes(
            rows[:10],
            docs,
            info["corpus_sha256"],
            corpus_info=info,
            modes=("lexical_unigram", "bm25", "embedding", "hybrid"),
            k=5,
        )
        self.assertEqual(set(rep["modes"]), {"lexical_unigram", "bm25", "embedding", "hybrid"})

        rel = load_profile_release(subject="toan", repo=ROOT)
        m_rep = evaluate_matrix_benchmark(
            DEFAULT_MATRIX_BENCHMARK, docs, info["corpus_sha256"], info, rel
        )
        self.assertEqual(m_rep["total_cases"], 40)
        self.assertIn("tp_structured", m_rep["methods"])
        self.assertIn("flat_hybrid", m_rep["methods"])


if __name__ == "__main__":
    unittest.main()
