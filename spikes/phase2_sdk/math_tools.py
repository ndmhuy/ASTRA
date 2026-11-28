"""Bounded rational arithmetic over a tiny Python-AST expression grammar."""

from __future__ import annotations

import ast
import operator
import time
from collections.abc import Callable
from fractions import Fraction

from .contracts import TaskData, ToolObservation


class MathFailure(Exception):
    def __init__(self, code: str, *, timed_out: bool = False):
        super().__init__(code)
        self.code = code
        self.timed_out = timed_out


def evaluate(expression: str, task: TaskData, *, x: Fraction | None = None) -> Fraction:
    limits = task.limits
    if len(expression) > limits.max_argument_chars:
        raise MathFailure("argument_too_large")
    deadline = time.monotonic() + limits.max_evaluation_ms / 1000
    try:
        tree = ast.parse(expression, mode="eval")
    except (SyntaxError, ValueError, RecursionError):
        raise MathFailure("invalid_expression") from None
    if sum(1 for _ in ast.walk(tree)) > limits.max_ast_nodes:
        raise MathFailure("expression_too_complex")
    count = 0

    def visit(node: ast.AST, depth: int) -> Fraction:
        nonlocal count
        if time.monotonic() > deadline:
            raise MathFailure("evaluation_timeout", timed_out=True)
        count += 1
        if count > limits.max_ast_nodes or depth > limits.max_ast_depth:
            raise MathFailure("expression_too_complex")
        if isinstance(node, ast.Expression):
            result = visit(node.body, depth + 1)
        elif isinstance(node, ast.Constant) and type(node.value) is int:
            result = Fraction(node.value)
        elif isinstance(node, ast.Name) and node.id == "x" and x is not None:
            result = x
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = visit(node.operand, depth + 1)
            result = value if isinstance(node.op, ast.UAdd) else -value
        elif isinstance(node, ast.BinOp):
            left, right = visit(node.left, depth + 1), visit(node.right, depth + 1)
            operations: dict[type[ast.operator], Callable[[Fraction, Fraction], Fraction]] = {
                ast.Add: operator.add,
                ast.Sub: operator.sub,
                ast.Mult: operator.mul,
                ast.Div: operator.truediv,
            }
            if isinstance(node.op, ast.Pow):
                if right.denominator != 1 or abs(right.numerator) > limits.max_exponent:
                    raise MathFailure("exponent_out_of_range")
                if max(abs(left.numerator).bit_length(), left.denominator.bit_length()) * abs(
                    right.numerator
                ) > (limits.max_integer_bits * 2):
                    raise MathFailure("integer_limit")
                try:
                    result = left**right.numerator
                except (ZeroDivisionError, OverflowError):
                    raise MathFailure("invalid_arithmetic") from None
            else:
                operation = operations.get(type(node.op))
                if operation is None:
                    raise MathFailure("operator_not_allowed")
                try:
                    result = operation(left, right)
                except ZeroDivisionError:
                    raise MathFailure("division_by_zero") from None
        else:
            raise MathFailure("syntax_not_allowed")
        if max(abs(result.numerator).bit_length(), result.denominator.bit_length()) > (
            limits.max_integer_bits
        ):
            raise MathFailure("integer_limit")
        if time.monotonic() > deadline:
            raise MathFailure("evaluation_timeout", timed_out=True)
        return result

    return visit(tree, 1)


def _observation(
    task: TaskData, book, tool: str, *, status: str, value=None, is_root=None, code=None
):
    body = {"status": status, "value": value, "is_root": is_root, "code": code}
    receipt_id = book.issue(task, tool, body)
    return ToolObservation(**body, receipt_id=receipt_id)


def _run(task: TaskData, book, tool: str, operation):
    try:
        value, is_root = operation()
        return _observation(task, book, tool, status="ok", value=value, is_root=is_root)
    except MathFailure as exc:
        return _observation(
            task,
            book,
            tool,
            status="timeout" if exc.timed_out else "error",
            code=exc.code,
        )


def calculate_rational(task: TaskData, book, expression: str) -> ToolObservation:
    if "calculate_rational" not in task.allowlist:
        raise ValueError("tool is not allowlisted")
    return _run(
        task,
        book,
        "calculate_rational",
        lambda: (str(evaluate(expression, task)), None),
    )


def check_candidate_root(task: TaskData, book, expression: str, candidate: str) -> ToolObservation:
    if "check_candidate_root" not in task.allowlist:
        raise ValueError("tool is not allowlisted")

    def check():
        proposed = evaluate(candidate, task)
        residual = evaluate(expression, task, x=proposed)
        return str(residual), residual == 0

    return _run(task, book, "check_candidate_root", check)
