"""Synthetic compatibility review of frozen pre-revert and reverted checkpoints.

Historical source executes only in isolated module objects; no checkout or migration.
"""

import json
import subprocess
from functools import cache
from types import ModuleType, SimpleNamespace

import pytest
from pydantic import BaseModel

from tests.paths import ROOT


@cache
def checkpoints(revision):
    result = subprocess.run(
        ["git", "show", f"{revision}:src/exam_baseline/core/checkpoints.py"],
        cwd=ROOT,
        capture_output=True,
    )
    if result.returncode:
        pytest.skip(f"Frozen review object {revision} unavailable; no automatic history fetch")
    module = ModuleType(f"g1_checkpoint_{revision}")
    exec(compile(result.stdout, f"{revision}:checkpoints.py", "exec"), module.__dict__)
    return module


class Payload(BaseModel):
    value: str


@pytest.mark.parametrize("writer", ["cc4d3ff", "9d0dec0"])
@pytest.mark.parametrize("reader", ["cc4d3ff", "9d0dec0"])
def test_same_version_roundtrip_and_cross_version_rejection_preserve_bytes(
    tmp_path, writer, reader
):
    old, new = checkpoints(writer), checkpoints(reader)
    path = tmp_path / "response.json"
    old.atomic_json(path, old.response_checkpoint("synthetic-operation", Payload(value="fixture")))
    before = path.read_bytes()
    if old.VERSION == new.VERSION:
        assert new.restore_response(path, "synthetic-operation", Payload).value == "fixture"
    else:
        with pytest.raises(new.CheckpointError, match="version"):
            new.restore_response(path, "synthetic-operation", Payload)
    assert path.read_bytes() == before


@pytest.mark.parametrize("revision", ["cc4d3ff", "9d0dec0"])
def test_tampered_response_is_rejected_without_rewriting(tmp_path, revision):
    module = checkpoints(revision)
    path = tmp_path / "response.json"
    saved = module.response_checkpoint("synthetic-operation", Payload(value="fixture"))
    saved["response"]["value"] = "changed"
    module.atomic_json(path, saved)
    before = path.read_bytes()
    with pytest.raises(module.CheckpointError, match="digest"):
        module.restore_response(path, "synthetic-operation", Payload)
    assert path.read_bytes() == before


@pytest.mark.parametrize(
    ("field", "changed"),
    [
        ("url", "https://changed.invalid"),
        ("strict", False),
        ("schema_as_tool", True),
        ("supports_images", True),
    ],
)
def test_candidate_transport_change_invalidates_manifest_but_credential_rotation_does_not(
    field,
    changed,
):
    module = checkpoints("9d0dec0")
    provider = SimpleNamespace(
        name="fixture",
        model="fixture",
        parameters={},
        url="https://fixture.invalid",
        strict=True,
        schema_as_tool=False,
        supports_images=False,
        credential="synthetic-private",
    )
    before = module.manifest({}, {"solver": provider}, "fixture", "template")
    provider.credential = "rotated-private"
    assert module.manifest({}, {"solver": provider}, "fixture", "template") == before
    assert "private" not in json.dumps(before)
    setattr(provider, field, changed)
    assert module.manifest({}, {"solver": provider}, "fixture", "template") != before
