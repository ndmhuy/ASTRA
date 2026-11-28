# Issue #55: offline Composer fixture and adapter

For ASTRA reviewers assessing the Composer experiment before G1. This is **pre-G1
offline evidence only**, not issue completion, Agentic integration, G2 or G3 evidence.
The prototype lives entirely in
[`spikes/phase2_issue55_composer/`](../../spikes/phase2_issue55_composer/).
The only existing file changed is the required append-only AI session log.

## Baseline and contracts inspected

On 2026-11-28, after `git fetch --all`, the branch was
`feat/ndmhuy/phase2-composer-fixtures`. HEAD, `origin/main`, and
`git merge-base HEAD origin/main` were all
`962780d58f12da4d0e9aff272289fda5e1f3c27e`.
`git rev-list --left-right --count main...origin/main` returned `0 0`.
`git status --short --untracked-files=all` was empty;
`git status --short --ignored=matching --untracked-files=all` showed only the protected
`!! DO_NOT_DELETE.txt` marker. The marker was read and preserved.

Inspected the public descriptions of issues [#55](https://github.com/ndmhuy/ASTRA/issues/55)
and [#42](https://github.com/ndmhuy/ASTRA/issues/42), and these current contracts:

- [`thpt/planner.py`](../../src/exam_baseline/thpt/planner.py),
  [`thpt/models.py`](../../src/exam_baseline/thpt/models.py): full objective/level in
  `Slot`, fixed `RagPassage`, ordered 22-slot `Request`, question/choice shape checks.
- [`thpt/agents.py`](../../src/exam_baseline/thpt/agents.py),
  [`thpt/orchestrator.py`](../../src/exam_baseline/thpt/orchestrator.py): section and
  targeted correction contracts, ID/count/order binding and answer comparison.
- [`draft/models.py`](../../src/exam_baseline/draft/models.py),
  [`draft/validation.py`](../../src/exam_baseline/draft/validation.py),
  [`core/validation.py`](../../src/exam_baseline/core/validation.py), pipeline contracts,
  validators and student views: structured provenance, deterministic shape checks and
  explicit limits on semantic claims. The MAS result envelope is described in the
  [existing I/O contract](../mas/ASTRA_MAS_IO_CONTRACT.md); it is not executed here.

The adapter imports existing `Slot`, `RagPassage`, `Question`, `Section`, `Model` and
`normalized_text`. Its versioned candidate/observation/fake-receipt envelopes are local
spike contracts. Its two-question scope is not a full native 22-slot `Request` or a
twelve-question `MultipleChoiceSection`; full-exam coverage is not demonstrated.

## Fixture, policy and observed behavior

All content is invented, including the fixed evidence source `synthetic-tank-v1`.
The frozen slot has an **829-character objective**, level `VD`, and explicit student
work: derive net rate, construct volume model, solve time, check domain and units.
The valid stem supplies the initial volume and both flows but no model equation.
The toy arithmetic independently gives `(50 - 20) / (5 - 2) = 10` minutes, uniquely
option B. The key, keyed option value, private solution, slot ID, curriculum IDs,
entire objective, required work and accepted evidence remain locked.

The runnable path observes and changes its next action as follows:

| Candidate / observation | Next action |
| --- | --- |
| Missing drain condition / `missing_condition` | Repair conditions |
| Both flows, but supplies the model / `work_given` | Repair student work |
| Both flows, no supplied model / `valid` | Check toy arithmetic and distractors |
| Feasible unique answer / `math_agreed` | Prepare target patch for teacher |

The configuration allows **three validation attempts and six total actions**; repairs
and arithmetic calls consume actions too. Exhaustion, unsupported prose, schema or
binding errors, duplicates and arithmetic disagreement defer to the teacher without
patching. A disagreement never grants authority to rewrite the key. Tests inject a
different observation and verify a different run, rather than merely checking a fixed
sequence. Reducing either budget and repeating a repair also has explicit controls.

Duplicate policy: use the existing conservative NFKC/case/whitespace normalization,
which preserves mathematical operators. Reject repeated question fingerprints within
a run and stem matches against outside questions. Candidate history and the short
objective-evidence claim cannot evade replay detection. Every validation attempt,
including duplicates, consumes budget. This is lexical detection, not semantic
paraphrase detection. Numeric toy distractors also must be finite and numerically
distinct, so `$10$` and `$10.0$` cannot create two correct choices.

Patching supports **only target ID P1-1**, with exactly the checked content. There is
no passage editing or dependency-closure implementation. Shared-passage edits require
a separate closure contract before use. The patch reuses the existing `Section`
validator and retains the outside question P1-2. Tests reject extra/missing IDs and
unchecked content, and compare every outside-question digest before and after.
The plan and evidence snapshots also remain identical throughout the run.

Code issues receipts marked `fake: true`, `issuer: offline-scripted-code`, bound to
the candidate, frozen plan and evidence digests. An in-memory issuance record rejects
forged, cross-adapter, changed or unsuccessful receipts. These are unsigned local
fixtures, not broker receipts, credentials or teacher approvals. The semantic findings
are scripted for the three known stems; unknown stems defer. The arithmetic oracle
uses frozen synthetic givens and does not parse arbitrary prose. No blind Solver
check is demonstrated; Solver access and privacy integration remain future work.

Observed reproducible digests (SHA-256 of sorted compact JSON, not RFC 8785):

```text
plan:     fe66c3d9b678ed261e240d79cbd54cc306b1044ced921fb7b6e875fb142e0786
evidence: 48cbc0d88e15b130dedc6fe67e57a593032ba84b1f705983c3a69c33d9ead76d
P1-2:     b1142ad9e251d10ea63a0368af3a45489f6be8e67ddfaaa54dd140cd570a0a59
```

## Commands and results

Run from the worktree root, using the already installed environment. Observed Windows
CPython **3.12.10**, Pydantic **2.14.4**, pytest **9.2.0**. The repository's
`.python-version` requests 3.11.1; this run does not verify that interpreter or the
CPython 3.11 MAS bytecode. No installation or dependency/lockfile changes were made.
The prototype needs only the standard library and existing Pydantic/THPT contracts;
pytest and Ruff are existing verification tools.

| Exact command | Observed result |
| --- | --- |
| `python --version` | Python 3.12.10 |
| `python -m pip check` | No broken requirements found |
| `python -m spikes.phase2_issue55_composer` | Exit 0; JSON: `prepared_for_teacher`, 3 candidates, 6 actions, 4 fake receipts, equal outside digests; human review required, no export |
| `python -m pytest -q spikes/phase2_issue55_composer` | 26 passed |
| `python -m ruff check spikes/phase2_issue55_composer` | All checks passed |
| `python -m ruff format --check spikes/phase2_issue55_composer` | 3 files already formatted |
| `python -m pytest -q tests/thpt/test_generation.py tests/thpt/test_content.py tests/core/test_validation.py tests/draft/test_draft.py tests/pipeline/test_agents.py tests/architecture/test_boundaries.py tests/tooling/test_repository_check.py` | 104 passed |
| `python scripts/verify.py` | Exit 1 after compile succeeded: existing RAG lint has 89 errors; later stages were not reached |
| `python -m ruff check rag_workflow tests scripts --statistics` | Same 89 errors: 68 E501, 13 I001, 5 B033, 3 B905 |
| `python -m unittest discover -s tests -v` | Run separately after the verifier stopped: 61 tests, OK; includes temporary localhost fixture servers |
| `python scripts/check_repository.py` | Exit 0; no detected local artifacts or credentials |
| `git diff --exit-code HEAD -- rag_workflow tests scripts src pyproject.toml requirements.txt requirements-dev.txt requirements-tested.txt` | Exit 0; existing verification inputs and production/dependency paths unchanged |

The 26 spike tests include execution of the actual module entry point with socket
connection/DNS methods and subprocess creation replaced by failing stubs. The normal
entry point was also run directly and its JSON inspected. Initial spike lint issues
were corrected and its final lint/format checks passed. The unrelated RAG lint errors
were not changed. Full repository pytest, render/export, MAS execution, live services,
SDK/admission integration and A/B quality/cost measurements were not run.

## Limits, dependencies and rollback

This only demonstrates bounded offline control and scope integrity for one invented
text-only multiple-choice slot. It provides no general mathematical/semantic accuracy,
difficulty calibration, production receipt security, render correctness or uplift
measurement. There are no model/gateway calls, runtime flags, Agentic imports,
retrieval-on-demand, real exam/student data or publication. `prepared_for_teacher`
is a local fixture result; teacher approval remains necessary for any later export.

Future integration depends on a team-approved exact G1 Fixed SHA, G2 runner/tool and
receipt/admission contracts, and G3 Solver gates before enabling Composer on B. This
spike neither changes those gates nor chooses their SDK or runtime policy.

Rollback: stop invoking the standalone module. If committed changes later need
removal, use a normal revert of the local spike commit; preserve the append-only
session log entry and protected marker. No runtime flag, production change, dependency
installation or data migration needs reversal. This session does not push or open a PR.
