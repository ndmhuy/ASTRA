"""Retain checked P2 statements after bounded correction; uncertainty is not success."""

import json

from pydantic import ValidationError

from exam_baseline.thpt.models import P2Solution
from exam_baseline.thpt.p2 import P2StatementSolve


def unknown(label, reason):
    return P2StatementSolve(
        label=label,
        method="Chưa kiểm chứng sau số lần hiệu chỉnh giới hạn. " + reason,
        checks=[],
        conclusion=None,
    )


def recover_p2(data, text, contract):
    try:
        packet = json.loads(text)
    except ValueError:
        return None
    if not isinstance(packet, dict) or set(packet) != {"entries"}:
        return None
    raw = packet["entries"]
    expected = [q["id"] for q in data["questions"]]
    if (
        not isinstance(raw, list)
        or any(not isinstance(entry, dict) for entry in raw)
        or any(not isinstance(entry.get("question_id"), str) for entry in raw)
        or sorted(entry["question_id"] for entry in raw) != sorted(expected)
    ):
        return None
    by_id = {entry["question_id"]: entry for entry in raw}
    entries = []
    for qid in expected:
        entry = by_id[qid]
        try:
            entries.append(P2Solution.model_validate(entry))
            continue
        except ValidationError:
            pass  # Recover only evidence, never treat the invalid entry as solved.
        statements = entry.get("statement_solutions")
        if (
            not isinstance(statements, list)
            or any(not isinstance(s, dict) for s in statements)
            or [s.get("label") for s in statements] != list("abcd")
            or set(entry) - set(P2Solution.model_fields)
        ):
            return None
        checked = []
        for statement in statements:
            try:
                checked.append(P2StatementSolve.model_validate(statement))
            except ValidationError as exc:
                # Show a bounded diagnosis without echoing input; full fields/raw remain in logs.
                reason = "; ".join(dict.fromkeys(e["msg"] for e in exc.errors()))[:1000]
                checked.append(unknown(statement["label"], "Bằng chứng không hợp lệ: " + reason))
        if all(s.conclusion is not None for s in checked):
            # Even valid checks cannot excuse a contradictory aggregate answer/status.
            checked = [unknown(s.label, "Tóm tắt Solver không khớp hợp đồng.") for s in checked]
        entries.append(
            P2Solution(
                question_id=entry["question_id"], status="ambiguous", statement_solutions=checked
            )
        )
    return contract.model_validate({"entries": entries}, context=data)
