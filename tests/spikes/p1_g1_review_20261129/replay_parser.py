"""Replay a frozen parser against the review regressions, without changing files."""

import argparse
import ast
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

import pytest  # noqa: E402

from exam_baseline.thpt import orchestrator  # noqa: E402

SOURCES = {
    "baseline": "cc4d3ff:src/exam_baseline/thpt/orchestrator.py",
    "candidate": "9d0dec0:src/exam_baseline/thpt/answer_format.py",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision", choices=SOURCES)
    args = parser.parse_args()
    source = subprocess.check_output(["git", "show", SOURCES[args.revision]], cwd=ROOT).decode(
        "utf-8"
    )
    function = next(
        node
        for node in ast.parse(source).body
        if isinstance(node, ast.FunctionDef) and node.name == "_parse_p2_booleans"
    )
    namespace = {"re": re, "_BOOL_TRUE": orchestrator._BOOL_TRUE}
    exec(
        compile(ast.Module(body=[function], type_ignores=[]), SOURCES[args.revision], "exec"),
        namespace,
    )
    orchestrator._parse_p2_booleans = namespace["_parse_p2_booleans"]
    return pytest.main(
        [str(Path(__file__).with_name("test_p2_answer_format.py")), "-q", "--tb=short"]
    )


if __name__ == "__main__":
    raise SystemExit(main())
