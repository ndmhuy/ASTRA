# Issue #59: synthetic protocol, scorer and blind rubric

Review material for the benchmark owner and future raters. This is **pre-G1
preparation only** for [public issue #59](https://github.com/ndmhuy/ASTRA/issues/59).
It supplies an offline ledger/scorer and synthetic controls. It does not integrate
Agentic, freeze A/B, select release tags, run a holdout, or establish a G5 pass.

## Pre-registration draft

The executable contract is [scorer.py](../../spikes/phase2_issue59_benchmark/scorer.py).
The [synthetic protocol](../../spikes/phase2_issue59_benchmark/protocol.json) binds
the [blind rubric](../../spikes/phase2_issue59_benchmark/rubric.md) and scorer source
by SHA-256. Scoped Git attributes preserve their LF bytes across operating systems.
`protocol_sha256` is the SHA-256 of the exact protocol file bytes, including
whitespace; moving files is harmless, rewriting a bound file requires a new hash.
This draft has no owner approval and no immutable arm manifests. Symbolic A/B
labels and synthetic build identifiers are test inputs, not frozen candidates.

Before a future authorized experiment, the owner must approve and register:

1. Case inventory and exclusions **before outputs**: cohort, family/source split,
   matrix clusters, planned item and answer-unit IDs, repeats, sample size and
   stopping rule. Keep family/source groups in one split, and related matrices in
   one cluster. All cases here are development-only inventions; no holdout is read
   or allocated. Future sample size needs a justified precision/power calculation.
2. Independent immutable A/B build SHAs and manifests; same plan, RAG snapshot,
   template, core prompt, model/settings/caps, retry/time budgets, human policy,
   rubric and input order policy. Separate caches and output directories. Record
   randomization seeds and actual effective modes; surface fallback, never relabel it.
3. G1/G4 evidence and live budget authorization, blinded rating/adjudication roles,
   artifact mapping custody, teacher clock policy, and append-only ledger storage.
   Each scheduled case/repeat has exactly one terminal row per arm, even on failure.
   Store attempts inside that row; retries never replace the original case.
4. Primary estimands, cohort-specific analysis, uncertainty method, confound
   handling, and owner-approved integrity/quality criteria. Suggested **+5 percentage
   points strict usable yield**, or **20% less teacher time with at most 2 points
   strict-yield loss**, are provisional discussion examples only. No increased false
   verification and complete integrity evidence also need an approved operational
   rule. This scorer makes no adoption decision.
5. Separate controlled ablations for core prompt, deterministic tool policy versus
   agent-selected tools, and delegation if enabled. They need their own registered
   protocols and paired ledgers; do not pool them into A/B. Record deviations and
   report confounded runs separately without deleting their original ITT rows.

Any change to rubric, IDs, eligibility, budgets or analysis after registration is
a dated amendment and a new protocol hash, with the original preserved. The draft
uses only `synthetic_stub`; mismatched effective modes or build changes within an
arm are integrity errors. A future mode/manifest contract needs separate review.

## Ledger and estimands

UTF-8 JSONL has one JSON object per nonblank line. Duplicate JSON keys, nonfinite
numbers, unknown fields, bad types and blank lines are errors. Both files have
`schema_version: 1`; the corrected output report uses `schema_version: 2`.
The scorer validates the entire schedule, not just observed
pairs: missing both arms is an error, as are missing/duplicate/extra rows, wrong
hash/build/mode, and reordered or changed planned IDs. It exits 2 on invalid input
and emits no partial report. Generated demo files use exclusive creation.

| Row field | Meaning |
| --- | --- |
| `case_id`, `repeat`, `arm` | Registered case, 1-based repeat, symbolic A/B arm |
| `protocol_sha256`, `build_sha` | Exact protocol digest; full 40-character Git SHA (synthetic stand-ins in demo) |
| `effective_mode`, `status` | Actual registered mode; complete/fail/defer/timeout/unsupported |
| `planned_ids` | Ordered `items` and `answer_units`, exactly as registered |
| `item_assessments` | Present/absent flag, five blind labels, per-unit key labels, nullable verifier acceptance |
| `metrics` | Nullable teacher minutes, USD cost, input/output tokens, attempts, end-to-end latency seconds |

Omitted item assessments are normalized to absent/unassessed, with null item and
unit scores. Omitted required row/metric fields are malformed; an unknown metric
must be explicitly null. No usage-to-price inference or null-to-zero conversion.
Represent present but unrated output explicitly with `present: true` and
unassessed labels; omission means the artifact is absent, not just unrated.
Cost covers all attempts/tools and uses a registered price/currency snapshot in a
future study. Attempts counts initiated attempts; latency is wall time from first
dispatch to terminal status, including retries/queues up to the deadline. A measured
timeout may have known latency/cost; otherwise they stay null. Missing item fields
within an assessment are errors. Unplanned or duplicate assessment IDs are errors.
Metric summaries include means, totals and known/total coverage; any unknown
observation makes that metric's mean and total null. False-verification rates
also stay null when a present artifact's acceptance verdict is unknown.

All five statuses stay in intention-to-treat denominators, including retained
partial artifacts. Per arm/cohort report pooled planned, present, assessed and
usable counts, primary rates, status counts, false verification and metric
coverage. Every count is a JSON integer, even for a one-item run.
THPT has **22 strict items / 34 answer units**:
12 single-choice, four items with four truth values each, six short answers.
Other cohorts have separate denominators and reports; never combine cohorts.
Presence does not imply assessment, and terminal `complete` is not a quality claim.

Each run's rates have the following explicit numerators and denominators:

| Rate | Numerator / denominator |
| --- | --- |
| `strict_yield` | Demonstrated usable strict items / all planned items |
| `answer_unit_yield` | Demonstrated usable answer units / all planned units |
| `completeness` | Present items / all planned items |
| `assessment_coverage` | Fully assessed items / all planned items |
| `answer_unit_assessment_coverage` | Fully assessed units / all planned units |
| `answer_unit_key_coverage` | Assessed unit keys / all planned units |
| `false_verification_rate` | Known false accepted items / accepted items, subject to the null rules below |

Full assessment requires all four non-key dimensions plus the relevant unit key;
a full item requires **every** unit key. A known failure can settle non-usability
without completing the rubric. Key coverage alone never implies full assessment.

Paired deltas are B minus A for every scheduled case/repeat, including failures.
First average repeats within each case; then weight cases equally within a cohort.
All primary `cohorts[cohort].arms[arm]` rates use these same weights, recorded as
`rate_weighting: equal_case_after_equal_repeat`. Each `paired[metric]` records the
same `weighting` and `contrast: B_minus_A` beside its mean and interval. With full
observations, primary B minus primary A equals the paired mean, up to rounding.
`runs[].scores` retains per-run rates. Arm `counts` remain pooled counts; secondary
`arms[arm].pooled_rates` explicitly pools each numerator/denominator across runs.
Do not reconstruct primary rates from those pooled counts: different case sizes
or acceptance denominators can reverse the sign. All coverage rates follow the
same primary/secondary distinction. Metric means keep their complete-observation
rule; the balanced schedule gives the same equal-repeat/equal-case weights.

For false verification, a run's ratio is null with no acceptances, unresolved
accepted usability, or an unknown acceptance verdict for a present item. If any
scheduled run has a null ratio, that arm's primary mean is null; never average
only known ratios. A pooled secondary ratio can be known when some runs have no
acceptances, because it has a different denominator. The paired primary mean/CI
remains null when either arm's run ratio is unknown. Known false counts remain.

Bootstrap whole matrix clusters, retaining both arms and all repeats/cases in a
selected cluster. The seed/resample count are registered in the protocol. Report
95% percentile intervals only with at least two independent clusters and complete
paired metric observations; otherwise null with counts. Unknown values make the
corresponding primary mean/delta/interval null, rather than silently selecting
complete cases. Coverage is reported explicitly. Tiny synthetic intervals exercise
the algorithm only; they do not establish precision, significance or performance.
The registered `source_or_family_components_within_matrix` policy constructs a
graph of cases **within each cohort**: an edge means equal `source_id` **or** equal
`family_id`. Source and family identifiers use separate namespaces. All cases in
each transitive connected component must declare the same `matrix_id`; splitting
a component fails closed before ledger scoring. Matrix IDs are the explicit
resampling manifest, globally unique across cohorts. One matrix may contain
several components to declare additional dependence. This coarsening prevents
known dependencies being resampled separately; it does not guarantee wider
intervals or nominal coverage. The scorer validates the manifest instead of
silently repairing it after outcomes are observed.

Each schema-2 cohort now also reports `cluster_policy`, sorted
`dependency_components` (case-ID lists), and `matrix_clusters` (matrix to case-ID
lists). Both arms and every repeat stay together in the declared block. A single
block suppresses the interval even with many case/repeat pairs. Shared labels
across cohorts never pool observations or imply a joint cross-cohort analysis.
The supported inventory has one nonempty canonical source and family ID per
case. Multiple-source ancestry, aliases or other dependence must be resolved in
the pre-output manifest, with additional linked cases put in one matrix, before
using this draft for inference. Ambiguous or unaudited ancestry is outside the
supported scope; labels alone cannot establish independence. Future official
inference still requires an owner-audited dependency manifest.

## Running and evidence

Run from the repository root with Python >=3.10 (repo pin `.python-version` is
3.11.1). The spike uses only the standard library and changes no dependencies.
The supplied environment is Python 3.12.10; cross-version execution is not claimed.
The existing dev environment supplies Ruff 0.17.6 / pytest 9.2.0 for repository checks.

Observed locally on 2026-11-28; commands below run from the repo root. The demo
commands require new output paths (use another filename on a later run). Tests
create the ignored `artifacts/` parent automatically; for demo-only use, create it
with `python -c "from pathlib import Path; Path('spikes/phase2_issue59_benchmark/artifacts').mkdir(exist_ok=True)"`.

| Exact command | Observed result |
| --- | --- |
| `python -m unittest discover -s spikes/phase2_issue59_benchmark -p test_scorer.py -v` | 12 tests passed, including real demo/scorer CLI execution and rejection exit 2 with no partial stdout |
| `python -m ruff check spikes/phase2_issue59_benchmark` | Passed |
| `python -m ruff format --check spikes/phase2_issue59_benchmark` | Passed |
| `python spikes/phase2_issue59_benchmark/demo.py --output spikes/phase2_issue59_benchmark/artifacts/demo-final.jsonl` | 16 invented rows: A complete=8; B complete=4, fail/defer/timeout/unsupported=1 each |
| `python spikes/phase2_issue59_benchmark/scorer.py spikes/phase2_issue59_benchmark/artifacts/demo-final.jsonl --output spikes/phase2_issue59_benchmark/artifacts/report-final.json` | Exit 0; UTF-8 report contains short and THPT cohorts, normalized unassessed items, nullable metrics and paired cluster analysis |
| `python -m pytest -q` | 544 passed, 1 skipped, 7 subtests passed; one Starlette/httpx deprecation warning. TeX compilation test skipped because no terminal TeX compiler is installed |
| `python -m ruff check src tests scripts --output-format concise --statistics` | Passed |
| `python -m ruff format --check src tests scripts` | Passed; 238 files already formatted |
| `python scripts/check_repository.py` | Passed; no detected local artifacts or credentials among Git candidates |
| `python scripts/smoke_server.py` | Passed against localhost with mock provider: 4 fixture questions, 36 checks |
| `python scripts/verify.py` | Exit 1: compile step passed, then 89 existing Ruff findings in unchanged `rag_workflow`; later steps were not reached |
| `python -m ruff check rag_workflow tests scripts --output-format concise --statistics` | Confirms 89 findings: 68 E501, 13 I001, 5 B033, 3 B905; no edits to these paths |

Positive controls independently assert the arithmetic: six THPT runs per arm
give 132 planned strict items and 204 planned answer units. Invented A labels
produce 120 strict usable / 192 usable units; invented B artifacts produce 45 / 69.
An omitted deferred output has null quality scores and zero demonstrated yield.
Unknown cost/tokens stay null, recorded zero stays zero, and incomplete teacher
times suppress the primary paired mean/interval. Unequal matrix cluster sizes,
repeat averaging, row-order invariance and the one-cluster interval limitation
are tested. These counts validate software arithmetic only.

The original 2026-11-28 demo protocol digest was
`29ce65653ef1bf84ab64ba758febc4b007e3088e0c80fa8072bc761064ad733c`.
Each draft's scorer/rubric digests are retained with its protocol in Git.
The original Git preflight confirmed
branch `feat/ndmhuy/phase2-benchmark`, clean tree and HEAD/base
`962780d58f12da4d0e9aff272289fda5e1f3c27e` after `git fetch --all`; local
`main...origin/main` counts were `0 0`. The protection marker was present.

### Correction evidence, 2026-11-29

The interrupted correction was recovered on the same branch at `9238223`, with
four modified files, this new regression suite and no staged changes. After
`git fetch --all`, local `main...origin/main` was `0 10`; the task branch still
matched its pushed backup. No merge or push was performed. The source repair
below was already present; this recovery verified it and completed the evidence.

Read the independent audit and adversarial controls in
`C:/ASTRA-Phase2/repo.worktrees/ndmhuy-p2-benchmark-review-20261129` without writing
there. A byte-identical copy of the pinned audit test was executed under this
worktree's ignored `artifacts/recovery-20261129-03/tests/issue59_review/`, against
the five original files extracted with `git show` from
`923822379e2dbd3891e4afb5acca6fee01aab154`: **10 tests, three expected failures**,
exit 0. Its wrapper also ran the original 12 tests. A separate corrected snapshot
passed all **10 audit controls, zero expected failures/skips**: the three marked
assertions ran without their markers; C1 was explicitly changed from demonstrating
split-cluster acceptance to requiring rejection and one-cluster CI suppression.
The historical audit pins, audit worktree and baseline controls were unchanged.
Expected failures on the baseline demonstrate unfixed defects, not repairs.

The new standalone [regressions](../../spikes/phase2_issue59_benchmark/test_scorer_regressions.py)
adopt and extend those counterexamples without environment opt-in, another
worktree, or expected-failure markers. Against the original commit, its eight tests
reported **11 failing assertions/subtests**, exit 1; both the exact-hash and unknown
analysis-policy rejection controls passed. The schema-version assertion stopped
the new weighting test early on old code; the independent audit separately
demonstrated the actual sign reversal. Against the correction, the original 12
unchanged tests and eight regressions all passed.

Recovery commands below ran from the repository root on Python 3.12.10. The
recovery-only runner and its three audit/negative-control logs are retained under
`spikes/phase2_issue59_benchmark/artifacts/recovery-20261129-03/`. It uses exclusive
output creation, so use a new recovery directory for another replay. No historical
artifact was overwritten.

| Exact command | Observed recovery result |
| --- | --- |
| `python -B spikes/phase2_issue59_benchmark/artifacts/recovery-20261129-03/run_controls.py` | Exit 0; baseline audit 10 tests / 3 expected failures; baseline regressions 8 tests / 11 failures (expected exit 1); corrected audit 10 passed, no expected failures/skips. Each audit wrapper additionally executes the original 12 tests |
| `python -B -m unittest discover -s spikes/phase2_issue59_benchmark -p 'test_scorer*.py' -v` | Exit 0; 20 tests passed |
| `python -B -m pytest -q spikes/phase2_issue59_benchmark/test_scorer.py spikes/phase2_issue59_benchmark/test_scorer_regressions.py tests/benchmarks` | Exit 0; 30 passed, 62 subtests passed |
| `python -m ruff check spikes/phase2_issue59_benchmark` | Exit 0; passed |
| `python -m ruff format --check spikes/phase2_issue59_benchmark` | Exit 0; five files already formatted |
| `git diff --check` | Exit 0 |
| `python -B scripts/check_repository.py` | Exit 0; no detected local artifacts or credentials among Git candidates |
| `python -B spikes/phase2_issue59_benchmark/demo.py --output spikes/phase2_issue59_benchmark/artifacts/recovery-20261129-03/demo.jsonl` | Exit 0; 16 invented rows, all five ITT statuses retained |
| `python -B spikes/phase2_issue59_benchmark/scorer.py spikes/phase2_issue59_benchmark/artifacts/recovery-20261129-03/demo.jsonl --output spikes/phase2_issue59_benchmark/artifacts/recovery-20261129-03/report.json` | Exit 0; parsed JSON equals the interrupted worker's retained `report-issue59-fix-20261129.json` |
| `python -B spikes/phase2_issue59_benchmark/scorer.py spikes/phase2_issue59_benchmark/artifacts/demo-final.jsonl` | Exit 2, empty stdout, `protocol hash mismatch`; original ledger preserved |

An earlier directory-wide invocation, `python -B -m pytest -q
spikes/phase2_issue59_benchmark tests/benchmarks`, exited 1 with four collection
errors because it recursed into retained audit snapshots with duplicate module
names. Use the explicit test files above; no caches or snapshots were deleted.
The full application suite and `scripts/verify.py` were **not rerun** during this
recovery; their table above is historical evidence from the original commit.
SHA-256 comparison confirmed all 14 inventoried pre-existing artifacts/protection
and audit files unchanged, including the untracked Microsoft module cache.
No root `pip/` existed at recovery preflight; no cache cleanup was performed.

The one-item/nine-item fixture reports primary A = 2/9, B = 1/2, paired B minus A
= 5/18; explicitly secondary pooled strict yields remain 0.4 versus 0.1. Its
four-unit item additionally checks answer-unit denominators. Separate controls
check partial key rollups, each missing non-key dimension, undefined primary
false-verification ratios, and exact JSON integer types for passing, failing and
absent single-item outputs. Unknown quality/metrics and all ITT statuses retain
the original semantics; no quality zero is substituted for null.

This dated draft amendment binds the weighting and cluster policy in `analysis`,
refreshes the scorer/rubric hashes, and changes the exact protocol digest to
`d6b45efaed2ba9e917161e69e8c85e439ff55273119a097d7d7c562d038a6606`.
The scorer/rubric digests remain in `protocol.json`. Old ledgers intentionally fail
the new protocol hash; regenerate only invented demo ledgers with the amended
protocol. Git commit `9238223` retains the original evidence. Report consumers
must handle schema 2: migrate pooled arm rates to `pooled_rates`, use primary arm
rates with paired deltas, and distinguish full rubric coverage from key coverage.

### Transitive clustering amendment, 2026-11-29

Independent follow-up review of `f57b342` identified an incomplete dependency
rule. A fresh protected-worktree preflight fetched all remotes, confirmed branch
`feat/ndmhuy/phase2-benchmark` at `c753c82`, and observed local
`main...origin/main = 0 10`. The Microsoft module cache was already untracked.
The earlier coverage, weighting and integer-count repairs remain valid.

The adversarial chain is `(s1,f1) -> (s1,f2) -> (s2,f2)`: the endpoints share
neither ID but are transitively dependent. With invented paired teacher-time
deltas 1, 4 and 7, each repeated twice, the old code accepts three matrix IDs,
reports mean 4 and CI `[1, 7]`, and rejects putting all three cases in one matrix.
The amended policy rejects the split manifest, accepts the shared matrix, keeps
mean 4 and all six pairs, and reports one cluster with a null interval. This
demonstrates unjustified independent resampling, not measured CI undercoverage.

Nine new [clustering tests](../../spikes/phase2_issue59_benchmark/test_scorer_clustering.py)
cover source-only/family-only links, alternating transitivity, a bridge processed
last, separate identifier namespaces, manifest coarsening, cohort separation,
unequal cluster sizes with repeat averaging, null propagation, schedule failures,
legacy-policy rejection and CLI failure without a partial report. Two existing
assertions change deliberately: a matrix may now span sources/families, so the
old invalid-protocol mutation now crosses cohorts; the old same-source-and-family
split test expects the new component error. No assessment or weighting assertions
were relaxed. In the two-block example, case means 1, 4, 7, 11 retain primary mean
23/4 and CI `[4, 11]`, with all three linked cases sampled together.

Evidence is retained under ignored
`spikes/phase2_issue59_benchmark/artifacts/clustering-20261129-04/`. Its `baseline/`
contains the original bound files from `c753c82` (identical to `f57b342`), plus a
copy of the new tests. `run_check.py <new-log-name> <command...>` retains exclusive
command/stdout/stderr/exit logs. Commands below run from the repository root;
paths prefixed by that evidence directory are abbreviated as `<run>`.

| Exact command | Observed result |
| --- | --- |
| `python -B -m unittest discover -s <run>/baseline -p 'test_scorer*.py' -v` (before adding the new tests to the snapshot) | 20 original tests passed; `baseline-old-tests.log` |
| `python -B -m unittest discover -s <run>/baseline -p test_scorer_clustering.py -v` | Nine tests, six failures and four errors, exit 1 as the negative control; no expected-failure markers; `baseline-final-overlap-tests.log` |
| `python -B <run>/overlap_probe.py <run>/baseline <run>/probe-baseline` | Split manifest accepted, 3 clusters, mean 4, CI `[1, 7]`; merged manifest rejected |
| `python -B <run>/overlap_probe.py spikes/phase2_issue59_benchmark <run>/probe-corrected` | Split rejected; merged accepted, 1 cluster, mean 4, CI null |
| `python -B -m unittest discover -s spikes/phase2_issue59_benchmark -p 'test_scorer*.py' -v` | 29 passed, exit 0; `corrected-tests.log` |
| `C:/ASTRA-Phase2/venv/Scripts/python.exe -B -m pytest -q spikes/phase2_issue59_benchmark/test_scorer.py spikes/phase2_issue59_benchmark/test_scorer_regressions.py spikes/phase2_issue59_benchmark/test_scorer_clustering.py tests/benchmarks` | 39 passed, 69 subtests passed, exit 0; `focused-pytest-venv.log` |
| `python -m ruff check spikes/phase2_issue59_benchmark` | Passed |
| `python -m ruff format --check spikes/phase2_issue59_benchmark` | Six files already formatted |
| `python -B scripts/check_repository.py` | Passed; `repository-check.log` |
| `python -B spikes/phase2_issue59_benchmark/demo.py --output <run>/demo.jsonl` | 16 invented rows, all five statuses retained; `demo.log` |
| `python -B spikes/phase2_issue59_benchmark/scorer.py <run>/demo.jsonl --output <run>/report.json` | Exit 0; `scorer-cli.log` |
| `python -B <run>/verify_evidence.py` | 31 pre-existing files unchanged; six baseline files match `f57b342`; exact LF hash bindings valid; all original demo report fields equal after removing changed hash bindings; old ledger rejected with exit 2, empty stdout and no report |
| `git diff --check` | Passed |

The first pytest attempt through the local logger used an unqualified child
`python`, which Windows resolved to the base interpreter without pytest; it
exited 1 (`No module named pytest`). The explicit existing virtual-environment
interpreter above passed. No packages were installed. Initial formatting checks
found two long lines; formatting was applied before refreshing the scorer hash
and running the passing checks. Both environments use Python 3.12.10; Ruff is
0.17.6 and pytest is 9.2.0. Cross-version execution, the full application suite
and `scripts/verify.py` were not run for this amendment.

The amended protocol SHA-256 is
`973f8287440aa9db3539c91818c0d37b6ba65a53a3d51c7cf88f380e312f8acf`;
`scorer_sha256` is refreshed and the rubric bytes/digest are unchanged. Input
schemas stay at 1; schema-2 output adds the manifest fields described above.
Old ledgers remain bound to their old protocol and must not be rewritten to pass
the new scorer. Historical protocols, reports and test evidence remain preserved.
The 31-file preservation inventory includes `DO_NOT_DELETE.txt`, the pre-existing
Microsoft cache and all files previously under this spike's `artifacts/`.
This is a synthetic draft analysis amendment, not a team decision, owner approval,
or validation of real-data independence or interval coverage.

## Limits, dependencies and rollback

The scorer validates labels and accounting, not the mathematical truth of a human
rating. It cannot prove blinding, source independence, timing authenticity or
artifact provenance; future manifests and retained worksheets must supply that
evidence. No live provider, paid benchmark, real exam/student data, holdout,
teacher study or Agentic integration is used. No quality or speed claim follows
from the invented labels, usage, build IDs or times. Full G5 deliverables (approved
registration, immutable builds, redacted real score sheets/logs and paired report)
remain future gated work. No threshold, A/B freeze or release tag is chosen here.

There are no runtime callers or production contract changes. Roll back this
correction with a follow-up revert commit, retaining the appended session log
entry and all pre-existing files. No dependency or runtime state needs restoration. Generated local
artifacts are disposable, ignored under this spike's `artifacts/`, and are not
benchmark evidence. Preserve `DO_NOT_DELETE.txt` and all existing files.
