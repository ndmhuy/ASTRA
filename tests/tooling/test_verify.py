import subprocess
import sys

import pytest

from scripts import verify


@pytest.mark.parametrize("node_path", [None, "node"])
def test_verify_runs_ci_checks_from_repository_root(monkeypatch, capsys, node_path):
    commands = []

    def run(command, *, cwd):
        assert cwd == verify.ROOT
        commands.append(command)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(verify.shutil, "which", lambda _name: node_path)
    monkeypatch.setattr(verify.subprocess, "run", run)

    assert verify.main() == 0
    python = sys.executable
    expected = [
        [python, "-m", "compileall", "-q", "src", "tests", "scripts", "rag_workflow"],
        [python, "-m", "ruff", "check", "src", "tests", "scripts"],
        [python, "-m", "ruff", "format", "--check", "src", "tests", "scripts"],
        [python, "scripts/check_repository.py"],
        [python, "-m", "pytest"],
        [python, "scripts/smoke_server.py"],
    ]
    if node_path:
        expected.append(["node", "--check", "rag_workflow/web/app.js"])
    assert commands == expected
    assert "Verification passed." in capsys.readouterr().out


def test_verify_reports_all_failures_and_returns_first_status(monkeypatch, capsys):
    def run(command, *, cwd):
        returncode = 1 if command[1:] == ["-m", "pytest"] else 0
        if command[1:4] == ["-m", "ruff", "check"]:
            returncode = 2
        return subprocess.CompletedProcess(command, returncode)

    monkeypatch.setattr(verify.shutil, "which", lambda _name: None)
    monkeypatch.setattr(verify.subprocess, "run", run)

    assert verify.main() == 2
    output = capsys.readouterr().out
    assert f"Running: {sys.executable} scripts/smoke_server.py" in output
    assert f"exit 2: {sys.executable} -m ruff check" in output
    assert f"exit 1: {sys.executable} -m pytest" in output
    assert "Verification passed." not in output
