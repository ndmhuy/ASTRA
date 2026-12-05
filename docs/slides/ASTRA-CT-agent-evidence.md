# ASTRA CT agent evidence: diversity, repair, and conversation

**Research scope.** This note answers the brief for the Xingchi evidence pass. It
covers question diversity (mutation and LLM augmentation), multi-agent and Solver
targeted repair, and chatbot/conversational-agent decisions. It separates observed
measurements, offline checks, design proposals, and missing evidence. The two source
trees were read through 2026-12-01; the ASTRA history was read through the
`eba77d0` slide branch and its `1ace642` main-line history.

## Findings at a glance

| Area | What was actually tried | Evidence strength | What is still unproven |
| --- | --- | --- | --- |
| Semantic question mutation / LLM augmentation | ASTRA proposed subject-diverse cases and direct-LLM comparison; Lecturing designed source-grounded augmentation on fixed real data; no ASTRA mutation harness appears in its history | Design records; Lecturing data/design counts | No controlled ASTRA novelty, duplication, pedagogy, or mutation-quality result |
| Print diversity | Lecturing shuffles options and question order with tracked key remapping and persisted slot maps | Code and commit history | No measured learner-equivalence or semantic-diversity benchmark |
| Multi-agent verification | ASTRA’s Writer/Appraiser/Blind Solver architecture; bounded Targeted Loop v2 and independent Solver repair | ASTRA 3-seed benchmark, repair receipt, tests | Small, mostly one-topic samples; no teacher acceptance study |
| Conversational agent | Single-chatbot prompt retained as a baseline; structured, state-grounded conversation implemented in both histories | Offline checks plus bounded live runs | Live language quality and end-to-end academic completion remain incomplete |

## 1. Question diversity: mutation and augmentation

### ASTRA’s original decision was a workflow baseline, not a mutation system

The founding report says that one unconstrained prompt cannot simultaneously enforce
counts, cognitive levels, topics, scoring, duration and evidence (`ASTRA_Trial_and_Success_Report.md`, §§03, 08). It proposes a common workflow with subject profiles rather than one system per subject (§§09–13), and explicitly treats creativity, fairness and distractor quality as things that cannot be reduced to simple text checks (§18). The proposed evaluation compares manual/teacher-edited output, a direct general-purpose LLM prompt, and the structured ASTRA workflow on matched tasks, with correctness, format/scope validity, difficulty distribution, ambiguity, teacher revision time, cost and export success as metrics (§17).

That is a **planned baseline and metric set**, not evidence that ASTRA generated more diverse questions. The report’s own limitation is decisive: no reproducible benchmark dataset, complete run logs, cost ledger or independent teacher-acceptance study was supplied (`ASTRA_Trial_and_Success_Report.md:411-457`). The next-step list still says to construct subject-diverse benchmark cases and run the baseline comparison (`:499-505`). A history search finds no ASTRA implementation or benchmark named mutation, paraphrase, question augmentation, novelty, or semantic-diversity scoring. The ASTRA RAG benchmark is relevant to grounding, but it is not a question-diversity experiment: its protocol is retrieval-method/Topic-Pack ablation and its E-R4 arm compares RAG on/off on generated papers (`83c2263`, `docs/reports/RAG_BENCHMARK_REPORT.md`, E-R1–E-R4).

### Lecturing’s LLM/data augmentation direction is source-preserving and still a design/data lane

The clearest augmentation decision is in `docs/plans/DESIGN-2026-11-23-passage-source.md` (status line: **“thiết kế chờ duyệt, chưa viết mã”**). For data that needs a real source, a variant may change the question wording, presentation and calculation while retaining the source, locator and original facts. For Geography, code computes totals, differences, percentages, rates, indices and comparisons from a fixed sourced series; the model does not invent or calculate the figures. A missing series blocks augmentation rather than being fabricated (sections 3A–3B, 5, 9).

The same document records the measurable starting point: 122 Geography passages, only 8 with a real source and 114 self-written; 280 real questions contain tables/charts, but those are only format references and not yet a source-series library (section 3A). The 2026-11-23 checkpoint reports 385 series in the corpus, 378 verified, while 65/123 lessons still lacked a series and the real-data augmentation remained a next step (`docs/plans/CHECKPOINT-2026-11-23-subagent-sweep.md`, §4–§5). The design was narrowed by two commits: `ed2e684bc` (“derive sums/percent/charts from a sourced series library”) and `de6a277a0` (“augment is for data that needs a real source (not near-real)”). These are evidence of a source-integrity decision and inventory work, not a measured LLM question-augmentation gain.

The proposed source policy distinguishes real, generated and teacher-supplied passages,
labels generated material, and requires confirmation before generated material is used
for a real-source part (`DESIGN-2026-11-23-passage-source.md`, §§2, 4–5). The related
assistant tools are deliberately guarded: `search_source`/`fetch_source` are `ask`
tools, search is capped at five per session, and results are marked untrusted
(`5efb1e471`, `Grading_Tools/exam_generator/assistant/source_tools.py`).

### A separate, deterministic kind of diversity is implemented: paper permutations

Lecturing’s `Grading_Tools/exam_generator/variant_shuffle.py` does not mutate
question meaning. It creates distinct printings by shuffling A–D option order and
question order within each part, moves shared-stimulus blocks intact, and persists a
new-address → root-address map plus a slot map so the existing key and cohort
statistics remain correct (module docstring, lines 1–24). Seeds are derived from the
base paper and issued code for reproducibility (lines 149–171). The implementation
history is explicit: `42ddfce18` introduced tracked option shuffling, `5491a490b`
added within-part question order and cohort mapping, and `858635e67` deferred
shuffling until the first real key and added letter balancing.

This is useful evidence for **controlled presentation diversity**, not semantic
augmentation. No source file or commit in either ASTRA’s history or this module’s
history reports a novelty score, duplicate-rate comparison, teacher-time result, or
learning outcome for the permutations.

## 2. Multi-agent and Solver targeted repair

### Architecture and alternatives

ASTRA’s proposed pipeline is Planner/Blueprint → Retriever → Writer → Appraiser →
Blind Solver → deterministic gates → teacher approval. The Writer’s key is
provisional; the Blind Solver must not see it; disagreement triggers bounded
rechecking and ultimately a teacher flag (`ASTRA_Trial_and_Success_Report.md:275-297`,
`docs/mvp-plan.md:106-151`). The rejected alternatives are recorded: a single
chatbot prompt is a baseline, all-in-one teacher-assistant scope was deferred,
fully autonomous publishing was rejected, and unrestricted agent debate was rejected
for latency, cost and correlated failures (`ASTRA_Trial_and_Success_Report.md:383-405`).

### ASTRA’s measured Loop v1 → Targeted Loop v2 result

The strongest evidence is `e1d7af2`,
`docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md` (2026-11-29). It is a
three-seed, 66-question benchmark on a controlled 22-question calculus paper,
using Haiku 5.5 for the new pipeline and historical Haiku 4.5/5.5 runs for v1:

| Arm | Correct | False positives | What happened |
| --- | ---: | ---: | --- |
| Historical v1, Sequence + Loop, Haiku 5.5 | 52/66 (78.8%) | 19 | Repair made the result worse than its 58/66 L0 state |
| Historical v1, Parallel + Loop, Haiku 5.5 | 46/66 (69.7%) | 18 | Repair made the result worse than its 54/66 L0 state |
| Targeted v2, Sequence | 65/66 (98.5%) | 2 | +10 questions on seed 303; 0 degradation |
| Targeted v2, Parallel | 65/66 (98.5%) | 0 | +1 question on seeds 202 and 303; 0 degradation |

The v2 controller attributes a finding to Solver or Writer, rewrites only the flagged
question when Writer is at fault, re-solves blindly, and retains the old question/
solve pair if the candidate fails. The report measures the added cost as about
18.5k tokens/+40.3 seconds (Sequence) and 22.3k/+36.8 seconds (Parallel) per repair
round, rather than claiming a free improvement. The remaining errors were identified
as deterministic numeric constraints, which the report says should move into code
gates. This is strong mechanism evidence, but its sample is narrow and does not
establish general subject or teacher-quality performance.

The associated implementation history is traceable: `635d98f` added flagged-question
repair and before/after evidence; `9dff4cc` routed Solver defects and validated P2
conclusions; `51a0b62` fixed repair status/dependent answers; `1eb9c71` isolated
Solver schemas; and `3cd28cd` accepted actionable Reviewer findings without requiring
duplicate summary fields. These commits are the v2 path referenced by the report.

### Independent Solver repair evidence

The frozen seed-101 P2 repair log at `ee20cb1` reports all 22 Writer questions
unchanged, correctness moving to 22/22, three flags reduced to zero, 12 statements
independently checked, one successful inference (8,335 tokens, 32.867 seconds), and
all three attempts retained (50,671 tokens). The same log reports 598 Python tests
passed with one skip and one timeout, 161 THPT tests after the final contract, and 81
frontend tests/build. It also says browser visual review and human review remained
pending, and `scripts/verify.py` was blocked by 89 inherited RAG lint findings. Treat
this as a successful targeted-repair receipt with explicit limits, not as a general
accuracy rate.

### Lecturing MAS evidence and limits

Lecturing’s cloud MAS lane required a red test, fix, mutation check and flag-off
byte-identical capture. `docs/mas-cloud/REPORT-after-L11.md` records 1,310 nearby
tests with one known base error, Node suites 29/29, 11/11, 27/27 and 32/32, and a
20/20 mutant-killed check for the L11 client (with one equivalent surviving mutant).
It also records a lexical RAG lane with 687 draft map rows and explicitly says no
embeddings or model calls could be tested because the environment had no key/network
(`REPORT-after-L11.md:7-59`).

The proposed reviewer-critic alternative is **not** measured. `R3-CRITIC-MODE-DESIGN.md`
states “STOPPED … no code, no test,” records that the current critic re-solves and
consumed about 55% of an indicative V-ACT lab bill, and lists three untested choices:
reviewer/no re-solve, flagged-only sampling, and batching. The underlying lab run was
also explicitly non-product: V-ACT saved/compiled but had the wrong shape, took 3,576
seconds and 15,561 VND over 76 calls, with six critic issues open
(`LAB-FINDINGS-2026-10-24.md:16-49`).

## 3. Chatbot and conversational-agent decisions

### Scope choice: chatbot as baseline, stateful conversation as the product path

ASTRA’s report retains a direct chatbot prompt as the comparison baseline, while
deferring the broad “all-in-one teacher assistant” promise and student practice mode
from the core exam-authoring MVP (`ASTRA_Trial_and_Success_Report.md:383-397`,
`docs/mvp-plan.md:14-22`). The intended conversation therefore collects/clarifies a
bounded request, passes structured state to the workflow, and leaves confirmation and
teacher approval at the boundary.

The ASTRA history shows an incremental alternative path rather than a single rewrite:
offline conversational orchestration (`52ebad6`), UI-first conversational agent
(`2c79e21`), current-workspace grounding (`1f633d8`, `e18df78`), versioned semantic
transport (`d57b7ae`), natural navigation/progress fixes (`bf40590`), guided exam
intake (`98ec539`), one-time generation confirmation (`8e6eef1`), multi-format chat
routing (`c411583`), and confirmed-chat → MAS planning handoff (`abacc12`).

### What the live and offline numbers mean

The ASTRA Agent v2 completion record (`ad19498`,
`docs/agent-main-v2/LIVE_CHAT_COMPLETION_SPEC.md`, `LIVE_CHAT_RESULTS.md`) reports
197 semantic evaluation records/scenarios, 56 focused Python checks, 39 frontend
checks, 20 local workerd groups and mounted coverage of all 34 adapters. Those are
offline/fixture and contract results. The same history records two earlier real
Cloudflare-backed attempts reaching HTTP 200 and returning JSON, but failing an
application semantic invariant; a later bounded run retained eight real attempts,
seven valid frames and one deadline, with zero exam writes. The exact original
conflicting fields were not retained. Therefore the evidence supports transport,
admission and safety work, not a claim of live conversational accuracy or completed
academic generation.

### Lecturing assistant evidence and decisions

Lecturing’s assistant v2 checkpoint records a tape baseline of **39.3% completion**
over 48 applicable cases, with nine no-record cases counted as failures, and a
replay that reproduced that score (`archive/plans-superseded-2026-11-20/CHECKPOINT-2026-11-18-P2.md`, §§Reference/owner decision and replay). The later hosted staging group-X checkpoint reports 18 records, 3/6 cases passing, weighted completion **44.4%**, clean guardrails, **79.6% cache hit**, 88 calls and 2,144 VND; it also says the adapter had a scoring defect and the post-fix hosted result remained open (`docs/plans/CHECKPOINT-2026-11-23-input-assistant-verification.md:16-45`).

The conversation design choices are concrete: attachment context is metadata-only,
file bytes remain local, handles are review-scoped, and source search/fetch requires
an `ask`-tier teacher agreement with a five-search session quota (`AGENTS.md` source
receipt directives; `5efb1e471`; `DESIGN-2026-11-23-passage-source.md:60-67`). The
2026-11-21 assistant checkpoint records 537 hosted calls in the measurement tape but
also says no fresh model/Worker benchmark was run for that lane and that real per-call
token counts were unavailable (`docs/plans/CHECKPOINT-2026-11-21-lane-a-assistant.md`,
§Reference and §Not verified). This distinction matters: the implementation and
guard tests are real, while language-quality claims remain unmeasured.

## Evidence gaps to keep on the slide

1. No ASTRA semantic mutation/augmentation benchmark compares generated variants with
   a direct-LLM baseline, human-written alternatives, or a duplicate/novelty metric.
2. Lecturing’s source-grounded augmentation has inventory and policy evidence, but the
   documented augmentation run is still pending; the 385/378 series counts do not
   measure question quality.
3. ASTRA’s repair benchmark is 66 questions from one controlled calculus family; the
   seed-101 Solver repair is one frozen case. Neither is an independent teacher study.
4. The critic “no re-solve,” flagged-only, and batching alternatives were discussed but
   not run in Lecturing’s recorded design lane.
5. Chat tests and semantic records are predominantly offline. HTTP 200, valid JSON,
   cache hit, or adapter coverage must not be presented as live conversational or
   academic success.

## Source register

**ASTRA:** `ASTRA_Trial_and_Success_Report.md`; `docs/mvp-plan.md`; `docs/spikes/phase2-issue59-benchmark.md` and `spikes/phase2_issue59_benchmark/protocol.json` at `9238223`; `docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md` at `e1d7af2`; `docs/reports/RAG_BENCHMARK_REPORT.md` at `83c2263`; commits `635d98f`, `9dff4cc`, `51a0b62`, `1eb9c71`, `3cd28cd`, `ee20cb1`, `52ebad6`, `2c79e21`, `d57b7ae`, `98ec539`, `8e6eef1`, `c411583`, `abacc12`, `ad19498`, `d59294e`.

**Lecturing_Source:** `docs/plans/DESIGN-2026-11-23-passage-source.md`; `docs/plans/CHECKPOINT-2026-11-23-subagent-sweep.md`; `Grading_Tools/exam_generator/variant_shuffle.py`; `docs/mas-cloud/REPORT-after-L11.md`; `docs/mas-cloud/R3-CRITIC-MODE-DESIGN.md`; `docs/mas-cloud/LAB-FINDINGS-2026-10-24.md`; `docs/plans/CHECKPOINT-2026-11-18-P2.md` (archived); `docs/plans/CHECKPOINT-2026-11-21-lane-a-assistant.md`; `docs/plans/CHECKPOINT-2026-11-23-input-assistant-verification.md`; commits `ed2e684bc`, `de6a277a0`, `42ddfce18`, `5491a490b`, `858635e67`, `5efb1e471`.

