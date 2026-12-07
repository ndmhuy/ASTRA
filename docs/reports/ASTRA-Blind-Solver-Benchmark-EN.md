# ASTRA benchmark — one vs. two blind solvers

**Date:** 2026-11-30. **Audience:** ASTRA team and course reviewers.

This paired pilot measures whether a second blind solver improves detection of injected answer-key errors on ASTRA's synthetic text-only mathematics fixtures.

## Method

- Used the local ASTRA SolverAgent, its production prompt and validation, and the MAS Worker. Requested model: gemini-3.1-flash-lite. Reported model: gemini-3.1-flash-lite.
- Used the committed Composer and archived Solver fixture keys where both references agreed. Projected only student-facing fields and used a text-only handoff without rendered LaTeX. Each question was scored once with its intended key and once with an injected incorrect key. Both conditions reused the same blind outputs.
- Both arms reuse the first request. The two-solver arm makes a second request with identical inputs in parallel. A question is flagged when a solver returns no answer or disagrees with the tested key under literal string comparison. The two-solver arm flags if either solver does. One schema correction per solver was allowed.
- Quality metrics use exams with two valid response books. Resource rows use the same successful pairs. Timings cover the solver stage in a paired concurrent run; single-arm latency may differ when run alone.

## Results

| Exam | Solver 1 status | Solver 2 status | Solver 1 seconds | Solver 2 seconds |
|---|---|---|---:|---:|
| text_01 | ok | ok | 3.77 | 3.57 |
| text_02 | provider_unavailable | provider_unavailable | 30.20 | 10.55 |
| text_03 | ok | ok | 1.50 | 2.33 |
| text_04 | ok | provider_unavailable | 1.24 | 28.63 |
| text_05 | ok | provider_unavailable | 2.86 | 20.82 |
| text_06 | ok | ok | 1.54 | 26.75 |
| text_07 | ok | ok | 17.60 | 2.25 |
| text_08 | provider_timeout | provider_unavailable | 50.01 | 44.34 |
| text_09 | ok | ok | 2.14 | 2.13 |
| text_10 | ok | ok | 35.10 | 1.29 |

Scored 24 distinct questions on 6 complete exam pairs. Correct and corrupted keys are two scoring conditions on the same questions.

| Metric | One solver | Two solvers |
|---|---:|---:|
| Injected wrong keys flagged | 24/24 (100.0%) | 24/24 (100.0%) |
| Valid keys falsely flagged | 0/24 (0.0%) | 0/24 (0.0%) |
| Provider calls on paired exams | 6 | 12 |
| Total reported input + output tokens | 7371 | 14793 |
| Mean solver-stage wall time | 10.27 s | 14.62 s |

## Decision

Adding the second solver flagged 0 additional injected errors and 0 additional valid keys. The observed results support one solver as the default for this fixture set.

The fixture set repeats a small set of problem patterns and covers injected key mismatches. Establishing equivalence for generated THPT exams would require representative defect labels, including ambiguous questions, equivalent numeric answers and drawing-dependent defects. This pilot measures solver-stage usage and latency. Reviewer, repair, PDF, and billing were outside this measurement.

## Paired observations

| Exam | Item | Fixture key | Injected key | Solver 1 | Solver 2 |
|---|---|---|---|---|---|
| text_01 | q1 | A | B | A | A |
| text_01 | q2 | 3 | 4 | 3 | 3 |
| text_01 | q3 | B | A | B | B |
| text_01 | q4 | 18 | 19 | 18 | 18 |
| text_03 | q1 | A | B | A | A |
| text_03 | q2 | 5 | 6 | 5 | 5 |
| text_03 | q3 | B | A | B | B |
| text_03 | q4 | 40 | 41 | 40 | 40 |
| text_06 | q1 | A | B | A | A |
| text_06 | q2 | 8 | 9 | 8 | 8 |
| text_06 | q3 | B | A | B | B |
| text_06 | q4 | 88 | 89 | 88 | 88 |
| text_07 | q1 | A | B | A | A |
| text_07 | q2 | 9 | 10 | 9 | 9 |
| text_07 | q3 | B | A | B | B |
| text_07 | q4 | 108 | 109 | 108 | 108 |
| text_09 | q1 | A | B | A | A |
| text_09 | q2 | 11 | 12 | 11 | 11 |
| text_09 | q3 | B | A | B | B |
| text_09 | q4 | 154 | 155 | 154 | 154 |
| text_10 | q1 | A | B | A | A |
| text_10 | q2 | 12 | 13 | 12 | 12 |
| text_10 | q3 | B | A | B | B |
| text_10 | q4 | 180 | 181 | 180 | 180 |

Fixture source: `ASTRA-pdf-qa/examples/pipeline/text_*/{composer_01,solver_01}.json`. The supplied CDN report could not be opened, so this report uses a standalone layout.
