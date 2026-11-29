"""Synthetic issue #47 fixtures, independent of Planner and Solver."""

import pytest
from pydantic import ValidationError

from exam_baseline.thpt.content import choice_latex
from exam_baseline.thpt.contract_artifacts import build_bundle, profile, rich, validators
from exam_baseline.thpt.models import Illustrations, Question
from exam_baseline.thpt.rendering import render_parts

TIKZ = r"\begin{tikzpicture}\draw (0,0)--(2,0)--(0,1)--cycle;\end{tikzpicture}"


def fixture_question(part="P1", number=1):
    raw = dict(
        id=f"{part}-{number}",
        stem=f"Dữ kiện giả định {number}: tính $1+1$.",
        solution="PRIVATE_FIXTURE: cộng hai số.",
    )
    if part == "P1":
        raw.update(choices=dict(A="2", B="3", C="4", D="5"), answer="A")
    elif part == "P2":
        raw["statements"] = [
            dict(text=f"$1+{i}={i + 1}$", answer=True, solution="PRIVATE_FIXTURE: phép cộng.")
            for i in range(1, 5)
        ]
    else:
        raw["answer"] = "2"
    return raw


def fixture_bundle(choice):
    spec = profile("thpt-biology")
    questions = [
        fixture_question(rule["id"], n)
        for rule in spec["sections"]
        for n in range(1, rule["count"] + 1)
    ]
    questions[0]["choices"]["A"] = choice
    return build_bundle(
        dict(
            jobId="issue47-synthetic",
            revision=1,
            request=dict(formatId="thpt-biology"),
            rawQuestions=questions,
        ),
        spec,
        (),
        {q["id"].lower(): "PENDING" for q in questions},
        {},
        {},
    )


@pytest.mark.parametrize("expression", [r"x^2+\cos x+C", r"2\sqrt{3}", "1/2", "{7}"])
@pytest.mark.parametrize("delimiters", [None, ("$", "$"), (r"\(", r"\)"), ("$$", "$$")])
def test_choice_math_agrees_between_tex_and_contract(expression, delimiters):
    formula = r"\{7\}" if expression == "{7}" else expression
    value = expression if delimiters is None else "".join((delimiters[0], formula, delimiters[1]))
    paper, key = fixture_bundle(value)
    for validator, artifact in zip(validators(), (paper, key), strict=True):
        validator.validate(artifact)
    runs = paper["sections"][0]["items"][0]["choices"]["A"]
    assert runs == [{"type": "math", "latex": formula}]
    assert formula in choice_latex(value)
    assert "PRIVATE_FIXTURE" not in str(paper)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (
            r"Dấu ~ và \ cùng {nhãn}, 50%, tiếng Việt Ω.",
            r"Dấu ~ và \ cùng {nhãn}, 50%, tiếng Việt Ω.",
        ),
        (r"Tỉ lệ 50\%, \{nhãn\} & dấu ~.", "Tỉ lệ 50%, {nhãn} & dấu ~."),
        (r"Giá \$5 và $x$.", r"Giá $5 và "),
    ],
)
def test_contract_choice_prose_keeps_its_meaning(value, expected):
    paper, _ = fixture_bundle(value)
    runs = paper["sections"][0]["items"][0]["choices"]["A"]
    assert runs[0] == {"type": "text", "text": expected}
    if "$x$" in value:
        assert runs[1:] == [{"type": "math", "latex": "x"}, {"type": "text", "text": "."}]
    else:
        assert len(runs) == 1
    assert r"\textbackslash" not in str(runs)
    assert r"\textasciitilde" not in str(runs)
    assert choice_latex(value)


@pytest.mark.parametrize("field", ["stem", *"ABCD", 0, 1, 2, 3])
@pytest.mark.parametrize("description", [None, "   "])
def test_each_student_field_requires_a_visual_request(field, description):
    raw = fixture_question("P2" if isinstance(field, int) else "P1")
    reference = "Dựa vào hình bên, chọn nhận xét đúng."
    if field == "stem":
        raw["stem"] = reference
    elif isinstance(field, int):
        raw["statements"][field]["text"] = reference
    else:
        raw["choices"][field] = reference
    raw["illustration_request"] = description
    with pytest.raises(ValidationError, match="missing_illustration_request"):
        Question.model_validate(raw)
    raw["illustration_request"] = "Vẽ tam giác với đỉnh (0,0), (2,0), (0,1)."
    question = Question.model_validate(raw)
    drawings = Illustrations(drawings=[dict(question_id=question.id, latex=TIKZ)])
    assert TIKZ in render_parts([question], drawings)[question.id[:2]]
    with pytest.raises(ValueError, match="exactly the requested"):
        render_parts([question], Illustrations())
    wrong = Illustrations(drawings=[dict(question_id="P3-6", latex=TIKZ)])
    with pytest.raises(ValueError, match="exactly the requested"):
        render_parts([question], wrong)


@pytest.mark.parametrize("part", ["P1", "P2", "P3"])
def test_self_contained_data_does_not_need_a_visual(part):
    raw = fixture_question(part)
    raw["stem"] = "Cho hình tam giác có độ dài ba cạnh là $3$, $4$, $5$. Tính chu vi."
    question = Question.model_validate(raw)
    source = render_parts([question], Illustrations())[part]
    assert "ba cạnh" in source
    assert "PRIVATE_FIXTURE" not in source


def test_explicit_rich_math_delimiters():
    assert rich(r"Giá \$5 và \[x^2\].") == [
        {"type": "text", "text": "Giá $5 và "},
        {"type": "math", "latex": "x^2"},
        {"type": "text", "text": "."},
    ]
