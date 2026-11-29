"""Issue #43: synthetic native THPT correction, blindness and review evidence."""

import asyncio
import json
import sys

import pytest

from exam_baseline.core.contracts import Completion
from exam_baseline.thpt import cli
from exam_baseline.thpt.agents import SectionSolverAgent, SolverAgent
from exam_baseline.thpt.orchestrator import Orchestrator, _parse_p2_booleans, compare_answer
from exam_baseline.thpt.rendering import student_view
from exam_baseline.thpt.runtime import ContractError, RecordingProvider
from tests.paths import ROOT
from tests.thpt.test_generation import Scripted, question, request


def entries(questions):
    return [
        dict(
            question_id=q["id"],
            answer=(
                "A"
                if q["id"].startswith("P1-")
                else "true true true true"
                if q["id"].startswith("P2-")
                else str(int(q["id"].split("-")[1]) + 1)
            ),
            reasoning="Independent synthetic reasoning.",
            status="solved",
        )
        for q in questions
    ]


@pytest.mark.parametrize(
    "answer",
    [
        "a: true; b: false; c: true; c: false",
        "a: true; b: false; c: true; d: false; a: true",
        "a: false; a: true; b: false; c: true; d: false",
        "a: true; b: false; c: true; e: false",
        "a: true; b: false; c: true; d: false; e: true",
        "a: true; b: false; c: true; d: unknown; false",
        "a: true; b: false; c: true; d: false; true",
        "a: true; b: false; c: true",
        "true false true",
        "true false true false true",
        "a: true; false; true; false",
        "a: true; b: false; c: true; d: false; d: unknown",
    ],
)
def test_invalid_p2_labels_are_unresolved(answer):
    assert _parse_p2_booleans(answer) is None
    q = question(request().slots[12]).model_dump()
    assert compare_answer(q, dict(status="solved", answer=answer)) == ("needs_recheck", None)


@pytest.mark.parametrize(
    "answer",
    [
        "d: false; b: false; a: true; c: true",
        "a) Đúng; b) Sai; c) Đúng; d) Sai",
        "true false true false",
        "[true, false, true, false]",
        "Đ S Đ S",
    ],
)
def test_valid_p2_labels_and_bare_booleans(answer):
    assert _parse_p2_booleans(answer) == [True, False, True, False]


@pytest.mark.parametrize("count", [4, 22])
@pytest.mark.parametrize("fault", ["missing", "unknown", "duplicate", "reordered"])
@pytest.mark.parametrize("repairs", [False, True])
def test_ids_use_one_contract_correction(tmp_path, count, fault, repairs):
    class Provider:
        calls = []

        async def complete(self, prompt):
            data = json.loads(prompt.user)
            self.calls.append(data)
            response = entries(data["questions"])
            if not (repairs and "contract_feedback" in data):
                if fault == "missing":
                    response.pop()
                elif fault == "unknown":
                    response[0]["question_id"] = "P1-99"
                elif fault == "duplicate":
                    response[0]["question_id"] = response[1]["question_id"]
                else:
                    response[0], response[1] = response[1], response[0]
            return Completion(text=json.dumps(dict(entries=response)), model="offline")

    provider, calls = Provider(), []
    tracer = RecordingProvider(provider, "solver", 1, calls, tmp_path)
    questions = student_view([question(s) for s in request().slots[:count]])
    agent = SectionSolverAgent() if count == 4 else SolverAgent()
    run = agent.run(tracer, dict(questions=questions))
    if repairs:
        result, _ = asyncio.run(run)
        assert [e.question_id for e in result.entries] == [q["id"] for q in questions]
    else:
        with pytest.raises(ContractError) as error:
            asyncio.run(run)
        assert error.value.stage == "solver"
        assert error.value.fields
    assert [c["status"] for c in calls] == [
        "invalid_contract",
        "validated" if repairs else "invalid_contract",
    ]
    assert len(provider.calls) == 2
    assert provider.calls[1]["contract_feedback"]["fields"] == calls[0]["fields"]


def test_scripted_happy_path_has_answers_for_all_parts():
    questions = [question(s) for s in request().slots]
    provider = Scripted("solver", False)
    result, _ = asyncio.run(SolverAgent().run(provider, dict(questions=student_view(questions))))
    assert all(
        compare_answer(q.model_dump(), e.model_dump()) == ("matched", None)
        for q, e in zip(questions, result.entries, strict=True)
    )


@pytest.mark.parametrize("repairs", [False, True])
def test_single_question_binding_uses_same_correction_bound(repairs):
    class Solver(Scripted):
        async def complete(self, prompt):
            completion = await super().complete(prompt)
            response = json.loads(completion.text)
            if not (repairs and "contract_feedback" in self.calls[-1]):
                response["entries"][0]["question_id"] = "P1-99"
            return Completion(text=json.dumps(response), model=self.model)

    provider = Solver("solver", False)
    data = dict(questions=student_view([question(request().slots[0])]))
    if repairs:
        result, _ = asyncio.run(SolverAgent().run(provider, data))
        assert result.entries[0].question_id == "P1-1"
    else:
        with pytest.raises(ContractError):
            asyncio.run(SolverAgent().run(provider, data))
    assert len(provider.calls) == 2


def test_format_correction_does_not_relax_id_validation():
    class Solver(Scripted):
        async def complete(self, prompt):
            completion = await super().complete(prompt)
            response = json.loads(completion.text)
            response["entries"][0]["answer"] = "a: true; b: true; c: true; c: true"
            if "contract_feedback" in self.calls[-1]:
                response["entries"][0]["question_id"] = "P2-99"
            return Completion(text=json.dumps(response), model=self.model)

    provider = Solver("solver", False)
    data = dict(questions=student_view([question(request().slots[12])]))
    with pytest.raises(ContractError, match="bounded correction") as error:
        asyncio.run(SolverAgent().run(provider, data))
    assert "exactly once in order" in error.value.fields[0]["message"]
    assert len(provider.calls) == 2


@pytest.mark.parametrize("mode", ["repaired", "unresolved", "content", "mismatch", "ambiguous"])
def test_native_workflow_preserves_review_budget_and_blindness(tmp_path, mode):
    class Solver(Scripted):
        async def complete(self, prompt):
            data = json.loads(prompt.user)
            self.calls.append(data)
            assert data["questions"] == student_view(
                [
                    question(s)
                    for s in request().slots
                    if s.id in {q["id"] for q in data["questions"]}
                ]
            )
            assert "Cộng trực tiếp" not in prompt.user
            response = entries(data["questions"])
            for entry in response:
                if entry["question_id"] == "P2-1":
                    if mode == "ambiguous":
                        entry.update(status="ambiguous", answer="Not determined")
                    elif mode == "mismatch":
                        entry["answer"] = "false true true true"
                    elif not (mode == "repaired" and "contract_feedback" in data):
                        entry["answer"] = "a: true; b: true; c: true; c: true"
            return Completion(text=json.dumps(dict(entries=response)), model=self.model)

    class Reviewer(Scripted):
        async def complete(self, prompt):
            data = json.loads(prompt.user)
            self.calls.append(data)
            by_id = {e["question_id"]: e for e in data["solver"]["entries"]}
            if mode in {"unresolved", "content"}:
                assert by_id["P2-1"] == dict(question_id="P2-1", status="unparsed")
            else:
                assert by_id["P2-1"]["status"] == ("ambiguous" if mode == "ambiguous" else "solved")
            assert by_id["P2-2"]["answer"] == "true true true true"
            issues = ["P2-1: A substantive condition is missing."] if mode == "content" else []
            return Completion(
                text=json.dumps(
                    dict(
                        checked_ids=[s.id for s in request().slots],
                        decision="needs_revision" if issues else "approved",
                        issues=issues,
                    )
                ),
                model=self.model,
            )

    pool = {role: Scripted(role, False) for role in ("composer", "illustrator")}
    pool.update(solver=Solver("solver", False), reviewer=Reviewer("reviewer", False))
    out = tmp_path / "paper"
    report = asyncio.run(Orchestrator(pool).run(request(), out))
    revised = mode in {"content", "mismatch", "ambiguous"}
    assert report["revision"] == (2 if revised else 1)
    assert report["quality_decision"] == "pending_human_review"
    assert report["reviewer_feedback_sent"] is revised
    assert len(pool["reviewer"].calls) == 1
    assert len(pool["composer"].calls) == (6 if revised else 3)
    per_revision = 3 if mode in {"mismatch", "ambiguous"} else 4
    assert len(pool["solver"].calls) == per_revision * (2 if revised else 1)
    agreement = report["solver_agreement"]
    assert agreement["agreed_count"] == (22 if mode == "repaired" else 21)
    assert agreement["unparsed"] == (
        ["P2-1"] if mode in {"unresolved", "content", "ambiguous"} else []
    )
    assert agreement["mismatched_count"] == (1 if mode == "mismatch" else 0)
    if mode in {"unresolved", "content"}:
        assert agreement["unresolved"] == [dict(question_id="P2-1", reason="answer_format")]
        handoff = json.loads((out / "dap_an_va_loi_giai.json").read_bytes())
        assert handoff["solver_agreement"] == agreement
        assert handoff["independent_solver"]["entries"][12]["answer"].endswith("c: true")
    solver_calls = [c for c in report["calls"] if c["role"] == "solver"]
    assert len(solver_calls) == len(pool["solver"].calls)
    assert sum(c["status"] == "invalid_contract" for c in solver_calls) == (
        (2 if revised else 1) if per_revision == 4 else 0
    )
    assert all(c["status"] in {"invalid_contract", "validated"} for c in solver_calls)


def test_exhausted_id_correction_stops_before_review_or_handoff(tmp_path):
    class Solver(Scripted):
        async def complete(self, prompt):
            completion = await super().complete(prompt)
            data = json.loads(prompt.user)
            response = json.loads(completion.text)
            if data["questions"][0]["id"] == "P1-1":
                response["entries"][0]["question_id"] = "P1-99"
            return Completion(text=json.dumps(response), model=self.model)

    pool = {role: Scripted(role, False) for role in ("composer", "illustrator", "reviewer")}
    pool["solver"] = Solver("solver", False)
    out = tmp_path / "rejected"
    with pytest.raises(ContractError):
        asyncio.run(Orchestrator(pool).run(request(), out))
    assert len([c for c in pool["solver"].calls if c["questions"][0]["id"] == "P1-1"]) == 2
    assert pool["reviewer"].calls == []
    assert not (out / "dap_an_va_loi_giai.json").exists()
    assert not (out / "de_thi.tex").exists()
    report = json.loads((out / "_internal/result.json").read_bytes())
    assert report["execution_status"] == "failed"
    assert report["error"]["stage"] == "solver"
    assert report["error"]["code"] == "invalid_contract"
    assert "exactly once in order" in report["error"]["fields"][0]["message"]


def test_final_coverage_gate_still_rejects_unbound_results(tmp_path, monkeypatch):
    original_run = SectionSolverAgent.run

    async def unbound_result(self, provider, data):
        result, completion = await original_run(self, provider, data)
        result.entries[0].question_id = "P1-99"
        return result, completion

    monkeypatch.setattr(SectionSolverAgent, "run", unbound_result)
    pool = {role: Scripted(role, False) for role in ("composer", "solver", "reviewer")}
    out = tmp_path / "unbound"
    with pytest.raises(ValueError, match="matrix order"):
        asyncio.run(Orchestrator(pool).run(request(), out))
    assert pool["reviewer"].calls == []
    assert not (out / "dap_an_va_loi_giai.json").exists()


def test_unparseable_p1_p3_remain_unresolved_without_content_revision(tmp_path):
    class Solver(Scripted):
        async def complete(self, prompt):
            completion = await super().complete(prompt)
            response = json.loads(completion.text)
            for entry in response["entries"]:
                if entry["question_id"] in {"P1-1", "P3-1"}:
                    entry["answer"] = "Cannot represent the result"
            return Completion(text=json.dumps(response), model=self.model)

    pool = {role: Scripted(role, False) for role in ("composer", "reviewer")}
    pool["solver"] = Solver("solver", False)
    out = tmp_path / "format-only"
    report = asyncio.run(Orchestrator(pool).run(request(), out))
    unresolved = [dict(question_id=qid, reason="answer_format") for qid in ("P1-1", "P3-1")]
    assert report["solver_agreement"]["unresolved"] == unresolved
    assert report["solver_agreement"]["mismatched"] == []
    assert report["revision"] == 1 and not report["reviewer_feedback_sent"]
    assert len(pool["reviewer"].calls) == 1 and len(pool["solver"].calls) == 3
    projected = {e["question_id"]: e for e in pool["reviewer"].calls[0]["solver"]["entries"]}
    for qid in ("P1-1", "P3-1"):
        assert projected[qid] == dict(question_id=qid, status="unparsed")
    handoff = json.loads((out / "dap_an_va_loi_giai.json").read_bytes())
    assert handoff["status"] == "pending_human_review"
    assert handoff["solver_agreement"]["unresolved"] == unresolved


def test_offline_cli_entry_point(tmp_path, monkeypatch, capsys):
    pool = {role: Scripted(role, False) for role in ("composer", "solver", "reviewer")}

    class Fixture:
        name = model = "p1-solver-offline-cli"
        parameters = {}

        async def complete(self, prompt):
            data = json.loads(prompt.user)
            role = "composer" if "slots" in data else "reviewer" if "matrix" in data else "solver"
            return await pool[role].complete(prompt)

    class OfflineSettings:
        provider = "chat_completions"

        def for_agent_generation(self):
            return self

    monkeypatch.setattr(cli, "Settings", OfflineSettings)
    monkeypatch.setattr(cli, "ChatCompletionsProvider", lambda *args: Fixture())
    out = tmp_path / "cli-paper"
    monkeypatch.setattr(
        sys,
        "argv",
        ["exam-thpt", "--request", str(ROOT / "examples/thpt/request.json"), "--output", str(out)],
    )
    assert cli.main() == 0
    report = json.loads(capsys.readouterr().out)
    assert report["solver_agreement"]["agreed_count"] == 22
    assert report["quality_decision"] == "pending_human_review"
    assert len(pool["reviewer"].calls) == 1
    assert (out / "de_thi.tex").is_file()
