"""Issue #45: synthetic provider-boundary replay, independent of Solver parsing changes."""

import asyncio
import json

import pytest

from exam_baseline.core.contracts import Completion
from exam_baseline.core.models import BankQuestion
from exam_baseline.core.text import normalized_text
from exam_baseline.draft.models import Evidence
from exam_baseline.pipeline.bootstrap import replay_providers
from exam_baseline.pipeline.orchestration.orchestrator import Orchestrator as GenericOrchestrator
from exam_baseline.thpt.orchestrator import Orchestrator
from tests.pipeline.helpers import TEXT, Scripted, payload, response
from tests.thpt.test_generation import question, request


def test_generic_reviewer_allowlist_at_actual_provider_boundary(tmp_path):
    packet = payload()
    packet.request.context.instructions = ["ALLOWED_INSTRUCTION"]
    packet.request.context.custom_requirements = ["ALLOWED_REQUIREMENT"]
    packet.request.matrix.additional_constraints = ["ALLOWED_MATRIX_CONSTRAINT"]
    packet.request.context.course_materials = ["PRIVATE_COURSE_MATERIAL"]
    packet.request.question_bank.questions.append(
        BankQuestion(
            id="private-bank",
            stem="PRIVATE_BANK_STEM",
            answer="PRIVATE_BANK_KEY",
            solution="PRIVATE_BANK_SOLUTION",
            topic_id="math",
            question_type="short_answer",
            difficulty="easy",
            metadata={"private": "PRIVATE_BANK_METADATA"},
        )
    )
    packet.evidence = [Evidence(id="e1", text="PRIVATE_EVIDENCE", role="content_support")]
    packet.user_prompt = "PRIVATE_RAW_COMPOSER_PROMPT"
    providers = replay_providers(TEXT)
    reviewer = Scripted(lambda req, _: response("reviewer", req))
    providers["reviewer"] = reviewer
    result = asyncio.run(GenericOrchestrator(providers).run(packet, tmp_path / "generic"))
    assert result.execution_status == "completed"
    assert len(reviewer.requests) == 1
    prompt = reviewer.requests[0]
    view = json.loads(prompt.user)["input"]
    assert view["instructions"] == ["ALLOWED_INSTRUCTION"]
    assert view["custom_requirements"] == ["ALLOWED_REQUIREMENT"]
    assert view["matrix"]["additional_constraints"] == ["ALLOWED_MATRIX_CONSTRAINT"]
    assert set(view) == {
        "student_view",
        "solutions",
        "solution_sha256",
        "matrix",
        "format_profile",
        "instructions",
        "custom_requirements",
        "required_visual_question_ids",
    }
    assert "PRIVATE_" not in prompt.user + prompt.system


class NativeReplay:
    """Fixed r1/r2 content and review responses; no model or gateway access."""

    name = model = "issue45-offline"
    parameters = {}

    def __init__(self, role, correction, unresolved=False, stems=None):
        self.role, self.correction, self.unresolved = role, correction, unresolved
        self.stems = stems or {}
        self.calls = []

    async def complete(self, prompt):
        data = json.loads(prompt.user)
        self.calls.append(data)
        if self.role == "composer":
            revision = 2 if data["feedback"] else 1
            questions = [
                question(s).model_dump() for s in request().slots if s.part == data["part"]
            ]
            for item in questions:
                if item["id"] == "P1-1":
                    item["stem"] = {
                        1: "Revision one: compute $1+1$.",
                        2: "Revision two: compute $1+1$.",
                    }[revision]
                item["solution"] = "PRIVATE_COMPOSER_SOLUTION"
                for statement in item["statements"]:
                    statement["solution"] = "PRIVATE_STATEMENT_SOLUTION"
                item["stem"] = self.stems.get(item["id"], item["stem"])
            result = {"questions": questions}
        elif self.role == "solver":
            assert "PRIVATE_" not in prompt.user
            student = json.dumps(data["questions"])
            assert '"answer"' not in student and '"solution"' not in student
            entries = []
            revision = 1 + (len(self.calls) > 3)
            for item in data["questions"]:
                qid = item["id"]
                answer = (
                    "A"
                    if qid.startswith("P1-")
                    else "a: true; b: true; c: true; d: true"
                    if qid.startswith("P2-")
                    else str(int(qid.split("-")[1]) + 1)
                )
                status = "solved"
                if revision == 2 and self.unresolved:
                    answer = {"P1-1": "B", "P3-1": "not numeric"}.get(qid, answer)
                    status = "ambiguous" if qid == "P1-2" else status
                entries.append(
                    dict(
                        question_id=qid,
                        answer=answer,
                        status=status,
                        reasoning="Fixed independent synthetic solve.",
                    )
                )
            result = {"entries": entries}
        elif self.role == "reviewer":
            assert data["questions"][0]["stem"] == "Revision one: compute $1+1$."
            result = dict(
                checked_ids=[s.id for s in request().slots],
                decision="needs_revision" if self.correction else "approved",
                issues=["P1-1: raise cognitive demand (r1 only)."] if self.correction else [],
            )
        else:
            result = {"drawings": []}
        return Completion(text=json.dumps(result), model=self.model)


def native_providers(correction=False, unresolved=False, stems=None):
    return {
        role: NativeReplay(role, correction, unresolved, stems)
        for role in ("composer", "illustrator", "solver", "reviewer")
    }


@pytest.mark.parametrize(
    "correction,unresolved,max_revisions",
    [
        (False, False, 2),
        (True, False, 2),
        (True, True, 2),
        (True, False, 1),
    ],
)
def test_native_revision_bound_review_and_final_handoff(
    tmp_path, correction, unresolved, max_revisions
):
    providers = native_providers(correction, unresolved)
    runner = Orchestrator(providers)
    runner.max_revisions = max_revisions
    output = tmp_path / "native"
    result = asyncio.run(runner.run(request(), output))
    revision = 2 if correction and max_revisions > 1 else 1
    covers_final = revision == 1
    expected_unresolved = ["P1-1", "P1-2", "P3-1"] if unresolved else []
    assert result["execution_status"] == "completed"
    assert result["quality_decision"] == "pending_human_review"
    assert result["human_review_required"] is True
    assert result["reviewed_revision"] == 1
    assert result["final_revision"] == result["revision"] == revision
    assert result["review_covers_final_revision"] is covers_final
    assert result["final_solver_unresolved_ids"] == expected_unresolved
    issues = ["P1-1: raise cognitive demand (r1 only)."] if correction else []
    assert result["review_issues"] == issues
    assert result["final_review_issues"] == (issues if covers_final else None)
    expected_checks = ["latex_compilation", "human_review"]
    if not covers_final:
        expected_checks.insert(0, "full_review_of_final_revision")
    assert result["checks_not_performed"] == expected_checks
    answers = json.loads((output / "dap_an_va_loi_giai.json").read_text(encoding="utf-8"))
    final_stem = f"Revision {'two' if revision == 2 else 'one'}: compute $1+1$."
    assert answers["composer"][0]["stem"] == final_stem
    assert final_stem in (output / "de_thi.tex").read_text(encoding="utf-8")
    for field in (
        "reviewed_revision",
        "final_revision",
        "review_covers_final_revision",
        "final_solver_unresolved_ids",
        "final_review_issues",
        "checks_not_performed",
    ):
        assert answers[field] == result[field]
    assert answers["solver_agreement"] == result["solver_agreement"]
    note = (output / "KIEM_TRA.txt").read_text(encoding="utf-8")
    assert f"reviewed_revision=1; final_revision={revision}" in note
    assert "final_solver_unresolved_ids=" + json.dumps(expected_unresolved) in note
    assert ("bản sửa chưa được Reviewer duyệt lại" in note) is (not covers_final)
    saved = json.loads((output / "_internal/result.json").read_text(encoding="utf-8"))
    assert saved == result
    assert (output / "_internal/revision_1/review.json").is_file()
    assert not (output / "_internal/revision_2/review.json").exists()
    assert len(providers["reviewer"].calls) == 1
    assert len(providers["composer"].calls) == len(providers["solver"].calls) == 3 * revision
    resumed = asyncio.run(runner.run(request(), output, resume=True))
    assert resumed == result and len(providers["reviewer"].calls) == 1


@pytest.mark.parametrize(
    "first,second,duplicate",
    [
        ("Synthetic $x+1$.", "Synthetic   $x+1$.", True),
        ("Synthetic $x+1$.", "Synthetic\n$x+1$.", True),
        ("Synthetic café $x+1$.", "Synthetic cafe\u0301 $x+1$.", True),
        ("Synthetic $x+1$.", "Ｓynthetic $x+1$.", True),
        ("Synthetic $x+1$.", "Synthetic $x-1$.", False),
        ("Synthetic x!", "Synthetic x", False),
        ("Synthetic x!!", "Synthetic x!", False),
        ("Synthetic x!.", "Synthetic x.", False),
        ("Synthetic x\uff01", "Synthetic x", False),
        ("Synthetic $x!$", "Synthetic $x$", False),
        ("Synthetic x!", "Synthetic x!", True),
        ("Synthetic x!", "  SYNTHETIC   x\uff01. ", True),
    ],
)
def test_native_duplicate_gate_uses_shared_normalization(tmp_path, first, second, duplicate):
    providers = native_providers(stems={"P1-1": first, "P2-1": second})
    # This test isolates duplicate detection from the Reviewer's r1 content sentinel.
    providers["reviewer"] = Scripted(
        lambda req, _: json.dumps(
            dict(checked_ids=[s.id for s in request().slots], decision="approved", issues=[])
        )
    )
    output = tmp_path / "duplicates"
    operation = Orchestrator(providers).run(request(), output)
    if duplicate:
        with pytest.raises(ValueError, match="Duplicate question stems"):
            asyncio.run(operation)
        assert not providers["reviewer"].requests
        assert not (output / "de_thi.tex").exists()
        saved = json.loads((output / "_internal/result.json").read_text(encoding="utf-8"))
        assert saved["execution_status"] == "failed" and saved["error_type"] == "ValueError"
    else:
        assert asyncio.run(operation)["execution_status"] == "completed"
        assert len(providers["reviewer"].requests) == 1
        answers = json.loads((output / "dap_an_va_loi_giai.json").read_bytes())
        delivered = {q["id"]: q["stem"] for q in answers["composer"]}
        assert delivered["P1-1"] == first and delivered["P2-1"] == second
    assert (normalized_text(first) == normalized_text(second)) is duplicate
