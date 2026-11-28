"""Invented numbers and scripted responses only; not exam or student data."""

from .reviewer import (
    Acceptance,
    Artifact,
    Evidence,
    Object,
    Policy,
    ReviewState,
    adapt,
)

POLICY = Policy(parent_responses=3)
REPAIR_FIELDS = frozenset({"p1.text", "q1.answer"})


def artifacts() -> tuple[Artifact, Artifact]:
    def question(identifier, passage, answer):
        return Object(
            id=identifier,
            kind="question",
            fields={"stem": "Add the passage integers.", "answer": answer, "passage_id": passage},
        )

    r1 = Artifact(
        revision=1,
        objects=(
            Object(id="p1", kind="passage", fields={"text": "2,3,4"}),
            question("q1", "p1", "8"),
            question("q2", "p1", "9"),
            Object(
                id="q3",
                kind="question",
                fields={
                    "stem": "Return the integer 7.",
                    "answer": "7",
                    "passage_id": "",
                },
            ),
        ),
    )
    data = r1.model_dump()
    data["revision"] = 2
    data["objects"][0]["fields"]["text"] = "2,3,5"
    data["objects"][1]["fields"]["answer"] = "10"
    return r1, Artifact.model_validate(data)


def observation(artifact, target):
    path = f"{target}.answer"
    pid = artifact.object(target).fields["passage_id"]
    reads = (path, f"{target}.stem") + ((f"{pid}.text",) if pid else ())
    return Evidence(
        id=f"snapshot-{artifact.revision}-{target}",
        binding=artifact.binding,
        path=path,
        value=artifact.read(path),
        reads=reads,
    )


def state(artifact):
    return ReviewState(
        binding=artifact.binding,
        evidence=tuple(observation(artifact, target) for target in ("q1", "q2", "q3")),
        review=artifact.binding,
        approval=artifact.binding,
    )


def issue(artifact, target="q1", *, kind="hypothesis", checker="passage_sum", expected="10"):
    # Use the real report/issue contracts as input to the isolated adapter.
    from exam_baseline.pipeline.contracts import ReviewIssue, ReviewReport

    report = ReviewReport(
        exam_id="synthetic",
        draft_id="offline-r1-r2",
        revision=artifact.revision,
        artifact_sha256=artifact.binding.artifact_sha256,
        solution_sha256="0" * 64,
        checked_question_ids=["q1", "q2", "q3"],
        decision="needs_revision",
        issues=[
            ReviewIssue(
                code="synthetic_disagreement",
                severity="major",
                target="composer",
                question_id=target,
                evidence="Synthetic snapshot; a role claim is not proof.",
                message="Check the claimed total.",
                suggested_action="Recompute from the passage.",
            )
        ],
    )
    return adapt(
        report,
        0,
        artifact,
        issue_id=f"issue-{target}",
        target_id=target,
        field="answer",
        observed_value=artifact.read(f"{target}.answer"),
        claim_kind=kind,
        repair_owner="composer",
        evidence_refs=(observation(artifact, target),),
        acceptance=Acceptance(checker=checker, expected=expected),
    )
