"""Offline G1 regression evidence for ambiguous native THPT P2 answers."""

import asyncio
import json

import pytest

from exam_baseline.core.contracts import Completion
from exam_baseline.thpt.orchestrator import Orchestrator, _parse_p2_booleans, compare_answer
from tests.thpt.test_generation import Scripted, request


@pytest.mark.parametrize(
    "answer",
    [
        "a: true; b: false; c: true; c: false",
        "a: true; b: false; c: true; d: false; d: true",
        "a: true; b: false; c: true; extra: false",
        "a: true; b: false; c: true",
        "a: true; false; true; false",
        "a: true; b: false; c: true; e: false",
        "a: true; b: false; c: true; d: false; explanation",
        "explanation: true false true false",
        "true false true false extra",
        "truefalse true false",
        "true false true false true",
    ],
)
def test_malformed_or_duplicate_labels_are_not_reinterpreted_positionally(answer):
    assert _parse_p2_booleans(answer) is None


def test_exact_labeled_booleans_allow_reordered_unique_labels():
    assert _parse_p2_booleans("d: false; b: false; a: true; c: true") == [
        True,
        False,
        True,
        False,
    ]


@pytest.mark.parametrize(
    "answer",
    [
        "true false true false",
        " TRUE, FALSE, TRUE, FALSE. ",
        "a: Đúng; b: Sai; c: Đúng; d: Sai",
        "a) dung\nb) sai\nc) dung\nd) sai;",
        "Đ S Đ S",
        "d s d s",
    ],
)
def test_exact_booleans_remain_supported_positive_controls(answer):
    assert _parse_p2_booleans(answer) == [True, False, True, False]


@pytest.mark.parametrize("last", [True, False])
def test_incomplete_labels_require_recheck_instead_of_a_match_or_mismatch(last):
    question = {
        "id": "P2-1",
        "statements": [{"answer": flag} for flag in [True, False, True, last]],
    }
    entry = {"status": "solved", "answer": "a: true; b: false; c: true; c: false"}
    assert compare_answer(question, entry) == ("needs_recheck", None)


def test_generation_report_keeps_malformed_p2_answer_unresolved(tmp_path):
    class Solver(Scripted):
        async def complete(self, prompt):
            completion = await super().complete(prompt)
            response = json.loads(completion.text)
            for entry in response["entries"]:
                qid = entry["question_id"]
                if qid.startswith("P2-"):
                    entry["answer"] = (
                        "a: true; b: true; c: true; c: true"
                        if qid == "P2-1"
                        else "true true true true"
                    )
                elif qid.startswith("P3-"):
                    entry["answer"] = str(int(qid.split("-")[1]) + 1)
            return Completion(text=json.dumps(response), model=completion.model)

    pool = {role: Scripted(role, False) for role in ("composer", "illustrator", "reviewer")}
    pool["solver"] = Solver("solver", False)
    report = asyncio.run(Orchestrator(pool).run(request(), tmp_path / "paper"))
    assert report["solver_agreement"]["unparsed"] == ["P2-1"]
    assert report["solver_agreement"]["agreed_count"] == 21
    assert report["solver_agreement"]["mismatched_count"] == 0
    assert report["human_review_required"] is True
