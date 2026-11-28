# Issue #54: offline Solver fixtures before G1

This is a runnable synthetic replay for the Solver/runner owners reviewing
[issue #54](https://github.com/ndmhuy/ASTRA/issues/54). It is **pre-G1 offline evidence**,
not an official Agentic branch, integration, model benchmark, or G3 acceptance.

Base inspected: `962780d58f12da4d0e9aff272289fda5e1f3c27e`.
Worktree: `C:\ASTRA-Phase2\repo.worktrees\ndmhuy-phase2-issue54`.
Branch: `feat/ndmhuy/phase2-solver-fixtures`. After `git fetch --all`, HEAD,
`origin/main`, and the merge base matched that SHA, `main...origin/main` was `0 0`,
the tree was clean, and the ignored `DO_NOT_DELETE.txt` marker was present.

## Contract and boundary findings

Read before implementation:

- [`Question`, `Solution`, `SingleQuestionSolutions`](../../src/exam_baseline/thpt/models.py)
  and [short-answer constraints](../../src/exam_baseline/thpt/short_answers.py).
  Reuse these types; only the spike envelopes are new. A non-solved `Solution` still
  requires an answer string, so ambiguous/unsolvable replay entries use `unresolved`.
- [`SolverAgent`](../../src/exam_baseline/thpt/agents.py),
  [orchestrator comparison/coverage](../../src/exam_baseline/thpt/orchestrator.py),
  and [`student_view`](../../src/exam_baseline/thpt/rendering.py).
  The student projection excludes Composer answers, solutions, and illustration requests.
- [`JobManager`](../../src/exam_baseline/ui/jobs.py): `_thpt_solver_input`,
  `verify_question`, `_current_solutions`, `_question_verification`, `_publish_contract`,
  `approve`, and `export`; [contract hashing/snapshots](../../src/exam_baseline/thpt/contract_artifacts.py)
  and [source publication/recovery](../../src/exam_baseline/ui/exam_source.py).
  At this base, `verify_question` validates revision and stable question ID, saves
  `solutions`, and returns the package. It does not republish the contract or update
  its revision/hash/approval binding. Publication consistency remains
  [Phase 1 issue #46](https://github.com/ndmhuy/ASTRA/issues/46).
- Existing [generation](../../tests/thpt/test_generation.py),
  [job verification/export](../../tests/api/test_ui_jobs.py),
  [question approval](../../tests/api/test_ui_question_approval.py),
  [preview](../../tests/api/test_ui_preview.py), [Word export](../../tests/api/test_word_export.py),
  and [vision transport](../../tests/providers/test_vision.py) tests.

## Prototype behavior

[`pilot.py`](../../spikes/phase2_issue54_solver/pilot.py) uses immutable, versioned
task/scope envelopes and typed `Finish | Defer`. Each question gets a fresh fake
runner/provider with no history. The provider receives only the existing student
projection, scope/policy metadata, and observations issued in that session. Image
data is never passed; a question requesting an illustration defers before any fake
provider turn. P1/P2 are outside this pilot's supported scope.

The fixture provider scripts either finish directly or request the single allowlisted
pure tool, `calculate_rational`. It accepts two bounded integers, uses exact fractions
and decimal-comma output, and reports zero denominators/non-terminating decimals as
tool errors. There is no expression evaluator, shell, network, recursive API call,
job creation, SDK, admission, or accounting ledger. Versioned fixture policy caps
steps, tool calls, and integer sizes. A changed tool observation changes the scripted
next step from Finish to Defer; this demonstrates fake control flow, not model agency.

The adapter checks the result envelope and code-issued receipt registry against job,
task, role, question, revision, student input digest, policy digest, and scope.
Foreign, stale, modified, missing, duplicate, or failed receipts cannot authorize a
`Solution`. A valid Finish becomes exactly one existing `SingleQuestionSolutions`
entry with the requested ID; solved P3 answers must retain the existing numeric,
decimal-comma and length rules. Defer carries no fabricated Solution or answer.

`FakePublication` is an in-memory example using the existing `compare_answer` and
canonical `content_hash` functions. It keeps the Composer key as the comparison
source. Changed verification status changes simulated revision/hash and clears
approval; an identical status is idempotent. In this example, Defer maps to PENDING.
Export requires an explicit simulated teacher approval bound to the current revision
and hash. This is a test double, not a schema-valid official student-paper bundle or
a fix for #46. No approval/publication policy decision is made for production.

## Synthetic cases and observations

[`fixtures.json`](../../spikes/phase2_issue54_solver/fixtures.json) contains only authored
math examples and fake scripts. Each generated question envelope records a synthetic
source ID, fake model name, and fixture-only validation status. Difficulty is an
author's fixture label, not a calibrated difficulty result. Dummy numeric Composer
keys on deliberately invalid/underspecified items satisfy the current `Question`
shape; they are not mathematical ground truth.

| Case | Typed outcome | Comparison | Fake turns / tool receipts |
| --- | --- | --- | --- |
| valid_easy: 2 + 3 | Finish / solved / 5 | matched | 1 / 0 |
| valid_decimal: -5 / 4 | Finish / solved / -1,25 | matched | 1 / 0 |
| valid_hard: (1 + ... + 20) / 8 | Finish / solved / 26,25 | matched | 2 / 1 |
| ambiguous: the real root of x² = 4 | Finish / ambiguous | needs_recheck | 1 / 0 |
| intentionally_unsatisfiable: real x² + 1 = 0 | Finish / unsolvable | needs_recheck | 1 / 0 |
| model_error | Defer / model_error | needs_recheck | 1 / 0 |
| explicit_defer: unspecified constant | Defer / insufficient_information | needs_recheck | 1 / 0 |
| wrong_answer_control: 2 + 3 reported as 6 | Finish / solved / 6 | mismatched | 1 / 0 |

Observed replay: all 8 expected outcomes matched; 6 Finish and 2 Defer. Four entries
claim solved (4/8 coverage), with three correct and one deliberately wrong answer;
only the three matching answers become simulated VERIFIED. The wrong answer and
invalid-item controls produce zero false VERIFIED states in this fixture set.
All 8 remain unapproved. External requests: zero; live cost, latency, accuracy and
uplift: unmeasured. These counts are script/guard observations, not model performance.

## Exact commands and local results (2026-11-28)

Run from the worktree root in PowerShell with the existing environment. No dependency
files were changed and no installation/download was needed. Observed environment:
Windows, Python `3.12.10`, pytest `9.2.0`, Ruff `0.17.6`. The repository pins Python
`3.11.1`; these results do not establish pinned-version or binary MAS compatibility.

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
python -m spikes.phase2_issue54_solver.pilot
python -m pytest -q spikes/phase2_issue54_solver
python -m ruff check spikes/phase2_issue54_solver
python -m ruff format --check spikes/phase2_issue54_solver
python -m pytest -q tests/thpt/test_generation.py tests/api/test_ui_question_approval.py tests/providers/test_vision.py tests/api/test_ui_jobs.py tests/api/test_ui_preview.py tests/api/test_word_export.py
python scripts/check_repository.py
python -m pip check
python scripts/verify.py
git diff --exit-code 962780d58f12da4d0e9aff272289fda5e1f3c27e -- rag_workflow tests scripts
```

- Replay entry point: exit 0, table above, all `matches_expected=true`.
- Spike tests: **32 passed**. Controls cover blind input under private-data mutation,
  no images/history/other questions, unsupported scopes, fresh sessions, direct/tool
  choices, observation-driven defer, exact arithmetic, model/schema errors, resource
  limits, correct/wrong-scope/forged/stale receipts, P3 format, singleton output,
  simulated publication hashes/idempotency and teacher approval. Socket, HTTP send,
  and subprocess launch are blocked while the complete replay runs in its offline test.
- Spike Ruff lint and format checks: passed.
- Existing selected offline suite: **37 passed**, one upstream Starlette/httpx
  deprecation warning. Before edits, the first three test files above separately
  passed **12 tests** with the same warning.
- Repository artifact/credential guard: passed.
- Installed dependency check: `No broken requirements found.`
- `scripts/verify.py`: compileall passed, then stopped with exit 1 on **89 existing
  Ruff diagnostics**, all in `rag_workflow` (68 E501, 13 I001, 5 B033, 3 B905).
  Its later format/unittest/Node stages did not run. The final `git diff` command
  exited 0, confirming its input paths are unchanged from the pinned base.
  No unrelated lint fixes were made. The full verification is not green.

## Integration dependencies, limitations and rollback

[G1 / #52](https://github.com/ndmhuy/ASTRA/issues/52) must approve/freeze the Fixed
baseline, its Phase 1 fixes, render evidence, supported environment, and release
manifest before any official B branch or parity claim. #46 must settle and implement
verification publication, snapshot/hash, and approval behavior before wiring this
adapter into the existing `verify_question` boundary. That method must not become a
tool or recursively create another generation job.

[G2 / #53](https://github.com/ndmhuy/ASTRA/issues/53) must provide the approved runner
contract, SDK/ADR, immutable server task, real receipt authority, admission/reservation,
physical-request accounting including repairs/retries, cancellation/timeout/lease
semantics, tracing policy, and flag-off parity. The local `issue54-*` envelopes are
disposable examples; they do not establish the G2 contract or prove no double ledger
under integration.

After those dependencies, G3 still needs an authorized, budgeted, pre-registered
fixed-question comparison reporting correct/wrong, false verification, coverage,
defer, and cost over every case. No live ASTRA, model, gateway, SDK or G3 run occurred.
Real teacher UI, official snapshot publication, restart/durability, cancellation,
concurrency, live usage accounting and end-to-end tool receipt transport are untested
by this spike. Existing preview/export regressions passed but do not supply new
representative render evidence. P1/P2 answer/label parity and real gateway image
delivery remain future gates before expanding beyond P3 text. All production roles
and dependencies remain as they were at the base.

Rollback: the spike is not imported by production. To stop using it, stop invoking its
module/tests. If the local change is later adopted and must be undone, revert its
scoped implementation commit through normal review while retaining the append-only
AI log. No data migration, role flag, dependency rollback or external cleanup is needed.
Preserve the worktree protection marker and existing files.

AI assistance: Codex authored the synthetic replay, tests and this note; the commands
and results above were observed locally. Human line-by-line review remains outstanding
before any future push, as required by AGENTS.md. This assignment ends with a local
commit, with no push or PR.
