"""Positive controls and boundary faults; no network or model fixtures required."""

import json

import pytest
from pydantic import ValidationError

from .__main__ import run
from .fixtures import POLICY, REPAIR_FIELDS, artifacts, issue, observation, state
from .reviewer import (
    Acceptance,
    Artifact,
    MockDesk,
    Policy,
    ScriptedResponse,
    TypedIssue,
    adjudicate,
    advance,
    recheck,
    validate_issue,
)


@pytest.fixture
def case():
    r1, r2 = artifacts()
    return r1, r2, recheck(r1, r2, REPAIR_FIELDS), issue(r2), MockDesk(POLICY)


def respond(desk, current, artifact, scope, role="solver", value="10"):
    return desk.request(
        current,
        artifact,
        scope,
        ScriptedResponse(
            role=role,
            value=value,
            claim="Synthetic role claim only.",
        ),
    )


def test_real_reviewissue_adapter_roundtrip_and_positive_proof(case):
    _, r2, plan, current, desk = case
    assert TypedIssue.model_validate_json(current.model_dump_json()) == current
    assert current.blocking and current.target == current.repair_owner == "composer"
    validate_issue(current, r2)
    receipt = respond(desk, current, r2, plan.scope)
    assert adjudicate(current, r2, desk, receipt, plan.scope).status == "supported"
    assert adjudicate(current, r2, desk, receipt, plan.scope).human_review_required


@pytest.mark.parametrize(
    "change",
    [
        {"target_id": "q404"},
        {"target_id": "q2"},
        {"field": "missing"},
        {"observed_value": "999"},
        {"observed_value": 10},
        {"observed_value": True},
        {"target": "solver"},
        {"repair_owner": "solver"},
        {"question_id": "q2"},
        {"visual_id": "v1"},
        {"claim_kind": "proven"},
        {"unexpected": "field"},
        {"schema_version": "v2"},
    ],
)
def test_reject_wrong_issue_binding_shape_owner_or_value(case, change):
    _, r2, _, current, _ = case
    with pytest.raises((ValueError, ValidationError)):
        validate_issue(current.model_copy(update=change), r2)


@pytest.mark.parametrize("binding_change", [{"revision": 1}, {"artifact_sha256": "a" * 64}])
def test_revision_and_hash_are_independently_required(case, binding_change):
    _, r2, _, current, _ = case
    binding = current.binding.model_copy(update=binding_change)
    with pytest.raises(ValueError, match="stale revision/hash"):
        validate_issue(current.model_copy(update={"binding": binding}), r2)


@pytest.mark.parametrize(
    "change",
    [
        {"value": "999"},
        {"path": "q2.answer"},
        {"reads": ("q2.answer",)},
    ],
)
def test_stale_unrelated_or_wrong_evidence_rejected(case, change):
    _, r2, _, current, _ = case
    evidence = current.evidence_refs[0].model_copy(update=change)
    with pytest.raises(ValueError):
        validate_issue(current.model_copy(update={"evidence_refs": (evidence,)}), r2)


def test_old_evidence_cannot_be_relabeled_for_new_issue(case):
    r1, r2, _, current, _ = case
    with pytest.raises(ValueError, match="stale or unrelated evidence"):
        validate_issue(current.model_copy(update={"evidence_refs": (observation(r1, "q1"),)}), r2)


def test_exact_changed_fields_and_transitive_passage_closure(case):
    r1, r2, plan, _, _ = case
    assert plan.changed == {"p1.text", "q1.answer"}
    assert plan.scope == {"p1.text", "q1.stem", "q1.answer", "q2.stem", "q2.answer"}
    assert plan.preserved_hashes == {"q3": r1.object_hashes()["q3"]}
    assert plan.preserved_hashes["q3"] == r2.object_hashes()["q3"]
    assert r1.model_dump() == artifacts()[0].model_dump()  # r1 preserved in full


def test_unauthorized_change_cannot_expand_its_own_repair_scope(case):
    r1, r2, _, _, _ = case
    data = r2.model_dump()
    data["objects"][3]["fields"]["answer"] = "99"
    with pytest.raises(ValueError, match="outside authorized scope"):
        recheck(r1, Artifact.model_validate(data), REPAIR_FIELDS)


def test_reference_move_keeps_old_passage_dependencies(case):
    r1, _, _, _, _ = case
    data = r1.model_dump()
    data["objects"] += ({"id": "p2", "kind": "passage", "fields": {"text": "1,1"}},)
    r1 = Artifact.model_validate(data)
    data = r1.model_dump()
    data["revision"] = 2
    data["objects"][0]["fields"]["text"] = "3,3,3"
    data["objects"][1]["fields"]["passage_id"] = "p2"
    allowed = frozenset({"p1.text", "q1.passage_id"})
    plan = recheck(r1, Artifact.model_validate(data), allowed)
    assert {"q1.stem", "q1.answer", "q2.stem", "q2.answer"} <= plan.scope
    assert set(plan.preserved_hashes) == {"p2", "q3"}


def test_new_revision_hash_clears_review_even_without_content_changes(case):
    r1, _, _, _, _ = case
    data = r1.model_dump()
    data["revision"] = 2
    updated, plan, _ = advance(state(r1), r1, Artifact.model_validate(data), frozenset())
    assert not plan.changed and not plan.scope
    assert updated.binding != r1.binding
    assert updated.review is updated.approval is None


def test_answer_only_edit_does_not_recheck_siblings(case):
    r1, _, _, _, _ = case
    data = r1.model_dump()
    data["revision"] = 2
    data["objects"][1]["fields"]["answer"] = "9"
    plan = recheck(r1, Artifact.model_validate(data), frozenset({"q1.answer"}))
    assert plan.scope == plan.changed == {"q1.answer"}
    assert set(plan.preserved_hashes) == {"p1", "q2", "q3"}


def test_stem_edit_rechecks_dependent_answer_only(case):
    r1, _, _, _, _ = case
    data = r1.model_dump()
    data["revision"] = 2
    data["objects"][1]["fields"]["stem"] = "A revised prompt."
    assert recheck(r1, Artifact.model_validate(data), frozenset({"q1.stem"})).scope == {
        "q1.stem",
        "q1.answer",
    }


def test_new_hash_invalidates_prior_review_approval_and_dependent_evidence(case):
    r1, r2, _, _, _ = case
    updated, _, invalid = advance(state(r1), r1, r2, REPAIR_FIELDS)
    assert set(invalid) == {"snapshot-1-q1", "snapshot-1-q2"}
    assert updated.review is updated.approval is None
    assert updated.binding == r2.binding != r1.binding
    assert [e.id for e in updated.evidence] == ["snapshot-1-q3"]
    assert updated.evidence[0].binding == r1.binding  # no silent promotion
    with pytest.raises(ValueError, match="stale state"):
        advance(state(r2), r1, r2, REPAIR_FIELDS)


@pytest.mark.parametrize(
    "mutation",
    [
        lambda data: data.update(revision=3),
        lambda data: data.update(objects=data["objects"][:-1]),
        lambda data: data["objects"][1]["fields"].update(passage_id="missing"),
        lambda data: data["objects"][1]["fields"].update(answer=True),
    ],
)
def test_unsupported_structure_types_and_revision_rejected(case, mutation):
    r1, r2, _, _, _ = case
    data = r2.model_dump()
    mutation(data)
    with pytest.raises(ValueError):
        recheck(r1, Artifact.model_validate(data), REPAIR_FIELDS)


@pytest.mark.parametrize(
    "change",
    [
        {"id": "forged"},
        {"path": "q3.answer"},
        {"value": "999"},
        {"role": "composer"},
        {"issue_id": "different"},
        {"scope": ("q3.answer",)},
        {"request_sha256": "b" * 64},
        {"issue_sha256": "b" * 64},
        {"claim": "forged claim"},
    ],
)
def test_forged_receipt_fields_rejected(case, change):
    _, r2, plan, current, desk = case
    receipt = respond(desk, current, r2, plan.scope)
    with pytest.raises(ValueError, match="forged or foreign"):
        desk.verify(receipt.model_copy(update=change), current, r2, plan.scope)


def test_genuine_receipts_rejected_for_foreign_ledger_scope_issue_or_new_hash(case):
    r1, r2, plan, current, desk = case
    receipt = respond(desk, current, r2, plan.scope)
    with pytest.raises(ValueError, match="foreign"):
        MockDesk(POLICY).verify(receipt, current, r2, plan.scope)
    with pytest.raises(ValueError, match="out-of-scope"):
        desk.verify(receipt, current, r2, {"q1.answer"})
    different_acceptance = current.model_copy(
        update={
            "acceptance": Acceptance(checker="equals", expected="10"),
        }
    )
    with pytest.raises(ValueError, match="wrong-issue"):
        desk.verify(receipt, different_acceptance, r2, plan.scope)
    old_issue = issue(r1, expected="9")
    old_receipt = respond(desk, old_issue, r1, plan.scope, value="8")
    with pytest.raises(ValueError, match="stale"):
        desk.verify(old_receipt, current, r2, plan.scope)


def test_genuine_wrong_value_receipt_is_rejected_without_resolving_disagreement(case):
    _, r2, plan, current, desk = case
    receipt = respond(desk, current, r2, plan.scope, value="11")
    with pytest.raises(ValueError, match="wrong receipt value; disagreement remains unresolved"):
        adjudicate(current, r2, desk, receipt, plan.scope)
    assert current.claim_kind == "hypothesis" and r2.read("q1.answer") == "10"


@pytest.mark.parametrize(
    "checker,role,kind,status",
    [
        ("equals", "composer", "hypothesis", "unresolved"),
        ("equals", "solver", "hypothesis", "unresolved"),
        ("passage_sum", "composer", "hypothesis", "unresolved"),
        ("passage_sum", "solver", "hypothesis", "supported"),
        ("equals", "composer", "observation", "supported"),
    ],
)
def test_claim_kind_and_independent_proof_control_resolution(case, checker, role, kind, status):
    _, r2, plan, _, desk = case
    current = issue(r2, checker=checker, kind=kind)
    receipt = respond(desk, current, r2, plan.scope, role=role)
    assert adjudicate(current, r2, desk, receipt, plan.scope).status == status


def test_wrong_acceptance_never_becomes_supported(case):
    _, r2, plan, _, desk = case
    current = issue(r2, expected="999")
    receipt = respond(desk, current, r2, plan.scope)
    assert adjudicate(current, r2, desk, receipt, plan.scope).status == "unresolved"


def test_passage_dependency_recheck_does_not_accept_unchanged_stale_answer(case):
    _, r2, plan, _, desk = case
    current = issue(r2, "q2")
    receipt = respond(desk, current, r2, plan.scope, value="9")
    assert current.path in plan.scope and current.path not in plan.changed
    assert adjudicate(current, r2, desk, receipt, plan.scope).status == "unresolved"


def test_missing_evidence_and_exhausted_budget_defer_with_human_required(case):
    _, r2, plan, current, desk = case
    no_evidence = current.model_copy(update={"evidence_refs": ()})
    receipt = respond(desk, no_evidence, r2, plan.scope)
    assert adjudicate(no_evidence, r2, desk, receipt, plan.scope).status == "defer_human_review"
    desk = MockDesk(Policy(parent_responses=0))
    receipt = respond(desk, current, r2, plan.scope)
    assert receipt is None and desk.used == 0
    assert adjudicate(current, r2, desk, receipt, plan.scope).human_review_required
    assert adjudicate(current, r2, desk, receipt, plan.scope).status == "defer_human_review"


def test_parent_budget_caps_all_single_response_children(case):
    _, r2, plan, current, _ = case
    desk = MockDesk(Policy(parent_responses=2))
    assert respond(desk, current, r2, plan.scope) is not None
    assert respond(desk, current, r2, plan.scope) is not None
    assert respond(desk, current, r2, plan.scope) is None
    assert desk.used == 2
    with pytest.raises(ValidationError):
        Policy(parent_responses=2, child_responses=2)


@pytest.mark.parametrize(
    "target,field,value",
    [
        (0, "text", "unsupported passage"),
        (1, "stem", "Multiply the passage integers."),
    ],
)
def test_unsupported_proof_evidence_defers(case, target, field, value):
    _, r2, plan, _, desk = case
    data = r2.model_dump()
    data["objects"][target]["fields"][field] = value
    artifact = Artifact.model_validate(data)
    current = issue(artifact)
    receipt = respond(desk, current, artifact, plan.scope)
    assert adjudicate(current, artifact, desk, receipt, plan.scope).status == "defer_human_review"


@pytest.mark.parametrize(
    "kwargs",
    [
        {"parent": "solver"},
        {"parent": "composer"},
        {"hop": 0},
        {"hop": 2},
        {"tools": ("publish",)},
        {"tools": ("delegate",)},
    ],
)
def test_mock_one_hop_no_self_delegation_and_no_tools(case, kwargs):
    _, r2, plan, current, desk = case
    with pytest.raises(ValueError, match="one-hop"):
        desk.request(
            current,
            r2,
            plan.scope,
            ScriptedResponse(
                role="solver",
                value="10",
                claim="Mock only.",
            ),
            **kwargs,
        )
    assert desk.used == 0


def test_solver_projection_contains_no_writer_key_issue_acceptance_or_prior_claims(case):
    _, r2, plan, _, desk = case
    data = r2.model_dump()
    data["objects"][1]["fields"]["answer"] = "WRITER_KEY_SENTINEL"
    r2 = Artifact.model_validate(data)
    current = issue(r2, expected="ACCEPTANCE_SENTINEL")
    receipt = respond(desk, current, r2, plan.scope)
    packet = desk.packet(receipt)
    assert set(packet) == {"binding", "target_id", "stem", "passage"}
    assert packet["passage"] == "2,3,5"
    assert "SENTINEL" not in json.dumps(packet)
    packet["passage"] = "tampered"
    assert desk.packet(receipt)["passage"] == "2,3,5"


def test_out_of_scope_request_rejected_before_budget_consumption(case):
    _, r2, _, current, desk = case
    with pytest.raises(ValueError, match="out-of-scope"):
        respond(desk, current, r2, frozenset({"q3.answer"}))
    assert desk.used == 0


def test_demo_has_complete_conservative_handoff():
    result = run()
    assert result["mock_responses"] == POLICY.parent_responses
    assert result["role_agreement"]["status"] == "unresolved"
    assert result["independent_proof"]["status"] == "supported"
    assert result["q2_recheck"]["status"] == "unresolved"
    assert result["budget_exhausted"]["status"] == "defer_human_review"
    assert result["human_review_required"]
    assert result["prior_review"] is result["prior_approval"] is None
