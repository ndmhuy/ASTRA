# ASTRA R06 — cold audience review

Read all 47 slides using only `R06-pending.pptx`; no briefs, notes, history or other reviews. PDF rendering failed, so I read native slide text, tables, diagram labels and chart values, and inspected the two embedded screenshots. This is a comprehension review, not a rendered-layout assessment.

## What I understood

ASTRA helps a teacher turn an exam request and supporting materials into a draft exam, answers, explanations and warnings. The difficult problem is preserving what the teacher actually asked for while detecting mistakes that a convincing AI draft can conceal. A teacher still decides whether to approve the result.

I reconstructed this reasoning chain:

1. Different files have different authority: a matrix specifies requirements, a sample demonstrates form, and a reference supplies knowledge. Reading must preserve these roles, relationships and unread portions.
2. Recurring exam structures become reusable plans. Each planned question gets suitable evidence, including the conditions under which a rule applies. Variations must preserve the intended learning task or receive authorization to change it.
3. Writing, drawing, solving without seeing the proposed answer, and reviewing require different information. Separating these jobs makes disagreements investigable. Repair should target the identified defect and be checked again.
4. Independent sections can overlap while preserving necessary dependencies. The reported results suggest better correctness and less waiting, but do not prove which individual change caused the improvement. Even the 65/66 result contains an unflagged error.
5. Questions, answers, checks and approval must stay attached to the same version. Editing invalidates old checks. The workspace and assistant must act on that current version.

The strongest explanation is slides 31–33: the missing `x > 0` condition makes independent solving and diagnosis necessary in a way I can understand immediately. I remain unsure how much of this complete workflow currently works together, because inherited results, proposals, fixtures and implementation details alternate throughout.

## Five concrete fixes, in priority order

1. **Introduce the everyday vocabulary before the formal records.** In slide 3, **“Given a user request, produce a reviewable exam package,”** I must infer “matrix,” “corpus,” “blueprint” and “provenance” while also decoding `T`, `K`, `θ` and `Φ`. Slide 5, **“Question and answer-key records keep the links intact,”** adds programming types before I understand why each matters. Add one short plain-language definition at first use; lead slide 5 with “one question number links its text, answer and checks.” Keep the schema as supporting detail. Also explain or remove the unexplained L1–L4 labels.

2. **Make the pattern observations precede the design conclusions.** Slide 7, **“Three recurring patterns suggest knowledge synthesis,”** names a solution direction before showing why these repetitions imply it. Slide 14, **“Recognizing two patterns: content role × reading condition,”** already presents the classification the system will use. Add one observed pair to each: two papers sharing counts but changing content; two PDFs serving different roles or needing different readers. Then state the reusable rule. Existing examples on slides 8–9 can supply this without adding a new section.

3. **Explain exactly what a flagged candidate permits.** In slide 15, **“History changed the design: preserve rows, bound reading, expose gaps,”** I cannot tell what “8 → 40” counts. “Candidate,” “flags continue” and “structural readiness” leave the consequence uncertain. Slide 17, **“Worked example: Chemistry files become a flagged candidate,”** clearly preserves Q08 as unknown, but I still cannot tell whether generation may proceed. Label the historical numbers and add one explicit decision to the Q08 example: what may happen next, what remains provisional, and what blocks proceeding.

4. **Translate the experiment labels into the decision being tested.** Across slide 37, **“One-shot format success still needed verification,”** slide 38, **“Repair the responsible stage, then re-check,”** and slide 41, **“Select a configuration within fair boundaries,”** L0/L1, v1/v2, Sequence/Parallel and Suite A/B make me repeatedly reconstruct the comparison. Define L0/L1 in words beside the chart. State the changed behavior beside v1/v2. Explain what “53/66 fixed” counts. Retain the caveats, but lead with the supported conclusion: the selected configuration reached 65/66 in a small test, still missed an error, and has no fair cross-model winner.

5. **Finish the promised reasoning loop with one teacher action.** Slide 46, **“Study scenarios before patching individual phrases,”** promises to place decisions on the whole problem tree and close the improvement loop; slide 47 is already **“Thank you.”** Add a brief closing synthesis to slide 46 using the existing workflow: preserve requirements → plan → independently check → review the current version. State the remaining limitation in one sentence. In slide 43, **“Changing a question retires its old verification,”** also align the Q5 example with the Q1 screenshot, or omit that screenshot: its explicitly unrelated content makes the version lesson harder to follow.
