"""Synthetic boundary and control-flow evidence; no service or model clients."""

import json
import runpy
import socket
import subprocess
from copy import deepcopy

import pytest

from spikes.phase2_issue55_composer.adapter import (
    Candidate,
    OfflineAdapter,
    digest,
    next_action,
    run,
)


def accepted(adapter):
    raw = adapter.candidate("valid")
    return raw, adapter.check_math(raw, adapter.validate(raw))


def test_observations_change_candidates_and_actions_without_changing_frozen_contract():
    adapter = OfflineAdapter()
    frozen = adapter.fixture.model_dump_json()
    candidates = []
    validate = adapter.validate

    def capture(raw):
        candidates.append(deepcopy(raw))
        return validate(raw)

    adapter.validate = capture
    result = run(adapter)
    assert result["status"] == "prepared_for_teacher"
    assert result["human_review_required"] and not result["exported"]
    assert (result["actions"], result["candidates"]) == (6, 3)
    assert [r["observation"]["code"] for r in result["receipts"]] == [
        "missing_condition",
        "work_given",
        "valid",
        "math_agreed",
    ]
    assert [e["action"] for e in result["events"]] == [
        "validate",
        "repair_conditions",
        "validate",
        "repair_student_work",
        "validate",
        "check_math",
    ]
    assert len({digest(c["question"]) for c in candidates}) == 3
    assert len(adapter.fixture.slot.objective) > 700
    for c in candidates:
        assert c["slot"] == adapter.fixture.slot.model_dump()
        assert c["required_student_work"] == adapter.fixture.required_student_work
        assert c["evidence_sha256"] == result["evidence_sha256"]
        assert c["question"]["answer"] == "B"
        assert c["question"]["solution"] == adapter.fixture.questions[0].solution
    assert adapter.fixture.model_dump_json() == frozen
    assert result == run()  # deterministic evidence from the public entry function


@pytest.mark.parametrize(
    "field,value",
    [
        ("objective", "Shortened objective"),
        ("level", "NB"),
        ("id", "P1-2"),
        ("curriculum_unit_ids", ["different-unit"]),
    ],
)
def test_rejects_objective_difficulty_and_slot_identity_drift(field, value):
    adapter = OfflineAdapter()
    raw = adapter.candidate("valid")
    raw["slot"][field] = value
    assert adapter.validate(raw).observation.code == "binding"


@pytest.mark.parametrize("change", ["work", "evidence", "key", "question_id", "solution"])
def test_rejects_locked_data_changes(change):
    adapter = OfflineAdapter()
    raw = adapter.candidate("valid")
    if change == "work":
        raw["required_student_work"].remove("construct_volume_model")
    elif change == "evidence":
        raw["evidence_sha256"] = "unaccepted-evidence"
    else:
        raw["question"][{"key": "answer", "question_id": "id", "solution": "solution"}[change]] = {
            "key": "A",
            "question_id": "P1-2",
            "solution": "Replacement explanation.",
        }[change]
    assert adapter.validate(raw).observation.code == "binding"


def test_existing_question_validator_rejects_bad_shape_before_script():
    adapter = OfflineAdapter()
    raw = adapter.candidate("valid")
    del raw["question"]["choices"]["D"]
    assert adapter.validate(raw).observation.code == "schema"
    assert next_action("schema") == "defer_to_teacher"


def test_unknown_prose_is_deferred_instead_of_assuming_semantic_correctness():
    adapter = OfflineAdapter()
    raw = adapter.candidate("valid")
    raw["question"]["stem"] += " The rate now changes with time."
    observation = adapter.validate(raw).observation
    assert observation.code == "unsupported"
    assert next_action(observation.code) == "defer_to_teacher"
    assert next_action("missing_condition") != next_action("work_given")


def test_different_observation_changes_the_run_instead_of_replaying_repairs():
    data = OfflineAdapter().fixture.model_dump(mode="json")
    data["scripted_findings"]["missing_condition"] = "unsupported"
    result = run(OfflineAdapter(data))
    assert [e["action"] for e in result["events"]] == ["validate"]
    assert result["status"] == "deferred_to_teacher" and result["artifacts"] is None


def test_normalized_duplicate_cannot_hide_behind_history_or_objective_evidence():
    adapter = OfflineAdapter()
    raw = adapter.candidate()
    adapter.validate(raw)
    raw["composer_history"].append("New wrapper, same question")
    raw["objective_evidence"] = "Another claim of coverage."
    raw["question"]["stem"] = "  " + raw["question"]["stem"].upper().replace(" ", "  ")
    assert adapter.validate(raw).observation.code == "duplicate"


def test_duplicate_against_outside_question_is_rejected():
    adapter = OfflineAdapter()
    raw = adapter.candidate("valid")
    raw["question"]["stem"] = adapter.fixture.questions[1].stem
    assert adapter.validate(raw).observation.code == "duplicate"


def test_duplicate_repair_is_charged_and_stops_without_patching():
    data = OfflineAdapter().fixture.model_dump(mode="json")
    data["stems"]["gives_model"] = data["stems"]["missing_condition"]
    result = run(OfflineAdapter(data))
    assert result["receipts"][-1]["observation"]["code"] == "duplicate"
    assert (result["actions"], result["candidates"]) == (3, 2)
    assert result["status"] == "deferred_to_teacher" and result["artifacts"] is None


@pytest.mark.parametrize("value,code", [("$10.0$", "math_disagreement"), ("$NaN$", "unsupported")])
def test_numeric_equivalent_distractors_cannot_pass_existing_string_distinctness(value, code):
    adapter = OfflineAdapter()
    raw = adapter.candidate("valid")
    raw["question"]["choices"]["A"] = value
    validation = adapter.validate(raw)
    assert validation.observation.code == "valid"  # existing typed shape and scripted stem pass
    receipt = adapter.check_math(raw, validation)
    assert receipt.observation.code == code
    assert next_action(code) == "defer_to_teacher"
    assert raw["question"]["answer"] == "B"
    with pytest.raises(ValueError, match="receipt"):
        adapter.patch({"P1-1": raw["question"]}, raw, receipt)


def test_receipts_are_code_issued_bound_to_content_and_not_teacher_approval():
    adapter = OfflineAdapter()
    raw, receipt = accepted(adapter)
    assert receipt.fake and receipt.issuer == "offline-scripted-code"
    assert receipt.candidate_sha256 == digest(raw)
    assert receipt.plan_sha256 == adapter.plan_hash
    assert receipt.evidence_sha256 == adapter.evidence_hash
    with pytest.raises(ValueError, match="receipt"):
        OfflineAdapter().patch({"P1-1": raw["question"]}, raw, receipt)
    forged = receipt.model_copy(deep=True)
    forged.observation.detail = "Invented success"
    with pytest.raises(ValueError, match="receipt"):
        adapter.patch({"P1-1": raw["question"]}, raw, forged)
    raw["question"]["stem"] += " Changed after checking."
    with pytest.raises(ValueError, match="receipt"):
        adapter.patch({"P1-1": raw["question"]}, raw, receipt)


def test_run_defers_disagreement_and_keeps_key_authority():
    adapter = OfflineAdapter()
    raw = adapter.candidate("valid")
    raw["question"]["choices"]["A"] = "$10.0$"
    adapter.candidate = lambda: deepcopy(raw)
    result = run(adapter)
    assert result["receipts"][-1]["observation"]["code"] == "math_disagreement"
    assert result["status"] == "deferred_to_teacher" and result["artifacts"] is None
    assert raw["question"]["answer"] == adapter.fixture.questions[0].answer == "B"


def test_patch_changes_target_and_preserves_every_outside_digest():
    adapter = OfflineAdapter()
    raw, receipt = accepted(adapter)
    before = {q.id: q.model_dump(mode="json") for q in adapter.fixture.questions}
    result = adapter.patch({"P1-1": raw["question"]}, raw, receipt)
    assert digest(result["questions"]["P1-1"]) != digest(before["P1-1"])
    assert result["outside_before"] == result["outside_after"] == {"P1-2": digest(before["P1-2"])}
    assert before["P1-2"] == result["questions"]["P1-2"]
    for replacements in [{}, {"P1-2": raw["question"]}, {**result["questions"]}]:
        with pytest.raises(ValueError, match="exactly"):
            adapter.patch(replacements, raw, receipt)
    changed = deepcopy(raw["question"])
    changed["stem"] += " Unchecked patch."
    with pytest.raises(ValueError, match="exactly"):
        adapter.patch({"P1-1": changed}, raw, receipt)


@pytest.mark.parametrize("limits", [{"max_actions": 5}, {"max_candidates": 2}])
def test_bounded_exhaustion_has_no_patch_or_export(limits):
    data = OfflineAdapter().fixture.model_dump(mode="json")
    data["policy"].update(limits)
    adapter = OfflineAdapter(data)
    result = run(adapter)
    assert result["status"] == "deferred_to_teacher" and result["artifacts"] is None
    assert result["actions"] <= data["policy"]["max_actions"]
    assert result["candidates"] <= data["policy"]["max_candidates"]
    assert result["human_review_required"] and not result["exported"]


def test_adapter_also_enforces_budget_for_direct_tool_calls():
    adapter = OfflineAdapter()
    raw = adapter.candidate()
    for _ in range(adapter.fixture.policy.max_candidates):
        adapter.validate(raw)
    with pytest.raises(ValueError, match="budget"):
        adapter.validate(raw)


def test_snapshots_and_returned_receipts_do_not_alias_private_state():
    adapter = OfflineAdapter()
    before = (adapter.plan_hash, adapter.evidence_hash)
    detached = adapter.fixture
    detached.slot.objective = "Truncated"
    detached.evidence.text = "Changed evidence"
    raw, receipt = accepted(adapter)
    receipt.observation.code = "math_disagreement"
    assert before == (adapter.plan_hash, adapter.evidence_hash)
    assert adapter.receipts[-1].observation.code == "math_agreed"
    assert Candidate.model_validate(raw).slot.objective != "Truncated"
    assert json.loads(adapter.fixture.model_dump_json())["schema_version"] == "composer-fixture-v1"


def test_real_entry_point_with_network_and_subprocesses_denied(monkeypatch, capsys):
    def denied(*args, **kwargs):
        pytest.fail("Offline prototype attempted network or subprocess I/O")

    monkeypatch.setattr(socket.socket, "connect", denied)
    monkeypatch.setattr(socket.socket, "connect_ex", denied)
    monkeypatch.setattr(socket, "create_connection", denied)
    monkeypatch.setattr(socket, "getaddrinfo", denied)
    monkeypatch.setattr(subprocess, "Popen", denied)
    runpy.run_module("spikes.phase2_issue55_composer", run_name="__main__")
    result = json.loads(capsys.readouterr().out)
    assert result["stage"] == "pre-G1-offline-only"
    assert result["status"] == "prepared_for_teacher"
    assert all(r["fake"] for r in result["receipts"])
