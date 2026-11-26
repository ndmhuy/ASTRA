"""Stage only the MAS planner and its shared dependencies into the ASTRA package."""

import argparse
import ast
import hashlib
import importlib.util
import io
import json
import py_compile
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

SOURCE_ROOT = "Grading_Tools/"
SOURCE_REF = "4cd3a7dc59"
ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "src/astra_mas"
OUTPUT = Path("src/astra_mas/lecturing_mas.zip")
ROOTS = (
    "exam_generator.plan_auto_preparation",
    "exam_generator.prompt_texts.plan_v2",
    "exam_generator.prompt_texts.intake",
    "exam_generator.pipeline",
    "exam_generator.plan_intake",
    "exam_generator.matrix_chat_ingestion",
    "exam_generator.small_intake",
    "exam_formats",
)
# Some shared modules refer to adapters for the full application. Those
# entry points are never reached by the ASTRA worker.
EXCLUDED = {
    "exam_generator.api",
    "exam_generator.assistant",
    "exam_generator.generation_runner",
    "exam_generator.plan_routes",
    "exam_generator.production_routes",
    "exam_generator.routes",
    "routes",
    "operator",
    "server",
    "server_windows",
    "flavour_staging",
    "licence_offline",
    "launch_token",
    "private_asset_client",
    "account_sessions",
    "exam_generator.external_step",
    "databank",
    "tests",
    "tools",
    "exam_generator.output",
    "exam_generator.latex",
    "exam_generator.draft_worker",
    "exam_generator.plan_start",
    "exam_generator.exam_review",
    "exam_generator.exam_plan_routes",
    "exam_generator.paper_pdf_routes",
    "exam_generator.review_routes",
    "exam_generator.live_events",
    "exam_generator.session",
    "exam_generator.reference_search",
    "config",
    "storage",
    "model_catalog",
    "exam_generator.matrix_cloud",
    "exam_generator.answer_distribution",
    "exam_generator.variant_shuffle",
    "external_launch",
    "omr_sheet",
    "toolchain_installer",
    "miktex_repair",
    "events",
    "alerts",
    "billing",
    "distribution_rules",
    "distribution_security",
    "drm",
    "entitlements",
    "flavour",
    "flavour_prod",
    "free_email",
    "licence_keys",
    "omr_ingest",
    "omr_pagecode",
    "omr_reader",
    "release_check",
    "sample_class",
    "schedule_memory",
    "schedule_rules",
    "schedule_scan",
    "schedule_service",
    "setup_wizard",
    "subject_split_migration",
    "teacher_identity",
    "update_proxy",
    "usage_tracker",
    "workspace_paths",
    "prototype_samples",
    "exam_generator.illustrator_review",
    "exam_generator.mas_inputs",
    "exam_generator.pipelined_parts",
    "exam_generator.agents.base",
    "exam_generator.pipelined",
}
DATA = (
    "exam_generator/curriculum_map_data/",
    "exam_generator/level_schemes/",
    "exam_profiles/",
)
DATA_SUFFIXES = {".json", ".jsonl"}


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def candidate(path):
    name = PurePosixPath(path)
    if path.startswith("exam_generator/agents/"):
        return path in {
            "exam_generator/agents/__init__.py",
            "exam_generator/agents/hosted_concurrency.py",
            "exam_generator/agents/providers/__init__.py",
            "exam_generator/agents/providers/cli.py",
        }
    if path.startswith("exam_generator/prompt_texts/"):
        return name.name in {"__init__.py", "plan_v2.py", "intake.py"}
    if name.suffix == ".py":
        suffix = name.with_suffix("").parts
        return not any(".".join(suffix[:i]) in EXCLUDED for i in range(1, len(suffix) + 1)) and (
            len(suffix) == 1 or suffix[0] in {"exam_formats", "exam_generator", "exchange", "latex"}
        )
    return path.startswith(DATA) and name.suffix in DATA_SUFFIXES


def dependencies(module, path, source):
    package = module if path.endswith("/__init__.py") else module.rpartition(".")[0]
    for node in ast.walk(ast.parse(source, filename=path)):
        if isinstance(node, ast.Import):
            yield from (name.name for name in node.names)
        if isinstance(node, ast.ImportFrom):
            name = node.module or ""
            if node.level:
                name = importlib.util.resolve_name("." * node.level + name, package)
            yield name
            yield from (f"{name}.{alias.name}" for alias in node.names)


def stage(repo, ref, output, bla_package, report, wheel_dir, node_executable):
    commit = git(repo, "rev-parse", "--verify", f"{ref}^{{commit}}").decode().strip()
    paths = git(repo, "ls-tree", "-r", "--name-only", commit, "--", SOURCE_ROOT)
    names = [raw for raw in paths.decode().splitlines() if candidate(raw.removeprefix(SOURCE_ROOT))]
    content = git(repo, "archive", "--format=tar", commit, "--", *names)
    with tarfile.open(fileobj=io.BytesIO(content)) as archive:
        sources = {
            item.name.removeprefix(SOURCE_ROOT): archive.extractfile(item).read()
            for item in archive
            if item.isfile()
        }
    # Keep these exact shared functions while omitting the generator and
    # Lecturing provider entry points that otherwise load alongside them.
    projections = {
        "parsers.py": ({"LADDER_BY_CORRECT"}, ""),
        "exam_generator/key_paper_check.py": ({"_letters"}, ""),
        "private_assets.py": (
            {"AssetRefused"},
            "def runtime():\n    return None\n",
        ),
        "jobs.py": (
            {"JobCancelled", "current_job", "adopt_job"},
            "from __future__ import annotations\nimport contextvars\n"
            "_current_job = contextvars.ContextVar('current_job', default=None)\n",
        ),
        "exam_generator/reference_papers.py": (
            {"enabled", "ReferenceError"},
            "",
        ),
        "exam_generator/pipeline.py": (
            {"composer_steps"},
            "import logging\nfrom exam_generator.latex_utils import range_for\n"
            "logger = logging.getLogger(__name__)\n",
        ),
        "exam_generator/agents/providers/cli.py": (
            {"extract_json_object"},
            "import json\nimport re\n",
        ),
        "exam_generator/external_brief.py": (
            {"data_block", "_FENCE_OPEN", "_FENCE_CLOSE"},
            "",
        ),
    }
    for path, (names, imports) in projections.items():
        source = sources[path].decode()
        selected_nodes = {}
        for node in ast.parse(source).body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef)) and node.name in names:
                selected_nodes[node.name] = node
            if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                if node.target.id in names:
                    selected_nodes[node.target.id] = node
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id in names:
                        selected_nodes[target.id] = node
        if selected_nodes.keys() != names:
            raise ValueError(f"Missing planning symbols in {path}")
        code = [ast.get_source_segment(source, node) for node in selected_nodes.values()]
        sources[path] = (imports + "\n\n".join(code) + "\n").encode()
    # The standalone caller supplies uploads and has no saved paper, custom
    # workspace, desktop admission transaction or legacy matrix entry point.
    for path, names in {
        "exam_generator/plan_v2.py": {"SessionStore", "accept", "dispatch"},
        "exam_generator/matrix_chat_ingestion.py": {"ingest"},
        "exam_generator/review_flags.py": {"flag_short_answer_grid"},
    }.items():
        source = sources[path].decode()
        lines = source.splitlines(keepends=True)
        for symbol in reversed(ast.parse(source).body):
            if isinstance(symbol, (ast.ClassDef, ast.FunctionDef)) and symbol.name in names:
                del lines[symbol.lineno - 1 : symbol.end_lineno]
        sources[path] = "".join(lines).encode()
    sources["exam_generator/agents/providers/__init__.py"] = b""
    modules = {}
    for path in sources:
        if path.endswith(".py"):
            name = path.removesuffix(".py").removesuffix("/__init__").replace("/", ".")
            modules[name] = path
    selected = set()
    queue = list(ROOTS)
    while queue:
        module = queue.pop()
        if module in selected or module not in modules:
            continue
        selected.add(module)
        path = modules[module]
        for i in range(1, module.count(".") + 1):
            queue.append(".".join(module.split(".")[:i]))
        queue.extend(dependencies(module, path, sources[path]))
    if not set(ROOTS) <= selected:
        raise ValueError("Lecturing snapshot does not contain the required MAS roots")
    output.parent.mkdir(parents=True, exist_ok=True)
    report.parent.mkdir(parents=True, exist_ok=True)
    wheel_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as folder:
        work = Path(folder)
        bytecode = work / "core"
        wheel_stage = work / "wheel"
        targets = work / "stage"
        targets.mkdir()
        (targets / ".lecturing-security-stage").touch()
        core = {modules[name]: sources[modules[name]] for name in selected}
        core["astra_worker.py"] = (PACKAGE / "worker.py").read_bytes()
        public = {
            "astra_mas/" + name: (PACKAGE / name).read_bytes()
            for name in ("__init__.py", "contracts.py", "runtime.py")
        }
        for path, source in (core | public).items():
            target = targets / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source)
        target_list = work / "targets.json"
        target_list.write_text(json.dumps([str(targets / p) for p in sorted(core | public)]))
        runner = work / "security_bla_stage.mjs"
        runner.write_bytes(git(repo, "show", f"{commit}:{SOURCE_ROOT}tools/security_bla_stage.mjs"))
        subprocess.run(
            [
                node_executable,
                str(runner),
                str(targets),
                str(target_list),
                str(bla_package),
                str(report),
            ],
            check=True,
        )
        receipt = json.loads(report.read_text())
        protected = {row["file"]: row for row in receipt["rows"]}
        if set(protected) != set(core | public) or receipt["refused"]:
            raise ValueError("BLA did not protect every staged module")
        for path in sorted(core | public):
            source = targets / path
            row = protected[path]
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            if row["status"] != "protected" or digest != row["protectedSha256"]:
                raise ValueError(f"Unexpected BLA output for {path}")
            if digest == row["originalSha256"]:
                raise ValueError(f"BLA left {path} unchanged")
            compiled = (bytecode if path in core else wheel_stage) / (path + "c")
            compiled.parent.mkdir(parents=True, exist_ok=True)
            py_compile.compile(
                str(source),
                cfile=str(compiled),
                dfile="<astra-mas>",
                doraise=True,
                invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH,
            )

        bundle = wheel_stage / "astra_mas/lecturing_mas.zip"
        with ZipFile(bundle, "w", ZIP_DEFLATED) as artifact:
            artifact.writestr("python_magic", importlib.util.MAGIC_NUMBER.hex())
            artifact.writestr("lecturing_commit", commit)
            for path in sorted(core):
                artifact.write(bytecode / (path + "c"), path + "c")
            data_hashes = {}
            for path, data in sorted(sources.items()):
                if not path.endswith(".py"):
                    artifact.writestr(path, data)
                    data_hashes[path] = hashlib.sha256(data).hexdigest()
            artifact.writestr(
                "data_manifest.json",
                json.dumps({"lecturing_commit": commit, "files": data_hashes}, indent=2) + "\n",
            )
        wheel = pack_wheel(wheel_stage, wheel_dir)
        shutil.copyfile(bundle, output)
    return commit, len(protected), wheel


def pack_wheel(stage, destination):
    name = "astra_mas-0.1.0"
    info = stage / (name + ".dist-info")
    info.mkdir()
    info.joinpath("METADATA").write_text(
        "Metadata-Version: 2.1\n"
        "Name: astra-mas\n"
        "Version: 0.1.0\n"
        "Summary: Confidential ASTRA MAS intake and planning component\n"
        "Requires-Python: >=3.11,<3.12\n"
        "Requires-Dist: fastapi>=0.115,<1\n"
        "Requires-Dist: httpx>=0.27,<1\n"
        "Requires-Dist: openpyxl>=3.1,<4\n"
        "Requires-Dist: pillow>=10,<13\n"
        "Requires-Dist: pydantic>=2.10,<3\n"
        "Requires-Dist: python-docx>=1.1,<2\n"
        "Requires-Dist: pypdf>=5,<7\n\n",
        encoding="utf-8",
    )
    info.joinpath("WHEEL").write_text(
        "Wheel-Version: 1.0\nGenerator: astra-mas\nRoot-Is-Purelib: true\nTag: cp311-none-any\n",
        encoding="utf-8",
    )
    subprocess.run(
        [sys.executable, "-m", "wheel", "pack", str(stage), "-d", str(destination)],
        check=True,
    )
    return destination / (name + "-cp311-none-any.whl")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lecturing_repo", type=Path)
    parser.add_argument("--ref", default=SOURCE_REF)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--bla-package", required=True, type=Path)
    parser.add_argument("--bla-report", type=Path, default=Path("build/mas-bla-report.json"))
    parser.add_argument("--wheel-dir", type=Path, default=Path("dist"))
    parser.add_argument("--node", default="node")
    options = parser.parse_args()
    if sys.implementation.name != "cpython" or sys.version_info[:2] != (3, 11):
        parser.error("build with CPython 3.11")
    commit, count, wheel = stage(
        options.lecturing_repo,
        options.ref,
        options.output,
        options.bla_package,
        options.bla_report,
        options.wheel_dir,
        options.node,
    )
    print(f"Packed {count} BLA-protected modules from {commit} and the ASTRA adapter into {wheel}")
