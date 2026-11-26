"""Child-process adapter for the bundled Lecturing planning runtime."""

import base64
import json
import logging
import os
import sys
from pathlib import Path
from threading import Lock
from types import ModuleType
from uuid import uuid4

# Keep incidental runtime output off the process protocol.
wire = sys.stdout
lock = Lock()


def send(message):
    print(json.dumps(message, ensure_ascii=False, allow_nan=False), file=wire, flush=True)


class AstraAgent:
    def __init__(self):
        self.generations = []
        self.model_used = None

    def generate(self, system, user, *, prompt_key_base, images=(), **_options):
        with lock:
            send(
                {
                    "type": "complete",
                    "recipe": prompt_key_base,
                    "system": str(system),
                    "user": user,
                    "images": [base64.b64encode(image).decode("ascii") for image in images],
                }
            )
            reply = json.loads(sys.stdin.readline())
        if "text" not in reply:
            raise RuntimeError("astra_provider_unavailable")
        self.generations.append({"usage": {}})
        return reply["text"]


def main():
    sys.stdout = sys.stderr
    root = Path(sys.argv[1])
    workspace = Path(os.environ["LECTURING_BASE_DIR"])
    sys.path.insert(0, str(root))

    # Install the provider and telemetry adapters in this one-shot interpreter
    # before loading the shared planning code. No Lecturing provider is loaded.
    def usage(agent, step, _model):
        return {
            "step": step,
            "model_answered": agent.model_used,
            "calls": len(agent.generations),
            "call_usage": [call["usage"] for call in agent.generations],
        }

    class InMemoryStorage:
        @staticmethod
        def read_matrix(_exam_type, _de_name, _subject):
            # Each API call starts a new session with an optional uploaded matrix.
            return None

    adapters = {
        "config": {
            "GRADING_TOOLS_DIR": str(root),
            "BASE_DIR": str(workspace),
            "is_frozen_build": lambda: False,
            "app_state_path": lambda *parts: str(workspace.joinpath(*parts)),
            "documents_dir": lambda: str(workspace / "documents"),
            "setup_logging": lambda: logging.getLogger("astra_mas"),
        },
        "model_catalog": {"default_for": lambda _role: "astra"},
        "storage": {"StorageManager": InMemoryStorage},
        "mas_inputs": {"new_agent": lambda _cls: AstraAgent()},
        "agents.base": {"BaseAgent": AstraAgent},
        "pipelined_parts": {"usage": usage},
    }
    for name, exports in adapters.items():
        qualified = (
            name if name in {"config", "model_catalog", "storage"} else "exam_generator." + name
        )
        module = ModuleType(qualified)
        module.__dict__.update(exports)
        sys.modules[qualified] = module

    from exam_formats import ExamFormatRegistry
    from exam_generator import (
        matrix_chat_ingestion,
        passage_source,
        plan_auto_preparation,
        plan_intake,
        plan_v2,
        small_intake,
    )
    from fastapi import HTTPException

    # The submission's sources are the supplied materials. Preserve MAS's
    # missing-passage findings without launching Lecturing web discovery.
    prepare_passage = passage_source.prepare_for_plan

    def local_passage(session, resolution, *, guard=None, offline=False):
        return prepare_passage(session, resolution, guard=guard, offline=True)

    passage_source.prepare_for_plan = local_passage
    request = json.loads(sys.stdin.readline())
    limits = request["limits"]
    for upper, lower in (
        ("MAX_FILES", "max_files"),
        ("MAX_FILE_BYTES", "max_file_bytes"),
        ("MAX_TOTAL_BYTES", "max_total_bytes"),
        ("MAX_PAGES", "max_pages"),
        ("MAX_IMAGES", "max_images"),
        ("MAX_TEXT_CHARS", "max_source_chars"),
        ("MAX_TOTAL_CHARS", "max_total_source_chars"),
        ("MAX_EXTRA_PROMPT_CHARS", "max_instruction_chars"),
    ):
        setattr(small_intake, upper, limits[lower])
    fmt = ExamFormatRegistry.get_format(request["exam_type"])
    if fmt is None:
        send({"type": "invalid", "code": "shape_unavailable"})
        return
    identity = uuid4().hex
    config = {
        "subject": request["subject"],
        "grade": request["grade"],
        "exam_plan_v2_enabled": True,
        "reference_papers_enabled": False,
    }
    session = {
        "de_name": identity,
        "planning_run_id": identity,
        "exam_type": request["exam_type"],
        "config": config,
        "teacher_instruction": request["instruction"],
        "matrix_intake": {
            "status": "pending" if request["matrix"] else "ready",
            "matrix_file": request["matrix"],
            "materials": request["materials"],
        },
    }
    try:
        small_intake.session(session)
        if not plan_intake.ingest(session):
            matrix_chat_ingestion.draft_plan(session)
        result = plan_auto_preparation.prepare(session)
    except HTTPException:
        send({"type": "invalid", "code": "mas_input_invalid"})
        return
    except (plan_v2.PlanError, small_intake.SmallInputError) as exc:
        send({"type": "invalid", "code": exc.code})
        return
    send(
        {
            "type": "result",
            "state": result["state"],
            "plan": result.get("plan"),
            "gaps": result.get("gaps", []),
        }
    )


if __name__ == "__main__":
    main()
