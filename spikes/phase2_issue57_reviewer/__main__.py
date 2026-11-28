"""Run from the repository root: python -m spikes.phase2_issue57_reviewer."""

import json

from .fixtures import POLICY, REPAIR_FIELDS, artifacts, issue, state
from .reviewer import MockDesk, ScriptedResponse, adjudicate, advance


def run() -> dict:
    r1, r2 = artifacts()
    current, plan, invalid = advance(state(r1), r1, r2, REPAIR_FIELDS)
    desk = MockDesk(POLICY)
    disputed = issue(r2)
    acknowledgment = desk.request(
        disputed,
        r2,
        plan.scope,
        ScriptedResponse(
            role="composer",
            value="10",
            claim="I agree with the new key.",
        ),
    )
    unresolved = adjudicate(disputed, r2, desk, acknowledgment, plan.scope)
    proof = desk.request(
        disputed,
        r2,
        plan.scope,
        ScriptedResponse(
            role="solver",
            value="10",
            claim="Scripted sum: 2+3+5=10.",
        ),
    )
    supported = adjudicate(disputed, r2, desk, proof, plan.scope)
    dependent = issue(r2, "q2")
    missing = adjudicate(dependent, r2, desk, None, plan.scope)
    dependent_receipt = desk.request(
        dependent,
        r2,
        plan.scope,
        ScriptedResponse(
            role="solver",
            value="9",
            claim="Scripted stale total; must not satisfy the new passage.",
        ),
    )
    dependent_outcome = adjudicate(dependent, r2, desk, dependent_receipt, plan.scope)
    exhausted = desk.request(
        dependent,
        r2,
        plan.scope,
        ScriptedResponse(
            role="solver",
            value="10",
            claim="Budget must prevent this response.",
        ),
    )
    deferred = adjudicate(dependent, r2, desk, exhausted, plan.scope)
    forged = proof.model_copy(update={"value": "999"})
    try:
        desk.verify(forged, disputed, r2, plan.scope)
    except ValueError as exc:
        rejected = str(exc)
    else:
        raise AssertionError("forged receipt was accepted")
    return {
        "mode": "pre-G1 offline synthetic evidence only",
        "r1": r1.binding.model_dump(),
        "r2": r2.binding.model_dump(),
        "changed_fields": sorted(plan.changed),
        "recheck_fields": sorted(plan.scope),
        "preserved_object_hashes": plan.preserved_hashes,
        "invalidated_evidence": invalid,
        "retained_evidence_old_binding": [e.id for e in current.evidence],
        "prior_review": current.review,
        "prior_approval": current.approval,
        "role_agreement": unresolved.model_dump(),
        "independent_proof": supported.model_dump(),
        "q2_missing_evidence": missing.model_dump(),
        "q2_recheck": dependent_outcome.model_dump(),
        "budget_exhausted": deferred.model_dump(),
        "forged_receipt": rejected,
        "mock_responses": desk.used,
        "human_review_required": True,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
