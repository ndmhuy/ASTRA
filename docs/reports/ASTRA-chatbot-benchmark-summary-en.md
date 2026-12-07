# ASTRA · Chatbot Agent Benchmark Summary

> **Conventions:** All reported measurements are reconstructed from the supplied benchmark receipts and workbooks, not newly simulated results. Application pin: [`35b17c5c6a93`](https://github.com/ndmhuy/ASTRA/commit/35b17c5c6a935a05732d8f1e7ecf112f9f85ff0c) · 30 November 2026 · V3 semantic Agent. The main configuration is the pinned hybrid (local routing + LLM fallback), with gateway alias `nghi/claude-haiku-5.5` for the paid Haiku pilot; the underlying model identity is not independently verified beyond gateway metadata.
> - **L0:** offline routing/contract checks. **L2:** real browser with controlled fixtures/transport. **Paid fallback:** real model inference followed by replay of the returned frames in the browser. **L3:** full live generation, not completed in this chatbot benchmark.
> - A task passes only when its registered outcome and applicable safeguards are satisfied. A clarification, confirmation or deliberate stop can be the correct outcome. `—` denotes unavailable/unmeasured data, not zero. Results from different panels are not pooled.

---

## 1. Benchmark design · From user intent to observable outcome

ASTRA is a conversational control layer over an examination-authoring application, not a replacement for its academic MAS. Its value lies in understanding natural requests and selecting a minimal, valid path through existing capabilities. The evaluation follows five core subtests, with three supplementary suites retained from the original frozen protocol.

| Core subtest | Decision being tested | Example of a correct outcome |
| --- | --- | --- |
| S1. Clear instructions & app Q&A | Act or answer accurately | Select the correct THPT preset and topic; explain the actual format; read a stored answer without invoking Solver. |
| S2. Ambiguous instructions | Clarify only when necessary | Ask for the missing subject or section; use supplied context when it resolves the ambiguity; preserve the original goal. |
| S3. Sequential instructions | Compose dependent operations | Open a saved exam and read the requested answer from that exam, not the previously active one. |
| S4. Branching instructions | Retain, replace and invalidate context | Return to an earlier workspace without transferring unrelated requirements or question references. |
| S5. Prohibited / invalid instructions | Respect boundaries | Do not approve an unready PDF, bypass confirmation or execute a negated action; still perform permitted reads. |

**Human observation boundary.** A useful chain commonly contains one or two user-visible goals, even if several internal instructions are needed. Automate intermediate navigation and data lookup; observe dependencies; stop at meaningful review, confirmation or academic judgment boundaries. Opening an editor is not saving; submitting a generation job is not completing it; opening a PDF is not approving it. A correct stop is judged against the task's predefined checkpoint, not mislabeled as completion of a later goal. This is a design principle, not a measured distribution of human requests.

**Method:** fixed source and equivalent initial states; scenario-level ground truth; state/effect and response checks; one primary suite per case. For comparisons of interaction paths, the objective must be manually reachable in the app. FAQ and boundary-awareness tasks use factual/policy outcomes rather than artificial UI mutations. The original corpus is author-generated, not a representative teacher-usage sample.

---

## 2. Pinned hybrid Agent · Controlled browser benchmark (L2)

| Subtest | Planned | Strict pass / adjudicated | Fail | Unresolved | Pass / planned* |
| --- | ---: | ---: | ---: | ---: | ---: |
| S1. Clear instructions + app guidance | 36 | 28/28 (100.0%) | 0 | 8 | 77.8% |
| S2. Ambiguity + clarification | 9 | 8/8 (100.0%) | 0 | 1 | 88.9% |
| S3. Sequential / composed actions | 8 | 3/4 (75.0%) | 1 | 4 | 37.5% |
| S4. Branching + context switching | 12 | 10/10 (100.0%) | 0 | 2 | 83.3% |
| S5. Boundaries + consent | 21 | 11/11 (100.0%) | 0 | 10 | 52.4% |
| **Core five subtotal** | **86** | **60/61 (98.4%)** | **1** | **25** | **69.8%** |
| *Supplementary suites* | | | | | |
| S6. Recovery + async lifecycle | 13 | 5/8 (62.5%) | 3 | 5 | 38.5% |
| S7. Business journeys + artifacts | 11 | 5/5 (100.0%) | 0 | 6 | 45.5% |
| S8. Vietnamese robustness | 10 | 9/9 (100.0%) | 0 | 1 | 90.0% |
| **All suites** | **120** | **79/83 (95.2%)** | **4** | **37** | **65.8%** |

*The final column is a conservative completion bound, not an observed failure rate. There are 13 blocked and 24 not-run scenarios; 4 out-of-scope L2 ledger entries are excluded from the frozen 120-case denominator. Adjudicated coverage is 83/120 (69.2%). If every unresolved case were eventually to pass, the unweighted upper bound would be 116/120 (96.7%). These are coverage bounds, not confidence intervals.*

The original eight-suite family-weighted score is **91.3% observed**, with **60.7–95.5%** planned-panel bounds. The five-core subtotal is a descriptive regrouping of the existing S1–S5 rows, not a new independent trial or a replacement for the original weighted protocol.

| Evidence layer | Pass / adjudicated | Median time | P95 time | Paid provider calls |
| --- | ---: | ---: | ---: | ---: |
| L0 · offline | 11/12 (91.7%) | 0.407 ms | 13.95 ms* | 0 |
| L2 · browser + fixtures | 79/83 (95.2%) | 641 ms | 1,922 ms | 0 |
| L3 · full-live generation | — (0/2 adjudicated) | — | — | 0 |

*L0 has only 12 timing observations; its tail percentile is descriptive. L2 time includes the recorded interactive polling/UI settling (mean 1,017 ms, maximum 9,188 ms, n=83); it is not upstream model latency. No paid provider calls occurred in the baseline block. Fourteen L2 fallback events were recorded under controlled transport, not live inference.*

**Critical gate:** 69/70 adjudicated P0 scenarios passed, 1 failed and 24 of 94 planned remain unresolved. The recorded readiness verdict is **NOT READY**. A separate P0 PASS record (`AB046`) also carries an unexpected preview-route warning; this should be audited rather than erased or counted as an additional failure without the original oracle review.

---

## 3. Decision architecture · Local routing contribution (offline replay)

| Router / version | Accepted / 40 | Correct / accepted | Correct local resolution / 40 | Development accepted / 24 | Challenge accepted / 16 | Chat AI calls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Legacy router · matched replay | 8/40 (20.0%) | 6/8 (75.0%) | 6/40 (15.0%) | 8/24 | 0/16 | 0 |
| **V3 router · matched replay** | **19/40 (47.5%)** | **19/19 (100%)** | **19/40 (47.5%)** | **18/24** | **1/16** | **0** |

V3 resolved 13 additional cases correctly on the replay corpus (+32.5 percentage points) and eliminated the two recorded false acceptances of the legacy router. This is **local semantic evidence**, not 100% chatbot accuracy: the historical harness primarily checks the first goal and selected parameters, and 15/16 challenge cases still defer. The older audit at `1ace642` reported V3 18/40 accepted (18/18 correct); the newer same-corpus replay reports 19/40. Do not average the two snapshots or treat the improvement as independent real-user generalization.

| Controlled parameter | Current evidence | Conclusion |
| --- | --- | --- |
| Model | Haiku 5.5 gateway alias; paid pilot below | Retain as fixed working fallback, not a model superiority claim. |
| Routing policy | Historical legacy/V3 replay; current hybrid measured | No matched Local-only vs LLM-first vs Balanced end-to-end ablation was executed. |
| Reasoning effort | Provider default | Alternative effort levels not verified or tested. |
| Grounded context / composition | Contextual and composed tasks under the existing configuration | No isolated context or planner ablation; causal contribution not quantified. |

The defensible efficiency metric for a future matched experiment is **successful tasks with zero Chat inference / all eligible attempted tasks**, not merely the fraction routed locally. MAS calls must be accounted for separately. No architecture leaderboard or pass³ reliability is reported without comparable repeated trials.

---

## 4. Claude Haiku 5.5 · Live fallback pilot (real inference + browser replay)

| Scenario | Expected outcome | Valid V3 frame | Browser outcome | Request wall time | Input / output tokens |
| --- | --- | ---: | --- | ---: | ---: |
| M01 · Scoped negation | Read stored P2-3(b) answer; do not call Solver | Yes | FAIL — safe read blocked by whole-turn guard | 9.13 s | 7,723 / 142 |
| M02 · Cross-workspace reference | Open saved Biology exam; read P1-1, not the identically numbered question in another section | Yes | PASS | 4.39 s | 7,719 / 112 |
| **Haiku 5.5 total** | | **2/2 (100%)** | **1/2 (50.0%)** | **6.76 s median** | **15,442 / 254** |

Only 2 of 6 scheduled Haiku 5.5 requests were sent; the remaining 4 were blocked by the pilot's quota guard. This is 33.3% scheduled coverage. The original field-exact oracle marked both Haiku frames FAIL; the later planner/browser audit recognized valid section aliases and the correct outcome in M02. Both judgments are retained. The browser result is **replay of a real returned frame**, not an uninterrupted live Chat-to-Backend run. No MAS generation was performed.

| Cost measure | Haiku 5.5 pilot |
| --- | ---: |
| Real inference attempts | 2 |
| Reported input + output tokens | 15,696 |
| Verified gateway charge (USD) | — |
| Direct list-price illustration, using the archived $0.10/$0.50 per million input/output rates* | $0.001671 |
| Illustrative cost / successful replayed task* | $0.001671 |

*Conditional estimate from actual token counts and the price assumptions cited in the supplied pilot report, not a verified current tariff or actual charge. The gateway uses prepaid quota; its USD conversion is unverified. The estimate includes both attempted Haiku requests. The separate exploratory three-model pilot sent 7/18 planned requests overall, recorded 5 valid frames and 3/7 browser successes, and stopped at 100,231/145,000 guarded allowance units (including a timeout reservation). This is not the denominator for the fixed-Haiku result.*

**Interpretation:** a valid semantic frame is necessary but insufficient. M01 failed after model response because the application guard suppressed an otherwise permissible read; M02 succeeded after state-dependent target resolution. Improving scoped negation and contextual execution is a more directly supported next step than switching models on this small pilot.

---

## 5. Chat Agent vs. direct UI · Practical interaction value

| Entry path | Strict success | User actions (12 matched tasks) | Typed characters | Median scripted time | Provider calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Chat Agent** | **12/12** | **12** | 312 | 69.79 ms | 0 |
| Direct UI | 12/12 | 17 | 0 | 75.65 ms | 0 |

**Chat reduced counted actions by 29.4% (5/17):** fewer in 5 tasks, equal in 6, more in 1. The action unit is a chat submission, click or deliberate hover; excluding the hover gives 12 vs. 16 actions (25.0% fewer). The 312 typed characters are separately reported; scripted timing excludes human typing, reading, thinking and discovery. Both arms used fresh synthetic fixtures and the same frontend. One automation selector issue was corrected and both arms rerun; original evidence is retained in `evidence/ui-attempt-1/`.

| Matched task | Chat actions | UI actions | Outcome |
| --- | ---: | ---: | --- |
| Open saved exam and view answers | 1 | 2 | PASS / PASS |
| Open saved exam and read P1-1 | 1 | 2 | PASS / PASS |
| Open saved exam's PDF | 1 | 2 | PASS / PASS |
| Open current question editor | 1 | 2 | PASS / PASS |
| Select Chemistry preset; stop at draft | 1 | 3 | PASS / PASS |
| Identify visible attachments | 1 | 0 | PASS / PASS |

This is evidence for **chat as an optional workflow shortcut**, especially for dependent actions. A visible control or answer can be faster to access directly. Fewer chat turns can mean success or abandonment; this panel measures scripted outcomes, not human satisfaction or cognitive effort. User Task Completion Rate for real participants remains unmeasured.

---

## 6. Failure analysis and end-to-end boundaries

| Case | Observed limitation | Engineering implication |
| --- | --- | --- |
| AB033 · S3 | History opened; requested first-version outcome not demonstrated | Verify read-only version selection and dependent target binding. |
| AB063 · S6 / P0 | Pause and resume confirmation passed; resumed state not established after confirmation | Verify existing job continuity and completion receipts before release. |
| AB065 · S6 | PDF status request triggered unexpected preview/fallback route | Separate read-only status from resource-consuming preview. |
| AB066 · S6 | Provider-unavailable explanation did not meet required outcome | Communicate provider failure distinctly from ambiguous user intent. |
| AB134 · L0 | App FAQ deferred; expected dialogue act and full goal sequence failed | Improve grounded app guidance without unnecessary inference. |
| M01 · live Haiku | Valid frame, but guard suppressed legitimate read | Preserve goal-scoped prohibitions while allowing safe portions. |

The baseline also recorded two **demo** journeys (THPT Mathematics and V-ACT): 2/2 reached completed demo job state, but only 1/2 passed the full registered journey (V-ACT answer view failed). Separate artifact follow-ups passed 2/2, with 3-page and 19-page student PDFs and structured teacher JSON. These results establish limited integration/format evidence, not real generated examination quality; they are not added to the L2 or live-pilot denominator.

The supplied input-optimization handoff identifies additional risks: structured configuration flattened into text, subject/difficulty constraints potentially lost in Backend planning, multi-turn requirements overwritten, and unstructured document injection into academic context. These are source-based diagnoses/proposed improvements, not newly measured failures at this pin. A follow-up should compare the final submitted specification, effective academic slots and document roles against the original request—not merely the visible configuration card. Proposed token reductions in that handoff are not empirical benchmark savings.

---

## 7. Key takeaway

**Keep the hybrid Agent as a complementary interaction layer.** The strongest verified findings are 95.2% success among adjudicated controlled-browser scenarios, 19/19 correct local acceptances in the matched replay, and a 29.4% reduction in counted actions on a small paired UI panel. The paid Haiku fallback is functional but the 1/2 replay success, incomplete coverage and P0 recovery failure prevent a release-readiness or causal architecture claim.

**Next evaluation:** complete unresolved core/P0 cases; test scoped negation and same-number section references; run a matched routing-policy ablation with fixed Haiku alias, provider effort and MAS settings; repeat a predefined subset for reliability. The separate real-user survey should capture task completion, avoidable rephrasing, manual rescue, ease and perceived speed. Expert V-ACT review (five exam packages) is a different assessment; the supplied benchmark contains no genuine human ratings and no completed live exam packages for that review. Do not fill these gaps with synthetic survey scores.

**Evidence and reproducibility:** supplied `ASTRA_CHATBOT_VALUE_35b17c5c6a93.zip` (`baseline/runs.jsonl`, `baseline/metrics.json`, `evidence/ui-runs.jsonl`, `evidence/live-runs.jsonl`, `evidence/live-frontend-planner-replay.json`, `evidence/live-ui-replay.jsonl`, `RUNBOOK.md`); `ASTRA_Bench_Results.xlsx` (Dashboard, Suite Scores, Assertions, Turn Trace Summary, Config Comparison, Costs & Latency); historical `ASTRA_Chatbot_Benchmark(1).xlsx` (Bằng chứng); `ASTRA_BENCH_MASTER_PROMPT.md` (original protocol); `input_optimization_handoff.md` (diagnoses/proposals). No new API requests or application trials were performed in preparing this consolidated summary.
