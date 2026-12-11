import asyncio
import json
from hashlib import sha256

import pytest
from pydantic import ValidationError

from exam_baseline.core.contracts import Completion, ProviderError
from exam_baseline.core.numerics import Calculation
from exam_baseline.thpt.fonts import apply_font_profile
from exam_baseline.thpt.models import Illustrations, Question, Request, Slot
from exam_baseline.thpt.orchestrator import Orchestrator
from exam_baseline.thpt.rendering import render, student_view
from exam_baseline.thpt.template import TEMPLATE_SHA256, assemble, original, spans
from tests.paths import ROOT


def request():
    return Request.model_validate_json((ROOT / "examples/thpt/request.json").read_bytes())


def question(slot):
    n = int(slot.id.split("-")[1])
    data = dict(id=slot.id, stem=f"Tính ${n}+1$ ({slot.id}).", solution=f"Cộng được ${n + 1}$.")
    if slot.part == "P1":
        data.update(
            choices=dict(A=str(n + 1), B=str(n + 2), C=str(n + 3), D=str(n + 4)), answer="A"
        )
    elif slot.part == "P2":
        data.update(
            statements=[
                dict(text=f"${n}+{i}={n + i}$", answer=True, solution="Cộng trực tiếp.")
                for i in range(1, 5)
            ]
        )
    else:
        data["stem"] += " Ghi kết quả chính xác, không làm tròn."
        data["answer"] = str(n + 1)
        data["calculation"] = Calculation(expression=f"{n}+1")
    return Question.model_validate(data)


def p2_solve_fixture(qid, *, unknown=False):
    """Synthetic fixture: each generated assertion is the true equality n+i=n+i."""
    n = int(qid.split("-")[1])
    return dict(
        question_id=qid,
        status="ambiguous" if unknown else "solved",
        statement_solutions=[
            dict(
                label=label,
                method="Đối chiếu phép cộng chính xác.",
                checks=[]
                if unknown
                else [
                    dict(
                        lhs=dict(expression=f"{n}+{i}"),
                        relation="eq",
                        rhs=dict(expression=str(n + i)),
                    )
                ],
                conclusion=None if unknown else True,
            )
            for i, label in enumerate("abcd", 1)
        ],
    )


def test_template_frame_is_byte_identical():
    raw = original()
    assert sha256(raw).hexdigest() == TEMPLATE_SHA256
    parts = {"P1": "ONE", "P2": "TWO", "P3": "THREE"}
    generated = assemble(parts)
    cursor = 0
    for part, (start, end) in zip(parts, spans(raw), strict=True):
        prefix = raw[cursor:start]
        assert generated.startswith(prefix + parts[part].encode())
        generated = generated[len(prefix) + len(parts[part]) :]
        cursor = end
    assert generated == raw[cursor:]


def test_changed_template_hash_is_rejected(monkeypatch):
    monkeypatch.setattr("exam_baseline.thpt.template.TEMPLATE_SHA256", "0" * 64)
    with pytest.raises(ValueError, match="original"):
        original()


def test_generated_content_cannot_inject_template_commands():
    questions = [question(s) for s in request().slots]
    questions[0].stem = r"$\usepackage{fontspec}$"
    with pytest.raises(ValueError):
        render(questions, Illustrations())


def test_matrix_rejects_wrong_part_count_and_missing_statement_levels():
    data = request().model_dump()
    data["slots"][0]["id"] = "P1-2"
    with pytest.raises(ValidationError):
        Request.model_validate(data)
    data = request().model_dump()
    data["slots"][12]["statement_levels"] = []
    with pytest.raises(ValidationError):
        Request.model_validate(data)


def test_private_answers_never_enter_student_view():
    questions = [question(s) for s in request().slots]
    serialized = json.dumps(student_view(questions))
    assert '"answer"' not in serialized and '"solution"' not in serialized
    source = render(questions, Illustrations()).decode()
    assert "Cộng trực tiếp" not in source
    assert source.count(r"\textbf{Câu ") == 22
    assert source.count(r"\documentclass") == 1
    assert r"\usepackage{fontspec}" in source
    assert r"\usepackage[T5]{fontenc}" not in source


def test_rejects_wrong_question_shapes_and_drawing_bindings():
    data = question(request().slots[0]).model_dump()
    data["choices"].pop("D")
    with pytest.raises(ValidationError):
        Question.model_validate(data)
    questions = [question(s) for s in request().slots]
    questions[0].illustration_request = "A graph"
    with pytest.raises(ValueError, match="exactly"):
        render(questions, Illustrations())


class Scripted:
    name = model = "offline-contract-fixture"
    parameters = {}

    def __init__(self, role, correction):
        self.role = role
        self.correction = correction
        self.calls = []

    async def complete(self, prompt):
        data = json.loads(prompt.user)
        self.calls.append(data)
        ids = [s.id for s in request().slots]
        if self.role == "composer":
            result = dict(
                questions=[question(Slot.model_validate(s)).model_dump() for s in data["slots"]]
            )
        elif self.role == "illustrator":
            result = dict(drawings=[])
        elif self.role == "solver":
            assert '"solution"' not in prompt.user and '"answer":' not in json.dumps(
                data["questions"]
            )
            result = dict(
                entries=[
                    p2_solve_fixture(q["id"], unknown=True)
                    if q["id"].startswith("P2-")
                    else dict(
                        question_id=q["id"], answer="A", reasoning="Test fixture.", status="solved"
                    )
                    for q in data["questions"]
                ]
            )
        else:
            result = dict(
                checked_ids=ids,
                decision="needs_revision" if self.correction else "approved",
                issues=["Raise cognitive demand."] if self.correction else [],
                question_issues=[
                    dict(
                        question_id=f"P2-{i}",
                        kind="scope",
                        target="composer",
                        message="Raise cognitive demand for this item.",
                    )
                    for i in range(1, 5)
                ]
                if self.correction
                else [],
            )
        return Completion(text=json.dumps(result), model=self.model)


def test_incomplete_math_batch_keeps_valid_questions_and_fills_only_missing_slots(tmp_path):
    class PartialComposer(Scripted):
        async def complete(self, prompt):
            reply = await super().complete(prompt)
            data = self.calls[-1]
            if data["part"] != "P1" or data.get("batch_recovery"):
                return reply
            if sum(call["part"] == "P1" for call in self.calls) == 3:
                return Completion(text='{"questions":"invalid array"}', model=self.model)
            first = json.loads(reply.text)["questions"][0]
            first["stem"] = "Tính $2 + 1$ theo đề xuất ban đầu."
            return Completion(text=json.dumps({"questions": [first]}), model=self.model)

    composer = PartialComposer("composer", False)
    providers = {
        "composer": composer,
        **{role: Scripted(role, False) for role in ("illustrator", "solver", "reviewer")},
    }
    output = tmp_path / "completed"
    assert (
        asyncio.run(Orchestrator(providers).run(request(), output))["execution_status"]
        == "completed"
    )
    recovered_ids = [
        slot["id"]
        for call in composer.calls
        if call.get("batch_recovery")
        for slot in call["slots"]
    ]
    assert recovered_ids == [f"P1-{n}" for n in range(2, 13)]
    saved = json.loads((output / "_internal/revision_1/P1.json").read_text(encoding="utf-8"))
    assert saved["questions"][0]["stem"] == "Tính $2 + 1$ theo đề xuất ban đầu."
    assert len(saved["questions"]) == 12


@pytest.mark.parametrize("correction", [False, True])
def test_end_to_end_review_once(tmp_path, correction):
    providers = {
        r: Scripted(r, correction) for r in ("composer", "illustrator", "solver", "reviewer")
    }
    out = tmp_path / "exam"
    result = asyncio.run(Orchestrator(providers).run(request(), out))
    assert result["execution_status"] == "completed"
    assert result["human_review_required"] is True
    # This fixture intentionally returns unverified P2 and unparseable P3 answers. Both kinds
    # of Reviewer decision must now trigger bounded repair of those ten items.
    assert result["reviewer_feedback_sent"] is True
    assert len(providers["reviewer"].calls) == 1
    assert len(providers["composer"].calls) == (4 if correction else 3)
    assert len(providers["solver"].calls) == 5
    assert {q["question_id"] for q in result["question_repairs"]["questions"]} == {
        s.id for s in request().slots if s.part in {"P2", "P3"}
    }
    header = original()[: spans(original())[0][0]]
    assert (out / "de_thi.tex").read_bytes().startswith(apply_font_profile(header))
    assert (out / "dap_an_va_loi_giai.json").exists()
    with pytest.raises(FileExistsError):
        asyncio.run(Orchestrator(providers).run(request(), out))


def test_failed_repair_keeps_originals_and_completed_resume_does_not_retry(tmp_path):
    class InterruptComposer(Scripted):
        interrupted = True

        async def complete(self, prompt):
            data = json.loads(prompt.user)
            if self.interrupted and data.get("feedback") and data["part"] == "P2":
                raise ProviderError(
                    "provider_bad_request", "Simulated interruption", http_status=400
                )
            return await super().complete(prompt)

    providers = {r: Scripted(r, True) for r in ("illustrator", "solver", "reviewer")}
    composer = InterruptComposer("composer", True)
    providers["composer"] = composer
    payload = request().model_copy(update={"composer_concurrency": 1})
    out = tmp_path / "exam"
    result = asyncio.run(Orchestrator(providers).run(payload, out))
    failed = [q for q in result["question_repairs"]["questions"] if q["failure"]]
    assert [q["question_id"] for q in failed] == [f"P2-{i}" for i in range(1, 5)]
    assert all(q["before"] == q["after"] and q["status"] == "needs_review" for q in failed)
    assert len(providers["reviewer"].calls) == 1
    completed = [call["part"] for call in composer.calls if call.get("feedback")]
    assert completed == []
    assert "P2" not in completed
    composer.interrupted = False
    result = asyncio.run(Orchestrator(providers).run(payload, out, resume=True))
    assert result["execution_status"] == "completed"
    assert len(providers["reviewer"].calls) == 1
    resumed = [call["part"] for call in composer.calls if call.get("feedback")]
    assert resumed == []
    assert result["question_repairs"] == json.loads((out / "bao_cao_sua_cau.json").read_bytes())
    changed = request().model_copy(deep=True)
    changed.requirements.append("Different matrix requirements")
    with pytest.raises(ValueError, match="same input"):
        asyncio.run(Orchestrator(providers).run(changed, out, resume=True))
