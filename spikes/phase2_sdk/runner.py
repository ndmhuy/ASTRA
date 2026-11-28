"""PydanticAI fake-model run, kept out of production imports and routing."""

from __future__ import annotations

import json
from fractions import Fraction

from pydantic_ai import Agent
from pydantic_ai.messages import ModelRequest, ModelResponse, ToolCallPart, ToolReturnPart
from pydantic_ai.models.function import AgentInfo, FunctionModel
from pydantic_ai.usage import UsageLimits

from .boundary import FakeBoundary, RequestContext
from .contracts import Defer, Expression, Finish, TaskData, ToolObservation
from .math_tools import calculate_rational, check_candidate_root


def _tool_observations(messages) -> list[tuple[str, ToolObservation]]:
    found = []
    for message in messages:
        if not isinstance(message, ModelRequest):
            continue
        for part in message.parts:
            if not isinstance(part, ToolReturnPart) or part.tool_name not in {
                "calculate_rational",
                "check_candidate_root",
            }:
                continue
            content = part.content
            if isinstance(content, str):
                content = json.loads(content)
            elif isinstance(content, list) and content and isinstance(content[0], str):
                content = json.loads(content[0])
            found.append((part.tool_name, ToolObservation.model_validate(content)))
    return found


def _output_call(info: AgentInfo, result: Finish | Defer) -> ToolCallPart:
    name = f"final_result_{type(result).__name__}"
    if name not in {tool.name for tool in info.output_tools}:
        raise AssertionError(f"SDK did not expose expected typed output tool: {name}")
    return ToolCallPart(tool_name=name, args=result.model_dump(mode="json"))


class ScriptedFakeModel:
    """A local PydanticAI FunctionModel; observations drive its next action."""

    def __init__(self, task: TaskData, boundary: FakeBoundary, mode: str = "observe") -> None:
        self.task = task
        self.boundary = boundary
        self.mode = mode
        self.actions: list[str] = []
        self.physical_requests = 0

    async def __call__(self, messages, info: AgentInfo) -> ModelResponse:
        async def physical_request(context: RequestContext) -> ModelResponse:
            context.mark_sent()
            self.physical_requests += 1
            return self.respond(messages, info)

        outcome = await self.boundary.request(self.task, "solver_model", physical_request)
        if outcome.kind != "ok" or not isinstance(outcome.value, ModelResponse):
            # No SDK retry is requested. The typed boundary outcome remains in trace.
            raise RuntimeError(f"fake model request failed: {outcome.kind}/{outcome.error_code}")
        return outcome.value

    def respond(self, messages, info: AgentInfo) -> ModelResponse:
        observations = _tool_observations(messages)
        if not observations and self.mode == "direct":
            self.actions.append("Finish")
            return ModelResponse(
                parts=[
                    _output_call(
                        info,
                        Finish(
                            action="finish",
                            answer=self.task.input.expression,
                            receipt_id=self.task.task_receipt_id,
                        ),
                    )
                ]
            )
        if not observations:
            self.actions.append("calculate_rational")
            return ModelResponse(
                parts=[
                    ToolCallPart(
                        tool_name="calculate_rational",
                        args={"expression": self.task.input.expression},
                    )
                ]
            )

        name, observation = observations[-1]
        if name == "calculate_rational":
            if observation.status != "ok" or observation.value is None:
                self.actions.append("Defer")
                action = Defer(
                    action="defer",
                    reason=observation.code or observation.status,
                    receipt_id=observation.receipt_id,
                )
                return ModelResponse(parts=[_output_call(info, action)])
            if Fraction(observation.value).numerator % 2:
                self.actions.append("Defer")
                action = Defer(
                    action="defer",
                    reason="odd observation needs teacher review",
                    receipt_id=observation.receipt_id,
                )
                return ModelResponse(parts=[_output_call(info, action)])
            self.actions.append("check_candidate_root")
            return ModelResponse(
                parts=[
                    ToolCallPart(
                        tool_name="check_candidate_root",
                        args={
                            "expression": f"x-({self.task.input.expression})",
                            "candidate": observation.value,
                        },
                    )
                ]
            )

        if observation.is_root:
            self.actions.append("Finish")
            action = Finish(
                action="finish",
                answer=f"candidate makes x-({self.task.input.expression}) zero",
                receipt_id=observation.receipt_id,
            )
        else:
            self.actions.append("Defer")
            action = Defer(
                action="defer",
                reason=observation.code or "candidate check was inconclusive",
                receipt_id=observation.receipt_id,
            )
        return ModelResponse(parts=[_output_call(info, action)])


def make_agent(task: TaskData, book, model: ScriptedFakeModel) -> Agent:
    """Build the real SDK Agent with bounded tools, no retries, and no telemetry."""
    agent = Agent(
        FunctionModel(model.__call__, model_name="astra-local-fake-v1"),
        output_type=Finish | Defer,
        retries=0,
        output_retries=0,
        tool_timeout=task.limits.request_timeout_ms / 1000,
        instrument=False,
    )

    @agent.tool_plain(name="calculate_rational", retries=0, strict=True)
    def calculate(expression: Expression) -> ToolObservation:
        """Calculate one bounded rational expression."""
        if expression != task.input.expression:
            raise ValueError("expression is outside the issued task")
        return calculate_rational(task, book, expression)

    @agent.tool_plain(name="check_candidate_root", retries=0, strict=True)
    def check_root(expression: Expression, candidate: Expression) -> ToolObservation:
        """Check whether a rational candidate makes an expression zero."""
        if expression != f"x-({task.input.expression})":
            raise ValueError("equation is outside the issued task")
        return check_candidate_root(task, book, expression, candidate)

    return agent


async def run_sdk(task: TaskData, book, *, mode: str = "observe", boundary=None):
    book.validate(task, task.task_receipt_id, allowed_operations={"task-issued"})
    boundary = boundary or FakeBoundary()
    model = ScriptedFakeModel(task, boundary, mode)
    agent = make_agent(task, book, model)
    prompt = (
        "Use only the immutable issued task below. Return Finish or Defer; use tools as needed.\n"
    )
    prompt += task.model_dump_json()
    result = await agent.run(
        prompt, usage_limits=UsageLimits(request_limit=task.limits.max_model_requests)
    )
    validate_action(task, book, result.output)
    return result.output, model, boundary


def validate_action(task, book, action):
    if not isinstance(action, (Finish, Defer)):
        raise TypeError("SDK returned an unrecognized action")
    if isinstance(action, Finish):
        receipt = book.validate(
            task,
            action.receipt_id,
            allowed_operations={"task-issued", "check_candidate_root"},
        )
        if receipt.operation == "check_candidate_root":
            observation = json.loads(receipt.observation_json)
            if observation["status"] != "ok" or observation["is_root"] is not True:
                raise ValueError("Finish requires a successful root check")
    else:
        book.validate(task, action.receipt_id)
