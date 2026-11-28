"""Runnable, entirely offline SDK demonstration."""

import asyncio

from .contracts import Defer, Finish, issue_task
from .runner import run_sdk


async def main() -> None:
    for expression in ("14", "2+3*4", "2+3*5"):
        task, book = issue_task(expression)
        result, model, boundary = await run_sdk(
            task, book, mode="direct" if expression == "14" else "observe"
        )
        print(
            f"input={expression!r} action={result.action} type={type(result).__name__} "
            f"model_actions={model.actions} requests={model.physical_requests} "
            f"traces={[row.outcome for row in boundary.trace]}"
        )
        if expression == "14":
            assert isinstance(result, Finish)
        elif expression.endswith("4"):
            assert isinstance(result, Finish) and model.actions == [
                "calculate_rational",
                "check_candidate_root",
                "Finish",
            ]
        else:
            assert isinstance(result, Defer) and model.actions == ["calculate_rational", "Defer"]


if __name__ == "__main__":
    asyncio.run(main())
