"""Verify the addressed matrix format against the bundled MAS reader."""

import asyncio
import sys

import pytest

from exam_baseline.thpt.subjects import subject_request
from exam_baseline.ui.mas_planning import _matrix_csv, project_mas_plan


@pytest.mark.skipif(sys.version_info[:2] != (3, 11), reason="MAS bundle requires CPython 3.11")
def test_physics_matrix_keeps_each_true_false_level_after_mas():
    from astra_mas import MasFile, MasInput, prepare_plan
    from scripts.smoke_mas import fixture_complete

    native = subject_request("thpt-physics", "")
    native.slots[18].statement_levels = ["NB", "TH", "VD", "NB"]
    source = MasFile(filename="matrix.csv", data=_matrix_csv(native.slots).encode())
    result = asyncio.run(
        prepare_plan(
            MasInput(exam_type="THPTQG", subject="Vật lí", grade=12, matrix=source),
            fixture_complete,
        )
    )

    planned = project_mas_plan(result, native, "thpt-physics")
    statements = [cell for cell in result["plan"]["cells"] if cell["part_id"] == "P2"]
    assert len(statements) == 16
    assert {cell["source"] for cell in statements} == {"file"}
    assert planned.slots[18].statement_levels == ["NB", "TH", "VD", "NB"]
