"""Observe targeted repair, rollback, report durability and blind Solver boundaries."""

import asyncio
import json

import pytest
from pydantic import ValidationError

from exam_baseline.core.contracts import Completion, ProviderError
from exam_baseline.thpt.models import QuestionRepair, Slot
from exam_baseline.thpt.orchestrator import Orchestrator
from tests.thpt.test_generation import p2_solve_fixture, question, request


class RepairFixture:
    name = model = "synthetic-repair-fixture"
    parameters = {}

    def __init__(self, role, *, failure=False, still_wrong=False, positive_only=False):
        self.role, self.failure, self.still_wrong = role, failure, still_wrong
        self.positive_only = positive_only
        self.calls = []

    async def complete(self, prompt):
        data = json.loads(prompt.user)
        self.calls.append(data)
        if self.role == "composer":
            if data.get("feedback") and self.failure:
                raise ProviderError(
                    "provider_bad_request", "Synthetic repair rejection", http_status=400
                )
            values = [question(Slot.model_validate(slot)).model_dump() for slot in data["slots"]]
            for item in values:
                if (
                    item["id"] == "P1-1"
                    and not self.positive_only
                    and (not data.get("feedback") or self.still_wrong)
                ):
                    item["answer"] = "B"
            response = {"questions": values}
        elif self.role == "solver":
            assert all("answer" not in q and "solution" not in q for q in data["questions"])
            assert all(
                isinstance(statement, str)
                for q in data["questions"]
                for statement in q["statements"]
            )
            response = {
                "entries": [
                    p2_solve_fixture(q["id"])
                    if q["id"].startswith("P2-")
                    else dict(
                        question_id=q["id"],
                        status="solved",
                        calculation=dict(expression=f"{int(q['id'].split('-')[1])}+1")
                        if q["id"].startswith("P3-")
                        else None,
                        reasoning="Independent fixture computation.",
                        answer="a: Đúng; b: Đúng; c: Đúng; d: Đúng"
                        if q["id"].startswith("P2")
                        else str(int(q["id"].split("-")[1]) + 1)
                        if q["id"].startswith("P3")
                        else "A",
                    )
                    for q in data["questions"]
                ]
            }
        elif self.role == "reviewer":
            response = dict(
                checked_ids=[s.id for s in request().slots],
                decision="needs_revision" if self.positive_only else "approved",
                issues=["P1-2 is correct; no actionable item defect."]
                if self.positive_only
                else [],
            )
            if not self.positive_only:
                response.update(
                    decision="needs_revision",
                    issues=["P1-1 Writer key needs repair."],
                    question_issues=[
                        dict(
                            question_id="P1-1",
                            kind="answer",
                            target="composer",
                            message="Recompute the Writer key from the question.",
                        )
                    ],
                )
        else:
            response = {"drawings": []}
        return Completion(text=json.dumps(response), model=self.model)


def pool(**kwargs):
    return {
        role: RepairFixture(role, **kwargs)
        for role in ("composer", "solver", "reviewer", "illustrator")
    }


@pytest.mark.parametrize("parallel", [1, 3])
def test_only_flagged_question_is_repaired_and_report_survives_resume(tmp_path, parallel):
    providers = pool()
    payload = request().model_copy(update={"composer_concurrency": parallel})
    output = tmp_path / "exam"
    report = asyncio.run(Orchestrator(providers).run(payload, output))
    (entry,) = report["question_repairs"]["questions"]
    assert (entry["question_id"], entry["status"], entry["before_check"], entry["after_check"]) == (
        "P1-1",
        "changed_matched",
        "mismatched",
        "matched",
    )
    assert entry["before"]["answer"] == "B" and entry["after"]["answer"] == "A"
    assert entry["changed_fields"] == ["answer"]
    with pytest.raises(ValidationError, match="same question"):
        QuestionRepair.model_validate({**entry, "question_id": "P1-2"})
    assert len(providers["composer"].calls) == len(providers["solver"].calls) == 4
    assert len(providers["reviewer"].calls) == 1
    assert [s["id"] for s in providers["composer"].calls[-1]["slots"]] == ["P1-1"]
    assert [q["id"] for q in providers["solver"].calls[-1]["questions"]] == ["P1-1"]
    answers = json.loads((output / "dap_an_va_loi_giai.json").read_bytes())
    original = {
        q["id"]: q
        for part in ("P1", "P2", "P3")
        for q in json.loads((output / f"_internal/revision_1/{part}.json").read_bytes())[
            "questions"
        ]
    }
    assert all(q == original[q["id"]] for q in answers["composer"] if q["id"] != "P1-1")
    assert "P1-1" in (output / "bao_cao_sua_cau.md").read_text("utf-8")
    counts = [len(p.calls) for p in providers.values()]
    resumed = asyncio.run(Orchestrator(providers).run(payload, output, resume=True))
    assert resumed["question_repairs"] == report["question_repairs"]
    assert counts == [len(p.calls) for p in providers.values()]


@pytest.mark.parametrize("failure", [False, True])
def test_unresolved_or_rejected_repair_is_bounded_and_keeps_evidence(tmp_path, failure):
    providers = pool(failure=failure, still_wrong=not failure)
    report = asyncio.run(Orchestrator(providers).run(request(), tmp_path / "exam"))
    (entry,) = report["question_repairs"]["questions"]
    assert entry["status"] == "needs_review" and entry["after_check"] == "mismatched"
    assert entry["after"]["answer"] == "B"
    assert len(providers["composer"].calls) == 4
    assert entry["failure"] == ("provider_bad_request" if failure else None)
    assert report["human_review_required"]


def test_positive_id_mention_without_bound_defect_does_not_trigger_repair(tmp_path):
    providers = pool(positive_only=True)
    report = asyncio.run(Orchestrator(providers).run(request(), tmp_path / "exam"))
    assert report["question_repairs"]["questions"] == []
    assert not report["reviewer_feedback_sent"]
    assert len(providers["composer"].calls) == 3


def test_structured_content_defect_stays_flagged_even_when_answers_match(tmp_path):
    providers = pool(positive_only=True)

    async def review(prompt):
        return Completion(
            json.dumps(
                dict(
                    checked_ids=[s.id for s in request().slots],
                    decision="needs_revision",
                    issues=["P1-2 assesses a different topic."],
                    question_issues=[
                        dict(
                            question_id="P1-2",
                            kind="scope",
                            message="Wrong topic.",
                            target="composer",
                        )
                    ],
                )
            ),
            "synthetic-repair-fixture",
        )

    providers["reviewer"].complete = review
    report = asyncio.run(Orchestrator(providers).run(request(), tmp_path / "exam"))
    (entry,) = report["question_repairs"]["questions"]
    assert entry["question_id"] == "P1-2"
    assert entry["before_check"] == entry["after_check"] == "matched"
    assert entry["status"] == "needs_review" and entry["reason"] == "Wrong topic."
    assert [s["id"] for s in providers["composer"].calls[-1]["slots"]] == ["P1-2"]


def test_wrong_repair_id_rolls_back_question_and_independent_solve(tmp_path):
    providers = pool()
    compose = providers["composer"].complete

    async def wrong_id(prompt):
        response = await compose(prompt)
        if json.loads(prompt.user).get("feedback"):
            data = json.loads(response.text)
            data["questions"][0]["id"] = "P1-2"
            return Completion(json.dumps(data), response.model)
        return response

    providers["composer"].complete = wrong_id
    report = asyncio.run(Orchestrator(providers).run(request(), tmp_path / "exam"))
    (entry,) = report["question_repairs"]["questions"]
    assert entry["before"] == entry["after"]
    assert entry["before_solver"] == entry["after_solver"]
    assert entry["status"] == "needs_review" and "IDs" in entry["failure"]
    assert len(providers["solver"].calls) == 3


def test_pause_after_repair_response_resumes_without_rewriting_again(tmp_path):
    from exam_baseline.core.checkpoints import GenerationPaused, atomic_json

    providers = pool()
    paused = False

    def commit(path, data):
        nonlocal paused
        atomic_json(path, data)
        if data.get("stage") == "composer" and data.get("revision") == 2:
            paused = True

    def control():
        if paused:
            raise GenerationPaused

    output = tmp_path / "exam"
    with pytest.raises(GenerationPaused):
        asyncio.run(
            Orchestrator(
                providers,
                check_control=control,
                checkpoint_writer=commit,
            ).run(request(), output)
        )
    assert len(providers["composer"].calls) == 4
    report = asyncio.run(Orchestrator(providers).run(request(), output, resume=True))
    assert report["question_repairs"]["questions"][0]["status"] == "changed_matched"
    assert len(providers["composer"].calls) == 4
    assert len(providers["reviewer"].calls) == 1
    assert len(providers["solver"].calls) == 4
