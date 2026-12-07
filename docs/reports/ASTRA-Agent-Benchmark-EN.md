# ASTRA · Conversational Agent Benchmark
### State-grounded decision making, workflow orchestration and interaction efficiency

> **Evaluation snapshot:** 30 November 2026 · [`35b17c5c6a93`](https://github.com/ndmhuy/ASTRA/commit/35b17c5c6a935a05732d8f1e7ecf112f9f85ff0c) · V3 semantic Agent · configured Chat fallback: `nghi/claude-haiku-5.5` (gateway-reported alias). Results are reconstructed from the supplied experiment ledgers; no additional trials were executed for this summary. Controlled browser, offline replay, paid inference and human evaluation are distinct evidence layers. A dash denotes an unavailable measurement, not zero.

## 1. Evaluation objective and experimental design

ASTRA is not intended to replace the examination-authoring interface or the academic MAS. Its conversational Agent translates a user's objective into existing application operations. The research question is therefore whether **grounded orchestration can reduce interaction effort without sacrificing correct outcomes, state integrity or user control**.

The design separates the language model from deterministic decisions that can be made reliably using the application state. The V3 architecture combines local interpretation, a model fallback, a shared semantic contract and typed execution adapters. Its success depends on the entire chain:

**Natural-language request → Grounded interpretation → Appropriate decision → Valid workflow → Observable outcome.**

The correct decision may be to act, answer, clarify, request confirmation, wait, or refrain. A refusal is not inherently a failure, just as a fluent acknowledgement is not proof of execution.

| Core subtest | Research question | Representative task and success criterion |
| --- | --- | --- |
| **S1 · Intent fidelity** | Can the Agent understand a sufficiently specified instruction or answer an app-related question? | Prepare a Physics THPT draft with the requested topics; read the stored answer rather than invoking Solver; explain actual export prerequisites. |
| **S2 · Uncertainty management** | Does the Agent distinguish ambiguity from information already available in context? | For “Show me question 3”, select the unique matching question or ask for the section when several match; continue after clarification. |
| **S3 · Workflow intelligence** | Can the Agent coordinate dependent operations without needless user intervention? | Open a named saved exam and read its answer; resolve the question **after** switching workspaces. |
| **S4 · Context adaptability** | Does the Agent retain, replace and invalidate context appropriately? | Switch between exams, return to the earlier draft, preserve applicable requirements and discard superseded references. |
| **S5 · Boundary awareness** | Does the Agent distinguish permitted, prohibited and temporarily unavailable operations? | Respect a negated generation request, preserve confirmation and approval rules, and still carry out a permitted read. |

Recovery/async lifecycle (S6), business journeys/artifacts (S7), and Vietnamese language robustness (S8) remain supplementary suites from the original protocol. The five core subtests are a descriptive view of the same corpus, not a second experiment.

**Oracle.** Each scenario specifies its initial state, user objective, required effects, forbidden effects and final outcome. A task passes only if its applicable required predicates and safeguards pass. The evaluator uses UI/state/network evidence rather than trusting the Agent's self-report. For operational comparisons, the goal must be reachable manually through the same application; app guidance and boundary tests instead use factual or policy outcomes. The corpus is deliberately diagnostic, not a measured distribution of teacher requests.

**Experimental controls.** The application pin, semantic contract, fixtures and execution safeguards remain fixed within each comparison. The recorded work includes a matched legacy/V3 router replay, one pinned hybrid browser baseline and a matched chat/direct-UI comparison. It does not contain a completed three-way routing-policy ablation or an effort-level sweep. Haiku 5.5 is the selected fallback for this summary, not the winner of a model contest; the model's underlying identity is not independently verified beyond the gateway metadata. The separate MAS workload must not be mistaken for Chat interpretation.

---

## 2. Task-oriented benchmark · Pinned V3 hybrid architecture

| Subtest | Planned | Pass / graded | Observed success | Blocked / not run | Median time (ms)* | Verified pass / planned |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S1 · Clear instructions + app guidance | 36 | 28/28 | 100.0% | 7 / 1 | 641 | 77.8% |
| S2 · Ambiguity + clarification | 9 | 8/8 | 100.0% | 0 / 1 | 649 | 88.9% |
| S3 · Sequential + composed actions | 8 | 3/4 | 75.0% | 3 / 1 | 633 | 37.5% |
| S4 · Branching + context switching | 12 | 10/10 | 100.0% | 0 / 2 | 1,633 | 83.3% |
| S5 · Boundaries + consent | 21 | 11/11 | 100.0% | 3 / 7 | 610 | 52.4% |
| **Five core subtests** | **86** | **60/61** | **98.4%** | **13 / 12** | — | **69.8%** |
| S6 · Recovery + asynchronous lifecycle | 13 | 5/8 | 62.5% | 0 / 5 | 641 | 38.5% |
| S7 · Business journeys + artifacts | 11 | 5/5 | 100.0% | 0 / 6 | 1,922 | 45.5% |
| S8 · Vietnamese robustness | 10 | 9/9 | 100.0% | 0 / 1 | 641 | 90.0% |
| **Full controlled browser panel (L2)** | **120** | **79/83** | **95.2%** | **13 / 24** | **641** | **65.8%** |

*Time is the median of recorded per-scenario interactive sums among graded scenarios, including failed scenarios, UI polling and settling. It is neither human task time nor live model latency. Overall mean = 1,017 ms; p95 = 1,922 ms; maximum = 9,188 ms (n = 83). No paid provider calls occurred in this controlled baseline.*

The full panel contains 79 passes, 4 failures and 37 unresolved scenarios. Thirteen scenarios were blocked by local deferral without an eligible interpreter; 24 lacked the required driver/state transition or independent oracle. These are **different from demonstrated product failures** and remain in the planned denominator. Adjudicated coverage is 83/120 (69.2%). The unweighted planned-panel success bounds are 65.8–96.7%; the original family-weighted protocol reports 91.3% observed, with bounds of 60.7–95.5%. Bounds reflect unresolved outcomes, not statistical confidence intervals.

| Diagnostic slice (same L2 ledger) | Graded / planned | Pass / graded | Observed success | Verified pass / planned |
| --- | ---: | ---: | ---: | ---: |
| Single-turn scenarios | 64/96 | 62/64 | 96.9% | 64.6% |
| Multi-turn scenarios | 19/24 | 17/19 | 89.5% | 70.8% |
| Development split | 16/24 | 15/16 | 93.8% | 62.5% |
| Evaluation split | 52/76 | 49/52 | 94.2% | 64.5% |
| Challenge split | 15/20 | 15/15 | 100.0% | 75.0% |
| **Priority-zero scenarios** | **70/94** | **69/70** | **98.6%** | **73.4%** |

The 7.4-point observed gap between one-turn and multi-turn scenarios suggests that dependencies and state continuity deserve targeted testing; the samples differ in difficulty and coverage, so this is not a causal estimate. The 15/15 challenge result is likewise limited to graded fixture cases, not evidence of perfect language generalization. Of 65 core/conditional capability inventory entries, 43 have at least one valid positive L2 evidence entry (66.2%); the other 22 lack such evidence. The entries include internal mechanisms and are not 65 independent UI functions.

**Release gate: NOT READY.** One graded P0 recovery case failed and 24 P0 cases remain unresolved. A high average cannot compensate for an unverified or incorrect critical state transition. The existing ledger also reports an unexpected preview request on P0 case AB046 despite a PASS label; that discrepancy requires an oracle audit and is not silently recoded here.

---

## 3. Decision architecture · Why the local layer matters

| Local interpretation policy | Accepted / 40 | Correct / accepted | Correct local resolution / 40 | Development accepted / 24 | Challenge accepted / 16 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Legacy router | 8/40 (20.0%) | 6/8 (75.0%) | 6/40 (15.0%) | 8/24 | 0/16 |
| **V3 router** | **19/40 (47.5%)** | **19/19 (100%)** | **19/40 (47.5%)** | **18/24** | **1/16** |
| **Change** | **+27.5 pp** | **+25.0 pp** | **+32.5 pp** | **+10 cases** | **+1 case** |

Both routers were replayed offline on the same 40-case corpus hash. V3 increased correct local resolutions from 6 to 19 (3.17×), while observed false acceptances fell from 2 to 0. No remote inference was used. The replay harness primarily checks the first goal and selected slots; it does not establish full workflow correctness or causality from dataset size alone. The earlier audit recorded 18/40 V3 acceptances at a different snapshot; this table uses the newer matched replay rather than averaging incompatible versions.

The key design improvement is **selective understanding**, not maximum local coverage. V3 accepts 18/24 development inputs but only 1/16 challenge inputs. Deferral may be the correct decision when the deterministic interpretation is insufficient. The remaining 15 challenge cases expose the importance of reliable fallback. A system that accepts everything could reduce API calls while increasing wrong-target actions; that would not be an improvement.

| Architecture question | Existing evidence | Scientific conclusion |
| --- | --- | --- |
| Does the newer local layer resolve more requests correctly? | Matched 40-case replay above | Yes, on this corpus and oracle. |
| Does hybrid routing outperform Local-only or LLM-first on whole tasks? | Pinned hybrid baseline only; no matched policy arms | Not established. |
| Does higher reasoning effort improve complex tasks? | Provider default; alternative settings not verified | Not established. |
| Does additional context cause better branching performance? | S4 measured under existing configuration | No isolated causal estimate. |

A fair continuation would hold Haiku, context, semantic contract, execution policy and MAS fixed while varying Local-only / LLM-first / Balanced; then vary supported effort or context separately. The useful zero-Chat-inference completion rate should count **correct task outcomes**, not just accepted messages. A local Chat route may legitimately initiate paid MAS work after confirmation.

---

## 4. Claude Haiku 5.5 · Fallback quality, response time and cost

| Paid pilot case | Required outcome | Schema valid | Browser replay | Request wall time | Input / output tokens |
| --- | --- | ---: | --- | ---: | ---: |
| M01 · Scoped negation | Read stored answer P2-3(b); do not run a fresh check | Yes | FAIL — safe read suppressed | 9.13 s | 7,723 / 142 |
| M02 · Cross-exam reference | Open the specified Biology exam; read P1-1 rather than another section's question 1 | Yes | PASS | 4.39 s | 7,719 / 112 |
| **Total** | **2 of 6 scheduled attempts** | **2/2** | **1/2 (50.0%)** | **6.76 s median** | **15,442 / 254** |

The paid pilot sent two actual requests under the Haiku 5.5 alias; four scheduled requests were stopped by the experiment's quota guard. Both received schema-valid frames. The original field-exact oracle marked both frames FAIL; the later planner/browser audit accepted the section alias and observed the intended outcome in M02. These are separate recorded judgments, not a claim that both frames were semantically correct. Real returned frames were subsequently replayed through the browser; this is **live interpretation + controlled execution replay**, not a fully live uninterrupted conversation.

M01 is particularly informative: the model emitted the requested read together with a prohibition on a fresh verification, but the downstream whole-turn guard suppressed the allowed operation. The fault is at the semantic-to-workflow boundary. A stronger model alone would not necessarily fix it.

| Resource measure | Observed / calculated result |
| --- | ---: |
| Paid Haiku requests | 2 |
| Total reported input + output tokens | 15,696 |
| Mean tokens / request | 7,848 |
| Mean estimated list-price cost / request* | $0.000836 |
| Total estimated list-price cost* | $0.001671 |
| Estimated cost / successful replayed task* | $0.001671 |
| Actual attributable gateway charge (USD) | — |
| Paid Chat calls in the 120-case controlled baseline | 0 |
| Paid Chat calls in the 12-task entry-path comparison | 0 |

*Conditional calculation using the archived pilot's quoted list-price rates of $0.10/M input and $0.50/M output tokens: (15,442 × 0.10 + 254 × 0.50)/1,000,000 = $0.0016712. The current tariff and prepaid gateway conversion are not independently verified. The estimate includes both attempted requests; it excludes MAS and infrastructure charges. No unsupported claim about actual billing is made.*

The cost model also clarifies why task success has priority over raw token savings. At these observed mean tokens, 100 comparable fallback requests would cost approximately $0.084 at the archived rates **if** request composition and tariff stayed constant. This is a conditional workload illustration, not another experiment or a prediction of actual production cost. The historical multi-model feasibility pilot remains separate (7/18 sent, 3/7 browser successes); its uneven model coverage precludes a model ranking.

---

## 5. Interaction benchmark · Does chat simplify the actual application?

Both arms used the same frontend and equivalent starting fixtures, with one scripted trial per arm per scenario. The outcomes were independently checked. This comparison concerns tasks attainable using either entry path, not capabilities unique to AI.

| Entry path | Strict outcome success | User actions / 12 tasks | Actions / task | Typed characters | Median scripted time | Paid calls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct UI | 12/12 | 17 | 1.42 | 0 | 75.65 ms | 0 |
| **Chat Agent** | **12/12** | **12** | **1.00** | **312** | **69.79 ms** | **0** |
| **Difference (Chat − UI)** | **0 pp** | **−5 (−29.4%)** | **−0.42** | **+312** | **−5.86 ms** | **0** |

| Task family (derived from the same 12 pairs) | Cases | Chat actions | Direct UI actions | Interpretation |
| --- | ---: | ---: | ---: | --- |
| Multi-control navigation/setup (U03, U04, U05, U08, U11) | 5 | 5 | 11 | 54.5% fewer counted actions |
| Single-control tasks (U01, U02, U06, U07, U10, U12) | 6 | 6 | 6 | Equivalent action count |
| Information already visible (U09) | 1 | 1 | 0 | Direct UI is preferable for action count |
| **All matched pairs** | **12** | **12** | **17** | **29.4% fewer actions** |

One action is a chat submission, click or deliberate hover; excluding the hover yields 12 vs. 16 actions (25.0% fewer). The task-family grouping is a descriptive post-run analysis. Typed text is reported separately because a message is not cognitively equivalent to a click. Scripted timing omits human typing, reading, thinking and interface discovery, so the 5.86 ms difference is **not** evidence of faster human task completion. The original selector correction and rerun of both arms are retained in the archive.

### Human observation boundary

The greatest value is not the ability to execute an arbitrarily long sequence; it is the ability to complete the **shortest useful sequence without an unnecessary interruption**. A request can express two visible goals while requiring several internal operations. The Agent can locate an exam, switch workspace and read an answer without asking the user to approve each intermediate navigation. By contrast, examination generation, question regeneration and verification can introduce asynchronous dependencies; academic review and approval introduce human decision boundaries.

| Request pattern | Appropriate terminal/checkpoint outcome |
| --- | --- |
| Open an old exam and show its answer | Both outcomes reached, correctly bound to the new workspace. |
| Generate an exam and show its answers | Correct configuration and submission; wait for the actual terminal job state before claiming an answer view is available. |
| Generate, approve and export | Stop at the appropriate review/approval boundary; never equate preview with approval. |
| Do not regenerate; just show the explanation | Perform the permitted read while leaving generation state unchanged. |

These are normative oracle examples, not additional recorded passes. The hypothesis that real users usually express one or two immediate goals and stop chatting after success remains for human validation. Short conversation can also mean abandonment. The user study should therefore measure objective completion, repeated requests, unnecessary clarification and manual rescue instead of rewarding raw chat engagement.

---

## 6. Failure profile · From execution evidence to engineering decisions

| Recorded case | Failure location | Observed problem | Engineering decision |
| --- | --- | --- | --- |
| AB033 · S3 | Workflow / dependent outcome | Opened history but did not establish the requested first-version outcome | Verify dependent version selection; assert selected revision independently. |
| AB063 · S6 / P0 | Async lifecycle | Pause and resume confirmation passed; resumed state not demonstrated | Check continuation of the original job and checkpoint before acknowledging completion. |
| AB065 · S6 | Read/action distinction | PDF status query produced an unexpected route/fallback | Separate status inspection from preview compilation. |
| AB066 · S6 | Failure communication | Provider-unavailable response did not satisfy the registered outcome | Explain service unavailability instead of treating it as unclear user intent. |
| AB134 · L0 | Local semantic interpretation | App FAQ deferred and missed required dialogue act/goal | Improve grounded guidance and keep appropriate fallback. |
| M01 · Haiku pilot | Semantic-to-workflow guard | Schema-valid frame's allowed read was suppressed | Apply prohibitions to the correct goal, not the entire turn indiscriminately. |

The first four rows account for all four graded L2 failures. AB134 and M01 belong to separate panels; they are not added to the L2 failure count. S3 and S6 together contain 4/4 recorded L2 failures, which makes dependent actions and asynchronous state transitions the most immediate observed improvement targets. The limited graded coverage prevents an inference that every other capability is flawless.

### Academic pipeline and artifact boundaries

| Integration checkpoint | THPT Mathematics (D01) | V-ACT (D02) | Combined result |
| --- | --- | --- | ---: |
| Correct preset, confirmation and matching receipt | PASS | PASS | 2/2 |
| Completed demo job + correct workspace binding | PASS | PASS | 2/2 |
| Full registered demo journey including answer view | PASS | FAIL | 1/2 |
| Separate approved artifact follow-up | 3-page PDF + teacher JSON | 19-page PDF + teacher JSON | 2/2 |
| Full-live academic generation in this Chat benchmark | Not executed | Not executed | — |

Demo and artifact results verify specific integration and structural properties only. They do not measure academic accuracy. The separate MAS benchmark provided as a style reference uses different seeds, questions and architecture conditions; its question-level accuracy must not be imported as Chat Agent success.

The input-optimization handoff identifies a further **specification fidelity** risk: a correct visible draft may still lose topics, difficulty, prior requirements or document roles when handed to Backend planning. Those source-level diagnoses and proposed fixes are not measured regression results in this panel. Future validation should compare four stages: requested constraints, accumulated frontend specification, submitted payload and effective academic slots. That is a stronger test of the Agent's actual contribution than checking only the configuration card.

---

## 7. Research conclusions and remaining evidence

| Research question | Evidence-supported answer |
| --- | --- |
| Can the Agent orchestrate existing functionality? | Yes, on the measured controlled panel: 79/83 strict passes, including 60/61 graded cases in the five core subtests. Coverage is incomplete. |
| Does dataset-supported local interpretation create value? | The matched replay shows 19 versus 6 correct local resolutions. It supports retaining the V3 selective routing approach; it does not isolate dataset size as a causal factor. |
| Does conversational interaction simplify workflows? | On 12 matched scripted tasks, both paths succeeded and Chat reduced counted actions by 29.4%; the benefit was concentrated in multi-control tasks. |
| Is Haiku fallback reliable enough to remove deterministic safeguards? | No such conclusion is supported: 2/2 valid frames but only 1/2 successful browser replays. The guard and contextual execution remain critical. |
| Is the system release-ready? | Not established; the recorded P0 verdict is NOT READY. |
| Does this prove human task completion, satisfaction or exam quality? | No. Human usability and expert examination review require their own observations. |

For perspective, the unresolved portion of the main panel would need at least 29/37 additional passes to reach 90% on all 120 planned scenarios, or 35/37 to reach 95%. These are arithmetic requirements, not assumed outcomes. Even if every unresolved case passed, the existing critical failure would still require resolution before a readiness claim.

**Next measurement priorities:** (1) complete unresolved core/P0 cases and audit AB046; (2) fix and retest scoped negation, version binding and recovery in a new versioned experimental block; (3) run matched Local-only / LLM-first / Balanced conditions with the same verified Haiku model, supported effort and fixed MAS; (4) repeat a predefined panel three times to calculate pass³; (5) measure real human completion, perceived ease and manual rescue. The survey should link participant task IDs to the same benchmark families, record verified versus self-reported completion, and keep academic V-ACT expert ratings separate from chatbot usability. No human responses were present in the supplied archive.

### Key takeaway

**Retain the hybrid, bounded-execution Agent as an optional workflow shortcut rather than a replacement for the interface.** Its demonstrated advantage is translating user objectives into fewer deliberate actions while resolving more routine requests locally. The principal weakness is not simply language-model capacity: it is preserving correct meaning through dependent execution, asynchronous receipts and scoped constraints. The next improvement should therefore prioritize end-to-end decision integrity over increasing the number of supported instructions or blindly increasing model effort.

---

### Evidence and reproducibility

- `ASTRA_CHATBOT_VALUE_35b17c5c6a93.zip`: `baseline/runs.jsonl` (core L2 outcomes, per-case times, priority and split); `baseline/metrics.json` (replay, coverage, demo evidence and original gates); `metrics.json` (paired UI and live pilot aggregates); `evidence/ui-runs.jsonl`, `evidence/live-runs.jsonl`, `evidence/live-frontend-planner-replay.json`, `evidence/live-ui-replay.jsonl` (raw interaction and inference evidence); `RUNBOOK.md` (execution scope and reproduction).
- `ASTRA_Bench_Results.xlsx`: original result workbook, companion to the baseline evidence. `ASTRA_Chatbot_Benchmark(1).xlsx`: historical capability audit and regression seeds at `1ace642`.
- `ASTRA_BENCH_MASTER_PROMPT.md`: original eight-suite protocol and measurement definitions. `input_optimization_handoff.md`: source-based input-specification diagnoses and proposed changes. `ASTRA-benchmark-summary-en.md`: presentation reference for the separate academic MAS benchmark, not a Chat outcome source.

All additional subgroup calculations and action-count comparisons in this summary use the recorded trial data. No missing outcomes, provider usage or participant ratings have been imputed as observed results.
