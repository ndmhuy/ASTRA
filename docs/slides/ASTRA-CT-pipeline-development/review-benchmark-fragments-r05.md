# Independent benchmark and claim review — R05 fragments

**Decision: CHANGES REQUIRED.** The displayed benchmark values and chart workbooks match their identified sources. One confirmed implementation error and two material metric-label corrections remain. They can be resolved by source/wording corrections; no new benchmark is required.

Reviewed 1 December 2026: all six evaluation slides, all eleven pipeline slides, their actual PPTX speaker notes, all three chart caches and embedded workbooks, the supplied DOCX/text, and relevant pinned ASTRA source. This reviewer authored neither fragment nor the benchmark measurements. Author-written audit notes were treated as leads and checked against the underlying files. Only this review file was written.

## Reviewed versions and evidence boundary

| Source | Identity |
| --- | --- |
| `evaluation-fragment.pptx` | SHA-256 `81c616ebe6418bd16e8104d8bcbe2c3bbc8b8758b1e49d837eb4d2b30182fa2f` |
| `pipeline-fragment.pptx` | SHA-256 `63fd19ce112a905c159b6413991a59e79ffbd1604cb90883d5ba45d065838295` |
| Supplied benchmark DOCX | SHA-256 `dcef4b5dc0e4ef365f4f7b185a82f9a9cb0a215307fe9d6e8c6884cfbb38926b`; original DOCX scope paragraphs and seven tables read directly |
| `benchmark-supplied-docx.txt` (D0) | SHA-256 `5e586a5d5b3de1bcfdd04328365cb2032e0d91c95434386d7cc374227ecdc216` |
| Pinned measurement report (R1) | ASTRA `e1d7af28c484116124a9e56282f30056df086212:docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md`; blob `f153b81fae32b5daa46c66fe00ab0fcd17b49271` |
| Reported v2 runtime (S2) | ASTRA `3cd28cd9bfcc3d5ab4294601ddc1ad041038c7b4` |
| Separately described core | ASTRA `dda66661fcc8cde37c85e7d55d8857ecb8cc9764`; core views checked separately from S2 |

The Windows generation/scoring receipts were unavailable. The Opus report named in D0, `ASTRA-benchmark-5-cau-hinh-opus55.md`, was not found in the bounded local ASTRA/Downloads file search or reachable Git object paths. Opus figures therefore remain supplied-report evidence. No application, provider, new benchmark, independent academic regrading, or slide renderer was run. Package inspection establishes text/data consistency, not rendered readability or complete visual acceptance.

## Corrections required before evidence closure

### R05-B01 — High: the Math Composer does not receive the collected earlier stems

**Locations:** evaluation E5 visible caption “earlier-stem context also differs” and its notes/source ledger; pipeline P5/P6 notes “serial admission may additionally pass previous stems”; pipeline P10 notes “Sequential mode also appends earlier stems for later Composer calls”. The same claim is repeated in the supporting benchmark table/audit.

**Confirmed error:** at S2, the base Math `Orchestrator.composer_data` accepts `previous_stems` but returns `composer.data(request, part, reference, feedback)` without it. `ComposerAgent.data` does not include that field. The collection at orchestrator lines 421–422 is not evidence of transport into a model call. The override that adds `previous_stems` belongs to `SubjectOrchestrator`, a different path. The current E5 caption invents a Math context difference and uses it to qualify the experiment.

**Direct evidence:** S2 `src/exam_baseline/thpt/orchestrator.py:161–162`, `:397–424`; `thpt/agents.py:264–289`; contrast `thpt/subject_workflow.py:210–225`.

**Exact E5 visible replacement:**

> Sequence already overlaps downstream work; Composer concurrency changes from 1 to 3.

**Exact shared note replacement:**

> In this pinned Math path, earlier stems are collected but are not forwarded in the Composer payload. The measured comparison changes Composer concurrency; both settings can overlap a completed section’s visual/solve work with later composition. The fully serial teaching schedule is not the measured Sequence trace.

Remove the false transport/context claim from P5/P6, P10, E5 and their supporting audit/table. Keep the valid warnings about generated-output differences, three-paper sample size, checkpoint recovery and the lack of a strict-serial-versus-overlap or sustained-throughput experiment. This finding does not establish a pure causal latency effect.

**Status:** unresolved in the reviewed PPTX hashes.

### R05-B02 — Medium: “53/66 fixed” can present a frozen-input property as an Opus repair result

**Location:** evaluation E6 visible Opus card: “53/66 fixed · 84.1 s”.

D0 says Suite A reuses frozen drafts D1–D3 with 53 originally correct keys and 13 wrong items. The inspected notes explain this accurately, but the visible word “fixed” can mean 53 repaired items. That would turn an input property into an output-quality claim, precisely where the slide is discussing a model/configuration decision.

**Evidence:** D0 Measurement Scope, line 5; table 5 / Opus Parallel L0, line 83; the matching original DOCX rows. The separately named Opus primary report remains unavailable.

**Exact replacement for that card’s measurement lines:**

> Frozen inputs: 53/66 keys reported correct
> Verification stage: 84.1 s; 69,946 tokens
> Composer excluded; supplied report only

Keep the existing “no matched Opus v2 arm” limitation. Do not turn the number into a count of questions repaired by Opus, or evidence that Opus generated papers at 80.3% accuracy in this arm.

**Status:** unresolved in the reviewed PPTX hash; the longer notes already contain the right explanation.

### R05-B03 — Medium: identify the correctness count without supplying an unverified grading rubric

**Locations:** evaluation E2/E3 chart headings “Reported correct answers”; reported-correct comparisons in E4/E6; pipeline P2/P9 benchmark notes.

R1 supplies a denominator of three papers × 22 top-level questions = 66 per configuration and labels the count “correct”. It does not provide a full academic-scoring rubric, identify the labeler, or establish whether a P2 item required all four statements correct for this particular count. “No independent regrading” is accurate, but does not tell a reader that those definitions are unavailable. Internal all-four Composer/Solver agreement is a separate code metric and cannot supply the missing gold-scoring rule. The supplied DOCX’s answer-key criterion does not authenticate that scoring protocol.

**Evidence:** R1 §§3.1–3.3 and the external receipt paths in §5; S2 `thpt/orchestrator.py:90–146` defines answer agreement, not the independent correctness labels used in R1.

**Exact E2/E3 chart-heading replacement:**

> Questions labelled correct in the report — out of 66

**Exact common note to add to the reported-accuracy slides:**

> Correctness labels are retained from the report. The primary grading rubric, labeler and P2 all-four scoring rule were unavailable; we do not infer them from Composer–Solver agreement. Each P2 group is one top-level question in the 66-item denominator.

Retain 65/66 as a reported result and the ≥95% criterion as a project target. Neither must be upgraded into independently verified expert accuracy, nor relabeled as a Solver-agreement rate.

**Status:** source status is disclosed, but this specific metric qualification is missing in the reviewed notes.

## Independent numerical and comparison checks

| Fragment / decision | Check | Result and permissible interpretation |
| --- | --- | --- |
| P2 / E2, whole-paper one-shot versus roles | Historical Haiku 5.5: 50/66 versus 58/66; 3/3 format/PDF in both; 7/8 wrong items flagged, FP 9 for Sequence L0; 93.3 versus 193.1 s | Matches R1 §3.3, rows 77/79. Baseline detector values are correctly N/A. Role, prompt and checking changes are combined; the slides do not isolate context as the cause. |
| E3, old versus targeted loop | Historical Seq 58→52, Par 54→46; v2 Seq 55→65, Par 63→65; every configuration has 66 items | Native chart cache, embedded workbook, notes and R1 rows match. Historical and v2 contracts differ. Generic prompting is not the recorded old loop. |
| E3, repairs / FP | +10 and +2 total +12 over six paper runs; reported regressions 0; FP v1 9→19 and 5→18, v2 4→2 and 1→0 | Correct arithmetic and attribution as reported observations. No universal regression guarantee is claimed. |
| E4, final parallel detector outcomes | 65 correct + 1 wrong = 66; FP 0/65 correct; remaining wrong unflagged 1/1 | Correctly derived from R1 §3.1 row 57. Zero FP is not zero errors or perfect detection. The sequential final row has FP 2. |
| E5, latency | 223.8→186.2 s; reduction 16.8007%, rounded 16.8%; both final configurations report 65/66 | Values match native chart/workbook and R1. Through-PDF elapsed time, not sustained throughput. Notes retain recovery of one run 101 per schedule. Apply B01 to the false context caveat. |
| E6, Haiku resources | 161,344 reported tokens per paper and 186.2 s; resumed run disclosed | Matches R1 row 57. Tokens are resources, not a paid invoice; sequential token totals retain their ≥ lower bound in supporting material. |
| E6, Opus resources | 84.1 s and 69,946 tokens post-Composer; 53/66 fixed original-key correctness | Matches original supplied DOCX table 5. The boundary and supplied-only status are visible. Apply B02 to the ambiguous score label. |
| Supplied Opus baseline / old loop | Baseline: 1/3 passes, 18/22 only on the passing paper; Seq L1: two completed drafts, 39/44 after the reported timeout | Correctly qualified in E6 notes. No 66-item denominator is silently assigned to the completion-conditional score. |
| Model/effort/cash-cost choice | Opus has no matched v2 arm; its timings omit Composer while Haiku includes generation/PDF; no complete priced-usage ledger | The fragment correctly rejects a universal model winner, a controlled effort winner, “Opus unnecessary”, or a cash-cost winner. Keeping a measured candidate is an explicitly bounded configuration decision. |
| Supplied cross-model percentages | The displayed Opus Seq L0 pair 137.9 s / 68,455 tokens is numerically below Haiku 193.1 s / 70,540 tokens, but covers less work | Correctly rejects the supplied blanket “33–52% more tokens / 11–39% slower” conclusion. Different boundaries also prevent inferring the opposite winner. |

All three native chart caches agree with their embedded workbook values. Value axes include zero. This confirms the stored numbers, not label placement or final rendered legibility. The meaning of the report’s ± is left unspecified; it is not presented as a confidence interval.

## Required conceptual separations — passed, subject to B01–B03

- **Generic feedback versus structured self-feedback:** P3 labels generic reprompting as an illustrative alternative without an ASTRA experiment. It does not attach v1’s losses to that proposal. Structured Self-Refine is explicitly separate.
- **Context and model diversity:** no invented same/different-context × same/different-model 2×2, context-dominates-model conclusion, 1,000+ sample claim, batch-30 error rate or small-Composer sufficiency result appears as measured evidence. Distinct calls/roles do not guarantee independent errors.
- **Blind Solver:** P7’s constructed whitelist matches S2 `rendering.py:102–106`; drawing data is separate. Private keys/solutions are withheld, necessary student information is retained, and the final printed PDF is not claimed as its input. Solver-only repair’s own earlier output is disclosed in notes.
- **Reviewer and attribution:** P9 accurately gives the THPT Reviewer Writer keys/solutions plus Solver results and source/requirements context. Mismatch does not prove Writer fault. Explicit Composer attribution selects Writer repair; other targeted discrepancies go to Solver, including unknown attribution. The one-Reviewer-call limit and continued human review are stated. Core views are separately identified rather than mixed into this route.
- **Scheduling:** P10’s fully serial loop and P11’s equal-slot overlap are explicitly teaching illustrations. Required visuals precede the corresponding solve, intact shared-stimulus units are preserved, and whole-paper review follows the merge barrier. No nine-to-five-slot ratio is sold as measured ASTRA speedup; latency is distinguished from steady-state throughput. B01 corrects which context fields are actually passed.
- **Examples:** the 2+3 packet and x²=9 omitted-condition case are labelled constructed. Both 3 and −3 satisfy the printed equation; notes require checking all legitimate printed instructions before diagnosing a missing condition. The example does not claim guaranteed detection.
- **Language and provenance:** inspected slide text and notes are English. Source snapshots and study boundaries are present; no unrelated product-history evidence is used as ASTRA generation results.

## Public-source boundaries checked

The bounded literature/analogy use is appropriate: Self-Refine uses structured same-model feedback; Anthropic’s evaluator-optimizer example likewise permits the same model with distinct calls/prompts; CriticGPT is a specialized critic rather than a blanket different-family rule. Cambridge/OCR describe formal paper production and a candidate-perspective solve. None supplies an ASTRA accuracy result or a universal convention. The CPU fetch/decode/execute analogy supports overlap across different work units, not a measured software throughput result.

Primary sources checked correspond to `public-primary-sources.json` P01, P03–P07: arXiv `2303.17651`; Anthropic *Building effective agents*; OpenAI *Finding GPT-4’s mistakes with GPT-4*; Cambridge International paper-production transcript; OCR *Scrutineer* guide; ARM7 technical reference material on the three-stage pipeline (the ARM support endpoint was access-denied, while the official Keil-hosted manual was discoverable). This is a check of the narrow cited claims, not a systematic literature review. Keep the current qualifications rather than importing published results into the benchmark charts.

## Closure condition

Correct B01 in the actual PPTX text/notes and supporting source summaries; clarify the E6 frozen-input score (B02); add the missing correctness-label definition boundary (B03). Recheck those localized changes against the final fragment hashes. No new inference, experiment, implementation or global redesign is needed for this review’s closure.
