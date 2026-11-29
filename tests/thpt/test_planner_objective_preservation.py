from collections import Counter

import pytest

from exam_baseline.thpt.agents import ComposerAgent
from exam_baseline.thpt.models import Request
from exam_baseline.thpt.planner import _pack_objectives, plan_request_from_prompt
from rag_workflow.query_parser import normalize


def _synthetic_release():
    maximum = (
        "Given synthetic data, model the scenario, preserve stated conditions, compare "
        "feasible outcomes, compute the requested quantity, and independently formulate "
        "constraints and then maximize the feasible solution."
    )
    minimum = maximum.replace("maximize", "minimize")
    assert len(maximum) == len(minimum) == 209
    assert maximum[:150] == minimum[:150]

    duplicate_with_whitespace_changes = maximum.replace(
        "preserve stated", "preserve   stated"
    ).replace("compare feasible", "compare\nfeasible")
    pack_id = "synthetic-objective-pack"
    pack = {
        "topic_pack_id": pack_id,
        "display_topic": "Synthetic Objective Study",
        "grades": [],
        "construction_observations": [
            {"part": "P1", "level": "NB", "ref": "p1-nb", "task": "Choose a synthetic value"},
            {"part": "P1", "level": "TH", "ref": "p1-th", "task": "Compare synthetic values"},
            {"part": "P2", "level": "NB", "ref": "p2-nb", "task": "Identify a synthetic condition"},
            {"part": "P2", "level": "TH", "ref": "p2-th", "task": "Apply a synthetic condition"},
            {"part": "P2", "level": "VD", "ref": "p2-vd", "task": "Derive a synthetic condition"},
            {"part": "P3", "level": "VD", "ref": "01-maximum", "task": maximum},
            {
                "part": "P3",
                "level": "VD",
                "ref": "02-maximum-whitespace-duplicate",
                "task": duplicate_with_whitespace_changes,
            },
            {"part": "P3", "level": "VD", "ref": "03-minimum", "task": minimum},
        ],
        "examples": [],
        "patterns": [],
        "curriculum_units": [],
    }
    release = {
        "norm_name_to_id": {normalize(pack["display_topic"]): pack_id},
        "topic_packs_by_id": {pack_id: pack},
    }
    return maximum, minimum, release


def _candidate_pack(source, texts):
    pack = {"construction_observations": [], "patterns": [], "curriculum_units": []}
    for index, text in enumerate(texts):
        if source == "observation":
            pack["construction_observations"].append(
                {"part": "P3", "level": "VD", "ref": str(index), "task": text}
            )
        elif source == "pattern":
            pack["patterns"].append({"part": "P3", "construction": text})
        else:
            pack["curriculum_units"].append({"title": "Synthetic unit", "outcomes_vi": [text]})
    return pack


@pytest.mark.parametrize("source", ["observation", "pattern", "curriculum"])
def test_long_candidate_tails_remain_distinct_after_whitespace_dedup(source):
    maximum, minimum, _ = _synthetic_release()
    whitespace_duplicate = maximum.replace("preserve stated", "preserve\t stated").replace(
        "compare feasible", "compare\nfeasible"
    )
    pack = _candidate_pack(source, [maximum, whitespace_duplicate, minimum])
    prefix = "Synthetic unit: " if source == "curriculum" else ""
    assert _pack_objectives(pack, "P3", "VD") == [
        prefix + maximum.rstrip("."),
        prefix + minimum.rstrip("."),
    ]


@pytest.mark.parametrize("source", ["observation", "pattern", "curriculum"])
def test_short_objectives_keep_existing_normalization_and_order(source):
    pack = _candidate_pack(
        source,
        [
            " \tCompare   synthetic\nvalues. ",
            "COMPARE synthetic values",
            "Compare synthetic outcomes.",
        ],
    )
    prefix = "Synthetic unit: " if source == "curriculum" else ""
    assert _pack_objectives(pack, "P3", "VD") == [
        prefix + "Compare synthetic values",
        prefix + "Compare synthetic outcomes",
    ]


def test_long_objectives_survive_planning_dedup_and_composer_handoff():
    maximum, minimum, release = _synthetic_release()
    request = plan_request_from_prompt(
        "Create a synthetic exam about Synthetic Objective Study.",
        release=release,
    )

    expected_ids = [
        *(f"P1-{index}" for index in range(1, 13)),
        *(f"P2-{index}" for index in range(1, 5)),
        *(f"P3-{index}" for index in range(1, 7)),
    ]
    assert [slot.id for slot in request.slots] == expected_ids
    assert Counter(slot.level for slot in request.slots[:12]) == {"NB": 5, "TH": 7}
    assert all(slot.statement_levels == ["NB", "TH", "TH", "VD"] for slot in request.slots[12:16])
    assert all(slot.level == "VD" for slot in request.slots[16:])

    expected_objectives = [maximum.rstrip("."), minimum.rstrip(".")]
    assert [slot.objective for slot in request.slots[16:]] == expected_objectives * 3
    assert request.slots[16].objective.endswith(
        "independently formulate constraints and then maximize the feasible solution"
    )
    assert request.slots[17].objective.endswith(
        "independently formulate constraints and then minimize the feasible solution"
    )
    assert Request.model_validate(request.model_dump()) == request

    payload = ComposerAgent().data(request, "P3", "unused reference", None)
    assert [slot["id"] for slot in payload["slots"]] == [f"P3-{index}" for index in range(1, 7)]
    assert [slot["objective"] for slot in payload["slots"]] == expected_objectives * 3
