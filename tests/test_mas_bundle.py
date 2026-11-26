"""ASTRA MAS input, prompt callback, validated plan and adjustable limits."""

import asyncio
import csv
import hashlib
import io
import json
import shutil
import subprocess
import sys
from importlib.resources import files
from zipfile import ZipFile

import pytest
from docx import Document
from PIL import Image
from pypdf import PdfWriter

from astra_mas import MasError, MasFile, MasInput, MasLimits, MasPrompt, prepare_plan

BUNDLE = files("astra_mas").joinpath("mas_core.zip")
STAGED = pytest.mark.skipif(not BUNDLE.is_file(), reason="run after staging the MAS bundle")
MATRIX = (
    "Phần,Câu,Chủ đề,Mức độ,Dạng,Yêu cầu cần đạt\n"
    "P1,C1,Đạo hàm,Nhận biết,Nhiều lựa chọn,Nhận biết đạo hàm\n"
).encode()


def sample(**inputs):
    return MasInput(
        exam_type="THPTQG",
        subject="Toán",
        grade=12,
        instruction="Chỉ dùng kiến thức đạo hàm.",
        **inputs,
    )


class FixtureModel:
    def __init__(self):
        self.calls = []

    async def complete(self, prompt: MasPrompt) -> str:
        self.calls.append(prompt)
        assert prompt.system
        data = json.loads(prompt.user.splitlines()[1])
        if prompt.recipe == "PLAN_INPUT_RESOLUTION":
            return json.dumps(
                {
                    "resolution": {"version": 1, "sources": [], "allocations": [], "groups": []},
                    "gaps": [],
                }
            )
        if prompt.recipe == "PLAN_PART_CONTENT":
            for cell in data["cells"]:
                cell["topic"] = cell["topic"] or "Đạo hàm"
                cell["requirement"] = cell["requirement"] or "Nhận biết đạo hàm"
            return json.dumps({"cells": data["cells"]})
        if prompt.recipe == "PLAN_SYNTHESIS":
            return json.dumps(
                {
                    "cells": [
                        {
                            "part_id": part["part_id"],
                            "idx": cell["idx"],
                            "sub": cell.get("sub"),
                            "topic": "Đạo hàm",
                            "requirement": "đạo hàm của hàm số",
                            "idea": "Đọc dấu đạo hàm trên bảng biến thiên.",
                        }
                        for part in data["parts"]
                        for cell in part["editable"]
                    ]
                }
            )
        raise AssertionError(prompt.recipe)


def with_matrix():
    return sample(matrix=MasFile(filename="ma-tran.csv", data=MATRIX))


@pytest.mark.parametrize(
    ("limits", "code"),
    [
        (MasLimits(max_files=0), "mas_file_count_limit"),
        (MasLimits(max_file_bytes=50), "mas_file_bytes_limit"),
        (MasLimits(max_total_bytes=50), "mas_total_bytes_limit"),
        (MasLimits(max_instruction_chars=5), "mas_instruction_limit"),
    ],
)
def test_input_limits_reject_before_llm(limits, code):
    model = FixtureModel()
    with pytest.raises(MasError, match=code):
        asyncio.run(prepare_plan(with_matrix(), model.complete, limits=limits))
    assert not model.calls


@STAGED
@pytest.mark.parametrize("extension", ["csv", "xlsx", "docx"])
def test_backend_returns_plan_and_preserves_addressed_matrix(extension):
    model = FixtureModel()
    raw = MATRIX
    rows = list(csv.reader(MATRIX.decode().splitlines()))
    if extension != "csv":
        file = io.BytesIO()
        if extension == "xlsx":
            from openpyxl import Workbook

            book = Workbook()
            for row in rows:
                book.active.append(row)
            book.save(file)
        else:
            doc = Document()
            table = doc.add_table(rows=0, cols=len(rows[0]))
            for row in rows:
                for cell, text in zip(table.add_row().cells, row, strict=True):
                    cell.text = text
            doc.save(file)
        raw = file.getvalue()
    value = sample(matrix=MasFile(filename=f"ma-tran.{extension}", data=raw))
    result = asyncio.run(prepare_plan(value, model.complete))
    assert result["schema_version"] == "astra-mas-plan-v1"
    assert result["state"] == "ready"
    assert {"inputs", "scope", "cells", "plan_revision"} <= result["plan"].keys()
    assert len(result["plan"]["inputs"]["shape"]) == 3
    assert len(result["plan"]["cells"]) == 34
    assert all(c["topic"] and c["requirement"] for c in result["plan"]["cells"])
    assert model.calls
    first = next(c for c in result["plan"]["cells"] if c["part_id"] == "P1" and c["idx"] == 1)
    assert first["topic"] == "Đạo hàm"
    assert first["source"] == "file"


@STAGED
def test_text_only_input_returns_complete_json():
    model = FixtureModel()
    result = asyncio.run(prepare_plan(sample(), model.complete))
    assert result["state"] == "ready"
    assert json.loads(json.dumps(result, ensure_ascii=False)) == result
    assert len(result["plan"]["cells"]) == 34
    assert model.calls[0].recipe == "PLAN_INPUT_RESOLUTION"


@STAGED
@pytest.mark.skipif(shutil.which("pandoc") is None, reason="Pandoc is unavailable")
def test_docx_equation_reaches_the_summary_callback(tmp_path):
    doc = tmp_path / "noi-dung.docx"
    subprocess.run(
        ["pandoc", "--from=markdown", "--to=docx", "--output", str(doc)],
        input=r"Bài 1. Đạo hàm của hàm số có hệ số $\frac{13}{17}$.",
        text=True,
        encoding="utf-8",
        check=True,
    )
    seen = []

    async def reject(prompt: MasPrompt) -> str:
        seen.append(prompt.recipe)
        text = json.loads(prompt.user.splitlines()[1])["text"]
        assert "Đạo hàm" in text and r"\frac{13}{17}" in text.replace(" ", "")
        raise RuntimeError("fixture provider stopped after verifying the converted input")

    value = sample(materials=(MasFile(filename=doc.name, data=doc.read_bytes()),))
    with pytest.raises(MasError, match="mas_llm_failed") as error:
        asyncio.run(prepare_plan(value, reject))
    assert isinstance(error.value.__cause__, RuntimeError)
    assert seen == ["PLAN_REFERENCE_SUMMARY"]


@STAGED
def test_incomplete_model_plan_preserves_candidate_and_marks_missing_addresses():
    async def incomplete(prompt: MasPrompt) -> str:
        return '{"cells": []}'

    raw = MATRIX.decode().replace("Nhiều lựa chọn", "Trắc nghiệm").encode()
    value = sample(matrix=MasFile(filename="ma-tran.csv", data=raw))
    result = asyncio.run(prepare_plan(value, incomplete))
    assert result["state"] == "blocked"
    finding = next(g for g in result["gaps"] if g["code"] == "mas_unfilled_cells")
    assert finding["blocking"] and finding["addresses"]
    assert len(result["plan"]["cells"]) == 34


@STAGED
@pytest.mark.parametrize(
    ("limits", "code"),
    [
        (MasLimits(max_prompt_chars=5), "mas_prompt_chars_limit"),
        (MasLimits(max_reply_chars=5), "mas_reply_chars_limit"),
        (MasLimits(max_plan_bytes=100), "mas_plan_bytes_limit"),
    ],
)
def test_output_limits_are_reported_without_returning_partial_json(limits, code):
    with pytest.raises(MasError, match=code):
        asyncio.run(prepare_plan(with_matrix(), FixtureModel().complete, limits=limits))


@STAGED
def test_adjusted_native_limit_is_applied_before_model():
    model = FixtureModel()
    value = sample(materials=(MasFile(filename="note.txt", data=b"sample source text"),))
    with pytest.raises(MasError, match="small_input_text_count"):
        asyncio.run(prepare_plan(value, model.complete, limits=MasLimits(max_source_chars=5)))
    assert not model.calls


@STAGED
@pytest.mark.parametrize("extension", ["png", "pdf"])
def test_image_bytes_reach_only_the_callback_and_callback_failure_propagates(extension):
    file = io.BytesIO()
    if extension == "pdf":
        if not all(shutil.which(tool) for tool in ("pdfinfo", "pdftotext", "pdftoppm")):
            pytest.skip("Poppler tools are unavailable")
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        writer.write(file)
    else:
        Image.new("RGB", (32, 32), "white").save(file, format="PNG")
    calls = []

    async def reject(prompt: MasPrompt) -> str:
        calls.append(prompt)
        assert prompt.recipe == "INTAKE_VISUAL_BATCH"
        assert len(prompt.images) == 1
        assert prompt.images[0].startswith(b"\x89PNG")
        raise RuntimeError("fixture provider failed")

    value = sample(materials=(MasFile(filename=f"example.{extension}", data=file.getvalue()),))
    with pytest.raises(MasError, match="mas_llm_failed"):
        asyncio.run(prepare_plan(value, reject))
    assert len(calls) == 1


@STAGED
def test_bundle_contains_planning_data_and_excludes_chatbot():
    with BUNDLE.open("rb") as source, ZipFile(source) as bundle:
        names = set(bundle.namelist())
        manifest = json.loads(bundle.read("data_manifest.json"))
        data_dirs = (
            "exam_generator/curriculum_map_data/",
            "exam_generator/level_schemes/",
            "exam_profiles/",
        )
        assert manifest["files"].keys() == {name for name in names if name.startswith(data_dirs)}
        for path, expected in manifest["files"].items():
            assert hashlib.sha256(bundle.read(path)).hexdigest() == expected
    assert {
        "exam_generator/curriculum_map_data/toan-12.jsonl",
        "exam_generator/level_schemes/default.json",
        "exam_profiles/toan.json",
    } <= names
    assert "planner_process.pyc" in names
    excluded = {"drm.pyc", "omr_sheet.pyc", "exam_generator/generation_runner.pyc"}
    assert not excluded & names
    assert not any("/assistant/" in name or name.endswith(".py") for name in names)


@STAGED
def test_planner_process_refuses_network_access(tmp_path):
    with BUNDLE.open("rb") as source, ZipFile(source) as bundle:
        planner = bundle.extract("planner_process.pyc", tmp_path)
    probe = """
import runpy
import socket
import sys
sys.addaudithook(runpy.run_path(sys.argv[1])["deny_network"])
try:
    socket.getaddrinfo("localhost", 80)
except PermissionError as exc:
    assert str(exc) == "astra_mas_network_disabled"
else:
    raise AssertionError("the standalone process allowed network name resolution")
"""
    subprocess.run([sys.executable, "-I", "-c", probe, planner], check=True)
