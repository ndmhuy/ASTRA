import asyncio
import json
from hashlib import sha256

import pytest
from pydantic import ValidationError

from exam_baseline.core.contracts import Completion, ProviderError
from exam_baseline.thpt.runtime import ContractError, RecordingProvider
from exam_baseline.vact import template
from exam_baseline.vact.agents import ComposerAgent, SolverAgent
from exam_baseline.vact.models import Request, Section
from exam_baseline.vact.orchestrator import Orchestrator
from exam_baseline.vact.rendering import render
from exam_baseline.vact.schema import compact_schema
from tests.paths import ROOT


def request():
    return Request.model_validate_json((ROOT / "examples/vact/request.json").read_bytes())


def section(batch):
    passages = [
        dict(
            id=g.id,
            heading=f"Fixture {g.id}",
            text=(
                "This is synthetic contract-test data, not an exam for students. "
                "Every item in this group uses the stated numbers: 1, 2, 3 and 4."
            ),
        )
        for g in batch.groups
        if g.shared
    ]
    for p in passages:
        if p["id"] == "g97_99":
            p["table"] = dict(columns=["Label", "Value"], rows=[["A", "$1$"], ["B", "$2$"]])
    questions = []
    for g in batch.groups:
        for i in range(g.start, g.end + 1):
            questions.append(
                dict(
                    id=f"q{i}",
                    stem=f"Contract fixture question {i}: compute $1+1$.",
                    choices=dict(A="$2$", B="$3$", C="$4$", D="$5$"),
                    answer="A",
                    solution="PRIVATE_COMPOSER_REASONING",
                    passage_id=g.id if g.shared else None,
                    illustration_request="Plot a line y=x." if i == 1 else None,
                )
            )
    return Section.model_validate(dict(questions=questions, passages=passages))


def test_exact_template_plan_and_frame():
    raw = template.original()
    assert sha256(raw).hexdigest() == template.TEMPLATE_SHA256
    assert [i for b in template.batches() for i in b.ids] == [f"q{i}" for i in range(1, 121)]
    assert [
        sum(len(b.ids) for b in template.batches() if b.section == s) for s in template.SECTIONS
    ] == [30, 30, 30, 12, 18]
    assert all(len(b.ids) <= 12 for b in template.batches())
    parts = {s: f"NEW_{s}" for s in template.SECTIONS}
    generated = template.assemble(parts)
    cursor = 0
    for s, (a, b) in zip(template.SECTIONS, template.spans(raw), strict=True):
        prefix = raw[cursor:a]
        assert generated.startswith(prefix + parts[s].encode())
        generated = generated[len(prefix) + len(parts[s]) :]
        cursor = b
    assert generated == raw[cursor:]


def test_matrix_and_group_bindings_reject_missing_data():
    data = request().model_dump()
    data["slots"][0]["part"] = "invalid"
    with pytest.raises(ValidationError):
        Request.model_validate(data)
    batch = next(b for b in template.batches() if b.id == "TV_21_30")
    agent = ComposerAgent()
    scope = agent.data(request(), batch.id, "reference", None)
    model = agent.contract(scope)
    output = section(batch).model_dump()
    model.model_validate(output)
    output["questions"][0]["passage_id"] = "g26_30"
    with pytest.raises(ValidationError):
        model.model_validate(output)
    output = section(batch).model_dump()
    output["passages"].pop()
    with pytest.raises(ValidationError):
        model.model_validate(output)


class Scripted:
    name = model = "offline-vact-contract-fixture"
    parameters = {}

    def __init__(self, role, correct=False):
        self.role = role
        self.correct = correct
        self.calls = []

    async def complete(self, prompt):
        data = json.loads(prompt.user)
        self.calls.append(data)
        if self.role == "composer":
            batch = next(b for b in template.batches() if b.id == data["part"])
            result = section(batch).model_dump()
        elif self.role == "illustrator":
            result = dict(
                drawings=[
                    dict(
                        question_id=r["question_id"],
                        latex=(r"\begin{tikzpicture}\draw (0,0)--(1,1);\end{tikzpicture}"),
                    )
                    for r in data["requests"]
                ]
            )
        elif self.role == "solver":
            assert "PRIVATE_COMPOSER_REASONING" not in prompt.user
            assert all("answer" not in q and "solution" not in q for q in data["questions"])
            for q in data["questions"]:
                if q["passage_id"]:
                    assert q["passage_id"] in {p["id"] for p in data["passages"]}
            result = dict(
                entries=[
                    dict(
                        question_id=i, answer="A", reasoning="Independent fixture.", status="solved"
                    )
                    for i in data["question_ids"]
                ]
            )
        else:
            assert len(data["passages"]) == 21
            assert len(data["questions"]) == 120
            result = dict(
                checked_ids=[f"q{i}" for i in range(1, 121)],
                decision="needs_revision" if self.correct else "approved",
                issues=["q1: revise this test fixture"] if self.correct else [],
            )
        return Completion(text=json.dumps(result), model="offline-vact-contract-fixture")


@pytest.mark.parametrize("correction", [False, True])
def test_full_120_question_pipeline_and_once_only_review(tmp_path, correction):
    providers = {
        r: Scripted(r, correction) for r in ("composer", "illustrator", "solver", "reviewer")
    }
    out = tmp_path / "exam"
    report = asyncio.run(Orchestrator(providers).run(request(), out))
    assert report["execution_status"] == "completed"
    assert report["human_review_required"]
    assert report["reviewer_feedback_sent"] == correction
    assert len(providers["reviewer"].calls) == 1
    assert len(providers["composer"].calls) == len(template.batches()) * (2 if correction else 1)
    source = (out / "de_thi.tex").read_text("utf-8")
    assert source.count(r"\textbf{Câu ") == 120
    assert "PRIVATE_COMPOSER_REASONING" not in source
    assert r"\begin{tabular}" in source and r"\begin{tikzpicture}" in source
    assert r"\usepackage{fontspec}" in source
    assert "3.2. SUY LUẬN KHOA HỌC" in source
    answers = json.loads((out / "dap_an_va_loi_giai.json").read_text("utf-8"))
    assert len(answers["composer"]) == 120 and len(answers["passages"]) == 21
    for call in providers["composer"].calls:
        feedback = call.get("feedback")
        if feedback:
            assert {q["id"] for q in feedback["previous_questions"]} == set(call["question_ids"])


def test_missing_requested_drawing_prevents_export():
    from exam_baseline.vact.models import Illustrations

    with pytest.raises(ValueError, match="bindings"):
        render([section(b) for b in template.batches()], Illustrations(), "unicode_times")


def test_compact_wire_schema_keeps_field_names_and_local_count_validation():
    schema = {
        "title": "Metadata",
        "type": "object",
        "properties": {
            "title": {"type": "string", "maxLength": 20},
        },
        "required": ["title"],
    }
    compact = compact_schema(schema)
    assert compact["properties"]["title"] == {"type": "string"}
    assert compact["required"] == ["title"]
    batch = next(b for b in template.batches() if b.id == "TV_21_30")
    agent = ComposerAgent()
    data = agent.data(request(), batch.id, "reference", None)
    model = agent.contract(data)
    assert "maxItems" not in agent.wire_schema(model.model_json_schema())["properties"]["questions"]
    invalid = section(batch).model_dump()
    invalid["questions"].pop()
    with pytest.raises(ValidationError):
        model.model_validate(invalid)


def test_solver_concurrency_limit_and_order(tmp_path):
    class DelayedSolver(Scripted):
        active = maximum = 0

        async def complete(self, prompt):
            self.active += 1
            self.maximum = max(self.maximum, self.active)
            try:
                await asyncio.sleep(0.002)
                return await super().complete(prompt)
            finally:
                self.active -= 1

    providers = {r: Scripted(r) for r in ("composer", "illustrator", "reviewer")}
    solver = DelayedSolver("solver")
    providers["solver"] = solver
    report = asyncio.run(Orchestrator(providers).run(request(), tmp_path / "exam"))
    assert report["execution_status"] == "completed"
    assert solver.maximum == request().solver_concurrency


def test_missing_shared_data_triggers_one_schema_correction():
    batch = next(b for b in template.batches() if b.id == "TV_21_30")
    agent = ComposerAgent()
    data = agent.data(request(), batch.id, "reference", None)
    correct = section(batch).model_dump()
    invalid = {**correct, "passages": []}

    class Repair:
        calls = 0

        async def complete(self, prompt):
            self.calls += 1
            payload = json.loads(prompt.user)
            if self.calls == 2:
                assert payload["contract_feedback"]["fields"]
            return Completion(
                text=json.dumps(invalid if self.calls == 1 else correct), model="fixture"
            )

    provider = Repair()
    result, _ = asyncio.run(agent.run(provider, data))
    assert provider.calls == 2 and len(result.passages) == 2


def test_legacy_range_prefix_is_normalized_without_changing_content():
    batch = next(b for b in template.batches() if b.id == "TO_73_84")
    agent = ComposerAgent()
    model = agent.contract(agent.data(request(), batch.id, "reference", None))
    data = section(batch).model_dump()
    texts = [p["text"] for p in data["passages"]]
    for passage in data["passages"]:
        passage["id"] = "p" + passage["id"][1:]
    for question in data["questions"]:
        question["passage_id"] = "p" + question["passage_id"][1:]
    validated = model.model_validate(data)
    assert [p.id for p in validated.passages] == [g.id for g in batch.groups]
    assert [p.text for p in validated.passages] == texts
    data["passages"][0]["id"] = "p73_75"
    with pytest.raises(ValidationError):
        model.model_validate(data)


def test_wire_schema_limits_shared_ids_to_actual_template_groups():
    batch = next(b for b in template.batches() if b.id == "TO_73_84")
    agent = ComposerAgent()
    data = agent.data(request(), batch.id, "reference", None)
    wire = agent.prepare_schema(agent.contract(data).model_json_schema(), data)
    assert wire["$defs"]["Passage"]["properties"]["id"]["enum"] == [g.id for g in batch.groups]
    assert "p1" not in wire["$defs"]["Passage"]["properties"]["id"]["enum"]


def test_shared_passage_and_table_cannot_hide_unwrapped_formulas():
    from exam_baseline.vact.models import Passage, Table

    with pytest.raises(ValidationError):
        Passage(id="g106_108", text="delta P = R P^2 / (U^2 cos^2 phi)")
    with pytest.raises(ValidationError):
        Table(columns=["Quantity", "Formula"], rows=[["growth", "r=(Nn/N0)^(1/n)-1"]])


class Sequence:
    """Return prepared Composer replies and keep what each call asked for."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.payloads = []

    async def complete(self, prompt):
        self.payloads.append(json.loads(prompt.user))
        return Completion(text=json.dumps(self.replies.pop(0)), model="fixture")


def math_batch():
    batch = next(b for b in template.batches() if b.id == "TO_73_84")
    agent = ComposerAgent()
    return agent, agent.data(request(), batch.id, "reference", None), section(batch).model_dump()


def pick(full, questions=(), passages=()):
    return dict(
        questions=[q for q in full["questions"] if q["id"] in questions],
        passages=[p for p in full["passages"] if p["id"] in passages],
    )


def test_truncated_batch_repair_requests_only_what_is_still_missing():
    agent, data, full = math_batch()
    ids = data["question_ids"]
    provider = Sequence(
        pick(full, ids[:4], ["g73_74", "g75_76"]),
        pick(full, ids[4:6], ["g77_78"]),
        pick(full, ids[6:], ["g79_81", "g82_84"]),
    )
    result, _ = asyncio.run(agent.run(provider, data, max_attempts=3))
    assert result.model_dump() == full
    second, third = provider.payloads[1:]
    assert second["question_ids"] == ids[4:]
    assert [s["id"] for s in second["slots"]] == ids[4:]
    assert second["contract_feedback"]["required_passage_ids"] == ["g77_78", "g79_81", "g82_84"]
    assert second["output_schema"]["properties"]["questions"]["minItems"] == 8
    assert third["question_ids"] == ids[6:]
    assert third["contract_feedback"]["required_passage_ids"] == ["g79_81", "g82_84"]


def test_invalid_question_repair_keeps_its_passage_and_ignores_unrequested_items():
    agent, data, full = math_batch()
    broken = json.loads(json.dumps(full))
    broken["questions"][3]["solution"] = "Ta có y = x^2 + 1."
    rewritten = json.loads(json.dumps(full))
    for question in rewritten["questions"]:
        question["stem"] += " (rewritten)"
    provider = Sequence(broken, rewritten)
    result, _ = asyncio.run(agent.run(provider, data, max_attempts=3))
    repair = provider.payloads[1]
    assert repair["question_ids"] == ["q76"]
    assert repair["contract_feedback"]["required_passage_ids"] == []
    assert [p["id"] for p in repair["contract_feedback"]["fixed_passages"]] == ["g75_76"]
    assert repair["contract_feedback"]["fields"][0]["id"] == "q76"
    assert [q.stem.endswith("(rewritten)") for q in result.questions].count(True) == 1
    assert result.passages[1].text == full["passages"][1]["text"]


def test_placeholder_solution_is_repaired_and_flagged_only_when_it_persists(tmp_path):
    agent, data, full = math_batch()
    stub = json.loads(json.dumps(full))
    stub["questions"][0]["solution"] = "placeholder"
    fixed = pick(full, ["q73"])
    provider = Sequence(stub, fixed)
    result, _ = asyncio.run(agent.run(provider, data, max_attempts=3))
    assert provider.payloads[1]["question_ids"] == ["q73"]
    assert "placeholder" not in json.dumps(provider.payloads[1]["contract_feedback"])
    assert result.questions[0].solution == full["questions"][0]["solution"]

    warnings = []
    calls = []
    traced = RecordingProvider(
        Sequence(stub, pick(stub, ["q73"]), pick(stub, ["q73"])),
        "composer",
        1,
        calls,
        tmp_path,
        on_warnings=warnings.extend,
    )
    result, _ = asyncio.run(agent.run(traced, data, max_attempts=3))
    assert result.questions[0].solution == "placeholder"
    assert [(w["code"], w["questionId"]) for w in warnings] == [("placeholder_content", "q73")]


def test_failed_batch_is_named_even_when_a_later_batch_reported_progress(tmp_path):
    class OneBatchFails(Scripted):
        async def complete(self, prompt):
            part = json.loads(prompt.user)["part"]
            if part == "TO_73_84":
                await asyncio.sleep(0.05)
                return Completion(text="{}", model="fixture")
            if part == "SCIENCE_115_120":
                await asyncio.sleep(5)
            return await super().complete(prompt)

    providers = {r: Scripted(r) for r in ("illustrator", "solver", "reviewer")}
    providers["composer"] = OneBatchFails("composer")
    with pytest.raises(ContractError):
        asyncio.run(Orchestrator(providers).run(request(), tmp_path / "exam"))
    report = json.loads((tmp_path / "exam/_internal/result.json").read_text("utf-8"))
    assert report["active_part"] == "TO_73_84"


def test_doubly_escaped_newline_is_not_read_as_tex():
    from exam_baseline.vact.models import Question

    _, _, full = math_batch()
    item = {**full["questions"][0], "solution": "Bước 1: $x \\neq 0$.\\n\\nBước 2: xong."}
    assert Question.model_validate(item).solution == "Bước 1: $x \\neq 0$.\n\nBước 2: xong."
    with pytest.raises(ValidationError):
        Question.model_validate({**item, "solution": "Ta có x \\neq 0."})


@pytest.mark.parametrize("part", ["LOGIC_91_102", "TO_61_72"])
def test_reply_that_hits_the_output_limit_is_split_into_smaller_requests(part, tmp_path):
    batch = next(b for b in template.batches() if b.id == part)
    agent = ComposerAgent()
    data = agent.data(request(), batch.id, "reference", None)
    full = section(batch).model_dump()

    class Truncated:
        payloads = []

        async def complete(self, prompt):
            payload = json.loads(prompt.user)
            self.payloads.append(payload)
            if len(self.payloads) == 1:
                raise ProviderError("provider_output_limit", "Stopped at the token limit.")
            groups = [p["id"] for p in full["passages"]]
            if "contract_feedback" in payload:
                groups = payload["contract_feedback"]["required_passage_ids"]
            reply = pick(full, payload["question_ids"], groups)
            return Completion(text=json.dumps(reply), model="fixture")

    provider = Truncated()
    calls = []
    traced = RecordingProvider(provider, "composer", 1, calls, tmp_path)
    result, _ = asyncio.run(agent.run(traced, data, max_attempts=5))
    assert result.model_dump() == full
    first, second, third = provider.payloads
    assert len(second["question_ids"]) == 6
    assert sorted(second["question_ids"] + third["question_ids"]) == sorted(first["question_ids"])


def test_other_provider_errors_are_not_split():
    agent, data, _ = math_batch()

    class Refused:
        calls = 0

        async def complete(self, prompt):
            self.calls += 1
            raise ProviderError("provider_refusal", "Refused.")

    provider = Refused()
    with pytest.raises(ProviderError):
        asyncio.run(agent.run(provider, data, max_attempts=5))
    # Asked once more unchanged, then surfaced; never split or reworded.
    assert provider.calls == 2


def test_solver_receipts_are_neither_requested_nor_validated():
    agent = SolverAgent()
    contract = agent.contract({"question_ids": ["q61"]})
    assert "calculation" not in json.dumps(agent.wire_schema(contract.model_json_schema()))
    entry = {"question_id": "q61", "reasoning": "Vì $x=1$.", "answer": "A", "status": "solved"}
    bad = {**entry, "calculation": {"inputs": {"a": "sqrt(3)"}, "expression": "a"}}
    assert contract.model_validate({"entries": [bad]}).entries[0].calculation is None


def test_composer_schema_asks_for_passages_before_questions():
    agent = ComposerAgent()
    data = agent.data(request(), "LOGIC_91_102", "reference", None)
    schema = agent.contract(data).model_json_schema()
    for wire in (schema, agent.prepare_schema(schema, data)):
        assert list(wire["properties"]) == ["passages", "questions"]


def test_rejected_equation_names_the_place_to_fix():
    _, _, full = math_batch()
    item = {**full["questions"][0], "stem": "Tính tốc độ trong giai đoạn (n = 4 năm)."}
    from exam_baseline.vact.models import Question

    with pytest.raises(ValidationError, match=r"near '.*\(n = 4 năm"):
        Question.model_validate(item)
