"""A planner may ask for a level that has curriculum coverage but no sample item."""

import subprocess
from pathlib import Path

import pytest

from exam_baseline.config import DEFAULT_RAG_CORPUS_REF
from exam_baseline.thpt.rag import bind_retrieval, default_request, retrieval_matrix
from rag_workflow import retrieve_exam_context

ROOT = Path(__file__).resolve().parents[2]


def test_planner_level_without_samples_binds_curriculum_evidence_with_warning():
    pinned = subprocess.run(
        ["git", "cat-file", "-e", f"{DEFAULT_RAG_CORPUS_REF}^{{commit}}"], cwd=ROOT
    )
    if pinned.returncode:
        pytest.skip("Fetch origin/staging/rag to run the corpus integration test")
    base = default_request()
    uncovered = {"topic": "Mũ và lôgarit", "objective": "Mũ và lôgarit — mức NB", "level": "NB"}
    request = base.model_copy(
        update={
            "slots": [
                slot.model_copy(update={**uncovered, "curriculum_unit_ids": []})
                if slot.id == "P1-6"
                else slot
                for slot in base.slots
            ]
        }
    )
    matrix = retrieval_matrix(request)

    strict = retrieve_exam_context(matrix, ref=DEFAULT_RAG_CORPUS_REF, repo=ROOT)
    assert [(gap["question_id"], gap["code"]) for gap in strict.gaps] == [
        ("P1-6", "level_not_covered")
    ]

    relaxed = retrieve_exam_context(
        {**matrix, "allow_curriculum_only": True}, ref=DEFAULT_RAG_CORPUS_REF, repo=ROOT
    )
    bound = bind_retrieval(request, relaxed)
    assert [w["code"] for w in bound.rag_evidence["P1-6"].warnings] == ["curriculum_only_for_level"]
    assert bound.slots == request.slots
