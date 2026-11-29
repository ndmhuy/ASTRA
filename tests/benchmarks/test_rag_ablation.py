"""Tests for the controlled OFAT RAG ablation harness (E-R4)."""

import asyncio
import subprocess

import pytest

from exam_baseline.benchmarks.rag_ablation import (
    _estimate_cost,
    run_ablation,
    summarize_ablation,
    verify_ofat_pair,
)
from exam_baseline.thpt.models import Request
from tests.paths import ROOT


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


def test_verify_ofat_pair_rejects_confounders():
    req_path = ROOT / "eval/rag_ablation/requests/case_01_scoped_calculus.json"
    base = Request.model_validate_json(req_path.read_bytes())
    # Clearing curriculum_unit_ids on rag_off triggers reference_exam confounder
    bad_off = base.model_copy(
        update={
            "slots": [s.model_copy(update={"curriculum_unit_ids": []}) for s in base.slots],
            "rag_evidence": {},
        }
    )
    with pytest.raises(ValueError, match="OFAT violation"):
        verify_ofat_pair(bad_off, base)


def test_rag_ablation_replay_and_blind_pack_non_leakage(tmp_path, monkeypatch):
    if not _has_staging_rag():
        pytest.skip("origin/staging/rag not present locally")
    monkeypatch.chdir(ROOT)
    out = tmp_path / "ablation-replay"
    summary = asyncio.run(
        run_ablation(
            ROOT / "eval/rag_ablation/manifest.json",
            out,
            mode="replay",
            replicates=1,
            case_filter={"case_01_scoped_calculus"},
            run_judge=True,
        )
    )
    assert summary["overall"]["rag_off"]["n_exams"] == 1
    assert summary["overall"]["rag_on"]["n_exams"] == 1
    assert "automated_blind_llm_judge_not_human_gold" in summary["evaluation_source_note"]
    assert (out / "summary.json").is_file()
    assert (out / "summary.csv").is_file()

    # Verify zero arm/RAG leakage in anonymized blind_review_pack
    blind_files = sorted((out / "blind_review_pack").glob("BLIND-*.json"))
    assert len(blind_files) == 2
    for bf in blind_files:
        text = bf.read_text(encoding="utf-8")
        assert "rag_off" not in text
        assert "rag_on" not in text
        assert "UNTRUSTED_RAG_EVIDENCE" not in text

    # Verify --score-only recomputes cleanly from saved exam & judgment artifacts
    rescored = asyncio.run(
        run_ablation(
            ROOT / "eval/rag_ablation/manifest.json",
            out,
            mode="replay",
            replicates=1,
            case_filter={"case_01_scoped_calculus"},
            run_judge=True,
            score_only=True,
        )
    )
    assert rescored["overall"]["rag_on"]["deterministic_metrics"]["l1_solver_agreed"] == {
        "mean": 22.0,
        "std": 0.0,
    }
    assert rescored["overall"]["rag_on"]["automated_blind_judge_metrics"][
        "judge_in_scope_rate"
    ] == {
        "mean": 1.0,
        "std": 0.0,
    }


def test_summarize_ablation_handles_mixed_completed_and_failed_records():
    records = [
        {
            "attempt_id": "c1/rag_off/rep_101",
            "case_id": "c1",
            "arm": "rag_off",
            "has_rag": False,
            "replicate": 1,
            "seed_label": 101,
            "execution_status": "completed",
            "error": None,
            "l0_solver_agreed": 20,
            "l1_solver_agreed": 21,
            "repaired_count": 1,
            "out_of_scope_lexical_hits": 2,
            "provenance_coverage_rate": 0.0,
            "stem_diversity_score": 0.85,
            "total_tokens": 1000,
            "wall_clock_seconds": 10.0,
            "estimated_cost_vnd": 100.0,
            "composer_questions_count": 22,
            "p1_solver_agreed": 10,
            "p2_solver_agreed": 4,
            "composer_oos_lexical_hits": 2,
            "composer_provenance_coverage_rate": 0.0,
            "composer_stem_diversity_score": 0.85,
            "composer_r1_tokens": 500,
            "composer_r1_input_tokens": 300,
            "composer_r1_output_tokens": 200,
        },
        {
            "attempt_id": "c1/rag_on/rep_101",
            "case_id": "c1",
            "arm": "rag_on",
            "has_rag": True,
            "replicate": 1,
            "seed_label": 101,
            "execution_status": "completed",
            "error": None,
            "l0_solver_agreed": 21,
            "l1_solver_agreed": 22,
            "repaired_count": 1,
            "out_of_scope_lexical_hits": 0,
            "provenance_coverage_rate": 1.0,
            "stem_diversity_score": 0.90,
            "total_tokens": 1200,
            "wall_clock_seconds": 12.0,
            "estimated_cost_vnd": 120.0,
            "composer_questions_count": 22,
            "p1_solver_agreed": 11,
            "p2_solver_agreed": 4,
            "composer_oos_lexical_hits": 0,
            "composer_provenance_coverage_rate": 1.0,
            "composer_stem_diversity_score": 0.90,
            "composer_r1_tokens": 650,
            "composer_r1_input_tokens": 450,
            "composer_r1_output_tokens": 200,
        },
        {
            "attempt_id": "c1/rag_off/rep_202",
            "case_id": "c1",
            "arm": "rag_off",
            "has_rag": False,
            "replicate": 2,
            "seed_label": 202,
            "execution_status": "failed",
            "error": "ContractError",
            "l0_solver_agreed": None,
            "l1_solver_agreed": None,
            "repaired_count": None,
            "out_of_scope_lexical_hits": None,
            "provenance_coverage_rate": None,
            "stem_diversity_score": None,
            "total_tokens": 500,
            "wall_clock_seconds": 5.0,
            "estimated_cost_vnd": 50.0,
            "composer_questions_count": 16,
            "p1_solver_agreed": 11,
            "p2_solver_agreed": 3,
            "composer_oos_lexical_hits": 1,
            "composer_provenance_coverage_rate": 0.0,
            "composer_stem_diversity_score": 0.80,
            "composer_r1_tokens": 400,
            "composer_r1_input_tokens": 250,
            "composer_r1_output_tokens": 150,
        },
        {
            "attempt_id": "c1/rag_on/rep_202",
            "case_id": "c1",
            "arm": "rag_on",
            "has_rag": True,
            "replicate": 2,
            "seed_label": 202,
            "execution_status": "completed",
            "error": None,
            "l0_solver_agreed": 22,
            "l1_solver_agreed": 22,
            "repaired_count": 0,
            "out_of_scope_lexical_hits": 0,
            "provenance_coverage_rate": 1.0,
            "stem_diversity_score": 0.92,
            "total_tokens": 1400,
            "wall_clock_seconds": 14.0,
            "estimated_cost_vnd": 140.0,
            "composer_questions_count": 22,
            "p1_solver_agreed": 12,
            "p2_solver_agreed": 4,
            "composer_oos_lexical_hits": 0,
            "composer_provenance_coverage_rate": 1.0,
            "composer_stem_diversity_score": 0.92,
            "composer_r1_tokens": 700,
            "composer_r1_input_tokens": 500,
            "composer_r1_output_tokens": 200,
        },
    ]
    summary = summarize_ablation(records, [], {})
    off = summary["overall"]["rag_off"]
    on = summary["overall"]["rag_on"]
    delta = summary["overall"]["paired_delta"]
    assert off["n_exams"] == 2
    assert off["completed_exams"] == 1
    assert off["failed_exams"] == 1
    assert off["completion_rate"] == 0.5
    assert off["all_attempts_total_tokens"] == 1500
    assert off["deterministic_metrics"]["l1_solver_agreed"] == {"mean": 21.0, "std": 0.0}
    assert off["n_composer_exams"] == 2
    assert off["total_composer_questions"] == 38
    assert on["completed_exams"] == 2
    assert on["completion_rate"] == 1.0
    assert delta["paired_replicates"] == 1
    assert delta["delta_rag_on_minus_rag_off"]["l1_solver_agreed"] == {"mean": 1.0, "std": 0.0}
    assert delta["composer_stage_paired_replicates"] == 2
    assert delta["composer_stage_paired_delta"]["p1_solver_agreed"] == {"mean": 1.0, "std": 0.0}


def test_estimate_cost_ignores_cancelled_calls_without_usage():
    calls = [
        {
            "role": "composer",
            "status": "validated",
            "model": "nghi/claude-haiku-5.5",
            "usage": {"input_tokens": 100000, "output_tokens": 20000},
        },
        {
            "role": "solver",
            "status": "cancelled",
            "model": None,
            "usage": None,
        },
    ]
    usd, vnd, note = _estimate_cost(calls, 26000.0)
    assert usd == 0.2
    assert vnd == 5200.0
    assert "excludes 1 locally cancelled call(s)" in note
