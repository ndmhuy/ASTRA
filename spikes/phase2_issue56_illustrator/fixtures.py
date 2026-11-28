"""Original synthetic givens and fake outcomes, never real exam data."""

from copy import deepcopy

from .preview import FakeRenderer, FakeRepair, FakeVision

TABLE = {
    "question_id": "synthetic-table",
    "stem": "Use the variation table to identify an increasing interval.",
    "assumptions": ["f is differentiable on (0, 2)."],
    "spec": {
        "points": [
            {"x": "0", "kind": "endpoint", "value": "0"},
            {"x": "1", "kind": "stationary", "value": "2"},
            {"x": "2", "kind": "endpoint", "value": "0"},
        ],
        "signs": ["+", "-"],
    },
}
GEOMETRY = {
    "question_id": "synthetic-geometry",
    "stem": "AB and BC meet at a right angle at B.",
    "assumptions": ["A=(0,2), B=(0,0), C=(2,0); AB perpendicular to BC."],
    "perpendicular": True,
    "spec": {
        "visual_id": "abc",
        "question_id": "synthetic-geometry",
        "revision": 1,
        "purpose": "Synthetic right angle",
        "kind": "geometry_segments",
        "labels": ["A", "B", "C"],
        "points": [[0, 2], [0, 0], [2, 0]],
        "segments": [[0, 1], [1, 2]],
        "scaling": "equal",
    },
}


def setup(target=None, render="ok", vision="ok", supports_images=True):
    return dict(
        raw={"target_ids": ["selected"]},
        targets={"selected": deepcopy(TABLE if target is None else target)},
        renderer=FakeRenderer(render),
        vision=FakeVision(vision, supports_images),
        repair=FakeRepair(),
    )


def scenarios():
    overlap = deepcopy(GEOMETRY)
    overlap["layout"] = {"label_gap": 1}
    invalid = deepcopy(TABLE)
    invalid["spec"]["signs"] = []
    empty = setup()
    empty["raw"]["target_ids"] = []
    return {
        "valid_table": setup(),
        "valid_geometry": setup(GEOMETRY),
        "invalid_input": setup(invalid),
        "empty": empty,
        "compile_failure": setup(render="compile_failure"),
        "render_failure": setup(render="render_failure"),
        "overlap_repaired": setup(overlap),
        "overlap_exhausted": setup(GEOMETRY, render="overlap"),
        "coordinate": setup(GEOMETRY, render="coordinate"),
        "wrong_relation": setup(GEOMETRY, render="relation"),
        "unsupported_vision": setup(supports_images=False),
        "render_timeout": setup(render="timeout"),
        "vision_timeout": setup(vision="timeout"),
    }
