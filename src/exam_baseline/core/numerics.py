"""Versioned numerical contract and exact arithmetic; rounding is a final operation."""

import ast
import json
import re
from fractions import Fraction
from importlib.resources import files
from math import isqrt

from pydantic import Field, model_validator

from exam_baseline.core.models import Model

POLICY = json.loads(
    files("exam_baseline.resources.contracts")
    .joinpath("numerical_precision_v1.json")
    .read_text("utf-8")
)
LIMITS = POLICY["limits"]
INSTRUCTION = f"\nNumerical contract {POLICY['id']}/{POLICY['schema_version']}:\n" + "\n".join(
    POLICY["instructions"]
)


def exact_number(value: str) -> Fraction:
    if (
        not isinstance(value, str)
        or len(value) > LIMITS["expression_characters"]
        or not re.fullmatch(r"-?\d+(?:\.\d+)?(?:/-?\d+)?", value)
    ):
        raise ValueError("Exact numbers must be decimal/fraction strings, never floats")
    try:
        return bounded(Fraction(value))
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("Invalid exact number") from exc


def bounded(value):
    if max(value.numerator.bit_length(), value.denominator.bit_length()) > LIMITS["integer_bits"]:
        raise ValueError("Exact arithmetic exceeds the numerical contract budget")
    return value


def exact_sqrt(value):
    if value < 0:
        raise ValueError("Negative square root is outside exact rational arithmetic")
    numerator, denominator = isqrt(value.numerator), isqrt(value.denominator)
    if numerator**2 != value.numerator or denominator**2 != value.denominator:
        raise ValueError("Irrational square root needs symbolic proof; never approximate it")
    return Fraction(numerator, denominator)


def evaluate(expression, values):
    if len(expression) > LIMITS["expression_characters"]:
        raise ValueError("Calculation expression too long")
    # This contract is mathematical arithmetic, never Python's bitwise XOR.
    # Normalize before parsing so ^ has power precedence and right associativity.
    syntax = POLICY["expression_syntax"]
    expression = expression.replace(syntax["power_alias"], syntax["power_operator"])
    try:
        tree = ast.parse(expression, mode="eval")
    except (SyntaxError, RecursionError) as exc:
        raise ValueError("Unsupported exact arithmetic expression") from exc
    if len(list(ast.walk(tree))) > LIMITS["ast_nodes"]:
        raise ValueError("Calculation expression too complex")

    def visit(node):
        if isinstance(node, ast.Name):
            if node.id in values:
                return values[node.id]
            raise ValueError(
                f"Unbound calculation variable {node.id!r}. Every name must be an exact "
                "numeric input or a prior numeric step. Put symbolic functions in reasoning; "
                "substitute the original numeric bounds in each executable calculation step. "
                "Do not assign an arbitrary value just to bind a symbolic variable."
            )
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return exact_number(ast.get_source_segment(expression, node))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            return -visit(node.operand) if isinstance(node.op, ast.USub) else visit(node.operand)
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id in POLICY["expression_syntax"]["exact_functions"]
            and len(node.args) == 1
            and not node.keywords
        ):
            value = visit(node.args[0])
            return abs(value) if node.func.id == "abs" else exact_sqrt(value)
        if isinstance(node, ast.BinOp):
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Add):
                result = left + right
            elif isinstance(node.op, ast.Sub):
                result = left - right
            elif isinstance(node.op, ast.Mult):
                result = left * right
            elif isinstance(node.op, ast.Div):
                if not right:
                    raise ValueError("Division by zero")
                result = left / right
            elif isinstance(node.op, ast.Pow) and right == Fraction(1, 2):
                result = exact_sqrt(left)
            elif isinstance(node.op, ast.Pow) and right.denominator == 1:
                if abs(right) > LIMITS["power"] or (not left and right < 0):
                    raise ValueError("Unsupported exact power")
                result = left**right.numerator
            else:
                raise ValueError("Unsupported exact arithmetic operation")
            return bounded(result)
        raise ValueError(
            "Only exact rational arithmetic is supported; rounding calls are forbidden"
        )

    return visit(tree.body)


class CalculationStep(Model):
    name: str = Field(pattern=r"^[A-Za-z][A-Za-z0-9_]*$", max_length=LIMITS["name_characters"])
    expression: str = Field(min_length=1, max_length=LIMITS["expression_characters"])
    claimed_exact: str | None = None


class Calculation(Model):
    schema_version: str = Field(default="1.0", pattern=r"^1\.0$")
    inputs: dict[str, str] = Field(default_factory=dict, max_length=LIMITS["inputs"])
    steps: list[CalculationStep] = Field(default_factory=list, max_length=LIMITS["steps"])
    expression: str = Field(min_length=1, max_length=LIMITS["expression_characters"])

    def exact(self):
        values = {name: exact_number(value) for name, value in self.inputs.items()}
        mismatches = []
        for step in self.steps:
            if step.name in values:
                raise ValueError("Calculation cannot overwrite an exact input or step")
            result = evaluate(step.expression, values)
            if step.claimed_exact is not None and exact_number(step.claimed_exact) != result:
                mismatches.append(
                    f"step {step.name!r}, expression {step.expression!r} evaluates exactly "
                    f"to {result}, not claimed {step.claimed_exact}"
                )
            values[step.name] = result
        final = evaluate(self.expression, values)
        if mismatches:
            raise ValueError(
                "Intermediate value was rounded or calculated incorrectly: "
                + "; ".join(mismatches)
                + f". Final expression {self.expression!r} evaluates exactly to {final} "
                "before any final rounding. Recompute from original givens and check "
                "coefficients/powers; update ALL dependent steps, answer and written solution "
                "together. Do not round, discard evidence or change only claimed_exact."
            )
        return final

    @model_validator(mode="after")
    def valid_exact_trace(self):
        self.exact()
        return self


def finalize(value: Fraction, places: int | None) -> str:
    """School rounding, including negative ties, using integer arithmetic only."""
    if places is None:
        denominator = value.denominator
        for factor in (2, 5):
            while denominator % factor == 0:
                denominator //= factor
        if denominator != 1:
            raise ValueError("Exact result is nonterminating; cannot invent a decimal answer")
        for digits in range(LIMITS["decimal_places"] + 1):
            if (value * 10**digits).denominator == 1:
                return finalize(value, digits)
        raise ValueError("Exact decimal exceeds tool precision budget")
    if type(places) is not int or abs(places) > LIMITS["decimal_places"]:
        raise ValueError("Unsupported final rounding place")
    scale = Fraction(10) ** places
    quotient, remainder = divmod(abs(value * scale).numerator, abs(value * scale).denominator)
    rounded = quotient + (2 * remainder >= abs(value * scale).denominator)
    sign = "-" if value < 0 and rounded else ""
    if places <= 0:
        return sign + str(rounded * 10 ** (-places))
    whole, fraction = divmod(rounded, 10**places)
    return f"{sign}{whole},{fraction:0{places}d}"


def verify_final(calculation: Calculation, stem: str, answer: str) -> None:
    from exam_baseline.thpt.short_answers import rounding_places

    exact = calculation.exact()
    places = rounding_places(stem)
    result = finalize(exact, places)
    try:
        provided = exact_number(answer.replace(",", "."))
    except ValueError as exc:
        raise ValueError(
            "P3 answer must contain only the final number, e.g. 27,27; put units such as % "
            "in reasoning, not answer. Preserve the exact calculation and requested quantity."
        ) from exc
    if provided != exact_number(result.replace(",", ".")):
        raise ValueError(
            "Answer differs from exact calculation rounded only at the final step: "
            f"answer={answer!r}, exact final value={exact}, required answer={result!r}, "
            f"rounding places={places!r} (None means exact, no rounding). "
            "Recompute from original givens; update answer and written solution together "
            "with all dependent steps. Do not change the givens or remove calculation."
        )
