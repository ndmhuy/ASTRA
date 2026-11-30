"""Versioned numerical contract and exact arithmetic; rounding is a final operation."""

import ast
import json
import math
import re
from dataclasses import dataclass
from fractions import Fraction
from importlib.resources import files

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
        raise ValueError(
            "Exact numbers must be decimal/fraction strings, never floats "
            f"(got {value!r}; put arithmetic formulas in steps/expression, not in inputs)"
        )
    try:
        return bounded(Fraction(value))
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("Invalid exact number") from exc


def bounded(value):
    if max(value.numerator.bit_length(), value.denominator.bit_length()) > LIMITS["integer_bits"]:
        raise ValueError("Exact arithmetic exceeds the numerical contract budget")
    return value


_INTERVAL_SCALE = 10**30


def _floor_scale(value: Fraction) -> Fraction:
    return Fraction((value.numerator * _INTERVAL_SCALE) // value.denominator, _INTERVAL_SCALE)


def _ceil_scale(value: Fraction) -> Fraction:
    return Fraction(-((-value.numerator * _INTERVAL_SCALE) // value.denominator), _INTERVAL_SCALE)


@dataclass(frozen=True)
class RealInterval:
    """Certified rational enclosure [low, high] using exact integer arithmetic only."""

    low: Fraction
    high: Fraction

    @classmethod
    def from_bounds(cls, low: Fraction, high: Fraction) -> "RealInterval":
        lo = bounded(_floor_scale(low))
        hi = bounded(_ceil_scale(high))
        if lo > hi:
            raise ValueError("Invalid interval bounds")
        return cls(lo, hi)

    def __str__(self) -> str:
        return f"~{finalize(self.low, 6)}"


NumericValue = Fraction | RealInterval


def _as_interval(value: NumericValue) -> RealInterval:
    if isinstance(value, RealInterval):
        return value
    return RealInterval(value, value)


def _interval_add(left: NumericValue, right: NumericValue) -> NumericValue:
    if isinstance(left, Fraction) and isinstance(right, Fraction):
        return bounded(left + right)
    a, b = _as_interval(left), _as_interval(right)
    return RealInterval.from_bounds(a.low + b.low, a.high + b.high)


def _interval_sub(left: NumericValue, right: NumericValue) -> NumericValue:
    if isinstance(left, Fraction) and isinstance(right, Fraction):
        return bounded(left - right)
    a, b = _as_interval(left), _as_interval(right)
    return RealInterval.from_bounds(a.low - b.high, a.high - b.low)


def _interval_neg(value: NumericValue) -> NumericValue:
    if isinstance(value, Fraction):
        return bounded(-value)
    return RealInterval(-value.high, -value.low)


def _interval_abs(value: NumericValue) -> NumericValue:
    if isinstance(value, Fraction):
        return bounded(abs(value))
    if value.low >= 0:
        return value
    if value.high <= 0:
        return RealInterval(-value.high, -value.low)
    return RealInterval(Fraction(0), max(-value.low, value.high))


def _interval_mul(left: NumericValue, right: NumericValue) -> NumericValue:
    if isinstance(left, Fraction) and isinstance(right, Fraction):
        return bounded(left * right)
    a, b = _as_interval(left), _as_interval(right)
    products = (a.low * b.low, a.low * b.high, a.high * b.low, a.high * b.high)
    return RealInterval.from_bounds(min(products), max(products))


def _interval_div(left: NumericValue, right: NumericValue) -> NumericValue:
    if isinstance(left, Fraction) and isinstance(right, Fraction):
        if not right:
            raise ValueError("Division by zero")
        return bounded(left / right)
    b = _as_interval(right)
    if b.low <= 0 <= b.high:
        raise ValueError("Division by zero")
    inv = RealInterval.from_bounds(Fraction(1) / b.high, Fraction(1) / b.low)
    return _interval_mul(left, inv)


def _interval_pow(left: NumericValue, exponent: int) -> NumericValue:
    if abs(exponent) > LIMITS["power"]:
        raise ValueError("Unsupported exact power")
    if isinstance(left, Fraction):
        if not left and exponent < 0:
            raise ValueError("Unsupported exact power")
        return bounded(left**exponent)
    if exponent == 0:
        return Fraction(1)
    if exponent < 0:
        if left.low <= 0 <= left.high:
            raise ValueError("Unsupported exact power")
        return _interval_pow(_interval_div(Fraction(1), left), -exponent)
    if exponent % 2 == 1 or left.low >= 0:
        return RealInterval.from_bounds(left.low**exponent, left.high**exponent)
    if left.high <= 0:
        return RealInterval.from_bounds(left.high**exponent, left.low**exponent)
    return RealInterval.from_bounds(Fraction(0), max(-left.low, left.high) ** exponent)


def _certified_sqrt(value: NumericValue) -> NumericValue:
    if isinstance(value, Fraction):
        if value < 0:
            raise ValueError("Square root of a negative number is not real")
        rn = math.isqrt(value.numerator)
        rd = math.isqrt(value.denominator)
        if rn * rn == value.numerator and rd * rd == value.denominator:
            return bounded(Fraction(rn, rd))
        s2 = _INTERVAL_SCALE * _INTERVAL_SCALE
        p, q = value.numerator, value.denominator
        low_int = math.isqrt((p * s2) // q)
        ceil_n = (p * s2 + q - 1) // q
        hi_root = math.isqrt(ceil_n)
        high_int = hi_root if hi_root * hi_root == ceil_n else hi_root + 1
        return RealInterval(
            bounded(Fraction(low_int, _INTERVAL_SCALE)),
            bounded(Fraction(high_int, _INTERVAL_SCALE)),
        )
    if value.low < 0:
        raise ValueError("Square root of a negative number is not real")
    low_sq = _certified_sqrt(value.low)
    high_sq = _certified_sqrt(value.high)
    lo = low_sq.low if isinstance(low_sq, RealInterval) else low_sq
    hi = high_sq.high if isinstance(high_sq, RealInterval) else high_sq
    return RealInterval.from_bounds(lo, hi)


def compare_exact(left: NumericValue, right: NumericValue, relation: str) -> bool:
    """Compare exact rationals or certified intervals without fabricating equalities."""
    if isinstance(left, Fraction) and isinstance(right, Fraction):
        return {
            "eq": left == right,
            "ne": left != right,
            "lt": left < right,
            "le": left <= right,
            "gt": left > right,
            "ge": left >= right,
        }[relation]
    a, b = _as_interval(left), _as_interval(right)
    if relation == "lt":
        if a.high < b.low:
            return True
        if a.low >= b.high:
            return False
    elif relation == "le":
        if a.high <= b.low:
            return True
        if a.low > b.high:
            return False
    elif relation == "gt":
        if a.low > b.high:
            return True
        if a.high <= b.low:
            return False
    elif relation == "ge":
        if a.low >= b.high:
            return True
        if a.high < b.low:
            return False
    elif relation == "eq":
        if a.high < b.low or b.high < a.low:
            return False
    elif relation == "ne":
        if a.high < b.low or b.high < a.low:
            return True
    raise ValueError(
        f"Cannot certify {relation!r} between overlapping radical intervals ({left} vs {right}); "
        "square both sides to compare exact rationals."
    )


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
            operand = visit(node.operand)
            return _interval_neg(operand) if isinstance(node.op, ast.USub) else operand
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id in POLICY["expression_syntax"]["exact_functions"]
            and len(node.args) == 1
            and not node.keywords
        ):
            arg = visit(node.args[0])
            return _interval_abs(arg) if node.func.id == "abs" else _certified_sqrt(arg)
        if isinstance(node, ast.BinOp):
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Add):
                return _interval_add(left, right)
            if isinstance(node.op, ast.Sub):
                return _interval_sub(left, right)
            if isinstance(node.op, ast.Mult):
                return _interval_mul(left, right)
            if isinstance(node.op, ast.Div):
                return _interval_div(left, right)
            if isinstance(node.op, ast.Pow) and isinstance(right, Fraction):
                if right == Fraction(1, 2):
                    return _certified_sqrt(left)
                if right.denominator == 1:
                    return _interval_pow(left, right.numerator)
            raise ValueError(
                "Unsupported arithmetic operation (only +,-,*,/, integer powers, abs(), and "
                "sqrt() / **(1/2) are supported; use calculation=null for pi/trig/log expressions)"
            )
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
            if step.claimed_exact is not None:
                if isinstance(result, RealInterval):
                    mismatches.append(
                        f"step {step.name!r}, expression {step.expression!r} evaluates to an "
                        f"irrational radical ({result}); omit claimed_exact for radical steps "
                        "instead of writing a rounded decimal"
                    )
                elif exact_number(step.claimed_exact) != result:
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


def finalize(value: NumericValue, places: int | None) -> str:
    """School rounding, including negative ties, using integer arithmetic only."""
    if isinstance(value, RealInterval):
        if places is None:
            raise ValueError(
                "Exact result is irrational/nonterminating; cannot invent an exact decimal answer"
            )
        low_rounded = finalize(value.low, places)
        high_rounded = finalize(value.high, places)
        if low_rounded != high_rounded:
            raise ValueError(
                "Irrational result is too close to a rounding midpoint to certify automatically"
            )
        return low_rounded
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
    from exam_baseline.thpt.short_answers import NUMERIC_ANSWER_PATTERN, rounding_places

    exact = calculation.exact()
    places = rounding_places(stem)
    result = finalize(exact, places)
    cleaned = answer.strip()
    if not re.fullmatch(NUMERIC_ANSWER_PATTERN, cleaned):
        raise ValueError(
            f"P3 answer {answer!r} must contain only the final number using a decimal comma with "
            f"no units or '%' sign (required answer={result!r}). Put units in reasoning, not "
            "answer. Preserve the exact calculation and requested quantity."
        )
    if exact_number(cleaned.replace(",", ".")) != exact_number(result.replace(",", ".")):
        raise ValueError(
            "Answer differs from exact calculation rounded only at the final step: "
            f"answer={answer!r}, exact final value={exact}, required answer={result!r}, "
            f"rounding places={places!r} (None means exact, no rounding). "
            "Recompute from original givens; update answer and written solution together "
            "with all dependent steps. Do not change the givens or remove calculation."
        )
