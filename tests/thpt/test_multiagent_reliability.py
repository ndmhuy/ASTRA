"""Regression tests for MultiAgents reliability across Illustrator, Composer, Solver, and syntax."""

import asyncio
import json
from fractions import Fraction

import pytest
from pydantic import ValidationError

from exam_baseline.core.contracts import Completion
from exam_baseline.core.numerics import Calculation, verify_final
from exam_baseline.pipeline.rendering.syntax import check_fragment
from exam_baseline.thpt.agents import ComposerAgent, IllustratorAgent, SectionSolverAgent
from exam_baseline.thpt.content import content_latex
from exam_baseline.thpt.models import P2Solution
from exam_baseline.thpt.orchestrator import Orchestrator
from exam_baseline.thpt.rendering import student_view
from exam_baseline.thpt.runtime import ContractError
from exam_baseline.vact.agents import IllustratorAgent as VactIllustratorAgent
from tests.thpt.test_generation import Scripted, p2_solve_fixture, question, request


def test_illustrator_empty_or_invalid_tikz_retries_and_succeeds(tmp_path):
    """Reproduces run 9eb02839: Illustrator returned drawings=[] for P1-12 without retrying."""

    class ComposerWithRequest(Scripted):
        async def complete(self, prompt):
            result = await super().complete(prompt)
            data = json.loads(result.text)
            for item in data["questions"]:
                if item["id"] == "P1-12":
                    item["illustration_request"] = (
                        "Bảng tần số ghép nhóm: [0;10) -> 4, [10;20) -> 7, [20;30) -> 6."
                    )
            return Completion(text=json.dumps(data), model=self.model)

    class RecoveringIllustrator(Scripted):
        async def complete(self, prompt):
            data = json.loads(prompt.user)
            self.calls.append(data)
            assert prompt.output_schema["$defs"]["Drawing"]["properties"]["question_id"] == {
                "type": "string",
                "enum": ["P1-12"],
            }
            if len(self.calls) == 1:
                return Completion(text=json.dumps({"drawings": []}), model=self.model)
            feedback = data["contract_feedback"]
            assert feedback["required_question_ids"] == ["P1-12"]
            assert "NEVER" in prompt.system or "never" in feedback["instruction"].lower()
            return Completion(
                text=json.dumps(
                    {
                        "drawings": [
                            {
                                "question_id": "P1-12",
                                "latex": (
                                    r"\begin{tikzpicture}\draw (0,0) rectangle (4,1);"
                                    r"\end{tikzpicture}"
                                ),
                            }
                        ]
                    }
                ),
                model=self.model,
            )

    providers = {role: Scripted(role, False) for role in ("solver", "reviewer")}
    providers["composer"] = ComposerWithRequest("composer", False)
    providers["illustrator"] = RecoveringIllustrator("illustrator", False)
    out = tmp_path / "exam"
    report = asyncio.run(Orchestrator(providers).run(request(), out))
    assert report["execution_status"] == "completed"
    assert len(providers["illustrator"].calls) == 2
    assert r"\begin{tikzpicture}\draw (0,0) rectangle (4,1);\end{tikzpicture}" in (
        out / "de_thi.tex"
    ).read_text(encoding="utf-8")


def test_illustrator_rejects_invalid_tikz_during_stage_and_recovers():
    class BadThenGoodTikz:
        calls = 0

        async def complete(self, prompt):
            self.calls += 1
            if self.calls == 1:
                latex = r"\begin{tikzpicture}\directlua{bad}\end{tikzpicture}"
            else:
                payload = json.loads(prompt.user)
                assert payload["contract_feedback"]["required_question_ids"] == ["q1"]
                latex = r"\begin{tikzpicture}\draw (0,0)--(1,1);\end{tikzpicture}"
            return Completion(
                text=json.dumps({"drawings": [{"question_id": "q1", "latex": latex}]}),
                model="fixture",
            )

    provider = BadThenGoodTikz()
    data = {
        "requests": [
            {"question_id": "q1", "stem": "Plot line.", "description": "Line from (0,0) to (1,1)."}
        ]
    }
    book, _ = asyncio.run(VactIllustratorAgent().run(provider, data))
    assert provider.calls == 2
    assert [d.question_id for d in book.drawings] == ["q1"]


def test_latex_syntax_handles_linebreaks_before_letters_and_mid():
    """Reproduces run ea0c4982: \\\\y and \\mid falsely failed validation."""
    parametric = r"$\left\{\begin{array}{l}x=2+3t\\y=-1+6t\\z=1+3t\end{array}\right.$"
    conditional = r"Xác suất là $P(N\mid L)=0,90$ và $\{x\in\mathbb{R}\mid x>0\}$."
    assert check_fragment(parametric) == []
    assert content_latex(parametric) == parametric
    assert content_latex(conditional) == conditional
    assert "unsupported_command:input" in check_fragment(r"x=1\\\input{secret}")
    assert "unsupported_command:directlua" in check_fragment(r"\directlua{os.exit()}")


def test_vietnamese_in_math_error_quotes_offending_fragment():
    """Reproduces run 84a5cfeb: $S_đ$ failure now names the exact offending span and char."""
    with pytest.raises(ValueError) as exc:
        content_latex(r"Thể tích là $V=\dfrac{1}{3}S_đh$.")
    message = str(exc.value)
    assert "Vietnamese prose inside math mode" in message
    assert "S_đ" in message
    assert "đ" in message


def test_p3_percent_unit_and_exact_abs_numerics():
    """Reproduces run 3a4f7968 & f194897b: clear P3 unit error, exact abs(), clear root guidance."""
    calc = Calculation(
        inputs={"favorable": "60", "total": "220"},
        steps=[{"name": "percent", "expression": "favorable*100/total", "claimed_exact": "300/11"}],
        expression="percent",
    )
    stem = "Tính xác suất theo phần trăm. Làm tròn kết quả đến hàng phần trăm."
    with pytest.raises(ValueError) as exc:
        verify_final(calc, stem, "27,27%")
    assert "27,27%" in str(exc.value)
    assert "27,27" in str(exc.value)
    assert "%" in str(exc.value)
    verify_final(calc, stem, "27,27")

    dist = Calculation(expression="abs(2*1-(-2)+2*3-6)/3")
    assert dist.exact() == Fraction(4, 3)

    assert Calculation(expression="(50**2-14**2)**(1/2)").exact() == Fraction(48)
    assert Calculation(expression="sqrt(2**2+(-1)**2+2**2)").exact() == Fraction(3)
    assert Calculation(expression="sqrt(9/4)").exact() == Fraction(3, 2)

    # Certified irrational square roots verify final rounding on P3 (e.g. run ba59147b P3-2/P3-3).
    from exam_baseline.ui.jobs import _question_verification

    rad_calc = Calculation(expression="sqrt(162)")
    verify_final(
        rad_calc,
        "Tính giá trị lớn nhất. Làm tròn kết quả đến hàng phần trăm.",
        "12,73",
    )
    rad_q = {
        "id": "P3-2",
        "stem": "Tính giá trị lớn nhất. Làm tròn kết quả đến hàng phần trăm.",
        "answer": "12,73",
        "calculation": rad_calc.model_dump(),
    }
    rad_s = {
        "question_id": "P3-2",
        "status": "solved",
        "answer": "12,73",
        "calculation": rad_calc.model_dump(),
    }
    assert (
        _question_verification(rad_q, rad_s, False, require_calculation=True)["status"]
        == "VERIFIED"
    )
    with pytest.raises(ValidationError, match="not real"):
        Calculation(expression="sqrt(-4)")

    from exam_baseline.thpt.models import ShortAnswerQuestion

    base_p3 = question(request().slots[-1]).model_dump()
    with pytest.raises(ValidationError, match="cannot be a fraction"):
        ShortAnswerQuestion.model_validate({**base_p3, "answer": "16/169"})
    with pytest.raises(ValidationError, match="exceeds 5 characters"):
        ShortAnswerQuestion.model_validate({**base_p3, "answer": "123456"})

    with pytest.raises(ValueError, match=r"\\x7f"):
        content_latex("Chọn từ tập $\x7f{1,2,3}$.")


def test_p2_discriminated_checks_suppress_polynomial_error_noise():
    entry = p2_solve_fixture("P2-1")
    entry["statement_solutions"][0]["checks"] = [
        {
            "kind": "numeric",
            "lhs": {"expression": "1/0"},
            "relation": "eq",
            "rhs": {"expression": "0"},
        }
    ]
    with pytest.raises(ValidationError) as exc:
        P2Solution.model_validate(entry)
    errors = exc.value.errors()
    assert len(errors) == 1
    assert "Division by zero" in errors[0]["msg"]

    bad_method = p2_solve_fixture("P2-1")
    bad_method["statement_solutions"][0]["method"] = "Suy ra khẳng định là đúng."
    with pytest.raises(ValidationError, match="'khẳng định là đúng'"):
        P2Solution.model_validate(bad_method)


def test_solver_targeted_correction_freezes_valid_entries_and_stays_blind():
    """Reproduces run f194897b: failing 1 of 4 P2 items repairs ONLY that item."""
    req = request()
    p2_questions = [question(slot) for slot in req.slots if slot.part == "P2"]
    data = {"questions": student_view(p2_questions), "drawings": {"drawings": []}}

    class PartiallyInvalidSolver:
        calls = []

        async def complete(self, prompt):
            payload = json.loads(prompt.user)
            self.calls.append(payload)
            assert all("answer" not in q and "solution" not in q for q in payload["questions"])
            if len(self.calls) == 1:
                entries = [p2_solve_fixture(q["id"]) for q in payload["questions"]]
                entries[2]["statement_solutions"][3]["conclusion"] = False
                return Completion(json.dumps({"entries": entries}), "fixture")
            assert [q["id"] for q in payload["questions"]] == ["P2-3"]
            assert payload["contract_feedback"]["required_question_ids"] == ["P2-3"]
            return Completion(
                json.dumps({"entries": [p2_solve_fixture("P2-3")]}),
                "fixture",
            )

    provider = PartiallyInvalidSolver()
    solved, _ = asyncio.run(SectionSolverAgent().run(provider, data))
    assert len(provider.calls) == 2
    assert [entry.question_id for entry in solved.entries] == ["P2-1", "P2-2", "P2-3", "P2-4"]
    assert all(entry.status == "solved" for entry in solved.entries)


def test_post_validation_id_order_triggers_retry():
    """Post-validation (e.g. wrong ID order) retries inside Agent.run before failing."""
    req = request()
    p1_questions = [question(slot) for slot in req.slots[:2]]
    data = {"questions": student_view(p1_questions), "drawings": {"drawings": []}}

    class ReorderedThenOrdered:
        calls = 0

        async def complete(self, prompt):
            self.calls += 1
            ids = ["P1-2", "P1-1"] if self.calls == 1 else ["P1-1", "P1-2"]
            return Completion(
                json.dumps(
                    {
                        "entries": [
                            {
                                "question_id": qid,
                                "answer": "A",
                                "reasoning": "Independent solve.",
                                "status": "solved",
                            }
                            for qid in ids
                        ]
                    }
                ),
                "fixture",
            )

    def check_order(book):
        if [e.question_id for e in book.entries] != ["P1-1", "P1-2"]:
            raise ValueError("Solver must cover P1 in matrix order")

    provider = ReorderedThenOrdered()
    solved, _ = asyncio.run(SectionSolverAgent().run(provider, data, validate=check_order))
    assert provider.calls == 2
    assert [e.question_id for e in solved.entries] == ["P1-1", "P1-2"]


def test_illustrator_wire_schema_remains_valid_for_empty_requests():
    agent = IllustratorAgent()
    data = {"requests": []}
    contract = agent.contract(data)
    assert contract.model_validate({"drawings": []}).drawings == []
    with pytest.raises(ValidationError):
        contract.model_validate(
            {
                "drawings": [
                    {
                        "question_id": "P1-1",
                        "latex": r"\begin{tikzpicture}\draw (0,0)--(1,1);\end{tikzpicture}",
                    }
                ]
            }
        )


def test_atomic_json_retries_transient_windows_permission_error(tmp_path, monkeypatch):
    import os

    from exam_baseline.core import checkpoints

    real_replace = os.replace
    attempts = 0

    def flaky_replace(src, dst):
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise PermissionError("transient lock")
        return real_replace(src, dst)

    monkeypatch.setattr(os, "replace", flaky_replace)
    monkeypatch.setattr(checkpoints, "_IS_WINDOWS", True)
    target = tmp_path / "result.json"
    checkpoints.atomic_json(target, {"ok": True})
    assert attempts == 3
    assert json.loads(target.read_text(encoding="utf-8")) == {"ok": True}


def test_p2_multi_step_targeted_repair_and_unverified_fallback(tmp_path):
    """Reproduces run 44924821: narrows from 2 bad entries -> 1 bad entry -> clean pass,
    and degrades only stubborn P2 statements honestly to ambiguous when retries exhaust."""
    from exam_baseline.thpt.runtime import RecordingProvider

    req = request()
    p2_questions = [question(slot) for slot in req.slots if slot.part == "P2"]
    data = {"questions": student_view(p2_questions), "drawings": {"drawings": []}}

    class NarrowingSolver:
        calls = []

        async def complete(self, prompt):
            payload = json.loads(prompt.user)
            self.calls.append([q["id"] for q in payload["questions"]])
            if len(self.calls) == 1:
                entries = [p2_solve_fixture(q["id"]) for q in payload["questions"]]
                entries[0]["statement_solutions"][1]["conclusion"] = False
                entries[2]["statement_solutions"][3]["conclusion"] = False
                return Completion(json.dumps({"entries": entries}), "fixture")
            if len(self.calls) == 2:
                entries = [p2_solve_fixture(q["id"]) for q in payload["questions"]]
                entries[1]["statement_solutions"][3]["method"] = "Suy ra mệnh đề là sai."
                return Completion(json.dumps({"entries": entries}), "fixture")
            return Completion(
                json.dumps({"entries": [p2_solve_fixture("P2-3")]}),
                "fixture",
            )

    narrow = NarrowingSolver()
    solved, _ = asyncio.run(SectionSolverAgent().run(narrow, data, max_attempts=3))
    assert narrow.calls == [["P2-1", "P2-2", "P2-3", "P2-4"], ["P2-1", "P2-3"], ["P2-3"]]
    assert all(entry.status == "solved" for entry in solved.entries)

    class StubbornSolver:
        async def complete(self, prompt):
            payload = json.loads(prompt.user)
            entries = [p2_solve_fixture(q["id"]) for q in payload["questions"]]
            for entry in entries:
                if entry["question_id"] == "P2-3":
                    entry["statement_solutions"][3]["method"] = "Suy ra mệnh đề là sai."
            return Completion(json.dumps({"entries": entries}), "fixture")

    calls = []
    traced = RecordingProvider(StubbornSolver(), "solver", 1, calls, tmp_path)
    recovered, _ = asyncio.run(
        SectionSolverAgent(allow_unverified_p2=True).run(traced, data, max_attempts=2)
    )
    assert [e.status for e in recovered.entries] == ["solved", "solved", "ambiguous", "solved"]
    p2_3 = recovered.entries[2]
    assert [s.conclusion for s in p2_3.statement_solutions] == [True, True, True, None]
    assert p2_3.statement_solutions[3].checks == []
    assert calls[-1]["recovery"] == "unverified_p2_evidence"


@pytest.mark.parametrize(
    "prompt",
    [
        "Tạo đề Toán THPT\nChuyên đề trọng tâm: chủ đề tổ hợp xác suất",
        "Tạo đề Toán THPT\nChuyên đề: tổ hợp xác suất\nPhân bố độ khó: nâng cao",
        "Tạo đề Toán THPT\nChủ đề: xác suất có điều kiện",
    ],
)
def test_resolve_request_triggers_topic_planner_for_chat_prompt_labels(monkeypatch, prompt):
    from pydantic import TypeAdapter

    from exam_baseline.config import Settings
    from exam_baseline.ui import jobs
    from exam_baseline.ui.contracts import ExamGenerateRequest

    captured = []

    def fake_planner(text, **kwargs):
        captured.append(text)
        return request()

    monkeypatch.setattr(jobs, "plan_request_from_prompt", fake_planner)
    payload = TypeAdapter(ExamGenerateRequest).validate_python(
        {
            "formatId": "thpt-math",
            "formatVersion": "1",
            "subject": "Toán Học",
            "grade": 12,
            "examType": "THPT_STANDARD",
            "durationMinutes": 90,
            "itemCount": 22,
            "prompt": prompt,
        }
    )
    settings = Settings(demo_mode=False)
    planned, matrix = jobs.resolve_request(payload, settings=settings)
    assert len(captured) == 1
    assert "xác suất" in captured[0].casefold()
    assert matrix is not None and len(planned.slots) == 22


def test_composer_soft_recovery_degrades_p3_fraction_bad_calc_and_vietnamese_math_to_warnings():
    """Reproduces run 100944cf: stubborn P3 Composer issues degrade to warnings + PENDING."""
    from exam_baseline.ui.jobs import _question_verification

    req = request()
    p3_slot_objs = [s for s in req.slots if s.part == "P3"]
    p3_slots = [s.model_dump() for s in p3_slot_objs]
    p3_questions = [question(s).model_dump() for s in p3_slot_objs]
    # P3-2: invalid irrational calculation (squared value mismatch)
    p3_questions[1]["calculation"] = {
        "steps": [{"name": "v", "expression": "12", "claimed_exact": "12"}],
        "final": "v",
    }
    p3_questions[1]["answer"] = "3,46"
    p3_questions[1]["stem"] = "Tính thể tích khối chóp. Làm tròn kết quả đến hàng phần trăm."
    # P3-3: Vietnamese char inside math mode + stray DEL control character
    p3_questions[2]["stem"] = (
        "Cho diện tích đáy $S_đ = 6$ và chiều cao\x7f $h = 2$. "
        "Ghi kết quả chính xác, không làm tròn."
    )
    # P3-4: stubborn fraction answer "16/169"
    p3_questions[3]["stem"] = "Tính xác suất biến cố $A$. Làm tròn kết quả đến hàng phần trăm."
    p3_questions[3]["answer"] = "16/169"
    p3_questions[3]["calculation"] = {
        "steps": [{"name": "p", "expression": "16/169", "claimed_exact": "16/169"}],
        "final": "p",
    }

    class StubbornComposer:
        def __init__(self):
            self.recovery = None
            self.warnings = []

        def record_recovery(self, code, warnings=None):
            self.recovery = code
            self.warnings.extend(warnings or [])

        async def complete(self, prompt):
            data = json.loads(prompt.user)
            ids = [s["id"] for s in data["slots"]]
            by_id = {q["id"]: q for q in p3_questions}
            return Completion(
                text=json.dumps({"questions": [by_id[i] for i in ids]}, ensure_ascii=False),
                model="stubborn-p3",
            )

    payload = {"part": "P3", "slots": p3_slots, "requirements": [], "reference_material": []}
    with pytest.raises(ContractError):
        asyncio.run(ComposerAgent().run(StubbornComposer(), payload, max_attempts=2))

    provider = StubbornComposer()
    section, _ = asyncio.run(
        ComposerAgent(allow_soft_recovery=True).run(provider, payload, max_attempts=2)
    )
    by_id = {q.id: q for q in section.questions}
    assert provider.recovery == "composer_soft_recovery"
    assert {w["questionId"] for w in provider.warnings} == {"P3-2", "P3-3", "P3-4"}
    assert by_id["P3-2"].calculation is None
    assert r"\text{đ}" in by_id["P3-3"].stem and "\x7f" not in by_id["P3-3"].stem
    assert by_id["P3-4"].answer == "0,09"
    assert by_id["P3-4"].calculation is None
    # Unchanged valid questions stay untouched.
    assert by_id["P3-1"].answer == p3_questions[0]["answer"]
    # UI verification marks recovered P3 questions without calculation as PENDING,
    # and also flags any question with generation_warnings even if answers match.
    ver_p3 = _question_verification(
        by_id["P3-4"].model_dump(),
        {"question_id": "P3-4", "status": "solved", "answer": "0,09", "reasoning": "ok"},
        False,
        require_calculation=True,
        generation_warnings=[w for w in provider.warnings if w.get("questionId") == "P3-4"],
    )
    assert ver_p3["status"] == "PENDING"
    assert "P3-4" in ver_p3["auditNotes"]
    p1_raw = question(req.slots[0]).model_dump()
    ver_p1_flagged = _question_verification(
        p1_raw,
        {
            "question_id": p1_raw["id"],
            "status": "solved",
            "answer": p1_raw["answer"],
            "reasoning": "ok",
        },
        False,
        require_calculation=True,
        generation_warnings=[
            {
                "code": "illustrator_placeholder_fallback",
                "questionId": p1_raw["id"],
                "message": "Khung giữ chỗ.",
            }
        ],
    )
    assert ver_p1_flagged["status"] == "PENDING"
    assert "Khung giữ chỗ." in ver_p1_flagged["auditNotes"]


def test_illustrator_soft_recovery_inserts_valid_placeholder_with_warning():
    """Stubborn Illustrator falls back to a valid TikZ placeholder with warning when allowed."""
    from exam_baseline.pipeline.rendering.syntax import validate_drawing_code

    class StubbornIllustrator:
        def __init__(self):
            self.recovery = None
            self.warnings = []

        def record_recovery(self, code, warnings=None):
            self.recovery = code
            self.warnings.extend(warnings or [])

        async def complete(self, prompt):
            return Completion(
                text=json.dumps(
                    {
                        "drawings": [
                            {
                                "question_id": "P1-1",
                                "latex": (
                                    r"\begin{tikzpicture}\draw (0,0) -- (2,0);"
                                    r"\end{tikzpicture}"
                                ),
                            }
                        ]
                    }
                ),
                model="stubborn-ill",
            )

    data = {
        "requests": [
            {"question_id": "P1-1", "stem": "Hình 1", "description": "Đoạn thẳng AB"},
            {"question_id": "P1-12", "stem": "Hình 2", "description": "Bảng tần số"},
        ]
    }
    with pytest.raises(ContractError):
        asyncio.run(IllustratorAgent().run(StubbornIllustrator(), data, max_attempts=2))

    provider = StubbornIllustrator()
    book, _ = asyncio.run(
        IllustratorAgent(allow_soft_recovery=True).run(provider, data, max_attempts=2)
    )
    by_id = {d.question_id: d.latex for d in book.drawings}
    assert set(by_id) == {"P1-1", "P1-12"}
    for code in by_id.values():
        validate_drawing_code(code)
    assert provider.recovery == "illustrator_placeholder_fallback"
    # Only the missing P1-12 got a placeholder warning; valid P1-1 was preserved.
    assert [w["questionId"] for w in provider.warnings] == ["P1-12"]
    assert "(0,0) -- (2,0)" in by_id["P1-1"]


def test_solver_soft_recovery_handles_stubborn_p3_entry_without_crashing():
    """Stubborn P3 Solver drops invalid calculation / marks ambiguous with warning when allowed."""
    p3_slot_objs = [s for s in request().slots if s.part == "P3"]
    q1 = question(p3_slot_objs[0])
    q2 = question(p3_slot_objs[1]).model_copy(
        update={"stem": "Tính xác suất (theo phần trăm). Làm tròn kết quả đến hàng phần trăm."}
    )
    data = {
        "questions": student_view([q1, q2]),
        "drawings": {"drawings": []},
    }

    class StubbornSolver:
        def __init__(self):
            self.recovery = None
            self.warnings = []

        def record_recovery(self, code, warnings=None):
            self.recovery = code
            self.warnings.extend(warnings or [])

        async def complete(self, prompt):
            req_data = json.loads(prompt.user)
            ids = [q["id"] for q in req_data["questions"]]
            entries = []
            for qid in ids:
                if qid == "P3-1":
                    entries.append(
                        {
                            "question_id": "P3-1",
                            "status": "solved",
                            "answer": "3",
                            "reasoning": "3",
                        }
                    )
                else:
                    entries.append(
                        {
                            "question_id": "P3-2",
                            "status": "solved",
                            "answer": "27,27%",
                            "reasoning": "Tính 300/11 %.",
                            "calculation": {
                                "steps": [
                                    {"name": "p", "expression": "300/11", "claimed_exact": "300/11"}
                                ],
                                "final": "p",
                            },
                        }
                    )
            return Completion(text=json.dumps({"entries": entries}), model="stubborn-solver")

    with pytest.raises(ContractError):
        asyncio.run(SectionSolverAgent().run(StubbornSolver(), data, max_attempts=2))

    provider = StubbornSolver()
    sols, _ = asyncio.run(
        SectionSolverAgent(allow_soft_recovery=True).run(provider, data, max_attempts=2)
    )
    by_id = {e.question_id: e for e in sols.entries}
    assert provider.recovery == "solver_soft_recovery"
    assert [w["questionId"] for w in provider.warnings] == ["P3-2"]
    assert by_id["P3-1"].answer == "3"
    assert by_id["P3-2"].calculation is None


def test_orchestrator_survives_composer_illustrator_and_reviewer_failures_with_warnings(tmp_path):
    """End-to-end THPT generation completes with warnings instead of aborting on stubborn flags."""

    class StubbornP3Composer(Scripted):
        async def complete(self, prompt):
            result = await super().complete(prompt)
            data = json.loads(result.text)
            for item in data["questions"]:
                if item["id"] == "P1-12":
                    item["illustration_request"] = "Vẽ bảng tần số ghép nhóm."
                if item["id"] == "P3-4":
                    item["stem"] = "Tính xác suất. Làm tròn kết quả đến hàng phần trăm."
                    item["answer"] = "16/169"
                    item["calculation"] = {
                        "steps": [{"name": "p", "expression": "16/169", "claimed_exact": "16/169"}],
                        "final": "p",
                    }
            return Completion(text=json.dumps(data, ensure_ascii=False), model=self.model)

    class AlwaysEmptyIllustrator(Scripted):
        async def complete(self, prompt):
            self.calls.append(json.loads(prompt.user))
            return Completion(text=json.dumps({"drawings": []}), model=self.model)

    class BrokenReviewer(Scripted):
        async def complete(self, prompt):
            self.calls.append(json.loads(prompt.user))
            return Completion(text="not-valid-json", model=self.model)

    providers = {
        "composer": StubbornP3Composer("composer", False),
        "illustrator": AlwaysEmptyIllustrator("illustrator", False),
        "solver": Scripted("solver", False),
        "reviewer": BrokenReviewer("reviewer", False),
    }
    report = asyncio.run(Orchestrator(providers).run(request(), tmp_path / "out"))
    assert report["execution_status"] == "completed"
    assert (tmp_path / "out" / "de_thi.tex").is_file()
    assert (tmp_path / "out" / "dap_an_va_loi_giai.json").is_file()
    codes = {w["code"] for w in report.get("generation_warnings", [])}
    assert "composer_soft_recovery" in codes
    assert "illustrator_placeholder_fallback" in codes
    assert "reviewer_soft_fallback" in codes


def test_matched_question_after_repair_loop_stays_verified_without_pending_override():
    """Questions that match Solver after repair_flagged must not be downgraded back to PENDING."""
    from exam_baseline.ui.jobs import _question_repair, _question_verification

    raw = question(request().slots[0]).model_dump()
    solved = {
        "question_id": raw["id"],
        "status": "solved",
        "answer": raw["answer"],
        "reasoning": "ok",
    }
    job = {
        "report": {
            "question_repairs": {
                "questions": [
                    {
                        "question_id": raw["id"],
                        "status": "needs_review",
                        "repair_target": "composer",
                        "before": raw,
                        "after": raw,
                        "before_check": "matched",
                        "after_check": "matched",
                        "before_solver": solved,
                        "after_solver": solved,
                        "changed_fields": ["stem"],
                        "reason": "Bổ sung giả thiết.",
                    }
                ]
            }
        }
    }
    merged = {
        **_question_verification(raw, solved, False, require_calculation=True),
        **_question_repair(job, raw, solved),
    }
    assert merged["answerCheck"] == "matched"
    assert merged["status"] == "VERIFIED"
    assert merged["repair"]["afterCheck"] == "matched"


def test_subject_solver_p2_omits_statement_solutions_and_recovers_stubborn_chemistry_p2():
    """Reproduces 3129ecfd (thpt-chemistry P2_1): SubjectSolver must not trap P2 in math schema."""
    from exam_baseline.thpt.subject_workflow import SubjectComposer, SubjectSolver

    p2_questions = [
        {
            "id": f"P2-{i}",
            "stem": f"Xét phản ứng hóa học số {i}.",
            "statements": [f"Mệnh đề {lbl}" for lbl in "abcd"],
        }
        for i in range(1, 5)
    ]
    data = {"subject": "Hóa Học", "part": "P2_1", "questions": p2_questions}
    schema = SubjectSolver().contract(data).model_json_schema()
    entry_props = schema["$defs"]["SingleAnswerSolution"]["properties"]
    assert "statement_solutions" not in entry_props

    # Normal qualitative Chemistry P2 response validates on the first try.
    class CleanChemSolver:
        async def complete(self, prompt):
            return Completion(
                text=json.dumps(
                    {
                        "entries": [
                            {
                                "question_id": q["id"],
                                "status": "solved",
                                "answer": "a: Đúng; b: Sai; c: Đúng; d: Sai",
                                "reasoning": "Phân tích từng ý a, b, c, d theo tính chất hóa học.",
                            }
                            for q in p2_questions
                        ]
                    },
                    ensure_ascii=False,
                ),
                model="chem-solver",
            )

    sols, _ = asyncio.run(SubjectSolver().run(CleanChemSolver(), data, max_attempts=2))
    assert [e.question_id for e in sols.entries] == ["P2-1", "P2-2", "P2-3", "P2-4"]
    assert all(e.status == "solved" for e in sols.entries)

    # Stubborn Chemistry solver still failing after retries degrades cleanly with warnings.
    class StubbornChemSolver:
        def __init__(self):
            self.recovery = None
            self.warnings = []

        def record_recovery(self, code, warnings=None):
            self.recovery = code
            self.warnings.extend(warnings or [])

        async def complete(self, prompt):
            return Completion(
                text=json.dumps(
                    {
                        "entries": [
                            {
                                "question_id": q["id"],
                                "status": "solved",
                                "answer": "a: Đúng; b: Sai; c: Đúng; d: Sai",
                                "reasoning": "Lý luận hóa học.",
                                "statement_solutions": [
                                    {
                                        "label": "a",
                                        "method": "x",
                                        "checks": [],
                                        "conclusion": True,
                                    }
                                ],
                            }
                            for q in p2_questions
                        ]
                    },
                    ensure_ascii=False,
                ),
                model="stubborn-chem",
            )

    provider = StubbornChemSolver()
    recovered, _ = asyncio.run(
        SubjectSolver(allow_soft_recovery=True).run(provider, data, max_attempts=2)
    )
    assert provider.recovery == "solver_soft_recovery"
    assert len(recovered.entries) == 4
    assert {w["questionId"] for w in provider.warnings} == {"P2-1", "P2-2", "P2-3", "P2-4"}

    # SubjectComposer soft recovery handles stubborn Chemistry P3 fraction answer.
    p3_slot = {
        "id": "P3-1",
        "part": "P3",
        "topic": "Hóa hữu cơ",
        "objective": "Tính hiệu suất",
        "level": "VD",
        "statement_levels": [],
        "curriculum_unit_ids": [],
    }
    comp_data = {
        "subject": "Hóa Học",
        "part": "P3_1",
        "slots": [p3_slot],
        "group": "Provide no separate passage.",
    }

    class StubbornChemComposer:
        def __init__(self):
            self.recovery = None
            self.warnings = []

        def record_recovery(self, code, warnings=None):
            self.recovery = code
            self.warnings.extend(warnings or [])

        async def complete(self, prompt):
            return Completion(
                text=json.dumps(
                    {
                        "questions": [
                            {
                                "id": "P3-1",
                                "stem": "Tính hiệu suất phản ứng (%). Làm tròn đến hàng phần trăm.",
                                "solution": "Hiệu suất bằng $16/169$.",
                                "answer": "16/169",
                                "choices": {},
                                "statements": [],
                            }
                        ],
                        "passage": None,
                    },
                    ensure_ascii=False,
                ),
                model="stubborn-chem-comp",
            )

    c_prov = StubbornChemComposer()
    section, _ = asyncio.run(
        SubjectComposer(allow_soft_recovery=True).run(c_prov, comp_data, max_attempts=2)
    )
    assert c_prov.recovery == "composer_soft_recovery"
    assert section.questions[0].answer == "0,09"
    assert [w["questionId"] for w in c_prov.warnings] == ["P3-1"]
