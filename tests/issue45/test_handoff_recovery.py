"""Issue #45 controls for resolved conflicts and a paused correction handoff."""

import asyncio
import json

import pytest

from exam_baseline.core.checkpoints import GenerationPaused
from exam_baseline.core.contracts import Completion
from exam_baseline.thpt.orchestrator import Orchestrator
from tests.issue45.test_reviewer import NativeReplay, native_providers
from tests.thpt.test_generation import request


class FirstRevisionConflict(NativeReplay):
    def __init__(self, kind):
        super().__init__("solver", correction=True)
        self.kind = kind

    async def complete(self, prompt):
        completion = await super().complete(prompt)
        data = json.loads(completion.text)
        if len(self.calls) <= 3:
            for entry in data["entries"]:
                if entry["question_id"] == "P1-1":
                    if self.kind in {"ambiguous", "unsolvable"}:
                        entry["status"] = self.kind
                    else:
                        entry["answer"] = "B" if self.kind == "mismatched" else "not a letter"
        return Completion(text=json.dumps(data), model=self.model)


@pytest.mark.parametrize("kind", ["mismatched", "ambiguous", "unsolvable", "unparsed"])
@pytest.mark.parametrize("max_revisions", [1, 2])
def test_final_unresolved_ids_use_final_solve_without_erasing_r1(tmp_path, kind, max_revisions):
    providers = native_providers(correction=True)
    providers["solver"] = FirstRevisionConflict(kind)
    runner = Orchestrator(providers)
    runner.max_revisions = max_revisions
    output = tmp_path / "conflict"
    result = asyncio.run(runner.run(request(), output))
    r1_review = json.loads((output / "_internal/revision_1/review.json").read_bytes())
    r1_solver = json.loads((output / "_internal/revision_1/solver.json").read_bytes())
    assert r1_solver["entries"][0]["answer"] != "A" or kind in {"ambiguous", "unsolvable"}
    assert r1_review["decision"] == "needs_revision"
    assert r1_review["issues"][0] == "P1-1: raise cognitive demand (r1 only)."
    assert result["review_issues"] == r1_review["issues"]
    assert result["reviewed_revision"] == 1
    assert result["final_revision"] == max_revisions
    assert result["final_solver_unresolved_ids"] == (["P1-1"] if max_revisions == 1 else [])
    assert result["final_review_issues"] == (r1_review["issues"] if max_revisions == 1 else None)
    agreement = result["solver_agreement"]
    assert agreement["mismatched_count"] == (max_revisions == 1 and kind == "mismatched")
    assert agreement["unparsed"] == (
        ["P1-1"] if max_revisions == 1 and kind != "mismatched" else []
    )
    assert result["quality_decision"] == "pending_human_review"
    assert len(providers["reviewer"].calls) == 1
    assert len(providers["solver"].calls) == 3 * max_revisions


def test_paused_correction_reuses_r1_review_and_binds_final_metadata(tmp_path):
    providers = native_providers(correction=True)
    packet = request().model_copy(update={"composer_concurrency": 1})
    output = tmp_path / "paused"

    def pause_before_correction(role, part, revision):
        if revision == 2:
            raise GenerationPaused("Synthetic pause before correction")

    with pytest.raises(GenerationPaused, match="Synthetic pause"):
        asyncio.run(
            Orchestrator(providers, on_progress=pause_before_correction).run(packet, output)
        )
    paused = json.loads((output / "_internal/result.json").read_bytes())
    assert paused["execution_status"] == "paused" and paused["reviewed_revision"] == 1
    assert "final_revision" not in paused
    assert not (output / "de_thi.tex").exists()
    review_path = output / "_internal/revision_1/review.json"
    review_bytes = review_path.read_bytes()
    result = asyncio.run(Orchestrator(providers).run(packet, output, resume=True))
    answers = json.loads((output / "dap_an_va_loi_giai.json").read_bytes())
    assert result["execution_status"] == "completed"
    assert result["reviewed_revision"] == answers["reviewed_revision"] == 1
    assert result["final_revision"] == answers["final_revision"] == 2
    assert result["review_covers_final_revision"] is False
    assert result["review_issues"] == json.loads(review_bytes)["issues"]
    assert result["final_review_issues"] is answers["final_review_issues"] is None
    assert result["final_solver_unresolved_ids"] == answers["final_solver_unresolved_ids"] == []
    assert "full_review_of_final_revision" in result["checks_not_performed"]
    assert review_path.read_bytes() == review_bytes
    assert not (output / "_internal/revision_2/review.json").exists()
    assert len(providers["reviewer"].calls) == 1
    assert len(providers["composer"].calls) == len(providers["solver"].calls) == 6
