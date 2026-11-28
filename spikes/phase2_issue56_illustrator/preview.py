"""Pre-G1 synthetic preview seam. No filesystem, TeX process, network or model adapter."""

import hashlib
import json
from typing import Annotated, Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from exam_baseline.draft.models import VisualSpec
from exam_baseline.pipeline.rendering.syntax import validate_drawing_code
from exam_baseline.thpt.variation_table import VariationTable, render_variation_table


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, allow_inf_nan=False)
    schema_version: Literal["issue56-offline-v1"] = "issue56-offline-v1"


class Policy(Contract):
    max_repairs: Literal[0, 1] = 1
    max_source_chars: int = Field(default=8000, gt=0, le=8000)
    max_artifact_bytes: int = Field(default=4096, gt=0, le=4096)
    timeout_ms: int = Field(default=100, gt=0, le=100)
    width: Literal[64] = 64
    height: Literal[48] = 48


class Request(Contract):
    target_ids: tuple[
        Annotated[str, Field(min_length=1, max_length=32, pattern=r"^[A-Za-z0-9_-]+$")], ...
    ] = Field(max_length=1)


class Layout(Contract):
    label_gap: int = Field(default=4, ge=1, le=8, strict=True)


class Target(Contract):
    question_id: str = Field(min_length=1, max_length=32)
    stem: str = Field(min_length=1, max_length=200)
    assumptions: tuple[str, ...] = Field(max_length=4)
    spec: VariationTable | VisualSpec
    perpendicular: bool = False  # Synthetic geometry: AB perpendicular to BC.
    layout: Layout = Field(default_factory=Layout)

    @model_validator(mode="after")
    def bounded_geometry(self):
        if any(len(a) > 100 for a in self.assumptions):
            raise ValueError("assumption limit")
        if isinstance(self.spec, VisualSpec):
            s = self.spec
            if (
                s.kind != "geometry_segments"
                or len(s.points) != 3
                or len(s.segments) > 3
                or any(len(label) > 8 or not label.isalpha() for label in s.labels)
                or s.question_id != self.question_id
            ):
                raise ValueError("only a three-point synthetic geometry is supported")
        elif self.perpendicular:
            raise ValueError("geometry relation on table")
        return self


class Receipt(Contract):
    issuer: Literal["offline-fake-renderer-v1"] = "offline-fake-renderer-v1"
    run_id: str
    target_id: str
    attempt: int
    target_sha256: str
    source_sha256: str
    artifact_sha256: str


class Rendered(Contract):
    artifact: bytes = b""
    points: tuple[tuple[float, float], ...] = Field(default=(), max_length=3)
    boxes: tuple[tuple[int, int, int, int], ...] = Field(default=(), max_length=3)
    failure: Literal["compile_failure", "render_failure", "timeout"] | None = None


class VisionCheck(Contract):
    diagnostics: tuple[Literal["overlap", "wrong_relation", "coordinate_error"], ...] = ()


class Observation(Contract):
    status: Literal["valid_preview", "defer", "skipped"]
    diagnostics: tuple[str, ...] = ()
    receipts: tuple[Receipt, ...] = ()
    repairs: int = 0
    human_review_required: Literal[True] = True

    @model_validator(mode="after")
    def require_receipt(self):
        if self.status == "valid_preview" and not self.receipts:
            raise ValueError("a valid preview requires a post-render receipt")
        return self


def sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def source_for(target: Target) -> str:
    if isinstance(target.spec, VariationTable):
        code = render_variation_table(target.spec)
    else:
        s = target.spec
        lines = [r"\begin{tikzpicture}"]
        lines += [rf"\coordinate (p{i}) at ({x},{y});" for i, (x, y) in enumerate(s.points)]
        lines += [rf"\draw (p{a}) -- (p{b});" for a, b in s.segments]
        code = "\n".join([*lines, r"\end{tikzpicture}"])
    validate_drawing_code(code)
    return code


class FakeRenderer:
    """In-memory fixture only: PGM swatches plus synthetic scene observations.

    Does not interpret TikZ. It models a future isolated runner, not an OS sandbox.
    """

    def __init__(self, outcome="ok"):
        self.outcome = outcome
        self.calls = 0

    def render(self, target: Target, source: str, layout: Layout, policy: Policy) -> Rendered:
        self.calls += 1
        if self.outcome in {"compile_failure", "render_failure", "timeout"}:
            return Rendered(failure=self.outcome)
        points = list(target.spec.points) if isinstance(target.spec, VisualSpec) else []
        if points and self.outcome == "coordinate":
            points[0] = (points[0][0], points[0][1] + 1)
        if points and self.outcome == "relation":
            points[2] = (points[2][0], points[2][1] + 1)
        gap = 1 if self.outcome == "overlap" else layout.label_gap
        boxes = [(2 + i * gap, 2, 5 + i * gap, 5) for i in range(3)]
        pixels = bytearray([255] * (policy.width * policy.height))
        for x0, y0, x1, y1 in boxes:
            for y in range(y0, y1):
                for x in range(x0, x1):
                    pixels[y * policy.width + x] = 0
        # Bind the swatch to the supplied drawing; these are not real TeX pixels.
        scene = json.dumps({"source": source, "points": points, "boxes": boxes}).encode()
        pixels[-32:] = hashlib.sha256(scene).digest()
        artifact = f"P5\n{policy.width} {policy.height}\n255\n".encode() + pixels
        return Rendered(artifact=artifact, points=tuple(points), boxes=tuple(boxes))


class FakeVision:
    def __init__(self, outcome="ok", supports_images=True):
        self.outcome, self.supports_images, self.calls = outcome, supports_images, 0

    def inspect(self, artifact: bytes, timeout_ms: int) -> VisionCheck:
        self.calls += 1
        if self.outcome == "timeout":
            raise TimeoutError
        return VisionCheck(diagnostics=() if self.outcome == "ok" else (self.outcome,))


class FakeRepair:
    def __init__(self, gap=4):
        self.gap, self.calls = gap, 0

    def propose(self, diagnostics):
        self.calls += 1
        return {"label_gap": self.gap}


def scene_diagnostics(target, points, boxes):
    issues = []
    if isinstance(target.spec, VisualSpec):
        if tuple(target.spec.points) != points:
            issues.append("coordinate_error")
        if target.perpendicular:
            a, b, c = points
            dot = sum((a[i] - b[i]) * (c[i] - b[i]) for i in (0, 1))
            if abs(dot) > 1e-9 or a == b or b == c:
                issues.append("wrong_relation")
    if any(
        max(a[0], b[0]) < min(a[2], b[2]) and max(a[1], b[1]) < min(a[3], b[3])
        for i, a in enumerate(boxes)
        for b in boxes[i + 1 :]
    ):
        issues.append("overlap")
    return issues


def render_preview(
    raw: dict,
    targets: dict[str, dict],
    renderer: FakeRenderer,
    vision: FakeVision,
    repair: FakeRepair,
    policy: Policy | None = None,
) -> Observation:
    """Selected IDs only; callers cannot submit TeX, paths, keys or receipts."""
    policy = policy or Policy()
    try:
        request = Request.model_validate(raw)
        if not request.target_ids:
            return Observation(status="skipped", diagnostics=("empty_targets",))
        target_id = request.target_ids[0]
        target = Target.model_validate(targets[target_id])
        # Snapshot the authoritative data before any fixture adapter sees it.
        target = Target.model_validate_json(target.model_dump_json())
        source = source_for(target)
    except (ValidationError, ValueError, KeyError):
        return Observation(status="defer", diagnostics=("invalid_input",))
    if len(source) > policy.max_source_chars:
        return Observation(status="defer", diagnostics=("source_limit",))
    run_id, receipts, history = uuid4().hex, [], []
    layout = target.layout
    for attempt in range(policy.max_repairs + 1):
        rendered = renderer.render(target.model_copy(deep=True), source, layout, policy)
        if rendered.failure:
            return Observation(
                status="defer",
                diagnostics=(*history, rendered.failure),
                receipts=tuple(receipts),
                repairs=attempt,
            )
        artifact = rendered.artifact
        if not artifact or len(artifact) > policy.max_artifact_bytes:
            return Observation(
                status="defer",
                diagnostics=(*history, "artifact_limit"),
                receipts=tuple(receipts),
                repairs=attempt,
            )
        # Issued by code only after bytes exist; bind layout as part of the source hash.
        receipts.append(
            Receipt(
                run_id=run_id,
                target_id=target_id,
                attempt=attempt,
                target_sha256=sha(target.model_dump_json().encode()),
                source_sha256=sha((source + layout.model_dump_json()).encode()),
                artifact_sha256=sha(artifact),
            )
        )
        issues = scene_diagnostics(target, rendered.points, rendered.boxes)
        if not vision.supports_images:
            issues.append("unsupported_vision")
        else:
            try:
                issues.extend(vision.inspect(artifact, policy.timeout_ms).diagnostics)
            except TimeoutError:
                issues.append("vision_timeout")
        history.extend(issues)
        if not issues:
            return Observation(
                status="valid_preview",
                diagnostics=tuple(history),
                receipts=tuple(receipts),
                repairs=attempt,
            )
        if set(issues) != {"overlap"} or attempt == policy.max_repairs:
            if set(issues) == {"overlap"}:
                history.append("repair_exhausted")
            return Observation(
                status="defer",
                diagnostics=tuple(history),
                receipts=tuple(receipts),
                repairs=attempt,
            )
        try:
            layout = Layout.model_validate(repair.propose(tuple(issues)))
        except ValidationError:
            return Observation(
                status="defer",
                diagnostics=(*history, "invalid_repair"),
                receipts=tuple(receipts),
                repairs=attempt,
            )
    raise AssertionError("bounded loop must return")


if __name__ == "__main__":
    from .fixtures import scenarios

    print(
        json.dumps(
            {
                name: render_preview(**args).model_dump(mode="json")
                for name, args in scenarios().items()
            },
            indent=2,
        )
    )
