# ASTRA verified benchmark table

Date: 2026-12-01. Status: complete for available local evidence. **Verification here means a pinned source and checked transcription/arithmetic. Academic labels and runtime measurements were not independently reproduced.** No new model calls, tests or fetches were made. See `pipeline-claim-audit.md` for the claim ledger, source register and scheduling caveat.

## 1. Main source and measurement units

ASTRA commit `e1d7af28c484116124a9e56282f30056df086212`, path `docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md`, blob `f153b81fae32b5daa46c66fe00ab0fcd17b49271`, dated 29 November 2026. Line numbers below refer to that immutable file. Runtime named for v2: `3cd28cd9bfcc3d5ab4294601ddc1ad041038c7b4`.

Each configuration comprises seeds 101/202/303 and three controlled antiderivative/integral papers. Each paper has 22 top-level questions: 12 MCQ + four true/false groups + six short answers. Thus the reported correctness denominator is 66 per configuration, not 66 independent paper runs, 102 answer units or >1,000 questions. No real RAG or visual track is included (:3–5,103).

“Wrong flagged” counts reported wrong items that received a warning. “FP” means reported correct items flagged, a false positive. Baseline has no independent Solver; its detector statistics are not applicable. Timing is mean wall-clock elapsed seconds per paper through Tectonic PDF compilation, excluding preparation/grading/code changes (:91). The report does not define the ± notation; it must not be relabeled a confidence interval.

## 2. Historical v1 results — report-supported, raw receipts unavailable

All rows below report 3/3 Format + PDF. Haiku names are the report's historical model labels, not separately verified vendor identities. Original full raw receipts are referenced at a Windows path outside Git (:105).

| Model | Configuration | Reported correct / 66 | Accuracy | Wrong flagged | FP | Mean seconds / paper | Mean reported tokens / paper | Report lines |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Haiku 4.5 | One-shot baseline | 48 | 72.7% | N/A | N/A | 81.3 ± 18.1 | 13,466 ± 3,422 | 76 |
| Haiku 5.5 | One-shot baseline | 50 | 75.8% | N/A | N/A | 93.3 ± 17.9 | 9,792 ± 228 | 77 |
| Haiku 4.5 | Sequence L0 | 53 | 80.3% | 11/13 (84.6%) | 2 | 183.5 ± 14.8 | 66,099 ± 1,183 | 78 |
| Haiku 5.5 | Sequence L0 | 58 | 87.9% | 7/8 (87.5%) | 9 | 193.1 ± 16.1 | 70,540 ± 1,770 | 79 |
| Haiku 4.5 | Parallel L0 | 52 | 78.8% | 13/14 (92.9%) | 9 | 100.5 ± 19.8 | 67,084 ± 6,073 | 80 |
| Haiku 5.5 | Parallel L0 | 54 | 81.8% | 11/12 (91.7%) | 5 | 114.4 ± 24.0 | 69,444 ± 2,233 | 81 |
| Haiku 4.5 | Sequence + old loop v1 | 41 | 62.1% | 25/25 (100%) | 18 | 233.7 ± 12.5 | 72,898 ± 5,963 | 82 |
| Haiku 5.5 | Sequence + old loop v1 | 52 | 78.8% | 12/14 (85.7%) | 19 | 237.9 ± 24.1 | 71,496 ± 9,478 | 83 |
| Haiku 4.5 | Parallel + old loop v1 | 48 | 72.7% | 16/18 (88.9%) | 8 | 176.2 ± 5.2 | 71,707 ± 10,363 | 84 |
| Haiku 5.5 | Parallel + old loop v1 | 46 | 69.7% | 17/20 (85.0%) | 18 | 149.8 ± 6.2 | 75,231 ± 3,784 | 85 |

The source describes old loop v1 as another blind solve with warning union (:36). Its reported decline must not be attributed to random feedback or generic self-refinement; no matching generic/random experiment was found. Full per-run mapping and label provenance are not supplied by this table.

## 3. Optimized v2 results — report-supported, raw receipts unavailable

Reported model identifier: `nghi/claude-haiku-5.5`. All four pipeline rows report completed 3/3 Format + PDF. L0 is the state before the content-repair pass; L1 is after at most one targeted content-repair pass. Schema retries are a separate mechanism. Both seed-101 paper runs resumed checkpoints; 202/303 ran fresh (:65–70,101).

| Configuration | Reported correct / 66 | Accuracy | Wrong flagged | FP | Mean seconds / paper | Mean reported tokens / paper | Report lines |
|---|---:|---:|---:|---:|---:|---:|---|
| Sequence L0 | 55 | 83.3% | 10/11 (90.9%) | 4 | 182.6 ± 11.9 | ≥126,372 | 54 |
| Parallel L0 | 63 | 95.5% | 2/3 (66.7%) | 1 | 148.4 ± 26.8 | 139,002 ± 12,973 | 55 |
| Sequence + targeted repair | 65 | 98.5% | 0/1 | 2 | 223.8 ± 38.7 | ≥144,887 | 56 |
| Parallel + targeted repair | 65 | 98.5% | 0/1 | 0 | 186.2 ± 28.1 | 161,344 ± 14,327 | 57 |

The historical 50/66 baseline belongs to its original checks. Under v2's stricter exact-numeric checks with `retries=0`, only one of three one-shot seeds passed: seed 101, 17/22 reported correct, 74.3 s, 12,049 tokens. Seeds 202 and 303 were rejected for numeric-contract defects (:59). The 17/22 is a completion-conditional result; do not relabel it 17/66 or silently exclude the failures when discussing reliability.

### Per-seed repair details

| Schedule | Seed | Completion condition | L0 correct / 22 | L1 correct / 22 | Reported improvement | Regressions | Final FP | Final seconds | Final reported tokens | Lines |
|---|---:|---|---:|---:|---|---:|---:|---:|---:|---|
| Sequence | 101 | Resumed checkpoint | 21 | 21 | None | 0 | 1 | 206.7 | ≥140,928 | 65 |
| Sequence | 202 | Fresh | 22 | 22 | None | 0 | 1 | 196.5 | 134,861 | 66 |
| Sequence | 303 | Fresh | 12 | 22 | +10, P1-1,3–8,10–12 | 0 | 0 | 268.1 | 158,871 | 67 |
| Parallel | 101 | Resumed checkpoint | 22 | 22 | No key gain; three Reviewer flags cleared | 0 | 0 | 203.3 | 144,896 | 68 |
| Parallel | 202 | Fresh | 21 | 22 | +1, P2-4 | 0 | 0 | 201.5 | 171,099 | 69 |
| Parallel | 303 | Fresh | 20 | 21 | +1, P1-3 | 0 | 0 | 153.7 | 168,038 | 70 |

Zero observed regressions across these six runs is bounded evidence. The remaining wrong items are Sequence seed 101 P1-1 (equivalent options 66/3 and 22) and Parallel seed 303 P1-11 (`wrong_numeric_key_or_nonunique_options`); both remain unflagged (:102,56–57). These source-reported content findings were not regraded here.

## 4. Checked derived comparisons and their limits

| Comparison | Checked arithmetic from report | Interpretation allowed |
|---|---|---|
| Historical Haiku 5.5 baseline → historical sequential L0 | 50→58/66; +8 items, +12.1 percentage points | Combined role/prompt/checking comparison; not a context-only effect. |
| Historical Haiku 5.5 sequential → parallel L0 | 193.1→114.4 s; 40.8% lower mean elapsed time | Historical configuration comparison; output correctness also differs (58 versus 54/66). |
| v2 sequential → parallel L0 | 182.6→148.4 s; 18.7% lower | Observed configuration comparison with different generated outputs. |
| v2 sequential → parallel after repair | 223.8→186.2 s; 37.6 s, 16.8% lower; about 1.20× inverse-time ratio | Both final rows report 65/66. This is whole-paper latency, not measured sustained throughput. |
| v2 targeted repair, sequential | 55→65/66; +10 items, +15.2 percentage points | Pre/post improvement at that v2 implementation, concentrated in seed 303. |
| v2 targeted repair, parallel | 63→65/66; +2 items, +3.0 percentage points | Pre/post improvement at that v2 implementation. |
| Historical baseline → v2 parallel final | 50→65/66; +22.7 percentage points; 93.3→186.2 s | Combined architecture/contracts/repair comparison. Roughly twice the elapsed time of the historical one-shot condition; not a pure scheduling or model effect. |

Timing caution: source `3cd28cd` serializes Composer admission at concurrency one, while section Solver work can already overlap. Sequential mode alone also passes previous stems to later Composer calls (`thpt/orchestrator.py:375–469`, especially :421–422). A strictly serial teaching diagram is a conceptual starting point, not the literal measured sequential trace.

Boundary discrepancy to retain in notes: subtracting the rounded v2 table means gives **41.2 s** sequential and **37.8 s** parallel added end-to-end time for repair. The report separately states +40.3/+36.8 s as marginal repair time (:41). These are not identical quantities; the raw stage receipts needed to reconcile their clock boundaries are unavailable. Prefer table means and the checked 16.8% comparison. Preserve all ≥ token lower bounds; neither a complete token total nor a cash cost can be inferred from them.

## 5. Separate supplied one-versus-two-Solver pilot — qualified

Source: supplied `ASTRA_Final_Classroom_EN.pptx`, SHA-256 `ca8779a3c419d2cca00b118b5f2346376210648621b59bbbc94aa441c058f223`, slide/notes 21; the local extracted Markdown files are under `../ASTRA-CT-revision-inputs/`. **No primary pilot run ledger, code version or model identity was located.** These are slide-reported values, not values verified against raw results.

| Pilot measure | One Solver | Two Solvers | Unit / condition |
|---|---:|---:|---|
| Completed fixture pairs | 6 | 6 | Six complete text-only pairs out of ten attempts. |
| Injected wrong keys flagged | 24/24 | 24/24 | The notes say 24 distinct items were tested with both correct and injected wrong keys. This is not 48 distinct generated questions. |
| Correct keys falsely flagged | 0/24 | 0/24 | Literal key-comparison scoring on those fixtures. |
| Provider calls | 6 | 12 | Reported completed-pair count; all-attempt totals not established. |
| Reported tokens | 7,371 | 14,793 | Coverage of failed/incomplete attempts not established. |
| Mean Solver-stage time | 10.27 s | 14.62 s | Paired-stage wall time, not whole-exam/PDF latency. |

Notes 21 say both arms reuse the first blind response; the second arm adds one parallel blind call. The second Solver detected zero additional injected-key errors in this completed subset. General generated questions, ambiguity, diagram-dependent items, teacher acceptance, conditional confidence and failure-inclusive utility require different evidence. The pilot is neither the old-loop experiment nor a context × model 2×2.

## 6. Claims that remain unverified or not found

| Proposed claim / row family | Local evidence status | Presentation treatment |
|---|---|---|
| Same/different verification context × same/different base model | No four-cell result found. A separately planned “Hero 2×2” varies other factors and records replay preparation. | No measured table cells or claim that context dominates. Define answer leakage explicitly if describing a future design. |
| Approximately 10% Composer error rate | Assertion located at `VERBATIM-USER-INPUTS.md:715`; no labeled numerator/denominator or corresponding receipt found. | Explicitly unverified user observation; no calibrated error probability. |
| Evaluated generation batch size 30 | A 30-question example is located at `VERBATIM-USER-INPUTS.md:719–723`; no matching measured batch record found. | Label it an example; do not describe it as the condition of the 22-question benchmark. |
| More than 1,000 generated questions underpinning that error rate | Claim requested in `BRIEF.md`; no matching inventory or team receipt located. | No measured sample-size claim. The main ASTRA report has three 22-question papers per configuration. |
| Small-model Composer sufficient for single-item authoring | No controlled matched single-item experiment found. | Design hypothesis, not a demonstrated capability guarantee. |
| Composer–Solver agreement implies ~98% correctness | No conditional-accuracy table found. | No numeric confidence claim. |
| Opus 5.5 medium baseline / Suite A / alert-only loop | Only user-supplied rows located; Suite A fixes Composer drafts and is post-Composer, and sequential L1 has only two completed drafts after a reported timeout. | Keep unverified and separate; no apples-to-apples cost/latency superiority claim over whole-exam Haiku or v2. |
| Random/generic-refinement benchmark | No matching strategy/run found. | Do not relabel the recorded extra-Solver/union experiment. |
| Sustained throughput | No load/queue/steady-state study found. | Conceptual scheduling illustration only; no papers/hour claim. |

The main report references three raw receipt locations on `D:\ASTRA-benchmarks\...` outside Git (:104–107). Those files and a matching committed raw generation-results ledger were not available locally. Pinned reports are stronger than unsourced slide figures, but synthetic replay fixtures and planned protocols must not be upgraded into live empirical evidence.

All generation results above come from the identified ASTRA report or the explicitly qualified supplied ASTRA deck. No historical result from another project or a framework analogy is used as ASTRA generation evidence. Follow root-owned `PUBLIC-CLAIM-CHECK.md` when discussing Self-Refine: structured same-model feedback, generic/random prompting and ASTRA's old extra-Solver/union loop are three distinct mechanisms.
