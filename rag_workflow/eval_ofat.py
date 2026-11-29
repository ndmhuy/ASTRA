"""OFAT continuous parameter sweeps and Toán THPT matrix retrieval benchmarks."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from .existing_corpus import search_existing
from .matrix_retriever import retrieve_exam_context
from .models import CONFIG, Gap


def _is_prefix_match(unit_id: str, prefixes: list[str]) -> bool:
    return any(unit_id.startswith(pref) for pref in prefixes)


def evaluate_continuous_sweeps(
    rows: list[dict[str, Any]],
    documents,
    corpus_sha256: str,
    corpus_info=None,
    *,
    sweep: str = "all",
    k: int = 5,
) -> dict[str, Any]:
    """Run controlled OFAT sweeps over continuous & quantitative retrieval parameters."""
    from .eval import evaluate_mode, verify_gold_queries

    verification = verify_gold_queries(rows, documents)
    results: dict[str, Any] = {
        "schema_version": CONFIG["schema_version"],
        "verification": verification,
        "corpus_snapshot": corpus_info["snapshot"] if corpus_info else None,
        "corpus_sha256": corpus_sha256,
        "k": k,
        "sweeps": {},
    }

    best_alpha = CONFIG.get("hybrid_alpha", 0.55)

    if sweep in ("alpha", "all"):
        alpha_points = []
        for idx in range(21):
            alpha = round(idx * 0.05, 2)
            res = evaluate_mode(
                rows,
                documents,
                corpus_sha256,
                corpus_info=corpus_info,
                mode="hybrid",
                k=k,
                search_params={"hybrid_alpha": alpha, "weighted_rrf": True},
            )
            ov = res["overall"]
            alpha_points.append(
                {
                    "hybrid_alpha": alpha,
                    "overall": ov,
                    "by_collection": res["by_collection"],
                    "by_split": res["by_split"],
                }
            )
        best_pt = max(
            alpha_points,
            key=lambda pt: (
                pt["overall"]["ndcg_at_k"],
                pt["overall"]["f1_at_k"],
                pt["overall"]["mrr"],
                -abs(pt["hybrid_alpha"] - 0.55),
            ),
        )
        best_alpha = best_pt["hybrid_alpha"]
        results["sweeps"]["hybrid_alpha"] = {
            "parameter": "hybrid_alpha",
            "type": "continuous",
            "range": [0.0, 1.0],
            "step": 0.05,
            "fixed_controls": {
                "mode": "hybrid",
                "weighted_rrf": True,
                "k": k,
                "bm25_b": CONFIG["bm25_b"],
                "min_relevance_score": 0.0,
            },
            "optimal": {
                "hybrid_alpha": best_alpha,
                "ndcg_at_k": best_pt["overall"]["ndcg_at_k"],
                "f1_at_k": best_pt["overall"]["f1_at_k"],
                "recall_at_k": best_pt["overall"]["recall_at_k"],
                "precision_at_k": best_pt["overall"]["precision_at_k"],
            },
            "points": alpha_points,
        }

    if sweep in ("threshold", "all"):
        tau_points = []
        for idx in range(20):
            tau = round(idx * 0.05, 2)
            res = evaluate_mode(
                rows,
                documents,
                corpus_sha256,
                corpus_info=corpus_info,
                mode="hybrid",
                k=k,
                search_params={
                    "hybrid_alpha": best_alpha,
                    "weighted_rrf": True,
                    "min_relevance_score": tau,
                },
            )
            tau_points.append(
                {
                    "min_relevance_score": tau,
                    "overall": res["overall"],
                    "by_split": res["by_split"],
                }
            )
        pareto = []
        for pt in tau_points:
            ov = pt["overall"]
            dominated = any(
                other["overall"]["f1_at_k"] >= ov["f1_at_k"]
                and other["overall"]["fpar"] <= ov["fpar"]
                and (
                    other["overall"]["f1_at_k"] > ov["f1_at_k"]
                    or other["overall"]["fpar"] < ov["fpar"]
                )
                for other in tau_points
            )
            if not dominated:
                pareto.append(
                    {
                        "min_relevance_score": pt["min_relevance_score"],
                        "f1_at_k": ov["f1_at_k"],
                        "precision_at_k": ov["precision_at_k"],
                        "recall_at_k": ov["recall_at_k"],
                        "fpar": ov["fpar"],
                        "false_gap_rate": ov["false_gap_rate"],
                    }
                )
        best_f1 = max(
            tau_points,
            key=lambda pt: (
                pt["overall"]["f1_at_k"],
                -pt["overall"]["fpar"],
                -pt["overall"]["false_gap_rate"],
            ),
        )
        zero_fpar = [pt for pt in tau_points if pt["overall"]["fpar"] == 0.0]
        best_zero_fpar = (
            max(zero_fpar, key=lambda pt: (pt["overall"]["f1_at_k"], pt["overall"]["recall_at_k"]))
            if zero_fpar
            else None
        )
        results["sweeps"]["min_relevance_score"] = {
            "parameter": "min_relevance_score",
            "type": "continuous",
            "range": [0.0, 0.95],
            "step": 0.05,
            "fixed_controls": {
                "mode": "hybrid",
                "hybrid_alpha": best_alpha,
                "weighted_rrf": True,
                "k": k,
            },
            "optimal_f1": {
                "min_relevance_score": best_f1["min_relevance_score"],
                "f1_at_k": best_f1["overall"]["f1_at_k"],
                "fpar": best_f1["overall"]["fpar"],
                "false_gap_rate": best_f1["overall"]["false_gap_rate"],
            },
            "optimal_zero_fpar": (
                {
                    "min_relevance_score": best_zero_fpar["min_relevance_score"],
                    "f1_at_k": best_zero_fpar["overall"]["f1_at_k"],
                    "recall_at_k": best_zero_fpar["overall"]["recall_at_k"],
                    "false_gap_rate": best_zero_fpar["overall"]["false_gap_rate"],
                }
                if best_zero_fpar
                else None
            ),
            "pareto_frontier": pareto,
            "points": tau_points,
        }

    if sweep in ("bm25_b", "all"):
        b_points = []
        for idx in range(11):
            b_val = round(idx * 0.1, 1)
            res = evaluate_mode(
                rows,
                documents,
                corpus_sha256,
                corpus_info=corpus_info,
                mode="bm25",
                k=k,
                search_params={"bm25_b": b_val},
            )
            b_points.append(
                {
                    "bm25_b": b_val,
                    "overall": res["overall"],
                    "by_collection": res["by_collection"],
                }
            )
        best_b = max(
            b_points,
            key=lambda pt: (
                pt["overall"]["ndcg_at_k"],
                pt["overall"]["f1_at_k"],
                -abs(pt["bm25_b"] - 0.75),
            ),
        )
        results["sweeps"]["bm25_b"] = {
            "parameter": "bm25_b",
            "type": "continuous",
            "range": [0.0, 1.0],
            "step": 0.1,
            "fixed_controls": {"mode": "bm25", "k": k, "bm25_k1": CONFIG["bm25_k1"]},
            "optimal": {
                "bm25_b": best_b["bm25_b"],
                "ndcg_at_k": best_b["overall"]["ndcg_at_k"],
                "f1_at_k": best_b["overall"]["f1_at_k"],
            },
            "points": b_points,
        }

    if sweep in ("top_k", "all"):
        k_points = []
        for k_val in (1, 2, 3, 5, 8, 10):
            res = evaluate_mode(
                rows,
                documents,
                corpus_sha256,
                corpus_info=corpus_info,
                mode="hybrid",
                k=k_val,
                search_params={"hybrid_alpha": best_alpha, "weighted_rrf": True},
            )
            k_points.append(
                {
                    "top_k": k_val,
                    "overall": res["overall"],
                    "by_split": res["by_split"],
                }
            )
        results["sweeps"]["top_k"] = {
            "parameter": "top_k",
            "type": "quantitative",
            "values": [1, 2, 3, 5, 8, 10],
            "fixed_controls": {
                "mode": "hybrid",
                "hybrid_alpha": best_alpha,
                "weighted_rrf": True,
                "min_relevance_score": 0.0,
            },
            "points": k_points,
        }

    return results


def _aggregate_matrix_rows(items: list[dict[str, Any]]) -> dict[str, Any]:
    pos = [r for r in items if not r["is_gap_case"]]
    neg = [r for r in items if r["is_gap_case"]]
    tp_pos = [r for r in pos if r["topic_pack_hit"] is not None]
    curr_pos = [r for r in pos if r["curriculum_precision"] is not None]
    leak_pos = [r for r in pos if r["cross_chapter_leak"] is not None]
    p2_rows = [r for r in pos if r["p2_coverage_ratio"] is not None]

    n_pos = len(pos)
    n_neg = len(neg)
    return {
        "cases": len(items),
        "positive_cases": n_pos,
        "gap_cases": n_neg,
        "topic_pack_hit_rate": (
            round(sum(r["topic_pack_hit"] for r in tp_pos) / len(tp_pos), 4) if tp_pos else None
        ),
        "topic_pack_precision": (
            round(sum(r["topic_pack_precision"] for r in tp_pos) / len(tp_pos), 4)
            if tp_pos
            else None
        ),
        "curriculum_precision": (
            round(sum(r["curriculum_precision"] for r in curr_pos) / len(curr_pos), 4)
            if curr_pos
            else 0.0
        ),
        "cross_chapter_leak": (
            round(sum(r["cross_chapter_leak"] for r in leak_pos) / len(leak_pos), 4)
            if leak_pos
            else 0.0
        ),
        "aspect_completeness": (
            round(sum(r["aspect_completeness"] for r in pos) / n_pos, 4) if n_pos else 0.0
        ),
        "p2_statement_coverage_rate": (
            round(sum(r["p2_coverage_ratio"] for r in p2_rows) / len(p2_rows), 4)
            if p2_rows
            else None
        ),
        "gap_accuracy": round(sum(r["gap_correct"] for r in neg) / n_neg, 4) if n_neg else 1.0,
        "fpar": (round(sum(not r["gap_rejected"] for r in neg) / n_neg, 4) if n_neg else 0.0),
        "false_gap_rate": (
            round(sum(r["actual_status"] == "gap" for r in pos) / n_pos, 4) if n_pos else 0.0
        ),
        "avg_elapsed_ms": round(sum(r["elapsed_ms"] for r in items) / len(items), 2)
        if items
        else 0.0,
        "avg_context_chars": round(sum(r["context_chars"] for r in pos) / n_pos, 1)
        if n_pos
        else 0.0,
    }


def evaluate_matrix_benchmark(
    suite_path: Path,
    documents,
    corpus_sha256: str,
    corpus_info: dict[str, Any] | None,
    release: dict[str, Any],
) -> dict[str, Any]:
    """Run controlled E-R2 comparison across flat corpus search and Topic-Pack rankers."""
    if not suite_path.is_file():
        raise Gap("eval_unavailable", f"Matrix benchmark file not found: {suite_path}")
    suite = json.loads(suite_path.read_text(encoding="utf-8-sig"))
    cases = suite.get("cases", [])
    toan_docs = [d for d in documents if d.subject == "toan"]
    toan_sha = corpus_sha256

    methods = [
        ("flat_bm25", "flat", "bm25"),
        ("flat_hybrid", "flat", "hybrid"),
        ("tp_lexical_unigram", "topic_pack", "lexical_unigram"),
        ("tp_bm25", "topic_pack", "bm25"),
        ("tp_embedding", "topic_pack", "embedding"),
        ("tp_hybrid", "topic_pack", "hybrid"),
        ("tp_structured", "topic_pack", "structured"),
    ]

    method_reports: dict[str, Any] = {}
    for method_id, kind, mode_name in methods:
        details = []
        for case in cases:
            q = case["question"]
            exp = case["expected"]
            is_gap_case = exp["status"] == "gap"
            exp_tp = set(exp.get("expected_topic_pack_ids") or ())
            exp_curr_pref = list(exp.get("expected_curriculum_prefixes") or ())
            forb_curr_pref = list(exp.get("forbidden_curriculum_prefixes") or ())

            started = time.perf_counter()
            if kind == "flat":
                query_text = f"{q['topic']} {q.get('learning_objective') or ''}".strip()
                resp = search_existing(
                    {
                        "query_text": query_text,
                        "collection": "all",
                        "mode": mode_name,
                        "top_k": 3,
                    },
                    toan_docs,
                    corpus_info["snapshot"] if corpus_info else "local",
                    toan_sha,
                )
                elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
                actual_status = "ready" if resp.status == "success" else "gap"
                actual_gap = resp.gaps[0]["code"] if resp.gaps else None
                curr_ids = [
                    d["document_id"] for d in resp.documents if d["content_kind"] == "curriculum"
                ]
                if exp_curr_pref:
                    curr_prec = (
                        sum(_is_prefix_match(cid, exp_curr_pref) for cid in curr_ids)
                        / len(curr_ids)
                        if curr_ids
                        else 0.0
                    )
                else:
                    curr_prec = None
                if forb_curr_pref:
                    leak = (
                        sum(_is_prefix_match(cid, forb_curr_pref) for cid in curr_ids)
                        / len(curr_ids)
                        if curr_ids
                        else 0.0
                    )
                else:
                    leak = None
                has_knowledge = bool(resp.documents)
                # Flat search only provides raw snippets, without structured patterns/mistakes.
                aspect_comp = 0.25 if has_knowledge else 0.0
                p2_ratio = 0.0 if q["part"] == "P2" and not is_gap_case else None
                ctx_chars = sum(len(d.get("excerpt", "")) for d in resp.documents)
                tp_hit = None
                tp_prec = None
                gap_rejected = actual_status == "gap"
                gap_correct = gap_rejected if is_gap_case else False
            else:
                payload = {
                    "matrix_id": case["case_id"],
                    "subject": suite.get("subject", "toan"),
                    "vdc_policy": case.get("vdc_policy", CONFIG["default_vdc_policy"]),
                    "pack_ranker": mode_name,
                    "questions": [q],
                    **CONFIG["thpt_mas_limits"],
                }
                res = retrieve_exam_context(payload, release=release)
                elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
                ctx = res.question_contexts[0]
                actual_status = ctx["status"]
                actual_gap = ctx["gaps"][0]["code"] if ctx.get("gaps") else None
                got_tps = [p["topic_pack_id"] for p in (ctx.get("matched_topic_packs") or [])]
                if exp_tp:
                    tp_hit = bool(set(got_tps) & exp_tp)
                    tp_prec = (
                        sum(tid in exp_tp for tid in got_tps) / len(got_tps) if got_tps else 0.0
                    )
                else:
                    tp_hit = None
                    tp_prec = None
                curr_ids = [c["unit_id"] for c in (ctx.get("curriculum_knowledge") or [])]
                if exp_curr_pref:
                    curr_prec = (
                        sum(_is_prefix_match(cid, exp_curr_pref) for cid in curr_ids)
                        / len(curr_ids)
                        if curr_ids
                        else 0.0
                    )
                else:
                    curr_prec = None
                if forb_curr_pref:
                    leak = (
                        sum(_is_prefix_match(cid, forb_curr_pref) for cid in curr_ids)
                        / len(curr_ids)
                        if curr_ids
                        else 0.0
                    )
                else:
                    leak = None
                aspects = [
                    bool(ctx.get("curriculum_knowledge")),
                    bool(ctx.get("construction_patterns") or ctx.get("construction_observations")),
                    bool(ctx.get("examples")),
                    bool(ctx.get("common_mistakes")),
                ]
                aspect_comp = sum(aspects) / 4.0
                if q["part"] == "P2" and not is_gap_case:
                    p2_cov = ctx.get("p2_statement_coverage") or {}
                    p2_ratio = (
                        sum(1 for v in p2_cov.values() if v.get("covered")) / 4.0 if p2_cov else 0.0
                    )
                else:
                    p2_ratio = None
                ctx_chars = len(ctx.get("reference_material_text") or "")
                gap_rejected = actual_status == "gap"
                if is_gap_case:
                    exp_gap = exp.get("expected_gap_code")
                    gap_correct = gap_rejected and (actual_gap == exp_gap)
                else:
                    gap_correct = False

            details.append(
                {
                    "case_id": case["case_id"],
                    "category": case["category"],
                    "is_gap_case": is_gap_case,
                    "actual_status": actual_status,
                    "actual_gap": actual_gap,
                    "topic_pack_hit": tp_hit,
                    "topic_pack_precision": round(tp_prec, 4) if tp_prec is not None else None,
                    "curriculum_precision": round(curr_prec, 4) if curr_prec is not None else None,
                    "cross_chapter_leak": round(leak, 4) if leak is not None else None,
                    "aspect_completeness": round(aspect_comp, 4),
                    "p2_coverage_ratio": round(p2_ratio, 4) if p2_ratio is not None else None,
                    "gap_rejected": gap_rejected,
                    "gap_correct": gap_correct,
                    "elapsed_ms": elapsed_ms,
                    "context_chars": ctx_chars,
                }
            )

        categories = sorted({d["category"] for d in details})
        method_reports[method_id] = {
            "kind": kind,
            "mode": mode_name,
            "overall": _aggregate_matrix_rows(details),
            "by_category": {
                cat: _aggregate_matrix_rows([d for d in details if d["category"] == cat])
                for cat in categories
            },
            "details": details,
        }

    return {
        "schema_version": CONFIG["schema_version"],
        "suite_id": suite.get("suite_id", "toan-thpt-matrix-benchmark-v1"),
        "total_cases": len(cases),
        "release_info": release["release_info"],
        "methods": {
            mid: {
                "kind": rep["kind"],
                "mode": rep["mode"],
                "overall": rep["overall"],
                "by_category": rep["by_category"],
            }
            for mid, rep in method_reports.items()
        },
        "method_details": {mid: rep["details"] for mid, rep in method_reports.items()},
    }
