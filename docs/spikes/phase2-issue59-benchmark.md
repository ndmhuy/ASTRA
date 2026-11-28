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
`schema_version: 1`. The scorer validates the entire schedule, not just observed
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
partial artifacts. Per arm/cohort report planned, present, assessed and usable
counts, strict-item yield, answer-unit yield, completeness, status counts, false
verification and metric coverage. THPT has **22 strict items / 34 answer units**:
12 single-choice, four items with four truth values each, six short answers.
Other cohorts have separate denominators and reports; there is no pooled accuracy.
Presence does not imply assessment, and terminal `complete` is not a quality claim.

Paired deltas are B minus A for every scheduled case/repeat, including failures.
First average repeats within each case; then weight cases equally within a cohort.
Bootstrap whole matrix clusters, retaining both arms and all repeats/cases in a
selected cluster. The seed/resample count are registered in the protocol. Report
95% percentile intervals only with at least two independent clusters and complete
paired metric observations; otherwise null with counts. Unknown values make the
corresponding primary mean/delta/interval null, rather than silently selecting
complete cases. Coverage is reported explicitly. Tiny synthetic intervals exercise
the algorithm only; they do not establish precision, significance or performance.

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

The demo protocol digest is
`29ce65653ef1bf84ab64ba758febc4b007e3088e0c80fa8072bc761064ad733c`.
Its scorer/rubric digests are stored in `protocol.json`. Git preflight confirmed
branch `feat/ndmhuy/phase2-benchmark`, clean tree and HEAD/base
`962780d58f12da4d0e9aff272289fda5e1f3c27e` after `git fetch --all`; local
`main...origin/main` counts were `0 0`. The protection marker was present.

## Limits, dependencies and rollback

The scorer validates labels and accounting, not the mathematical truth of a human
rating. It cannot prove blinding, source independence, timing authenticity or
artifact provenance; future manifests and retained worksheets must supply that
evidence. No live provider, paid benchmark, real exam/student data, holdout,
teacher study or Agentic integration is used. No quality or speed claim follows
from the invented labels, usage, build IDs or times. Full G5 deliverables (approved
registration, immutable builds, redacted real score sheets/logs and paired report)
remain future gated work. No threshold, A/B freeze or release tag is chosen here.

There are no runtime callers or production contract changes. Roll back with a
follow-up commit removing only the new spike files and this document; retain the
appended session log entry. No dependency or runtime state needs restoration. Generated local
artifacts are disposable, ignored under this spike's `artifacts/`, and are not
benchmark evidence. Preserve `DO_NOT_DELETE.txt` and all existing files.
