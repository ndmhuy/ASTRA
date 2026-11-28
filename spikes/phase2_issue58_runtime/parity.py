"""Proposed flag-off contract comparison. No runtime flag is read or changed."""

from copy import deepcopy

from .harness import Rejected, digest


def fixed_contract():
    # Synthetic output envelope only: no PDF, academic content, or approval is produced.
    return dict(
        schema_version="issue58-output-v1",
        job="parity-job",
        effective_mode="fixed",
        format="synthetic-thpt-p3-no-image",
        roles={"solver": "fixed"},
        student={"question_ids": ["synthetic-1"]},
        private={"answers": {"synthetic-1": "4"}, "solutions": {"synthetic-1": "2 + 2"}},
        artifacts={"synthetic.txt": digest("synthetic bytes, not a PDF")},
        approval={"approved": False, "revision": 1},
        export_allowed=False,
    )


def dispatch(*, b_enabled, path, fixed, agentic):
    if not b_enabled:
        return fixed()
    if path != "synthetic-thpt-p3-no-image":
        return dict(
            schema_version="issue58-output-v1",
            effective_mode="unsupported",
            reason="fixture_scope",
            export_allowed=False,
        )
    return agentic()


def compare_contracts(reference, candidate):
    expected = set(fixed_contract())
    if set(reference) != expected or set(candidate) != expected or reference != candidate:
        raise Rejected("flag_off_contract_drift")
    return deepcopy(candidate)
