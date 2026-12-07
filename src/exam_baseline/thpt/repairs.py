"""One bounded, transactional repair pass over explicitly flagged Math questions."""

from exam_baseline.core.contracts import ProviderError
from exam_baseline.thpt.agents import QuestionRepairAgent, SectionSolverAgent
from exam_baseline.thpt.duplicates import validate_unique_questions
from exam_baseline.thpt.mas_context import context_for_slots
from exam_baseline.thpt.models import Illustrations, QuestionRepair, RepairReport, Solutions
from exam_baseline.thpt.rendering import student_view
from exam_baseline.thpt.runtime import ContractError


async def repair_flagged(engine, call, request, questions, drawings, solutions, review, revision):
    from exam_baseline.thpt.orchestrator import compare_answer

    originals = {q.id: q for q in questions}
    initial_solvers = {s.question_id: s for s in solutions.entries}
    checks = {
        q.id: compare_answer(q.model_dump(), initial_solvers[q.id].model_dump())[0]
        for q in questions
    }
    issues = {}
    for issue in review.question_issues:
        issues.setdefault(issue.question_id, []).append(issue)
    targets = {qid for qid, check in checks.items() if check != "matched"} | set(issues)
    repair_targets = {
        qid: "solver"
        if not any(issue.target == "composer" for issue in issues.get(qid, []))
        else "composer"
        for qid in targets
    }
    current, solved = dict(originals), dict(initial_solvers)
    figures = {d.question_id: d for d in drawings.drawings}
    failures = {}
    for part in engine.parts(request):
        solver_ids = [
            q.id
            for q in questions
            if q.id in targets and repair_targets[q.id] == "solver" and q.id.startswith(part + "-")
        ]
        if solver_ids:

            def check_solver_ids(value, expected=solver_ids):
                if [s.question_id for s in value.entries] != expected:
                    raise ValueError(
                        "Solver repair must preserve exactly the targeted IDs and order"
                    )

            try:
                independent = await call(
                    SectionSolverAgent(),
                    dict(
                        questions=student_view([originals[qid] for qid in solver_ids]),
                        drawings={
                            "drawings": [
                                d.model_dump() for qid, d in figures.items() if qid in solver_ids
                            ]
                        },
                        # Only its OWN prior output is visible. Reviewer prose saw Writer keys.
                        solver_repair={
                            "previous_solver": [
                                initial_solvers[qid].model_dump() for qid in solver_ids
                            ],
                            "instruction": "Recompute from student givens. Repair your evidence "
                            "and conclusions; previous output is not an oracle. No Writer key or "
                            "Reviewer answer is provided. Check every P2 statement independently.",
                        },
                    ),
                    revision,
                    validate=check_solver_ids,
                    part=part,
                )
                solved.update({s.question_id: s for s in independent.entries})
            except (ContractError, ProviderError, ValueError) as exc:
                for qid in solver_ids:
                    failures[qid] = getattr(exc, "code", None) or str(exc)
        ids = [
            q.id
            for q in questions
            if q.id in targets
            and repair_targets[q.id] == "composer"
            and q.id.startswith(part + "-")
        ]
        if not ids:
            continue
        agent = QuestionRepairAgent()
        previous = [originals[qid].model_dump() for qid in ids]
        data = agent.data(request, part, "", None)
        data["slots"] = [slot for slot in data["slots"] if slot["id"] in ids]
        data.update(context_for_slots(request.mas_context, ids))
        data["reference_material"] = [
            text
            for text in request.reference_material
            if not text.startswith("[THPT_PART:") or text.startswith(f"[THPT_PART:{part}]")
        ] + [request.rag_evidence[qid].text for qid in ids if request.rag_evidence]
        data["feedback"] = dict(
            previous_questions=previous,
            solver=[initial_solvers[qid].model_dump() for qid in ids],
            issues=[issue.model_dump() for qid in ids for issue in issues.get(qid, [])],
        )
        data["contract_feedback"] = {"previous_questions": previous}

        def check_ids(value, expected=ids):
            actual = (
                [q.id for q in value.questions]
                if hasattr(value, "questions")
                else [s.question_id for s in value.entries]
            )
            if actual != expected:
                raise ValueError("Repair must preserve exactly the targeted question IDs and order")

        try:
            replacement = await call(agent, data, revision, validate=check_ids, part=part)
            updated = {q.id: q for q in replacement.questions}
            candidate_figures = dict(figures)
            redraw = []
            for qid, q in updated.items():
                if not q.illustration_request:
                    candidate_figures.pop(qid, None)
                elif (q.stem, q.illustration_request) != (
                    originals[qid].stem,
                    originals[qid].illustration_request,
                ):
                    redraw.append(q)
            if redraw:
                new_drawings = await engine.illustrate(call, redraw, revision)
                candidate_figures.update({d.question_id: d for d in new_drawings.drawings})
            blind = student_view(replacement.questions)
            independent = await call(
                SectionSolverAgent(),
                dict(
                    questions=blind,
                    drawings={
                        "drawings": [
                            d.model_dump() for qid, d in candidate_figures.items() if qid in ids
                        ]
                    },
                ),
                revision,
                validate=check_ids,
                part=part,
            )
            candidate = {**current, **updated}
            validate_unique_questions(candidate.values())
            engine.render_source(
                list(candidate.values()),
                Illustrations(drawings=list(candidate_figures.values())),
                request,
                [],
            )
            current = candidate
            figures = candidate_figures
            solved.update({s.question_id: s for s in independent.entries})
        except (ContractError, ProviderError, ValueError) as exc:
            # Retain the original question AND its valid old solve, never a stale solve
            # paired with new content. Pauses/cancellation/programming errors propagate.
            for qid in ids:
                failures[qid] = getattr(exc, "code", None) or str(exc)

    entries = []
    for qid in originals:
        if qid not in targets:
            continue
        before, after = originals[qid], current[qid]
        changed = [
            name
            for name in type(before).model_fields
            if getattr(before, name) != getattr(after, name)
        ]
        after_check = compare_answer(after.model_dump(), solved[qid].model_dump())[0]
        needs_content_review = any(
            issue.kind not in {"answer", "precision"} and issue.target != "solver"
            for issue in issues.get(qid, [])
        )
        if qid.startswith("P3-") and (after.calculation is None or solved[qid].calculation is None):
            needs_content_review = True
        resolved = after_check == "matched" and qid not in failures and not needs_content_review
        entries.append(
            QuestionRepair(
                question_id=qid,
                before=before,
                after=after,
                before_check=checks[qid],
                after_check=after_check,
                before_solver=initial_solvers[qid],
                after_solver=solved[qid],
                changed_fields=changed,
                reason="; ".join(issue.message for issue in issues.get(qid, []))
                or "Đáp án chưa khớp hoặc chưa có kết quả giải độc lập hợp lệ.",
                status=("changed_matched" if changed else "unchanged_matched")
                if resolved
                else "needs_review",
                failure=failures.get(qid),
                repair_target=repair_targets[qid],
            )
        )
    return (
        list(current.values()),
        Illustrations(drawings=list(figures.values())),
        Solutions(entries=list(solved.values())),
        RepairReport(questions=entries),
    )


def repair_markdown(report):
    labels = {
        "changed_matched": "Đã sửa, khớp đối chiếu lại",
        "unchanged_matched": "Giữ nguyên, khớp đối chiếu lại",
        "needs_review": "Cần giáo viên xem lại",
    }
    lines = [
        "# Báo cáo sửa câu bị đánh dấu",
        "",
        "Kết quả đối chiếu tự động; giáo viên vẫn cần duyệt đề.",
        "",
    ]
    for item in report.questions:
        label = labels[item.status]
        if item.repair_target == "solver" and item.status != "needs_review":
            label = "Đã sửa kết quả Solver, khớp đối chiếu lại"
        lines += [
            f"## {item.question_id}: {label}",
            f"Nhánh sửa: {item.repair_target}",
            f"Lý do ban đầu: {item.reason}",
            f"Đối chiếu: {item.before_check} → {item.after_check}",
            f"Trường thay đổi: {', '.join(item.changed_fields) or 'không thay đổi'}",
            f"Đáp án người soạn trước/sau: {answer_key(item.before)} → {answer_key(item.after)}",
            "Đáp án giải độc lập trước/sau: "
            f"{item.before_solver.answer if item.before_solver else 'chưa có'} → "
            f"{item.after_solver.answer if item.after_solver else 'chưa có'}",
            f"Trước: {item.before.stem}",
            f"Sau: {item.after.stem}",
            "",
        ]
        if item.failure:
            lines += [f"Lượt sửa chưa được xác nhận: {item.failure}", ""]
    return "\n".join(lines)


def answer_key(question):
    if question.statements:
        return "; ".join(
            f"{label}: {'Đúng' if statement.answer else 'Sai'}"
            for label, statement in zip("abcd", question.statements, strict=True)
        )
    return question.answer or "chưa có"
