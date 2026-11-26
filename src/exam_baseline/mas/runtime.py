"""Run the bundled MAS planner and broker prompt/reply calls to the caller."""

import asyncio
import base64
import json
import os
import sys
from importlib.resources import as_file, files
from importlib.util import MAGIC_NUMBER
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

from exam_baseline.mas.contracts import (
    MIB,
    MasCompletion,
    MasError,
    MasFile,
    MasInput,
    MasLimits,
    MasPrompt,
    MasResult,
)

RECIPES = {
    "PLAN_INPUT_RESOLUTION",
    "PLAN_REFERENCE_SUMMARY",
    "PLAN_PART_CONTENT",
    "PLAN_SYNTHESIS",
    "INTAKE_BLUEPRINT",
    "INTAKE_VISUAL_READ",
    "INTAKE_VISUAL_BATCH",
}


def _json(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()


def _upload(value: MasFile) -> dict:
    return {"filename": value.filename, "data_base64": base64.b64encode(value.data).decode("ascii")}


def _input(value: MasInput, limits: MasLimits) -> dict:
    uploads = ((value.matrix,) if value.matrix is not None else ()) + value.materials
    if len(uploads) > limits.max_files:
        raise MasError("mas_file_count_limit")
    if any(len(file.data) > limits.max_file_bytes for file in uploads):
        raise MasError("mas_file_bytes_limit")
    if sum(len(file.data) for file in uploads) > limits.max_total_bytes:
        raise MasError("mas_total_bytes_limit")
    if len(value.instruction) > limits.max_instruction_chars:
        raise MasError("mas_instruction_limit")
    return {
        **value.model_dump(exclude={"matrix", "materials"}),
        "matrix": _upload(value.matrix) if value.matrix is not None else None,
        "materials": [_upload(file) for file in value.materials],
        "limits": limits.model_dump(),
    }


async def _write(process, data):
    process.stdin.write(_json(data) + b"\n")
    await process.stdin.drain()


async def _exchange(process, payload, complete: MasCompletion, limits: MasLimits) -> MasResult:
    await _write(process, payload)
    while line := await process.stdout.readline():
        message = json.loads(line)
        if message["type"] == "invalid":
            raise MasError(message["code"])
        if message["type"] == "result":
            state, plan = message["state"], message["plan"]
            if state not in {"ready", "blocked"} or not isinstance(plan, dict):
                raise MasError("mas_protocol_error")
            result: MasResult = {
                "schema_version": "astra-mas-plan-v1",
                "state": state,
                "plan": plan,
                "gaps": message["gaps"],
            }
            missing = [
                {key: cell[key] for key in ("part_id", "idx", "sub")}
                for cell in plan["cells"]
                if not cell.get("topic") or not cell.get("requirement")
            ]
            if missing:
                result["state"] = "blocked"
                result["gaps"] = [
                    *result["gaps"],
                    {"code": "mas_unfilled_cells", "blocking": True, "addresses": missing},
                ]
            if len(_json(result)) > limits.max_plan_bytes:
                raise MasError("mas_plan_bytes_limit")
            return result
        if message["type"] != "complete" or message["recipe"] not in RECIPES:
            raise MasError("mas_protocol_error")
        system, user = message["system"], message["user"]
        if not system or len(system) + len(user) > limits.max_prompt_chars:
            raise MasError("mas_prompt_chars_limit")
        images = tuple(base64.b64decode(image, validate=True) for image in message["images"])
        try:
            reply = await complete(MasPrompt(message["recipe"], system, user, images))
        except Exception as exc:
            raise MasError("mas_llm_failed") from exc
        if not isinstance(reply, str) or not reply.strip():
            raise MasError("mas_llm_reply_invalid")
        if len(reply) > limits.max_reply_chars:
            raise MasError("mas_reply_chars_limit")
        await _write(process, {"text": reply})
    raise MasError("mas_runtime_failed")


async def prepare_plan(
    value: MasInput, complete: MasCompletion, *, limits: MasLimits | None = None
) -> MasResult:
    """Return the complete MAS plan envelope and findings using the supplied LLM callback."""
    limits = limits if limits is not None else MasLimits()
    payload = _input(value, limits)
    bundle = files("exam_baseline.mas").joinpath("lecturing_mas.zip")
    if not bundle.is_file():
        raise MasError("mas_bundle_missing")
    # Only the OS settings needed by the parser and subprocesses cross this
    # boundary. The caller owns LLM credentials and configuration.
    env = {
        key: item
        for key, item in os.environ.items()
        if key.upper()
        in {
            "PATH",
            "SYSTEMROOT",
            "SYSTEMDRIVE",
            "WINDIR",
            "COMSPEC",
            "PATHEXT",
            "TEMP",
            "TMP",
            "TMPDIR",
            "LANG",
            "LC_ALL",
        }
    }
    with TemporaryDirectory(prefix="astra-mas-") as work, as_file(bundle) as archive:
        try:
            with ZipFile(archive) as package:
                if package.read("python_magic").decode() != MAGIC_NUMBER.hex():
                    raise MasError("mas_python_version_mismatch")
                package.extractall(work)
        except (OSError, BadZipFile, KeyError) as exc:
            raise MasError("mas_bundle_invalid") from exc
        workspace = Path(work) / "workspace"
        workspace.mkdir()
        env["LECTURING_BASE_DIR"] = str(workspace)
        env["HOME"] = env["USERPROFILE"] = str(workspace)
        with as_file(files("exam_baseline.mas").joinpath("worker.py")) as worker:
            try:
                process = await asyncio.create_subprocess_exec(
                    sys.executable,
                    "-I",
                    "-X",
                    "utf8",
                    str(worker),
                    work,
                    cwd=work,
                    env=env,
                    limit=max(32 * MIB, limits.max_plan_bytes + MIB),
                    stdin=asyncio.subprocess.PIPE,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.DEVNULL,
                )
            except OSError as exc:
                raise MasError("mas_runtime_failed") from exc
            try:
                return await asyncio.wait_for(
                    _exchange(process, payload, complete, limits), limits.max_run_seconds
                )
            except asyncio.TimeoutError as exc:
                raise MasError("mas_timeout") from exc
            except (ValueError, KeyError, OSError) as exc:
                raise MasError("mas_protocol_error") from exc
            finally:
                if process.returncode is None:
                    try:
                        process.kill()
                    except ProcessLookupError:
                        pass
                await process.wait()
