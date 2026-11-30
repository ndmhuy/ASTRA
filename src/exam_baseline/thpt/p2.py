"""Exact per-statement P2 evidence and a single source for rendered conclusions."""

import re
from typing import Annotated, Literal

from pydantic import Discriminator, Field, Tag, TypeAdapter, model_validator

from exam_baseline.core.models import Model, Text
from exam_baseline.core.numerics import LIMITS, Calculation, compare_exact, exact_number


class ExactComparison(Model):
    kind: Literal["numeric"] = "numeric"
    lhs: Calculation
    relation: Literal["eq", "ne", "lt", "le", "gt", "ge"]
    rhs: Calculation

    def result(self):
        return compare_exact(self.lhs.exact(), self.rhs.exact(), self.relation)

    def describe(self):
        return f"{self.lhs.exact()} {self.relation} {self.rhs.exact()}"


class PolynomialComparison(Model):
    kind: Literal["polynomial"] = "polynomial"
    lhs_coefficients: list[str] = Field(
        min_length=1,
        max_length=LIMITS["p2_polynomial_coefficients"],
        description="[c0,c1,c2,...] for c0+c1*x+c2*x**2+...; constant FIRST. "
        "For a nonzero constant do not prepend zero. Exact rational strings only.",
    )
    rhs_coefficients: list[str] = Field(
        min_length=1,
        max_length=LIMITS["p2_polynomial_coefficients"],
        description="[c0,c1,c2,...] for c0+c1*x+c2*x**2+...; constant FIRST. "
        "For a nonzero constant do not prepend zero. Exact rational strings only.",
    )
    relation: Literal["eq", "ne"]

    def result(self):
        left = [exact_number(value) for value in self.lhs_coefficients]
        right = [exact_number(value) for value in self.rhs_coefficients]
        count = max(len(left), len(right))
        equal = left + [0] * (count - len(left)) == right + [0] * (count - len(right))
        return equal if self.relation == "eq" else not equal

    @model_validator(mode="after")
    def exact_coefficients(self):
        self.result()
        return self

    def describe(self):
        return (
            f"Hệ số theo bậc tăng: {self.lhs_coefficients} {self.relation} {self.rhs_coefficients}"
        )


def _check_kind(value) -> str:
    if isinstance(value, dict):
        if "kind" in value:
            return value["kind"]
        if "lhs_coefficients" in value or "rhs_coefficients" in value:
            return "polynomial"
        return "numeric"
    return getattr(value, "kind", "numeric")


StatementCheck = Annotated[
    Annotated[ExactComparison, Tag("numeric")] | Annotated[PolynomialComparison, Tag("polynomial")],
    Discriminator(_check_kind),
]


class P2StatementSolve(Model):
    schema_version: Literal["1.0"] = "1.0"
    label: Literal["a", "b", "c", "d"]
    method: Text
    checks: list[StatementCheck] = Field(default_factory=list, max_length=LIMITS["p2_checks"])
    conclusion: bool | None = Field(strict=True)

    @model_validator(mode="after")
    def coherent(self):
        # The method describes a reduction, not a second free-text verdict.
        if match := re.search(
            r"\b(?:khẳng định|mệnh đề|kết luận|statement|assertion)\s+"
            r"(?:(?:là|is)\s+)?(?:đúng|sai|true|false)\b",
            self.method.casefold(),
        ):
            raise ValueError(
                f"Put the truth verdict only in conclusion; method must describe the reduction "
                f"(remove forbidden word {match.group(0)!r} from method; use phrases like "
                f"'chính xác' or 'duy nhất' instead)"
            )
        if not self.checks:
            if self.conclusion is not None:
                raise ValueError(
                    "Supply exact checks or use conclusion=null for unverified evidence"
                )
        elif self.conclusion != all(check.result() for check in self.checks):
            results = [(check.describe(), check.result()) for check in self.checks]
            raise ValueError(
                f"P2 {self.label}: conclusion contradicts exact per-statement checks; "
                f"checks evaluate to {results}. "
                "Checks must express the ORIGINAL assertion, not its negation: "
                "for an equality use eq even when it is false. Recompute from the student text."
            )
        return self


def assemble_p2(raw):
    """Validate redundant summaries if supplied; never silently overwrite a wrong answer."""
    if not isinstance(raw, dict) or not raw.get("statement_solutions"):
        return raw
    data = dict(raw)
    statements = TypeAdapter(list[P2StatementSolve]).validate_python(data["statement_solutions"])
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
            lines.append(f"Kiểm chứng chính xác: {check.describe()} → {words[check.result()]}.")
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
