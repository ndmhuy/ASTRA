"""Offline controls for scope, receipts, semantic defects and bounded repair."""

import json
import socket
import subprocess
from copy import deepcopy
from pathlib import Path

import pytest
from pydantic import ValidationError

from exam_baseline.thpt.models import Question
from exam_baseline.thpt.rendering import student_view

from .fixtures import GEOMETRY, TABLE, scenarios, setup
from .preview import (
    FakeRenderer,
    Observation,
    Policy,
    Target,
    render_preview,
    sha,
    source_for,
)


@pytest.mark.parametrize(
    "name,status,codes,renders,visions,repairs",
    [
        ("valid_table", "valid_preview", (), 1, 1, 0),
        ("valid_geometry", "valid_preview", (), 1, 1, 0),
        ("invalid_input", "defer", ("invalid_input",), 0, 0, 0),
        ("empty", "skipped", ("empty_targets",), 0, 0, 0),
        ("compile_failure", "defer", ("compile_failure",), 1, 0, 0),
        ("render_failure", "defer", ("render_failure",), 1, 0, 0),
        ("overlap_repaired", "valid_preview", ("overlap",), 2, 2, 1),
        ("overlap_exhausted", "defer", ("overlap", "repair_exhausted"), 2, 2, 1),
        ("coordinate", "defer", ("coordinate_error",), 1, 1, 0),
        ("wrong_relation", "defer", ("coordinate_error", "wrong_relation"), 1, 1, 0),
        ("unsupported_vision", "defer", ("unsupported_vision",), 1, 0, 0),
        ("render_timeout", "defer", ("timeout",), 1, 0, 0),
        ("vision_timeout", "defer", ("vision_timeout",), 1, 1, 0),
    ],
)
def test_scenarios(name, status, codes, renders, visions, repairs):
    args = scenarios()[name]
    before = deepcopy(args["targets"])
    result = render_preview(**args)
    assert result.status == status
    assert set(result.diagnostics) == set(codes)
    assert args["renderer"].calls == renders
    assert args["vision"].calls == visions
    assert args["repair"].calls == repairs
    assert result.repairs == repairs
    assert args["targets"] == before  # Givens, assumptions and student stem survive.
    assert result.human_review_required
    if status == "valid_preview":
        assert len(result.receipts) == renders
    if name in {"invalid_input", "empty", "compile_failure", "render_failure", "render_timeout"}:
        assert not result.receipts


def test_receipts_bind_actual_bytes_after_render_and_change_with_layout(monkeypatch):
    from . import preview

    timeline, artifacts, sources = [], [], []
    receipt_type = preview.Receipt

    class CapturingRenderer(FakeRenderer):
        def render(self, *args):
            output = super().render(*args)
            artifacts.append(output.artifact)
            sources.append(args[1] + args[2].model_dump_json())
            timeline.append("rendered")
            return output

    def issue(**fields):
        timeline.append("issued")
        return receipt_type(**fields)

    args = scenarios()["overlap_repaired"]
    args["renderer"] = CapturingRenderer()
    monkeypatch.setattr(preview, "Receipt", issue)
    result = render_preview(**args)
    assert timeline == ["rendered", "issued", "rendered", "issued"]
    first, last = result.receipts
    assert first.artifact_sha256 != last.artifact_sha256
    for i, receipt in enumerate(result.receipts):
        assert receipt.artifact_sha256 == sha(artifacts[i])
        assert receipt.source_sha256 == sha(sources[i].encode())
        assert receipt.target_sha256 == sha(
            Target.model_validate(args["targets"]["selected"]).model_dump_json().encode()
        )
        assert receipt.attempt == i
    assert first.run_id == last.run_id
    assert render_preview(**setup()).receipts[0].run_id != first.run_id
    assert "offline-fake-renderer" in last.issuer


@pytest.mark.parametrize(
    "extra", ["receipt", "latex", "path", "answer", "solution", "shell_escape"]
)
def test_tool_rejects_authority_and_private_fields(extra):
    args = setup()
    args["raw"][extra] = "untrusted"
    assert render_preview(**args).diagnostics == ("invalid_input",)
    assert args["renderer"].calls == args["vision"].calls == 0


@pytest.mark.parametrize("ids", [["../secret"], ["unknown"], ["a" * 33], ["selected"] * 2])
def test_ids_are_bounded_selected_handles(ids):
    args = setup()
    args["raw"]["target_ids"] = ids
    assert render_preview(**args).diagnostics == ("invalid_input",)
    assert args["renderer"].calls == 0


@pytest.mark.parametrize("command", [r"\input{secret}", r"\write18{bad}", r"\directlua{bad}"])
def test_existing_table_label_allowlist_blocks_tex_io(command):
    target = deepcopy(TABLE)
    target["spec"]["points"][0]["value"] = command
    args = setup(target)
    assert render_preview(**args).diagnostics == ("invalid_input",)
    assert args["renderer"].calls == 0


def test_native_table_source_keeps_values_and_signs():
    source = source_for(Target.model_validate(TABLE))
    assert source.count(r"\draw[->") == 2
    assert r"\(+\)" in source and r"\(-\)" in source
    assert r"\(2\)" in source


@pytest.mark.parametrize("field", ["spec", "stem", "assumptions", "answer"])
def test_repair_cannot_change_mathematics_or_student_content(field):
    args = scenarios()["overlap_repaired"]
    args["repair"].propose = lambda _: {"label_gap": 4, field: "changed"}
    result = render_preview(**args)
    assert result.status == "defer" and result.diagnostics[-1] == "invalid_repair"
    assert args["renderer"].calls == 1


def test_resource_caps_stop_before_observation_or_receipt():
    args = setup()
    result = render_preview(**args, policy=Policy(max_source_chars=1))
    assert result.diagnostics == ("source_limit",) and args["renderer"].calls == 0

    class OversizedRenderer(FakeRenderer):
        def render(self, *args):
            rendered = super().render(*args)
            return rendered.model_copy(update={"artifact": rendered.artifact * 2})

    args["renderer"] = OversizedRenderer()
    result = render_preview(**args)
    assert result.diagnostics == ("artifact_limit",)
    assert not result.receipts and args["vision"].calls == 0
    args = scenarios()["overlap_exhausted"]
    result = render_preview(**args, policy=Policy(max_repairs=0))
    assert result.diagnostics[-1] == "repair_exhausted"
    assert args["renderer"].calls == 1 and args["repair"].calls == 0
    with pytest.raises(ValidationError):
        Policy(max_repairs=2)
    with pytest.raises(ValidationError, match="post-render receipt"):
        Observation(status="valid_preview")


def test_runtime_needs_no_file_process_or_network_access(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("offline preview attempted an external capability")

    monkeypatch.setattr("builtins.open", forbidden)
    for method in ("read_bytes", "read_text", "write_bytes", "write_text"):
        monkeypatch.setattr(Path, method, forbidden)
    monkeypatch.setattr(socket, "socket", forbidden)
    monkeypatch.setattr(subprocess, "run", forbidden)
    monkeypatch.setattr(subprocess, "Popen", forbidden)
    for args in scenarios().values():
        assert render_preview(**args).status in {"valid_preview", "defer", "skipped"}


def test_inputs_do_not_offer_teacher_keys_and_nonfinite_coordinates_fail():
    for field in ("answer", "solution", "student_view"):
        target = deepcopy(GEOMETRY)
        target[field] = "PRIVATE_KEY_SENTINEL"
        assert render_preview(**setup(target)).diagnostics == ("invalid_input",)
    target = deepcopy(GEOMETRY)
    target["spec"]["points"][0][0] = float("nan")
    assert render_preview(**setup(target)).diagnostics == ("invalid_input",)
    assert "PRIVATE_KEY_SENTINEL" not in json.dumps(render_preview(**setup()).model_dump())


def test_real_student_projection_and_private_key_survive_preview():
    q = Question(
        id="P1-1",
        stem=TABLE["stem"],
        choices=dict(A="(0,1)", B="(1,2)", C="(0,2)", D="None"),
        answer="A",
        solution="PRIVATE_KEY_SENTINEL",
        illustration_request="variation table",
    )
    before, private = student_view([q]), q.model_dump_json()
    target = {**deepcopy(TABLE), "question_id": q.id, "stem": q.stem, "layout": {"label_gap": 1}}
    args = setup(target)

    class StudentOnlyRenderer(FakeRenderer):
        def render(self, target, *rest):
            assert "PRIVATE_KEY_SENTINEL" not in target.model_dump_json()
            assert not ({"answer", "solution"} & target.model_dump().keys())
            return super().render(target, *rest)

    args["renderer"] = StudentOnlyRenderer()
    assert render_preview(**args).status == "valid_preview"
    assert student_view([q]) == before and q.model_dump_json() == private
    assert not ({"answer", "solution"} & before[0].keys())


def test_inconsistent_given_relation_defers_without_changing_givens():
    target = deepcopy(GEOMETRY)
    target["spec"]["points"][2] = [2, 1]
    args = setup(target)
    assert render_preview(**args).diagnostics == ("wrong_relation",)
    assert args["targets"]["selected"] == target and args["repair"].calls == 0


def test_fake_vision_observation_can_block_a_clean_scene():
    args = setup(vision="wrong_relation")
    result = render_preview(**args)
    assert result.status == "defer" and result.diagnostics == ("wrong_relation",)
    assert len(result.receipts) == 1 and args["repair"].calls == 0


def test_unselected_invalid_target_is_never_validated():
    args = setup()
    args["targets"]["unselected"] = {"invalid": True}
    assert render_preview(**args).status == "valid_preview"
    args["raw"]["target_ids"] = []
    args["targets"] = None
    assert render_preview(**args).status == "skipped"
