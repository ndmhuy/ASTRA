"""Pre-G1 offline experiment. No runtime, transport, agent or publication integration."""

import json
from dataclasses import dataclass
from typing import Literal

from pydantic import ConfigDict, Field, model_validator

from exam_baseline.core.hashing import digest
from exam_baseline.core.models import Model
from exam_baseline.pipeline.contracts import Hash, ReviewIssue, ReviewReport


class Record(Model):
    model_config = ConfigDict(
        extra="forbid", strict=True, frozen=True, revalidate_instances="always"
    )
    schema_version: Literal["reviewer-spike-v1"] = "reviewer-spike-v1"


def fingerprint(value: dict) -> str:
    return digest(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


class Binding(Record):
    revision: int = Field(ge=1)
    artifact_sha256: Hash


class Object(Record):
    id: str = Field(pattern=r"^[a-z][a-z0-9]*$")
    kind: Literal["passage", "question"]
    fields: dict[str, str]

    @model_validator(mode="after")
    def shape(self):
        expected = {"text"} if self.kind == "passage" else {"stem", "answer", "passage_id"}
        if self.fields.keys() != expected:
            raise ValueError("wrong object fields")
        return self


class Artifact(Record):
    revision: int = Field(ge=1)
    objects: tuple[Object, ...]

    @model_validator(mode="after")
    def references(self):
        ids = {obj.id for obj in self.objects}
        passages = {obj.id for obj in self.objects if obj.kind == "passage"}
        if not ids or len(ids) != len(self.objects):
            raise ValueError("duplicate or missing objects")
        for obj in self.objects:
            if obj.kind == "question" and obj.fields["passage_id"] not in passages | {""}:
                raise ValueError("unknown passage")
        return self

    @property
    def binding(self) -> Binding:
        return Binding(revision=self.revision, artifact_sha256=fingerprint(self.model_dump()))

    def object(self, target: str) -> Object:
        for obj in self.objects:
            if obj.id == target:
                return obj
        raise ValueError("wrong target")

    def read(self, path: str) -> str:
        target, separator, field = path.partition(".")
        obj = self.object(target)
        if not separator or field not in obj.fields:
            raise ValueError("wrong field")
        return obj.fields[field]

    def fields(self) -> set[str]:
        return {f"{obj.id}.{field}" for obj in self.objects for field in obj.fields}

    def object_hashes(self) -> dict[str, str]:
        return {obj.id: fingerprint(obj.model_dump()) for obj in self.objects}


class Evidence(Record):
    id: str
    binding: Binding
    path: str
    value: str
    reads: tuple[str, ...]


class Acceptance(Record):
    checker: Literal["equals", "passage_sum"]
    expected: str = Field(min_length=1)


class TypedIssue(ReviewIssue):
    """Extend the existing contract; do not change its production definition."""

    model_config = ConfigDict(
        extra="forbid", strict=True, frozen=True, revalidate_instances="always"
    )
    schema_version: Literal["reviewer-spike-v1"] = "reviewer-spike-v1"
    issue_id: str
    binding: Binding
    target_id: str
    field: str
    observed_value: str
    claim_kind: Literal["observation", "hypothesis"]
    repair_owner: Literal["composer"]
    evidence_refs: tuple[Evidence, ...]
    acceptance: Acceptance

    @property
    def path(self) -> str:
        return f"{self.target_id}.{self.field}"


def validate_issue(issue: TypedIssue, artifact: Artifact) -> None:
    # Reparse at the boundary: model_copy(update=...) itself does not validate.
    issue = TypedIssue.model_validate(vars(issue))
    if issue.binding != artifact.binding:
        raise ValueError("stale revision/hash")
    if artifact.read(issue.path) != issue.observed_value:
        raise ValueError("wrong value")
    if issue.target != issue.repair_owner:
        raise ValueError("wrong owner")
    obj = artifact.object(issue.target_id)
    if issue.visual_id is not None or issue.question_id != (
        obj.id if obj.kind == "question" else None
    ):
        raise ValueError("wrong legacy target ID")
    for evidence in issue.evidence_refs:
        if (
            evidence.binding != artifact.binding
            or evidence.path != issue.path
            or evidence.value != issue.observed_value
            or issue.path not in evidence.reads
        ):
            raise ValueError("stale or unrelated evidence")
        for path in evidence.reads:
            artifact.read(path)


def adapt(report: ReviewReport, index: int, artifact: Artifact, **details) -> TypedIssue:
    if (report.revision, report.artifact_sha256) != (
        artifact.revision,
        artifact.binding.artifact_sha256,
    ):
        raise ValueError("stale report")
    issue = TypedIssue(**report.issues[index].model_dump(), binding=artifact.binding, **details)
    validate_issue(issue, artifact)
    return issue


@dataclass(frozen=True)
class Recheck:
    changed: frozenset[str]
    scope: frozenset[str]
    preserved_hashes: dict[str, str]


def recheck(before: Artifact, after: Artifact, allowed_changes: frozenset[str]) -> Recheck:
    # This version intentionally rejects object/schema changes instead of guessing scope.
    if after.revision != before.revision + 1 or before.fields() != after.fields():
        raise ValueError("unsupported revision or structural change")
    if {o.id: o.kind for o in before.objects} != {o.id: o.kind for o in after.objects}:
        raise ValueError("unsupported object kind change")
    changed = {path for path in before.fields() if before.read(path) != after.read(path)}
    if not allowed_changes <= before.fields() or not changed <= allowed_changes:
        raise ValueError("repair changed a field outside authorized scope")
    scope = set(changed)
    # Version v1 edges: passage.text -> question.stem -> question.answer;
    # passage_id -> stem. Union both graphs so moving a reference cannot hide a dependency.
    edges = []
    for artifact in (before, after):
        for obj in artifact.objects:
            if obj.kind == "question":
                stem, answer = f"{obj.id}.stem", f"{obj.id}.answer"
                edges.extend([(f"{obj.id}.passage_id", stem), (stem, answer)])
                if obj.fields["passage_id"]:
                    edges.append((f"{obj.fields['passage_id']}.text", stem))
    while True:
        expanded = scope | {target for source, target in edges if source in scope}
        if expanded == scope:
            break
        scope = expanded
    outside = {obj.id for obj in before.objects} - {path.split(".")[0] for path in scope}
    hashes, new_hashes = before.object_hashes(), after.object_hashes()
    preserved = {target: hashes[target] for target in sorted(outside)}
    if any(new_hashes[target] != value for target, value in preserved.items()):
        raise ValueError("outside-scope object changed")
    return Recheck(frozenset(changed), frozenset(scope), preserved)


class ReviewState(Record):
    binding: Binding
    evidence: tuple[Evidence, ...]
    review: Binding | None = None
    approval: Binding | None = None


def advance(state: ReviewState, before: Artifact, after: Artifact, allowed_changes):
    plan = recheck(before, after, allowed_changes)
    if state.binding != before.binding or any(
        evidence.binding != before.binding for evidence in state.evidence
    ):
        raise ValueError("stale state/evidence")
    invalid = tuple(e.id for e in state.evidence if set(e.reads) & plan.scope)
    # Retained observations keep their OLD binding; they are not new-hash proof.
    retained = tuple(e for e in state.evidence if e.id not in invalid)
    return ReviewState(binding=after.binding, evidence=retained), plan, invalid


class Policy(Record):
    parent_responses: int = Field(ge=0)
    child_responses: Literal[1] = 1
    max_hops: Literal[1] = 1


class ScriptedResponse(Record):
    role: Literal["composer", "solver"]
    value: str
    claim: str


class Receipt(Record):
    id: str
    issue_id: str
    issue_sha256: Hash
    binding: Binding
    role: Literal["composer", "solver"]
    path: str
    value: str
    scope: tuple[str, ...]
    request_sha256: Hash
    claim: str


class MockDesk:
    """Local fake ledger; exact recorded bytes, not a cryptographic trust mechanism."""

    def __init__(self, policy: Policy):
        self.policy = policy
        self.used = 0
        self._receipts: dict[str, str] = {}
        self._requests: dict[str, dict] = {}

    def request(
        self,
        issue: TypedIssue,
        artifact: Artifact,
        scope: frozenset[str],
        response: ScriptedResponse,
        *,
        parent="reviewer",
        hop=1,
        tools=(),
    ) -> Receipt | None:
        validate_issue(issue, artifact)
        response = ScriptedResponse.model_validate(vars(response))
        if parent != "reviewer" or response.role == parent or hop != self.policy.max_hops or tools:
            raise ValueError("mock one-hop, no self-delegation or tools")
        if issue.path not in scope or not scope <= artifact.fields():
            raise ValueError("out-of-scope request")
        if self.used >= self.policy.parent_responses:
            return None
        # Solver receives only student content. No issue/expected value, key or prior claims.
        obj = artifact.object(issue.target_id)
        packet = {"binding": artifact.binding.model_dump(), "target_id": obj.id}
        if response.role == "solver":
            if obj.kind != "question":
                raise ValueError("solver requires a question")
            packet["stem"] = obj.fields["stem"]
            pid = obj.fields["passage_id"]
            packet["passage"] = artifact.read(f"{pid}.text") if pid else ""
        else:
            packet["issue"] = issue.model_dump()
        self.used += self.policy.child_responses
        receipt = Receipt(
            id=f"mock-{self.used}",
            issue_id=issue.issue_id,
            issue_sha256=fingerprint(issue.model_dump()),
            binding=artifact.binding,
            role=response.role,
            path=issue.path,
            value=response.value,
            scope=tuple(sorted(scope)),
            request_sha256=fingerprint(packet),
            claim=response.claim,
        )
        self._receipts[receipt.id] = receipt.model_dump_json()
        self._requests[receipt.id] = packet
        return receipt

    def packet(self, receipt: Receipt) -> dict:
        # Return a copy so consumers cannot modify the ledger.
        return json.loads(json.dumps(self._requests[receipt.id]))

    def verify(self, receipt: Receipt, issue: TypedIssue, artifact: Artifact, scope):
        validate_issue(issue, artifact)
        receipt = Receipt.model_validate(vars(receipt))
        if self._receipts.get(receipt.id) != receipt.model_dump_json():
            raise ValueError("forged or foreign receipt")
        if (
            receipt.binding != artifact.binding
            or receipt.issue_id != issue.issue_id
            or receipt.issue_sha256 != fingerprint(issue.model_dump())
        ):
            raise ValueError("stale or wrong-issue receipt")
        if receipt.path != issue.path or receipt.scope != tuple(sorted(scope)):
            raise ValueError("out-of-scope receipt")
        if receipt.value != artifact.read(receipt.path):
            raise ValueError("wrong receipt value; disagreement remains unresolved")
        if receipt.role != "solver" and receipt.role != issue.repair_owner:
            raise ValueError("wrong receipt owner")


class Outcome(Record):
    status: Literal["supported", "unresolved", "defer_human_review"]
    reason: str
    human_review_required: Literal[True] = True


def adjudicate(issue, artifact, desk, receipt, scope) -> Outcome:
    validate_issue(issue, artifact)
    if receipt is not None:
        desk.verify(receipt, issue, artifact, scope)
    if not issue.evidence_refs or receipt is None:
        return Outcome(status="defer_human_review", reason="missing evidence or response budget")
    expected = issue.acceptance.expected
    if issue.acceptance.checker == "passage_sum":
        obj = artifact.object(issue.target_id)
        if obj.kind != "question" or issue.field != "answer" or receipt.role != "solver":
            return Outcome(status="unresolved", reason="independent passage proof required")
        if obj.fields["stem"] != "Add the passage integers.":
            return Outcome(status="defer_human_review", reason="unsupported question evidence")
        text = artifact.read(f"{obj.fields['passage_id']}.text") if obj.fields["passage_id"] else ""
        try:
            proof = str(sum(int(value) for value in text.split(",")))
        except ValueError:
            return Outcome(status="defer_human_review", reason="unsupported passage evidence")
        supported = proof == expected == receipt.value
    else:
        supported = issue.claim_kind == "observation" and receipt.value == expected
    return Outcome(
        status="supported" if supported else "unresolved",
        reason="deterministic acceptance met" if supported else "claim lacks sufficient proof",
    )
