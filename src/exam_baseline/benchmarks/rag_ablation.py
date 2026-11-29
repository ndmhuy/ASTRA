"""Controlled OFAT end-to-end ablation harness comparing has_rag=False vs has_rag=True."""

from __future__ import annotations

import argparse
import asyncio
import csv
import json
import math
import random
import re
import shutil
import subprocess
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace
from typing import Any, Literal

import httpx
from pydantic import BaseModel, Field, TypeAdapter, ValidationError, model_validator

from exam_baseline.config import Settings
from exam_baseline.core.contracts import Completion, CompletionRequest, LLMProvider, ProviderError
from exam_baseline.core.numerics import Calculation
from exam_baseline.providers.http import http_provider
from exam_baseline.thpt.agents import ComposerAgent
from exam_baseline.thpt.metrics import PRICES
from exam_baseline.thpt.models import Question, Request, Solution, Solutions
from exam_baseline.thpt.orchestrator import Orchestrator, compare_answers
from exam_baseline.thpt.rag import retrieve_request
from exam_baseline.thpt.runtime import ContractError
from rag_workflow.matrix_retriever import OUT_OF_CURRICULUM_PHRASES
from rag_workflow.profile_pack import load_profile_release
from rag_workflow.query_parser import normalize

REPLICATE_KEYS = (101, 202, 303, 404, 505)
USD_TO_VND_DEFAULT = 26000.0
REFERENCE_PRICES = {
    **PRICES,
    "nghi/claude-haiku-4.5": PRICES["claude-haiku-4-5-20251001"],
    "nghi/claude-haiku-5.5": PRICES["claude-haiku-4-5-20251001"],
}
TRANSIENT_PROVIDER_CODES = frozenset(
    {
        "provider_protocol_error",
        "provider_unavailable",
        "provider_timeout",
        "provider_incomplete",
        "provider_rate_limited",
    }
)


class BlindItemJudgment(BaseModel):
    question_id: str
    in_scope: bool
    out_of_scope_reason: str = ""
    level_aligned: bool
    observed_level: Literal["NB", "TH", "VD"]
    math_soundness: bool
    defect_note: str = ""
    curriculum_faithfulness: Literal[0, 1, 2]


class BlindSectionJudgment(BaseModel):
    items: list[BlindItemJudgment] = Field(min_length=1, max_length=12)

    @model_validator(mode="after")
    def unique_ids(self):
        ids = [item.question_id for item in self.items]
        if len(set(ids)) != len(ids):
            raise ValueError("Duplicate question_id in blind judgment")
        return self


class ReplayThptProvider:
    """Deterministic offline provider for CI replay verification (never used for quality claims)."""

    name = "replay"
    model = "fixture-not-a-live-model"
    parameters: dict[str, Any] = {}

    def __init__(self, *, is_rag: bool = False):
        self.is_rag = is_rag

    async def complete(self, request: CompletionRequest) -> Completion:
        data = json.loads(request.user)
        if "part" in data and "slots" in data:
            questions = []
            for slot in data["slots"]:
                n = int(slot["id"].split("-")[1])
                topic_hint = slot["topic"]
                if self.is_rag:
                    stem = f"[{topic_hint}] Tính giá trị biểu thức ${n}+1$ cho {slot['id']}."
                else:
                    stem = f"Tìm giá trị biểu thức ${n}+1$ cho {slot['id']}."
                item: dict[str, Any] = {
                    "id": slot["id"],
                    "stem": stem,
                    "solution": f"Áp dụng quy tắc tính trực tiếp ta được ${n + 1}$.",
                }
                if slot["part"] == "P1":
                    item["choices"] = {
                        "A": f"${n + 1}$",
                        "B": f"${n + 2}$",
                        "C": f"${n + 3}$",
                        "D": f"${n + 4}$",
                    }
                    item["answer"] = "A"
                elif slot["part"] == "P2":
                    item["statements"] = [
                        {
                            "text": f"Giá trị thứ {i} thỏa mãn ${n}+{i}={n + i}$.",
                            "answer": True,
                            "solution": "Kiểm tra trực tiếp theo giả thiết.",
                        }
                        for i in range(1, 5)
                    ]
                else:
                    item["stem"] += " Ghi kết quả chính xác, không làm tròn."
                    item["answer"] = str(n + 1)
                    item["calculation"] = Calculation(expression=f"{n}+1").model_dump()
                questions.append(item)
            return Completion(
                text=json.dumps({"questions": questions}, ensure_ascii=False),
                model=self.model,
            )

        if "requests" in data:
            return Completion(text=json.dumps({"drawings": []}), model=self.model)

        if "matrix" in data:
            checked = [q["id"] for q in data["questions"]]
            return Completion(
                text=json.dumps(
                    {
                        "decision": "approved",
                        "checked_ids": checked,
                        "issues": [],
                        "question_issues": [],
                    },
                    ensure_ascii=False,
                ),
                model=self.model,
            )

        entries = []
        for q in data["questions"]:
            qid = q["id"]
            n = int(qid.split("-")[1])
            if qid.startswith("P2-"):
                entries.append(
                    {
                        "question_id": qid,
                        "status": "solved",
                        "statement_solutions": [
                            {
                                "label": label,
                                "method": "Kiểm tra đồng nhất thức tuyến tính.",
                                "checks": [
                                    {
                                        "lhs": {"expression": f"{n}+{i}"},
                                        "relation": "eq",
                                        "rhs": {"expression": str(n + i)},
                                    }
                                ],
                                "conclusion": True,
                            }
                            for i, label in enumerate("abcd", 1)
                        ],
                    }
                )
            elif qid.startswith("P1-"):
                entries.append(
                    {
                        "question_id": qid,
                        "answer": "A",
                        "reasoning": f"Tính được ${n + 1}$ ứng với phương án A.",
                        "status": "solved",
                    }
                )
            else:
                entries.append(
                    {
                        "question_id": qid,
                        "answer": str(n + 1),
                        "reasoning": f"Tính chính xác thu được ${n + 1}$.",
                        "status": "solved",
                        "calculation": {"expression": f"{n}+1"},
                    }
                )
        return Completion(
            text=json.dumps({"entries": entries}, ensure_ascii=False), model=self.model
        )


class ReplayJudgeProvider:
    """Deterministic offline judge provider for replay verification."""

    name = "replay-judge"
    model = "fixture-judge-not-live"
    parameters: dict[str, Any] = {}

    async def complete(self, request: CompletionRequest) -> Completion:
        payload = json.loads(request.user)
        items = []
        for entry in payload["items"]:
            lvl = entry["target_level"]
            if lvl == "VDC":
                lvl = "VD"
            if lvl not in ("NB", "TH", "VD"):
                lvl = "TH"
            items.append(
                {
                    "question_id": entry["question_id"],
                    "in_scope": True,
                    "out_of_scope_reason": "",
                    "level_aligned": True,
                    "observed_level": lvl,
                    "math_soundness": True,
                    "defect_note": "",
                    "curriculum_faithfulness": 2,
                }
            )
        return Completion(text=json.dumps({"items": items}, ensure_ascii=False), model=self.model)


def verify_ofat_pair(req_off: Request, req_on: Request) -> None:
    """Assert strict OFAT invariance: ONLY rag_evidence differs between arms."""
    if req_off.model_dump(exclude={"rag_evidence"}) != req_on.model_dump(exclude={"rag_evidence"}):
        raise ValueError("OFAT violation: req_off and req_on differ outside rag_evidence")
    if req_off.rag_evidence:
        raise ValueError("OFAT violation: rag_off must have empty rag_evidence")
    if len(req_on.rag_evidence) != len(req_on.slots):
        raise ValueError("OFAT violation: rag_on must cover every slot")
    composer = ComposerAgent()
    for part in ("P1", "P2", "P3"):
        ref_off = composer.data(req_off, part, "REFERENCE_CANARY", None)["reference_exam"]
        ref_on = composer.data(req_on, part, "REFERENCE_CANARY", None)["reference_exam"]
        if ref_off != ref_on:
            raise ValueError(
                f"Confounder detected on {part}: reference_exam differs "
                f"({bool(ref_off)} vs {bool(ref_on)})"
            )


def _question_text_blob(q: dict[str, Any]) -> str:
    parts = [str(q.get("stem") or ""), str(q.get("solution") or "")]
    for val in (q.get("choices") or {}).values():
        parts.append(str(val))
    for st in q.get("statements") or []:
        parts.append(str(st.get("text") or ""))
        parts.append(str(st.get("solution") or ""))
    return normalize(" ".join(parts))


def _count_out_of_scope_hits(
    questions: list[dict[str, Any]], forbidden_patterns: list[str]
) -> tuple[int, list[dict[str, Any]]]:
    patterns = list(OUT_OF_CURRICULUM_PHRASES) + [normalize(p) for p in forbidden_patterns if p]
    hits = []
    for q in questions:
        blob = _question_text_blob(q)
        matched = [
            p for p in patterns if p and re.search(r"(?<!\w)" + re.escape(p) + r"(?!\w)", blob)
        ]
        if matched:
            hits.append({"question_id": q["id"], "matched_patterns": matched})
    return len(hits), hits


def _stem_diversity_score(questions: list[dict[str, Any]]) -> float:
    shingles: list[set[tuple[str, ...]]] = []
    for q in questions:
        words = re.findall(r"\w+", normalize(str(q.get("stem") or "")))
        if len(words) >= 3:
            shingles.append({tuple(words[i : i + 3]) for i in range(len(words) - 2)})
        else:
            shingles.append(set(tuple([w]) for w in words))
    if len(shingles) < 2:
        return 0.0
    dists = []
    for i in range(len(shingles)):
        for j in range(i + 1, len(shingles)):
            union = shingles[i] | shingles[j]
            if not union:
                dists.append(0.0)
            else:
                dists.append(1.0 - len(shingles[i] & shingles[j]) / len(union))
    return round(sum(dists) / len(dists), 4)


def _find_latex_compiler() -> Path | None:
    repo_tectonic = Path.cwd() / "tools/.local/tectonic/tectonic.exe"
    if repo_tectonic.is_file():
        return repo_tectonic
    for name in ("tectonic", "xelatex", "lualatex"):
        found = shutil.which(name)
        if found:
            return Path(found)
    return None


def _try_compile_tex(exam_dir: Path) -> str:
    tex = exam_dir / "de_thi.tex"
    if not tex.is_file():
        return "missing_tex"
    compiler = _find_latex_compiler()
    if compiler is None:
        return "compiler_unavailable"
    cmd = [str(compiler), str(tex)]
    if "xelatex" in compiler.name.lower() or "lualatex" in compiler.name.lower():
        cmd = [
            str(compiler),
            "-interaction=nonstopmode",
            "-halt-on-error",
            f"-output-directory={exam_dir}",
            str(tex),
        ]
    try:
        res = subprocess.run(cmd, cwd=exam_dir, capture_output=True, timeout=120)
        return "compiled" if res.returncode == 0 else "compile_failed"
    except (OSError, subprocess.TimeoutExpired):
        return "compile_failed"


def _estimate_cost(
    calls: list[dict[str, Any]], usd_to_vnd: float
) -> tuple[float | None, float | None, str]:
    total_usd = 0.0
    billed_calls = 0
    cancelled_no_usage = 0
    complete = bool(calls)
    models = set()
    for c in calls:
        m = c.get("model")
        usage = c.get("usage") or {}
        inc, out = usage.get("input_tokens"), usage.get("output_tokens")
        if c.get("status") == "cancelled" and (inc is None or out is None):
            cancelled_no_usage += 1
            continue
        if m:
            models.add(m)
        rates = REFERENCE_PRICES.get(m)
        if inc is None or out is None or rates is None:
            complete = False
        else:
            billed_calls += 1
            total_usd += (inc * rates[0] + out * rates[1]) / 1_000_000
    if not complete or billed_calls == 0:
        return None, None, "Pricing unavailable or fixture model"
    note = (
        f"Haiku-tier standard API reference rate ($1.00/$5.00 per 1M tok; "
        f"{', '.join(sorted(models))}), not proxy billing invoice"
    )
    if cancelled_no_usage:
        note += f"; excludes {cancelled_no_usage} locally cancelled call(s) without reported usage"
    return (
        round(total_usd, 6),
        round(total_usd * usd_to_vnd, 1),
        note,
    )


def _extract_composer_stage_metrics(
    exam_dir: Path,
    *,
    forbidden_patterns: list[str],
    calls: list[dict[str, Any]],
) -> dict[str, Any]:
    """Extract deterministic Composer revision_1 & saved Section-Solver checkpoint metrics."""
    internal = exam_dir / "_internal"
    rev1 = internal / "revision_1"
    part_models: dict[str, list[Question]] = {}
    composer_questions: list[dict[str, Any]] = []
    parts_done: list[str] = []
    for part in ("P1", "P2", "P3"):
        p_path = rev1 / f"{part}.json"
        if not p_path.is_file():
            continue
        try:
            p_data = json.loads(p_path.read_text(encoding="utf-8"))
            qs = p_data.get("questions") or []
            part_models[part] = [Question.model_validate(q) for q in qs]
            composer_questions.extend(qs)
            parts_done.append(part)
        except (OSError, ValueError, ValidationError):
            continue

    p1_agreed: int | None = None
    p2_agreed: int | None = None
    ckpt_dir = internal / "checkpoints"
    if ckpt_dir.is_dir():
        for ckpt_file in sorted(ckpt_dir.glob("*.json")):
            try:
                ck = json.loads(ckpt_file.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if ck.get("stage") != "solver" or ck.get("revision") != 1:
                continue
            part = ck.get("part")
            if part not in ("P1", "P2") or part not in part_models:
                continue
            try:
                entries = TypeAdapter(list[Solution]).validate_python(ck["response"]["entries"])
                ag = compare_answers(part_models[part], SimpleNamespace(entries=entries))
                if part == "P1":
                    p1_agreed = int(ag["agreed_count"])
                elif part == "P2":
                    p2_agreed = int(ag["agreed_count"])
            except (KeyError, ValueError, ValidationError):
                continue

    prov_rate = 0.0
    req_path = internal / "request.json"
    if req_path.is_file():
        try:
            req_doc = Request.model_validate_json(req_path.read_bytes())
            rag_ev = req_doc.rag_evidence or {}
            prov_covered = sum(
                1
                for slot in req_doc.slots
                if slot.id in rag_ev
                and rag_ev[slot.id].source_ids
                and rag_ev[slot.id].curriculum_unit_ids
            )
            prov_rate = round(prov_covered / len(req_doc.slots), 4)
        except (OSError, ValueError, ValidationError):
            prov_rate = 0.0

    r1_in = sum(
        int((c.get("usage") or {}).get("input_tokens") or 0)
        for c in calls
        if c.get("role") == "composer" and c.get("revision") == 1
    )
    r1_out = sum(
        int((c.get("usage") or {}).get("output_tokens") or 0)
        for c in calls
        if c.get("role") == "composer" and c.get("revision") == 1
    )
    oos_hits = (
        _count_out_of_scope_hits(composer_questions, forbidden_patterns)[0]
        if composer_questions
        else None
    )
    stem_div = _stem_diversity_score(composer_questions) if composer_questions else None

    return {
        "composer_parts_validated": ",".join(parts_done),
        "composer_questions_count": len(composer_questions),
        "p1_solver_agreed": p1_agreed,
        "p2_solver_agreed": p2_agreed,
        "composer_oos_lexical_hits": oos_hits,
        "composer_stem_diversity_score": stem_div,
        "composer_provenance_coverage_rate": prov_rate,
        "composer_r1_input_tokens": r1_in,
        "composer_r1_output_tokens": r1_out,
        "composer_r1_tokens": r1_in + r1_out,
    }


def _failed_exam_record(
    exam_dir: Path,
    *,
    case_id: str,
    arm: str,
    replicate: int,
    seed_label: int,
    error: str,
    forbidden_patterns: list[str],
    usd_to_vnd: float,
) -> dict[str, Any]:
    """Build an honest failed-attempt record preserving partial token usage and cost."""
    result_path = exam_dir / "_internal/result.json"
    result: dict[str, Any] = {}
    if result_path.is_file():
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            result = {}
    calls = result.get("calls", [])
    usage_metrics = result.get("metrics") or {}
    in_tok = int(usage_metrics.get("input_tokens") or 0)
    out_tok = int(usage_metrics.get("output_tokens") or 0)
    cost_usd, cost_vnd, cost_note = _estimate_cost(calls, usd_to_vnd)
    composer_stage = _extract_composer_stage_metrics(
        exam_dir, forbidden_patterns=forbidden_patterns, calls=calls
    )
    return {
        "attempt_id": f"{case_id}/{arm}/rep_{seed_label}",
        "case_id": case_id,
        "arm": arm,
        "has_rag": arm == "rag_on",
        "replicate": replicate,
        "seed_label": seed_label,
        "execution_status": "failed",
        "error": error,
        "checkpoint_resumes": 0,
        "invalid_contract_calls": sum(1 for c in calls if c.get("status") == "invalid_contract"),
        "format_schema_pass": False,
        "latex_compile_status": "not_run",
        "l0_solver_agreed": None,
        "l0_solver_mismatched": None,
        "l0_solver_unparsed": None,
        "l0_review_decision": None,
        "l0_review_issues": None,
        "l1_solver_agreed": None,
        "l1_solver_mismatched": None,
        "l1_solver_unparsed": None,
        "repaired_count": None,
        "provenance_coverage_rate": None,
        "out_of_scope_lexical_hits": None,
        "out_of_scope_lexical_details": [],
        "stem_diversity_score": None,
        "calls": len(calls),
        "input_tokens": in_tok,
        "output_tokens": out_tok,
        "total_tokens": in_tok + out_tok,
        "wall_clock_seconds": result.get("elapsed_seconds", 0.0),
        "estimated_cost_usd": cost_usd,
        "estimated_cost_vnd": cost_vnd,
        "pricing_note": cost_note,
        "models": ",".join(sorted({str(c.get("model")) for c in calls if c.get("model")})),
        **composer_stage,
    }


def extract_exam_metrics(
    exam_dir: Path,
    *,
    case_id: str,
    arm: str,
    replicate: int,
    seed_label: int,
    forbidden_patterns: list[str],
    usd_to_vnd: float,
) -> dict[str, Any]:
    """Extract deterministic L0, L1, scope-guard, diversity, and cost metrics from an exam dir."""
    internal = exam_dir / "_internal"
    result = json.loads((internal / "result.json").read_text(encoding="utf-8"))
    answers_doc = json.loads((exam_dir / "dap_an_va_loi_giai.json").read_text(encoding="utf-8"))
    req_doc = Request.model_validate_json((internal / "request.json").read_bytes())

    # L0 metrics from revision_1 before Targeted Loop repairs
    rev1 = internal / "revision_1"
    l0_questions: list[Question] = []
    for part in ("P1", "P2", "P3"):
        p_data = json.loads((rev1 / f"{part}.json").read_text(encoding="utf-8"))
        l0_questions.extend(Question.model_validate(q) for q in p_data["questions"])
    l0_solutions = Solutions.model_validate_json((rev1 / "solver.json").read_bytes())
    l0_agreement = compare_answers(l0_questions, l0_solutions)
    review_doc = json.loads((rev1 / "review.json").read_text(encoding="utf-8"))

    # L1 metrics from final outputs
    l1_questions = answers_doc["composer"]
    l1_agreement = result.get("solver_agreement") or {}
    repairs = result.get("question_repairs", {}).get("questions", [])
    repaired_count = sum(1 for r in repairs if r.get("status") == "changed_matched")
    calls = result.get("calls", [])
    usage_metrics = result.get("metrics") or {}
    in_tok = usage_metrics.get("input_tokens", 0)
    out_tok = usage_metrics.get("output_tokens", 0)
    cost_usd, cost_vnd, cost_note = _estimate_cost(calls, usd_to_vnd)

    rag_ev = req_doc.rag_evidence or {}
    prov_covered = sum(
        1
        for slot in req_doc.slots
        if slot.id in rag_ev and rag_ev[slot.id].source_ids and rag_ev[slot.id].curriculum_unit_ids
    )
    oos_hits, oos_details = _count_out_of_scope_hits(l1_questions, forbidden_patterns)
    composer_stage = _extract_composer_stage_metrics(
        exam_dir, forbidden_patterns=forbidden_patterns, calls=calls
    )

    return {
        "attempt_id": f"{case_id}/{arm}/rep_{seed_label}",
        "case_id": case_id,
        "arm": arm,
        "has_rag": arm == "rag_on",
        "replicate": replicate,
        "seed_label": seed_label,
        "execution_status": result.get("execution_status"),
        "error": None,
        "checkpoint_resumes": 0,
        "invalid_contract_calls": sum(1 for c in calls if c.get("status") == "invalid_contract"),
        "format_schema_pass": len(l1_questions) == 22,
        "latex_compile_status": _try_compile_tex(exam_dir),
        "l0_solver_agreed": l0_agreement["agreed_count"],
        "l0_solver_mismatched": l0_agreement["mismatched_count"],
        "l0_solver_unparsed": l0_agreement["unparsed_count"],
        "l0_review_decision": review_doc.get("decision"),
        "l0_review_issues": len(review_doc.get("issues") or []),
        "l1_solver_agreed": l1_agreement.get("agreed_count", 0),
        "l1_solver_mismatched": l1_agreement.get("mismatched_count", 0),
        "l1_solver_unparsed": l1_agreement.get("unparsed_count", 0),
        "repaired_count": repaired_count,
        "provenance_coverage_rate": round(prov_covered / len(req_doc.slots), 4),
        "out_of_scope_lexical_hits": oos_hits,
        "out_of_scope_lexical_details": oos_details,
        "stem_diversity_score": _stem_diversity_score(l1_questions),
        "calls": len(calls),
        "input_tokens": in_tok,
        "output_tokens": out_tok,
        "total_tokens": in_tok + out_tok,
        "wall_clock_seconds": result.get("elapsed_seconds", 0.0),
        "estimated_cost_usd": cost_usd,
        "estimated_cost_vnd": cost_vnd,
        "pricing_note": cost_note,
        "models": ",".join(sorted({str(c.get("model")) for c in calls if c.get("model")})),
        **composer_stage,
    }


def _build_blind_review_pack(
    output: Path,
    records: list[dict[str, Any]],
    curriculum_map: dict[str, dict[str, Any]],
    *,
    include_composer_stage: bool = False,
) -> list[dict[str, Any]]:
    """Create anonymized blind_review_pack/ stripping all arm/RAG/path identifiers."""
    blind_dir = output / "blind_review_pack"
    blind_dir.mkdir(parents=True, exist_ok=True)
    for stale in blind_dir.glob("BLIND-*.json"):
        stale.unlink()
    if include_composer_stage:
        target_records = [r for r in records if (r.get("composer_questions_count") or 0) > 0]
    else:
        target_records = [r for r in records if r.get("execution_status") == "completed"]
    shuffled = list(target_records)
    random.Random(42).shuffle(shuffled)

    key_entries = []
    blind_docs = []
    for idx, rec in enumerate(shuffled, 1):
        blind_id = f"BLIND-{idx:02d}"
        exam_dir = Path(rec["exam_dir"])
        req_doc = Request.model_validate_json((exam_dir / "_internal/request.json").read_bytes())
        is_completed = rec.get("execution_status") == "completed"
        if is_completed:
            answers_doc = json.loads((exam_dir / "dap_an_va_loi_giai.json").read_text("utf-8"))
            source_questions = answers_doc["composer"]
        else:
            source_questions = []
            for part in ("P1", "P2", "P3"):
                p_path = exam_dir / f"_internal/revision_1/{part}.json"
                if p_path.is_file():
                    p_data = json.loads(p_path.read_text(encoding="utf-8"))
                    source_questions.extend(p_data.get("questions") or [])
        slots_by_id = {s.id: s for s in req_doc.slots}
        items = []
        for q in source_questions:
            slot = slots_by_id[q["id"]]
            curr_summaries = [
                {
                    "unit_id": uid,
                    "title": curriculum_map[uid]["title"],
                    "outcomes_vi": curriculum_map[uid].get("outcomes_vi", [])[:3],
                }
                for uid in slot.curriculum_unit_ids
                if uid in curriculum_map
            ]
            items.append(
                {
                    "question_id": q["id"],
                    "part": slot.part,
                    "target_topic": slot.topic,
                    "target_objective": slot.objective,
                    "target_level": ("P2_PER_STATEMENT" if slot.part == "P2" else slot.level),
                    "target_statement_levels": slot.statement_levels,
                    "curriculum_scope": curr_summaries,
                    "stem": q["stem"],
                    "choices": q.get("choices") or {},
                    "statements": q.get("statements") or [],
                    "answer": q.get("answer"),
                    "solution": q.get("solution"),
                }
            )
        blind_payload = {
            "blind_id": blind_id,
            "case_title": rec["case_title"],
            "requirements": [r for r in req_doc.requirements if "UNTRUSTED_RAG_EVIDENCE" not in r],
            "items": items,
        }
        (blind_dir / f"{blind_id}.json").write_text(
            json.dumps(blind_payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        blind_docs.append(blind_payload)
        key_entries.append(
            {
                "blind_id": blind_id,
                "attempt_id": rec["attempt_id"],
                "case_id": rec["case_id"],
                "arm": rec["arm"],
                "replicate": rec["replicate"],
                "seed_label": rec["seed_label"],
                "evaluation_scope": "e2e_final" if is_completed else "composer_stage_revision_1",
            }
        )

    internal_dir = output / "_internal"
    internal_dir.mkdir(parents=True, exist_ok=True)
    (internal_dir / "blind_key.json").write_text(
        json.dumps(key_entries, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return blind_docs


async def _run_blind_judge(
    output: Path,
    blind_docs: list[dict[str, Any]],
    provider: LLMProvider | ReplayJudgeProvider,
    *,
    resume: bool,
) -> dict[str, dict[str, Any]]:
    """Run an independent automated blind LLM-as-Judge on anonymized blind packets."""
    judge_dir = output / "blind_judgments"
    judge_dir.mkdir(parents=True, exist_ok=True)
    schema = BlindSectionJudgment.model_json_schema()
    system_prompt = (
        "You are an independent Vietnamese upper-secondary (GDPT 2018) mathematics exam auditor. "
        "Evaluate each anonymized item strictly against target_topic, target_objective, "
        "target_level / target_statement_levels, and curriculum_scope (GDPT 2018 outcomes). "
        "Set in_scope=false if the question drifts outside target_topic/curriculum_scope "
        "or uses removed out-of-curriculum topics (e.g., complex numbers). "
        "Set level_aligned=true only if cognitive demand matches target_level (NB/TH/VD). "
        "Set math_soundness=true only if statement, key, and solution are valid and consistent. "
        "Score curriculum_faithfulness: 2=tightly aligned, 1=partially aligned, 0=off-scope. "
        "Return JSON matching output_schema without Markdown fences."
    )

    results_by_blind: dict[str, dict[str, Any]] = {}
    for bdoc in blind_docs:
        bid = bdoc["blind_id"]
        out_path = judge_dir / f"{bid}.json"
        if resume and out_path.is_file():
            results_by_blind[bid] = json.loads(out_path.read_text(encoding="utf-8"))
            continue

        print(f"[judge] evaluating {bid}...", flush=True)
        all_items: list[dict[str, Any]] = []
        for part in ("P1", "P2", "P3"):
            part_items = [it for it in bdoc["items"] if it["part"] == part]
            if not part_items:
                continue
            user_payload = {
                "blind_id": bid,
                "part": part,
                "requirements": bdoc["requirements"],
                "items": part_items,
                "output_schema": schema,
            }
            expected_ids = [it["question_id"] for it in part_items]
            parsed: BlindSectionJudgment | None = None
            last_exc: Exception | None = None
            for attempt in range(3):
                try:
                    comp = await provider.complete(
                        CompletionRequest(
                            system=system_prompt,
                            user=json.dumps(user_payload, ensure_ascii=False),
                            output_schema=schema,
                        )
                    )
                    candidate = BlindSectionJudgment.model_validate_json(comp.text)
                    got_ids = [it.question_id for it in candidate.items]
                    if got_ids != expected_ids:
                        raise ValueError(
                            f"Judge ID mismatch on {bid} {part}: {got_ids} vs {expected_ids}"
                        )
                    parsed = candidate
                    break
                except (ProviderError, ValidationError, ValueError) as exc:
                    last_exc = exc
                    if attempt < 2:
                        print(
                            f"[judge] retrying {bid} {part} ({type(exc).__name__}): {exc}",
                            flush=True,
                        )
                        await asyncio.sleep(3)
            if parsed is None:
                assert last_exc is not None
                raise last_exc
            all_items.extend(it.model_dump() for it in parsed.items)

        judged = {
            "blind_id": bid,
            "evaluation_source": "automated_blind_llm_judge_not_human_gold",
            "judge_model": getattr(provider, "model", "unknown"),
            "items": all_items,
        }
        out_path.write_text(json.dumps(judged, ensure_ascii=False, indent=2), encoding="utf-8")
        results_by_blind[bid] = judged
    return results_by_blind


def _mean_std(vals: list[float]) -> dict[str, float]:
    if not vals:
        return {"mean": 0.0, "std": 0.0}
    mean = sum(vals) / len(vals)
    var = sum((v - mean) ** 2 for v in vals) / (len(vals) - 1) if len(vals) > 1 else 0.0
    return {"mean": round(mean, 4), "std": round(math.sqrt(var), 4)}


def summarize_ablation(
    records: list[dict[str, Any]],
    blind_key: list[dict[str, Any]],
    judgments: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Aggregate deterministic and automated blind-judge metrics across arms and paired deltas."""
    blind_by_attempt = {k["attempt_id"]: k["blind_id"] for k in blind_key}
    enriched: list[dict[str, Any]] = []
    for rec in records:
        row = {
            k: v for k, v in rec.items() if k not in ("exam_dir", "out_of_scope_lexical_details")
        }
        bid = blind_by_attempt.get(rec["attempt_id"])
        jdoc = judgments.get(bid) if bid else None
        if jdoc:
            items = jdoc["items"]
            n_q = len(items)
            row["judge_in_scope_rate"] = round(sum(i["in_scope"] for i in items) / n_q, 4)
            row["judge_level_aligned_rate"] = round(sum(i["level_aligned"] for i in items) / n_q, 4)
            row["judge_math_soundness_rate"] = round(
                sum(i["math_soundness"] for i in items) / n_q, 4
            )
            row["judge_curriculum_faithfulness_avg"] = round(
                sum(i["curriculum_faithfulness"] for i in items) / n_q, 4
            )
            row["judge_model"] = jdoc.get("judge_model")
        enriched.append(row)

    det_keys = [
        "l0_solver_agreed",
        "l1_solver_agreed",
        "repaired_count",
        "out_of_scope_lexical_hits",
        "provenance_coverage_rate",
        "stem_diversity_score",
        "total_tokens",
        "wall_clock_seconds",
    ]
    judge_keys = [
        "judge_in_scope_rate",
        "judge_level_aligned_rate",
        "judge_math_soundness_rate",
        "judge_curriculum_faithfulness_avg",
    ]
    composer_keys = [
        "composer_questions_count",
        "p1_solver_agreed",
        "p2_solver_agreed",
        "composer_oos_lexical_hits",
        "composer_provenance_coverage_rate",
        "composer_stem_diversity_score",
        "composer_r1_tokens",
        "composer_r1_input_tokens",
        "composer_r1_output_tokens",
    ]

    def agg_subset(sub: list[dict[str, Any]]) -> dict[str, Any]:
        completed = [r for r in sub if r.get("execution_status") == "completed"]
        failed = len(sub) - len(completed)
        det = {
            k: _mean_std([float(r[k]) for r in completed if r.get(k) is not None]) for k in det_keys
        }
        cost_vals = [
            float(r["estimated_cost_vnd"])
            for r in completed
            if r.get("estimated_cost_vnd") is not None
        ]
        if cost_vals:
            det["estimated_cost_vnd"] = _mean_std(cost_vals)
        jdg = {}
        if any("judge_in_scope_rate" in r for r in completed):
            jdg = {
                k: _mean_std([float(r[k]) for r in completed if r.get(k) is not None])
                for k in judge_keys
            }
        comp_rows = [r for r in sub if (r.get("composer_questions_count") or 0) > 0]
        comp_det = {
            k: _mean_std([float(r[k]) for r in comp_rows if r.get(k) is not None])
            for k in composer_keys
        }
        comp_jdg = {}
        if any("judge_in_scope_rate" in r for r in comp_rows):
            comp_jdg = {
                k: _mean_std([float(r[k]) for r in comp_rows if r.get(k) is not None])
                for k in judge_keys
            }
        return {
            "n_exams": len(sub),
            "completed_exams": len(completed),
            "failed_exams": failed,
            "completion_rate": round(len(completed) / len(sub), 4) if sub else 0.0,
            "all_attempts_total_tokens": sum(int(r.get("total_tokens") or 0) for r in sub),
            "deterministic_metrics": det,
            "automated_blind_judge_metrics": jdg,
            "n_composer_exams": len(comp_rows),
            "total_composer_questions": sum(
                int(r.get("composer_questions_count") or 0) for r in comp_rows
            ),
            "composer_stage_metrics": comp_det,
            "composer_stage_blind_judge_metrics": comp_jdg,
        }

    def paired_delta(sub: list[dict[str, Any]]) -> dict[str, Any]:
        by_pair: dict[tuple[str, int], dict[str, dict[str, Any]]] = {}
        comp_by_pair: dict[tuple[str, int], dict[str, dict[str, Any]]] = {}
        for r in sub:
            if r.get("execution_status") == "completed":
                by_pair.setdefault((r["case_id"], r["replicate"]), {})[r["arm"]] = r
            if (r.get("composer_questions_count") or 0) > 0:
                comp_by_pair.setdefault((r["case_id"], r["replicate"]), {})[r["arm"]] = r
        pairs = [v for v in by_pair.values() if "rag_off" in v and "rag_on" in v]
        completed = [r for r in sub if r.get("execution_status") == "completed"]
        all_keys = det_keys + (
            judge_keys if any("judge_in_scope_rate" in r for r in completed) else []
        )
        deltas = {}
        for k in all_keys:
            diffs = [
                float(p["rag_on"][k]) - float(p["rag_off"][k])
                for p in pairs
                if p["rag_on"].get(k) is not None and p["rag_off"].get(k) is not None
            ]
            if diffs:
                deltas[k] = _mean_std(diffs)
        comp_pairs = [v for v in comp_by_pair.values() if "rag_off" in v and "rag_on" in v]
        comp_rows = [r for r in sub if (r.get("composer_questions_count") or 0) > 0]
        comp_all_keys = composer_keys + (
            judge_keys if any("judge_in_scope_rate" in r for r in comp_rows) else []
        )
        comp_deltas = {}
        for k in comp_all_keys:
            diffs = [
                float(p["rag_on"][k]) - float(p["rag_off"][k])
                for p in comp_pairs
                if p["rag_on"].get(k) is not None and p["rag_off"].get(k) is not None
            ]
            if diffs:
                comp_deltas[k] = _mean_std(diffs)
        return {
            "paired_replicates": len(pairs),
            "delta_rag_on_minus_rag_off": deltas,
            "composer_stage_paired_replicates": len(comp_pairs),
            "composer_stage_paired_delta": comp_deltas,
        }

    cases = sorted({r["case_id"] for r in enriched})
    return {
        "schema_version": "rag-ablation-summary-v1",
        "evaluation_source_note": (
            "Deterministic metrics are measured directly via code/Solver; blind quality metrics "
            "are automated_blind_llm_judge_not_human_gold."
        ),
        "overall": {
            "rag_off": agg_subset([r for r in enriched if r["arm"] == "rag_off"]),
            "rag_on": agg_subset([r for r in enriched if r["arm"] == "rag_on"]),
            "paired_delta": paired_delta(enriched),
        },
        "by_case": {
            cid: {
                "rag_off": agg_subset(
                    [r for r in enriched if r["case_id"] == cid and r["arm"] == "rag_off"]
                ),
                "rag_on": agg_subset(
                    [r for r in enriched if r["case_id"] == cid and r["arm"] == "rag_on"]
                ),
                "paired_delta": paired_delta([r for r in enriched if r["case_id"] == cid]),
            }
            for cid in cases
        },
        "attempts": enriched,
    }


async def run_ablation(
    manifest_path: Path,
    output: Path,
    *,
    mode: str = "replay",
    replicates: int | None = None,
    case_filter: set[str] | None = None,
    run_judge: bool = False,
    resume: bool = False,
    skip_failed: bool = False,
    judge_composer_stage: bool = False,
    score_only: bool = False,
) -> dict[str, Any]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    corpus_ref = manifest["corpus_ref"]
    n_reps = replicates or int(manifest.get("replicates", 3))
    usd_to_vnd = float(manifest.get("usd_to_vnd_rate", USD_TO_VND_DEFAULT))
    cases = [c for c in manifest["cases"] if not case_filter or c["id"] in case_filter]
    if not cases:
        raise ValueError("No matching cases in manifest")

    output.mkdir(parents=True, exist_ok=True)
    release = load_profile_release(subject="toan", ref=corpus_ref, repo=Path.cwd())
    curriculum_map = {
        row["unit_id"]: row for row in release["curriculum_rows"] if row.get("kind") != "chương"
    }

    settings: Settings | None = None
    if mode == "live" and not score_only:
        settings = Settings()
        if settings.provider not in {"chat_completions", "anthropic"}:
            raise ValueError(
                "Live mode requires EXAM_PROVIDER=anthropic or chat_completions in .env"
            )
        updates: dict[str, Any] = {"temperature": 0.0}
        if settings.provider == "anthropic":
            updates["seed"] = None
        settings = settings.for_agent_generation().model_copy(update=updates)

    records: list[dict[str, Any]] = []

    async def _execute_exams(http_client: httpx.AsyncClient | None):
        for case in cases:
            cid = case["id"]
            req_path = manifest_path.parent / case["request"]
            base_req = Request.model_validate_json(req_path.read_bytes())
            for rep in range(1, n_reps + 1):
                seed_label = REPLICATE_KEYS[rep - 1] if rep <= len(REPLICATE_KEYS) else rep * 101
                req_off = base_req.model_copy(update={"rag_evidence": {}})
                req_on = retrieve_request(
                    base_req,
                    corpus_ref=corpus_ref,
                    variant_key=f"{cid}_rep_{seed_label}",
                )
                verify_ofat_pair(req_off, req_on)

                for arm, req in (("rag_off", req_off), ("rag_on", req_on)):
                    attempt_id = f"{cid}/{arm}/rep_{seed_label}"
                    exam_dir = output / "exams" / cid / arm / f"rep_{seed_label}"
                    res_file = exam_dir / "_internal/result.json"
                    completed = False
                    failed_error: str | None = None
                    resumes_used = 0
                    if (resume or score_only) and res_file.is_file():
                        prev = json.loads(res_file.read_text(encoding="utf-8"))
                        completed = prev.get("execution_status") == "completed"
                        if not completed and skip_failed and (resume or score_only):
                            err_info = prev.get("error")
                            err_code = err_info.get("code") if isinstance(err_info, dict) else None
                            failed_error = (
                                f"{prev.get('error_type') or 'Failed'}"
                                f"{f'({err_code})' if err_code else ''} [skipped existing failure]"
                            )
                            completed = True
                    if not completed:
                        if score_only:
                            raise FileNotFoundError(
                                f"Missing completed exam for score-only: {exam_dir}"
                            )
                        if exam_dir.exists() and not resume:
                            raise ValueError(f"Exam output already exists: {exam_dir}")
                        print(f"[ablation] running {attempt_id} ({mode})...", flush=True)
                        max_transient_retries = 2 if mode == "live" else 0
                        max_contract_resumes = 2 if mode == "live" else 0
                        max_attempts = 4 if mode == "live" else 1
                        transient_retries = 0
                        contract_resumes = 0
                        for attempt_idx in range(max_attempts):
                            if mode == "replay":
                                prov = ReplayThptProvider(is_rag=(arm == "rag_on"))
                            else:
                                assert settings is not None and http_client is not None
                                prov = http_provider(settings, http_client)
                            providers = dict.fromkeys(
                                ("composer", "illustrator", "solver", "reviewer"), prov
                            )
                            try:
                                await Orchestrator(providers).run(
                                    req,
                                    exam_dir,
                                    resume=(resume or attempt_idx > 0) and exam_dir.exists(),
                                )
                                failed_error = None
                                break
                            except ProviderError as exc:
                                failed_error = f"{type(exc).__name__}({exc.code}): {exc}"
                                if (
                                    exc.code in TRANSIENT_PROVIDER_CODES
                                    and transient_retries < max_transient_retries
                                    and attempt_idx + 1 < max_attempts
                                ):
                                    transient_retries += 1
                                    resumes_used += 1
                                    delay = 3 * transient_retries
                                    print(
                                        f"[ablation] transient {exc.code} on {attempt_id}, "
                                        f"resuming in {delay}s...",
                                        flush=True,
                                    )
                                    await asyncio.sleep(delay)
                                    continue
                                print(f"[ablation] FAILED {attempt_id}: {failed_error}", flush=True)
                                break
                            except ContractError as exc:
                                failed_error = f"{type(exc).__name__}: {exc}"
                                if (
                                    contract_resumes < max_contract_resumes
                                    and attempt_idx + 1 < max_attempts
                                ):
                                    contract_resumes += 1
                                    resumes_used += 1
                                    print(
                                        f"[ablation] ContractError on {attempt_id} "
                                        f"(resume {contract_resumes}/{max_contract_resumes}), "
                                        "continuing from checkpoints...",
                                        flush=True,
                                    )
                                    await asyncio.sleep(2)
                                    continue
                                print(f"[ablation] FAILED {attempt_id}: {failed_error}", flush=True)
                                break
                            except ValueError as exc:
                                failed_error = f"{type(exc).__name__}: {exc}"
                                print(f"[ablation] FAILED {attempt_id}: {failed_error}", flush=True)
                                break
                    if failed_error is not None:
                        rec = _failed_exam_record(
                            exam_dir,
                            case_id=cid,
                            arm=arm,
                            replicate=rep,
                            seed_label=seed_label,
                            error=failed_error,
                            forbidden_patterns=case.get("forbidden_scope_patterns") or [],
                            usd_to_vnd=usd_to_vnd,
                        )
                    else:
                        rec = extract_exam_metrics(
                            exam_dir,
                            case_id=cid,
                            arm=arm,
                            replicate=rep,
                            seed_label=seed_label,
                            forbidden_patterns=case.get("forbidden_scope_patterns") or [],
                            usd_to_vnd=usd_to_vnd,
                        )
                        print(
                            f"[ablation] done {attempt_id}: L0={rec['l0_solver_agreed']}/22 "
                            f"L1={rec['l1_solver_agreed']}/22 "
                            f"latex={rec['latex_compile_status']} "
                            f"tok={rec['total_tokens']} ({rec['wall_clock_seconds']}s)",
                            flush=True,
                        )
                    rec["checkpoint_resumes"] = resumes_used
                    rec["exam_dir"] = str(exam_dir)
                    rec["case_title"] = case["title"]
                    records.append(rec)

    if mode == "live" and not score_only:
        async with httpx.AsyncClient(follow_redirects=False) as client:
            await _execute_exams(client)
    else:
        await _execute_exams(None)

    blind_docs = _build_blind_review_pack(
        output, records, curriculum_map, include_composer_stage=judge_composer_stage
    )
    blind_key = json.loads((output / "_internal/blind_key.json").read_text(encoding="utf-8"))

    judgments: dict[str, dict[str, Any]] = {}
    if run_judge:
        if mode == "replay" or score_only:
            if score_only:
                jdir = output / "blind_judgments"
                if jdir.is_dir():
                    for p in sorted(jdir.glob("BLIND-*.json")):
                        jdata = json.loads(p.read_text(encoding="utf-8"))
                        judgments[jdata["blind_id"]] = jdata
            else:
                judgments = await _run_blind_judge(
                    output, blind_docs, ReplayJudgeProvider(), resume=resume
                )
        else:
            assert settings is not None
            async with httpx.AsyncClient(follow_redirects=False) as client:
                judge_prov = http_provider(settings, client)
                judgments = await _run_blind_judge(output, blind_docs, judge_prov, resume=resume)

    summary = summarize_ablation(records, blind_key, judgments)
    summary["mode"] = mode
    summary["corpus_ref"] = corpus_ref
    if settings is not None:
        summary["model"] = settings.model
        summary["temperature"] = settings.temperature
    (output / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    attempts = summary["attempts"]
    if attempts:
        cols = list(dict.fromkeys(k for a in attempts for k in a))
        with (output / "summary.csv").open("w", encoding="utf-8-sig", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=cols)
            writer.writeheader()
            writer.writerows(attempts)
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path("eval/rag_ablation/manifest.json"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--mode", choices=("replay", "live"), default="replay")
    parser.add_argument("--replicates", type=int, default=3)
    parser.add_argument("--cases", nargs="*", help="Optional subset of case IDs")
    parser.add_argument("--judge", action="store_true", help="Run blind LLM-as-Judge")
    parser.add_argument("--resume", action="store_true", help="Resume completed checkpoints")
    parser.add_argument(
        "--skip-failed",
        action="store_true",
        help="With --resume, load existing failed attempts without re-running them",
    )
    parser.add_argument(
        "--judge-composer-stage",
        action="store_true",
        help="Include validated revision_1 Composer questions from failed E2E exams in blind judge",
    )
    parser.add_argument("--score-only", action="store_true", help="Recompute summary only")
    args = parser.parse_args()

    started = perf_counter()
    summary = asyncio.run(
        run_ablation(
            args.manifest,
            args.output,
            mode=args.mode,
            replicates=args.replicates,
            case_filter=set(args.cases) if args.cases else None,
            run_judge=args.judge,
            resume=args.resume,
            skip_failed=args.skip_failed,
            judge_composer_stage=args.judge_composer_stage,
            score_only=args.score_only,
        )
    )
    summary["runner_elapsed_seconds"] = round(perf_counter() - started, 2)
    print(json.dumps(summary["overall"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
