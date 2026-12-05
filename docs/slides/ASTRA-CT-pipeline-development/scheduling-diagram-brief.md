# ASTRA — Scheduling diagram brief

The narrative's P1–P10 are available in [pipeline-story-en.md](pipeline-story-en.md). P8 defines the sequential reference, P9 explains overlap, and P10 carries the measured configuration comparison. This owned file specifies their diagrams; root integrates the editable shapes/charts into the working PPTX.

## Invariants for the scheduling drawing

- Keep each section or shared-stimulus question group intact as one work unit. Independent work units can overlap; dependent stages of the same unit retain their order.
- Show **Draft → required visuals and structural validation → Blind solve** as dependencies for each unit. Units without required visuals skip the visual work explicitly; the solver never starts before its required student-visible content is available. In the pinned THPT runtime, **Reviewer follows the gather/merge of all sections**, not each section independently.
- Show one exam-level completion boundary after the participating units have completed their required checks; teacher review/approval and export remain downstream. Scheduling does not certify content correctness.
- Use an explicitly illustrative equal-duration schedule to explain the mechanism. Do not label diagram cells with measured seconds, claim sustained throughput from a three-paper timing benchmark, or promise linear speedup.
- Public analogy: different instructions may occupy different CPU pipeline stages concurrently. Transfer that dependency-preserving overlap idea, not a literal CPU architecture or a claim that all stages of one question run at once. P07 in [primary sources](public-primary-sources.json).

## P8 — Dependency reference, before scheduling

Use the Mermaid source in P8. A left-to-right sequence shows plan → intact unit → Composer/structural checks → required visual/handoff checks → blind solve/coverage checks. A small loop asks whether all intact units have been processed. After the loop, merge/cross-check → Reviewer once → bounded targeted repair/affected checks if flagged → teacher review. Processing may return unresolved findings; it does not mean every answer is correct. For readability, only the unit-selection loop returns left; repair is a bounded sub-box, not an infinite arrow back through the whole pipeline.

Visible caption: **Conceptual sequential reference; not a measured execution trace.** An absent visual is skipped only when the item needs none. Preserve the mathematical/source content needed by a shared-stimulus group.

## P9 — Exact native-shape occupancy

### Canvas and reusable locator

Use the working deck's existing 16:9 geometry, fonts and palette. Positions below are percentages of the slide, so they scale with that geometry:

- Title: x=5%, y=3%; connecting description x=5%, y=10%, width=90%.
- Locator strip: y=17%, height=6%. Reuse P1's four workflow positions; only inside Create Exam show Planner/Knowledge Retrieval → Generation/Verification. Highlight the latter. Keep the shared ExamModel and spanning Wrapper labels compact.
- Left schedule labels: x=5–23%. Slot grid begins x=25%; slot width=7%; nine slots extend to x=88%.
- Upper panel unit tracks: y=32%, 39%, 46%; lower panel tracks: y=64%, 71%, 78%. Each stage shape is 6% high, with a 1% gap between tracks.
- Upper panel heading at y=26%: **Fully serial reference (conceptual)**. Lower heading at y=57%: **Dependency-preserving overlap (illustrative)**.
- Footer dependency strip at y=86%, width=90%: **Merge → whole-paper Review → bounded repair/checks if needed → teacher review**. The takeaway is below, in the deck's existing footer style. If the working template reserves more footer space, move both panels up while retaining the exact occupancy and labels.

### Labels and colour

Three stable colours identify **Unit A**, **Unit B**, **Unit C** across both panels. Use one restrained blue/green/orange palette with sufficient text contrast; colour denotes identity, not correctness. Each block contains a stage letter:

- **D:** Draft, including its structural check.
- **V:** Required visual content and handoff validation.
- **S:** Blind solve and coverage check.

Print this legend once. Each row is an intact independent section or shared-stimulus group. Assume every illustrated unit requires V. Do not make each individual question a separate row when it depends on a common passage or diagram.

### Exact occupied slots

This table is the drawing recipe, not an on-slide data table:

| Panel | Unit | D slot | V slot | S slot |
| --- | --- | ---: | ---: | ---: |
| Fully serial reference | A | 1 | 2 | 3 |
| Fully serial reference | B | 4 | 5 | 6 |
| Fully serial reference | C | 7 | 8 | 9 |
| Illustrative overlap | A | 1 | 2 | 3 |
| Illustrative overlap | B | 2 | 3 | 4 |
| Illustrative overlap | C | 3 | 4 | 5 |

Set each block's left edge to `25% + (slot−1)×7%`. Use thin row arrows D→V→S and a completion bracket after the last S in each panel. The overlap panel leaves slots 6–9 empty; its visible caption reads **Equal-duration slots explain overlap; these are not seconds or measured ASTRA traces.** Do not write a measured speedup percentage on this schedule.

### What the drawing may and may not imply

At slot 3 in the lower panel, A is solving, B is preparing its required visual and C is drafting. Different units occupy different stages. No unit solves before its own D and V complete. This ideal example assumes enough stage resources; real concurrency caps and unequal durations change the shape.

The fully serial panel is a teaching reference. ASTRA's measured **Sequence** mode already permits a completed section's visual/Solver work to overlap another section's Composer when Composer concurrency is one. Do **not** rename the upper panel “ASTRA Sequential” or the lower panel “ASTRA Parallel.” Only the separate P10 chart carries those measured configuration names.

CPU analogy footer for notes: ARM's documented instruction pipeline overlaps stages for different instructions. We borrow that idea, not a literal mapping to processor hardware or a guarantee about sustained exam throughput. P07 in [primary sources](public-primary-sources.json).

## P10 — Measured timing chart, kept separate

Prefer an editable native horizontal bar chart. Store numeric seconds **223.8** and **186.2**, with category labels **Sequential + targeted repair** and **Parallel + targeted repair**. Horizontal numeric axis starts at zero, labelled **Mean seconds per paper, through PDF**. Use the deck's existing single accent colour and direct value labels; remove redundant legend and heavy outer frame. Display **65/66 reported correct** alongside each bar as a separate text label, not an extra numerical series on the seconds axis.

Callout: **37.6 s / 16.8% lower mean elapsed time**. Caption: **Three calculus papers per configuration; both retained one wrong, unflagged item. Reported configuration comparison, not a scheduling-only ablation.** Do not infer uncertainty error bars from the report's undefined ± notation. If native chart creation is unavailable in the root's slide tooling, retain the precise two-row numeric comparison with these same labels; never substitute fabricated per-stage timings.

## Source bindings and edit checks

- ASTRA runtime `3cd28cd9bfcc3d5ab4294601ddc1ad041038c7b4`, `src/exam_baseline/thpt/orchestrator.py:375–498`: Composer semaphore, per-section D→V→S tasks, gather/merge barrier and whole-paper Reviewer. This is a pinned source reading, not a new trace.
- Only serial Composer admission passes prior stems to later Composer calls at this version; the timing comparison is therefore not an isolated switch in scheduling.
- Main report at commit `e1d7af28c484116124a9e56282f30056df086212`, blob `f153b81fae32b5daa46c66fe00ab0fcd17b49271`: final means 223.8/186.2 s and correctness 65/66. See [verified table](verified-benchmark-table.md), sections 3–4, for scope, checkpoint continuations and unavailable raw receipts.
- Before root publishes the drawing, inspect that shared groups remain intact, V precedes its dependent solve, Reviewer is behind the section barrier, conceptual slots are not presented as seconds, the measured chart begins at zero, and no papers/hour or universal speedup claim has appeared.
