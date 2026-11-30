"""Unit display never changes numeric scale, exact receipts or final rounding."""

import pytest
from pydantic import ValidationError

from exam_baseline.thpt.models import ShortAnswerQuestion, SingleAnswerSolution
from exam_baseline.thpt.short_answers import numeric_answer


@pytest.mark.parametrize("unit", ["%", "m²", "km/h", "triệu đồng", "m^3", "°C", "kg"])
def test_composer_and_solver_store_only_number(unit):
    display_unit = "$m^3$" if unit == "m^3" else unit
    stem = f"Tính giá trị theo đơn vị {display_unit}. Làm tròn đến hàng phần trăm."
    writer = ShortAnswerQuestion.model_validate(
        dict(
            id="P3-1",
            stem=stem,
            answer=f"2,001 {unit}",
            solution="Cộng chính xác.",
        )
    )
    assert writer.answer == "2,001"
    # An exact receipt must still satisfy the requested final rounding.
    solve = dict(
        question_id="P3-1",
        reasoning="Giữ 2.0008 đến bước cuối.",
        answer=f"2,00 {unit}",
        status="solved",
        calculation=dict(inputs={"A": "1.0004", "B": "1.0004"}, expression="A+B"),
    )
    with pytest.raises(ValidationError, match="final step"):
        SingleAnswerSolution.model_validate(
            solve,
            context={
                "questions": [{"id": "P3-1", "stem": stem.replace("phần trăm", "phần nghìn")}]
            },
        )
    solve["answer"] = f"2,001 {unit}"
    result = SingleAnswerSolution.model_validate(
        solve,
        context={"questions": [{"id": "P3-1", "stem": stem.replace("phần trăm", "phần nghìn")}]},
    )
    assert result.answer == "2,001"
    assert str(result.calculation.exact()) == "2501/1250"


def test_units_are_removed_without_receipt_but_evidence_remains_missing():
    result = SingleAnswerSolution(
        question_id="P3-3", reasoning="Căn vô tỉ cần xem lại.", answer="2,24 km", status="solved"
    )
    assert result.answer == "2,24" and result.calculation is None


@pytest.mark.parametrize("answer", ["1+2", "1/3", "1e3", "2,00 hoặc 3,00", "2 kg + 1 kg"])
def test_unit_parser_does_not_evaluate_or_drop_extra_numbers(answer):
    assert numeric_answer(answer) == answer


def test_unit_suffix_never_converts_scale_or_hides_wrong_final_value():
    entry = dict(
        question_id="P3-1",
        reasoning="Kết quả ở đơn vị đề yêu cầu.",
        answer="2 km",
        status="solved",
        calculation=dict(expression="2000"),
    )
    with pytest.raises(ValidationError, match="final step"):
        SingleAnswerSolution.model_validate(
            entry,
            context={
                "questions": [
                    {"id": "P3-1", "stem": "Tính độ dài theo mét. Làm tròn đến hàng đơn vị."}
                ]
            },
        )
