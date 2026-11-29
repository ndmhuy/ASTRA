"""Seed101 has equal P2 scenario text and different assessed assertions."""

import asyncio
import json

import pytest

from exam_baseline.core.contracts import Completion
from exam_baseline.thpt.duplicates import validate_unique_questions
from exam_baseline.thpt.orchestrator import Orchestrator
from tests.thpt.test_generation import question, request
from tests.thpt.test_repairs import pool


@pytest.mark.parametrize("part", ["P1", "P2", "P3"])
def test_identical_student_question_is_rejected_even_with_a_new_id(part):
    slots = [s for s in request().slots if s.part == part]
    first = question(slots[0])
    duplicate = first.model_copy(deep=True, update={"id": slots[1].id})
    if duplicate.statements:
        duplicate.statements.reverse()  # Rearranging the same assertions is still a duplicate.
    with pytest.raises(ValueError, match="Duplicate student question"):
        validate_unique_questions([first, duplicate])


def test_shared_p2_context_with_distinct_assertions_survives_generation_and_repair(tmp_path):
    providers = pool()
    compose = providers["composer"].complete

    async def shared_context(prompt):
        response = await compose(prompt)
        data = json.loads(response.text)
        if json.loads(prompt.user)["part"] == "P2":
            data["questions"][1]["stem"] = data["questions"][3]["stem"]
        return Completion(json.dumps(data), response.model)

    providers["composer"].complete = shared_context
    report = asyncio.run(Orchestrator(providers).run(request(), tmp_path / "exam"))
    assert report["execution_status"] == "completed"
    assert [q["question_id"] for q in report["question_repairs"]["questions"]] == ["P1-1"]
    assert report["question_repairs"]["questions"][0]["status"] == "changed_matched"
