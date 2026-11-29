"""Exact per-statement P2 evidence and a single source for rendered conclusions."""

import re
from typing import Literal

from pydantic import Field, model_validator

from exam_baseline.core.models import Model, Text
from exam_baseline.core.numerics import LIMITS, Calculation


class ExactComparison(Model):
    lhs: Calculation
    relation: Literal["eq", "ne", "lt", "le", "gt", "ge"]
    rhs: Calculation

    def result(self):
        left, right = self.lhs.exact(), self.rhs.exact()
        return {
            "eq": left == right,
            "ne": left != right,
            "lt": left < right,
            "le": left <= right,
            "gt": left > right,
            "ge": left >= right,
        }[self.relation]


class P2StatementSolve(Model):
    schema_version: Literal["1.0"] = "1.0"
    label: Literal["a", "b", "c", "d"]
    method: Text
    checks: list[ExactComparison] = Field(default_factory=list, max_length=LIMITS["p2_checks"])
    conclusion: bool | None = Field(strict=True)

    @model_validator(mode="after")
    def coherent(self):
        # The method describes a reduction, not a second free-text verdict.
        if re.search(r"\b(?:đúng|sai|true|false)\b", self.method.casefold()):
            raise ValueError(
                "Put the truth verdict only in conclusion; method must describe the reduction"
            )
        if not self.checks:
            if self.conclusion is not None:
                raise ValueError(
                    "Supply exact checks or use conclusion=null for unverified evidence"
                )
        elif self.conclusion != all(check.result() for check in self.checks):
            raise ValueError(f"P2 {self.label}: conclusion contradicts exact per-statement checks")
        return self


def assemble_p2(raw):
    """Validate redundant summaries if supplied; never silently overwrite a wrong answer."""
    if not isinstance(raw, dict) or not raw.get("statement_solutions"):
        return raw
    data = dict(raw)
    statements = [
        P2StatementSolve.model_validate(item) if isinstance(item, dict) else item
        for item in data["statement_solutions"]
    ]
    if [s.label for s in statements] != list("abcd"):
        raise ValueError("P2 must cover a,b,c,d once in order")
    known = all(s.conclusion is not None for s in statements)
    status = "solved" if known else "ambiguous"
    if data.get("status") != status:
        raise ValueError("P2 status must be solved only when every statement has checked evidence")
    words = {True: "Đúng", False: "Sai", None: "Chưa kiểm chứng"}
    answer = "; ".join(f"{s.label}: {words[s.conclusion]}" for s in statements)
    lines = []
    for s in statements:
        lines.append(f"{s.label}) {s.method}")
        for check in s.checks:
            lines.append(
                f"Kiểm chứng chính xác: {check.lhs.exact()} {check.relation} "
                f"{check.rhs.exact()} → {words[check.result()]}."
            )
        lines.append(f"Kết luận {s.label}: {words[s.conclusion]}.")
    reasoning = "\n".join(lines)
    if data.get("answer") and data["answer"] != answer:
        raise ValueError(
            "P2 answer contradicts statement conclusions; omit the server-derived answer"
        )
    if data.get("reasoning") and data["reasoning"] != reasoning:
        raise ValueError(
            "P2 reasoning is server-derived from per-statement evidence; omit the summary"
        )
    return {**data, "statement_solutions": statements, "answer": answer, "reasoning": reasoning}
