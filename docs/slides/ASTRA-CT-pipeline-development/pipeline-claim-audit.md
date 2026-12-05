# ASTRA pipeline claim audit

Date: 2026-12-01. Owner: local benchmark auditor. Status: complete for the available local evidence. The early ledger was saved before the detailed object search. Scope: supplied ASTRA material and existing local Git objects only; no model calls, tests, fetches, deployments or regrading of question content.

## Classification

- **Supported:** the bounded statement is present in a pinned ASTRA report or directly visible in pinned source. Numerical results remain **reported results**, not independently reproduced measurements or independently adjudicated academic labels.
- **Qualified:** some evidence exists, but the proposed interpretation exceeds its conditions, provenance or measurement unit.
- **Not found:** no matching experiment or primary record was located in the searched local material. This does not assert that no such experiment ever existed.

## Claim ledger for the story writer

| ID | Proposed claim | Classification | Evidence, conditions and usable wording |
|---|---|---|---|
| C01 | A single call can generate the whole paper, but the recorded baseline was insufficient for the target. | **Supported, reported narrow result.** | S1:53,76–79. Historical Haiku 5.5 baseline: 50/66 reported correct, three 22-question calculus papers, 3/3 format/PDF; no independent Solver. Say “in this reported calculus benchmark.” Format success alone did not establish answer correctness. |
| C02 | Adding separated-role verification improved the recorded baseline. | **Qualified as a combined architecture comparison.** | S1:77,79: historical Haiku 5.5 baseline 50/66 → sequential L0 58/66; 7/8 remaining wrong items flagged, 9 correct items flagged. Role separation, prompts, section generation and checking differ together. These numbers do not isolate the causal contribution of hidden answers or different context. |
| C03 | The stronger model fixes one-shot generation, or a small Composer is sufficient for an individual question. | **Not found as a controlled sufficiency/comparative result.** | S1 is a whole-paper benchmark. Its improved result uses several roles plus contracts and repair. No same-item, single-question small-versus-large Composer study was located. Supplied Opus figures are discussed below, with separate conditions. |
| C04 | There is a measured same/different verification context × same/different base-model 2×2. | **Not found.** | No four-cell experiment, per-cell sample size, leakage condition or per-call model record was located. S4's “Hero 2×2” is a different proposed architecture/model/effort benchmark; S5:149 treats independence as an open design question. Leave the proposed factorial table unpopulated. |
| C05 | Context separation matters more than model identity, or using a different model is universally required. | **Not found.** | Neither S1 nor the supplied solver pilot isolates these variables. Distinct roles and calls do not establish statistically independent errors. Public research interpretation belongs to the root researcher. |
| C06a | Approximately 10% of Composer questions were erroneous. | **Not found as a measured error rate.** | Source of the assertion: S6:715. This is the user's informal explanation; no labeled numerator/denominator, model/settings or error rubric was located. Keep explicitly unverified if retained. |
| C06b | Questions were evaluated in generation batches of 30. | **Qualified as a supplied example; measured batch condition not found.** | Source of the example: S6:719–723 (“Composer: [generate] a section of 30 questions”), with illustrative question 10/20 defects. No corresponding batch inventory or run receipt was located. A 30-question example does not establish an evaluated batch size. |
| C06c | The approximately 10% finding covers more than 1,000 generated questions. | **Not found.** | The requested >1,000-question claim appears in the current `BRIEF.md`; no corresponding question inventory, aggregation record or team receipt was located. The actual S1 comparison is three 22-question papers per configuration. Do not aggregate configurations, retries, test fixtures or bootstrap resamples into a 1,000-question study. |
| C07 | Agreement makes the answer about 98% likely to be correct. | **Not found.** | S6:726 supplies this assertion. S1's 98.5% final reported accuracy is a different statistic. A conditional accuracy estimate for agreed answers was not located. The final pipeline still had an unflagged wrong item per configuration. |
| C08 | Generic “not good / refine / make no mistakes” prompts or random feedback were a recorded ASTRA repair strategy. | **Not found.** | S1:36 describes the historical loop as another Blind Solver pass plus a union of warnings. No recorded random prompt-selection strategy or generic-refinement experiment was located. Generic prompting may be introduced as a considered alternative, accurately labeled; it is not the measured v1 condition. |
| C09 | Historical loop v1 performed worse in the reported tests. | **Supported, reported narrow result.** | S1:78–85: lower reported correctness in all four historical model/scheduling combinations. Haiku 5.5 sequential 58→52/66; false positives 9→19. Exact v1 run/source mapping and raw labels remain unavailable. Do not generalize this to all structured feedback or all second-Solver designs. |
| C10 | Targeted v2 repair improved outputs without observed regressions. | **Supported within the reported sample.** | S1:54–70: sequential 55→65/66, parallel 63→65/66; reported zero regressions across the six paper runs. Both final configurations retain one wrong, unflagged item. Across v1→v2, six groups of changes were introduced together (S1:11–24). |
| C11 | One Blind Solver was enough; a second adds no value. | **Qualified: supplied-deck pilot only.** | S3, slide/notes 21: six completed text-only fixture pairs out of ten attempts, 24 distinct items assessed with correct and injected wrong keys. Both arms reportedly caught 24/24 wrong keys with 0/24 false alarms. This is a narrow paired fixture observation, not a universal sufficiency result; no primary pilot ledger was found locally. |
| C12 | Parallel scheduling reduced whole-exam latency. | **Supported as a configuration-level reported observation; causal isolation qualified.** | S1:54–57,91–95: v2 final means 223.8→186.2 s through PDF (16.8% lower), both 65/66. S2 shows serial Composer admission can already overlap section Solver work, and sequential mode alone carries previous stems. Do not label these as a perfectly controlled strictly-serial-versus-pipelined experiment. |
| C13 | The benchmark demonstrates higher sustained throughput or a fixed number of papers per hour. | **Not found.** | S1 measures elapsed time for a single paper. No steady-state multi-paper queue, arrival rate, saturation or resource-capacity study was located. The CPU analogy can explain overlap; it supplies no measured throughput number. |
| C14 | The final pipeline guarantees correct exams or zero silent errors. | **Contradicted by the reported sample.** | S1:56–57,102: each final configuration is 65/66 with its one remaining wrong item unflagged. Zero false positives in the final parallel row is a different statement from zero errors. |

## Pinned source register

**S1 — Main experimental report.** Repository `/Users/huynguyen/Documents/ASTRA`; commit `e1d7af28c484116124a9e56282f30056df086212` (29 November 2026); path `docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md`; immutable blob `f153b81fae32b5daa46c66fe00ab0fcd17b49271`. Line references above refer to `git show e1d7af2:docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md | nl -ba`. Scope :3–5; combined changes :11–24; loop descriptions :28–41; v2 table :49–70; historical table :72–85; clock :89–95; limitations/raw paths :99–107. Numerical results were transcribed from this report, not from generated slides.

**S2 — Measured-runtime source.** Commit `3cd28cd9bfcc3d5ab4294601ddc1ad041038c7b4`, the runtime named by S1. `src/exam_baseline/thpt/orchestrator.py` blob `4bcbb2982d22b576af8356197325d829554cc775`; `agents.py` blob `018f43357ee9bcce99ca68398a8917b63c4dd03a`; `rendering.py` blob `c0a07b4d7274611717b21624951d69aba894a421`. These source objects verify mechanism at that version; no live run was made.

**S3 — Supplied one-versus-two-Solver pilot, secondary evidence.** `/Users/huynguyen/Downloads/ASTRA_Final_Classroom_EN.pptx`, SHA-256 `ca8779a3c419d2cca00b118b5f2346376210648621b59bbbc94aa441c058f223`, slide 21 and notes 21. Readable extracts: `../ASTRA-CT-revision-inputs/ASTRA_Final_Classroom_EN-extracted.md:403–429` and `ASTRA_Final_Classroom_EN-notes-extracted.md:123–127`. A source caption names a benchmark but supplies no locally located primary ledger, runtime or model identifier for this pilot.

**S4 — Different, planned “Hero 2×2.”** `docs/benchmarks/THPT_BENCHMARK_CHECKPOINT.md`, blob `442319ec2a48f1cb8575e4e9cd64ff020abe4051`: :17–18 define four architectures and model/effort comparisons; :35 records replay/testing; :50–51 hands off future live work. Replay success is not measured model performance. This is not the user's verification-context × base-model experiment.

**S5 — Independence explicitly left open.** `docs/mvp-plan.md`, blob `258362adb0738c15be2d5c0ac760cff94c730684`, :137–149. Blind solving with the key withheld is specified; same model/different prompt, different model, or a math computation tool are alternatives, with shared bias acknowledged. No experimental ranking is supplied there.

**S6 — User-supplied observations.** `../ASTRA-CT-revision-inputs/VERBATIM-USER-INPUTS.md`: :715–727 for 10%, the 30-question example and 98% agreement assertion; :59–448 for the original comparative tables. The current `BRIEF.md` also asks to investigate the >1,000-question assertion. These preserve what the user said; they are not independent measurement records.

**S7 — Root-owned public-research wording check.** `PUBLIC-CLAIM-CHECK.md`, with primary-source metadata in `public-primary-sources.json`. The root's check distinguishes same-model Self-Refine with structured feedback from both a generic/random prompt loop and ASTRA's historical extra-Solver/union loop. It also rejects a universal different-model convention. This local audit adopts that wording boundary; published research supplies no ASTRA benchmark cells or substitute generation measurements.

## Critical conditions to keep attached to the numbers

**Units and scope.** S1 uses 22 top-level questions per paper: 12 multiple-choice items, four true/false groups, six short answers. Three papers make 66 top-level questions per configuration. A later suite's 34 answer-unit denominator (12 + 4×4 + 6) is not interchangeable with 22. S1 does not provide a complete independent rating/adjudication rubric. Its controlled integral/antiderivative papers had no real RAG or visual track (:103); they do not establish all-subject or figure-dependent performance.

**What is blind.** In S2 `rendering.py:102–106`, `student_view` projects only ID, stem, options and statement texts. `orchestrator.py:426–446` sends that view and drawings to section Solver. Composer keys and private solutions are omitted; `agents.py:368–406` asks for independent solving and explicit ambiguity/unsolvability. This supports the implemented information boundary. It does not establish elimination of confirmation bias, independence of model errors, or context causality.

**What “Sequence” actually schedules.** In S2 `orchestrator.py:375–383,426–469`, normal THPT Math creates one task per section even with Composer concurrency one. The semaphore encloses Composer work (:397–419); that task proceeds to its own visuals and Solver while another section can acquire the Composer slot. Only sequential mode appends earlier stems for subsequent Composer calls (:421–422). The report's timing is usable, but a diagram of C1→S1→C2→S2 as the literal measured sequential implementation would be inaccurate. A fully serial teaching diagram must be labeled conceptual. Preserve per-section dependencies and shared groups in any proposed schedule.

**Repairs and reliability.** In S1, L0 means the pre-content-repair state, L1 the result after at most one content-repair pass. Schema correction and checkpoint continuation are separate. Both seed-101 v2 runs resumed checkpoints; seeds 202/303 completed fresh (:65–70,101). A completed 3/3 table is not proof of 100% first-attempt reliability. The report's zero regressions is an observation in this sample, not a general guarantee.

**Model and version identity.** S1 labels the v2 experiment `nghi/claude-haiku-5.5` and historical runs `nghi/claude-haiku-4.5`/`nghi/claude-haiku-5.5`. Keep these literal experiment identifiers. Provider-returned role-by-role identities were not available for audit. Do not turn a name in a report into independent vendor model verification, or transfer these measurements to a later runtime/UI version.

**Opus comparisons.** S6 supplies Opus 5.5 medium baseline 18/22 on one of three format-passing attempts; its later “Suite A · post-Composer” comparison fixes Composer drafts and excludes Composer work. Sequential old-loop completion falls to two drafts (44 questions) after a reported 240 s timeout (:261–281,349–374). No matching primary Opus report or raw results were found in the searched objects. These user-supplied rows must stay explicitly unverified and separate from whole-exam Haiku timings. They do not establish that Opus is unnecessary for v2.

## Raw evidence and search boundary

The ASTRA working checkout is stale at `1035b9efac220f177a47fb0da822a3f52f8597e4` (12 November); cached `origin` points to `1ace6422011fb180e98e4a00bcae2c4d5f4b08a3`. No refs were fetched or modified. The audit read pinned objects using `git show`, enumerated locally reachable paths with `git rev-list --objects --all`, and searched 757 unique selected source/report/data text blobs. A complementary report/data search covered 518 overlapping blobs; these counts are not additive. Sources scanned include `docs/`, `eval/`, `spikes/`, relevant `examples/pipeline/`, THPT source and root reports, plus supplied local extracts. Credentials and account-session files were excluded.

S1:104–107 explicitly places its full raw receipts outside Git:

- `D:\ASTRA-benchmarks\haiku-3seeds-20261129\verified_summary.json`
- `D:\ASTRA-benchmarks\haiku55-seed101-status-numeric-recovery-resumed-20261129\results.json`
- `D:\ASTRA-benchmarks\haiku55-seeds202-303-measured-20261129\results.json`

Those receipts were not available in this local audit. No matching committed raw generation-result ledger or one-versus-two-Solver pilot result was located in the reachable objects searched. Committed synthetic protocol, test fixtures, scorer demos and intended output paths exist; they are not substitutes for live measurements. Unreachable objects and remote-only history were not searched.

Search traps: `bootstrap_resamples: 1000` in the Phase-2 synthetic benchmark protocol means bootstrap resampling, not 1,000 generated questions. A 30-question assistant-evaluation log in `rag/docs/lab04/p2-run-log.md` concerns another task. A synthetic `1/10 = 10%` critical-fraction example is not the claimed Composer error rate. None fills the missing empirical claim.

## Safe presentation wording

“In ASTRA's reported three-paper calculus benchmark, the historical one-shot baseline produced 50 correct questions out of 66. The later pipeline with targeted repair reported 65/66. Several prompts, checks and repair mechanisms changed together, so this comparison describes the combined configuration.”

“In the v2 report, the final sequential and parallel configurations both reached 65/66. Mean elapsed time through PDF compilation was 223.8 versus 186.2 seconds, a 16.8% observed reduction. One incorrect item still escaped flagging in each configuration.”

“The additional text-only Solver pilot reported no extra injected-key errors detected by the second Solver among six completed pairs. Its primary run records were not available for this audit.”
