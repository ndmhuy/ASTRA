"""Run local verification after installing the project with its dev extra."""

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CI_SOURCES = ("src", "tests", "scripts")


def main():
    commands = [
        [sys.executable, "-m", "compileall", "-q", *CI_SOURCES, "rag_workflow"],
        [sys.executable, "-m", "ruff", "check", *CI_SOURCES],
        [sys.executable, "-m", "ruff", "format", "--check", *CI_SOURCES],
        [sys.executable, "scripts/check_repository.py"],
        [sys.executable, "-m", "pytest"],
        [sys.executable, "scripts/smoke_server.py"],
    ]
    if shutil.which("node"):
        commands.append(["node", "--check", "rag_workflow/web/app.js"])
    else:
        print("Node not found: skipping optional JavaScript syntax check.", flush=True)
    failures = []
    for command in commands:
        print("Running: " + " ".join(command), flush=True)
        result = subprocess.run(command, cwd=ROOT)
        if result.returncode:
            failures.append(result)
    if failures:
        print("Verification failed:", flush=True)
        for result in failures:
            print(f"  exit {result.returncode}: {' '.join(result.args)}", flush=True)
        return failures[0].returncode
    print("Verification passed. Browser checks are separate; see docs/rag-workflow.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
