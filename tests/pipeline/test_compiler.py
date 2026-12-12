import importlib.util
import io
import os
import tarfile
from pathlib import Path

import pytest

from exam_baseline.pipeline.rendering.compiler import find_compiler

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "install_latex_compiler", ROOT / "scripts/install_latex_compiler.py"
)
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


@pytest.mark.skipif(os.name == "nt", reason="TeX Live on Windows ships real executables")
def test_find_compiler_keeps_the_invoked_symlink_name(tmp_path):
    engine = tmp_path / "xetex"
    engine.write_text("#!/bin/sh\n")
    link = tmp_path / "xelatex"
    link.symlink_to(engine.name)
    # preview.py resolves once, then compile_document resolves the result again.
    assert Path(find_compiler(find_compiler(link))).name == "xelatex"


@pytest.mark.parametrize(
    ("system", "machine", "asset"),
    [
        ("Windows", "AMD64", "x86_64-pc-windows-msvc.zip"),
        ("Darwin", "arm64", "aarch64-apple-darwin.tar.gz"),
        ("Darwin", "x86_64", "x86_64-apple-darwin.tar.gz"),
        ("Linux", "aarch64", "aarch64-unknown-linux-musl.tar.gz"),
        ("Linux", "x86_64", "x86_64-unknown-linux-musl.tar.gz"),
    ],
)
def test_release_target_per_platform(system, machine, asset):
    url, checksum = installer.release_target(system, machine)
    assert url.endswith(asset)
    assert len(checksum) == 64


def test_release_target_unsupported_platform():
    assert installer.release_target("FreeBSD", "x86_64") is None


def test_extract_executable_reads_only_the_compiler():
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        member = tarfile.TarInfo("tectonic")
        member.size = 6
        archive.addfile(member, io.BytesIO(b"binary"))
    name, content = installer.extract_executable(buffer.getvalue(), "x.tar.gz")
    assert (name, content) == ("tectonic", b"binary")
