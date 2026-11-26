"""Stage only the MAS planner and its shared dependencies into the ASTRA package."""

import argparse
import ast
import hashlib
import importlib.util
import io
import json
import py_compile
import subprocess
import tarfile
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

SOURCE_ROOT = "Grading_Tools/"
SOURCE_REF = "4cd3a7dc59"
OUTPUT = Path("src/exam_baseline/mas/lecturing_mas.zip")
ROOTS = (
    "exam_generator.plan_auto_preparation",
    "exam_generator.prompt_texts.plan_v2",
    "exam_generator.prompt_texts.intake",
    "exam_generator.pipeline",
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


def stage(repo, ref, output):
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
            if isinstance(node, ast.FunctionDef) and node.name in names:
                selected_nodes[node.name] = node
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id in names:
                        selected_nodes[target.id] = node
        if selected_nodes.keys() != names:
            raise ValueError(f"Missing planning symbols in {path}")
        code = [ast.get_source_segment(source, node) for node in selected_nodes.values()]
        sources[path] = (imports + "\n\n".join(code) + "\n").encode()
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
    with TemporaryDirectory(dir=output.parent) as folder:
        work = Path(folder)
        with ZipFile(work / "bundle.zip", "w", ZIP_DEFLATED) as artifact:
            artifact.writestr("python_magic", importlib.util.MAGIC_NUMBER.hex())
            artifact.writestr("lecturing_commit", commit)
            for module in sorted(selected):
                path = modules[module]
                (work / "module.py").write_bytes(sources[path])
                py_compile.compile(
                    str(work / "module.py"),
                    cfile=str(work / "module.pyc"),
                    dfile=path,
                    doraise=True,
                    invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH,
                )
                artifact.writestr(path + "c", (work / "module.pyc").read_bytes())
            data_hashes = {}
            for path, data in sorted(sources.items()):
                if not path.endswith(".py"):
                    artifact.writestr(path, data)
                    data_hashes[path] = hashlib.sha256(data).hexdigest()
            artifact.writestr(
                "data_manifest.json",
                json.dumps({"lecturing_commit": commit, "files": data_hashes}, indent=2) + "\n",
            )
        (work / "bundle.zip").replace(output)
    return commit, len(selected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lecturing_repo", type=Path)
    parser.add_argument("--ref", default=SOURCE_REF)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    options = parser.parse_args()
    commit, count = stage(options.lecturing_repo, options.ref, options.output)
    print(f"Staged {count} MAS and shared modules from {commit} in {options.output}")
