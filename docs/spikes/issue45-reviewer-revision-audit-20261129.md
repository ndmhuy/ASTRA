# Issue #45: Reviewer view, revision and duplicate audit

Independent review proposal for ASTRA maintainers, 2026-11-29, FAMILY-PC.
Scope: GEN-02/03/05 only, with synthetic/offline evidence. This is not G1 approval
or official Phase 2 integration evidence. User-supplied issue #45 snapshot is the
acceptance reference; no GitHub write, publication, live model or gateway call.

Recovery note, 2026-11-29: this report was found untracked after the interrupted
worker. Its historical command claims are retained below as inherited notes, not
as a receipt from that worker. The recovery section records new observations,
reconciles the three existing commits, and identifies checks still blocked.

## Baseline and relation to the revert

- Task branch: `fix/ndmhuy/p1-reviewer-20261129` in the assigned worktree.
- `git fetch --all` succeeded before editing. `HEAD` and `origin/main` were
  `cc4d3ffffc3ec0a2ab31b4a7865c2b1ade2f3302`; `HEAD...origin/main` was `0 0`.
  `main...origin/main` was `0 10`. Local `main` was not changed.
- Read `AGENTS.md`, relevant implementation, existing tests, checks and log script.
  `DO_NOT_DELETE.txt` was present and preserved.
- `git show --stat a5377fc` confirms #62 reverted application/test changes of #60
  (`9d0dec0`) while retaining AI logs. `git diff 9d0dec0^1 9d0dec0 --
  src/exam_baseline/pipeline/views.py src/exam_baseline/thpt/orchestrator.py`
  was inspected as historical evidence, not applied as a patch.
- The supplied two-phase ZIP / `02_FINDINGS_GENERATION.md` /
  `test_generation_audit.py` were not found in the available `C:/ASTRA-Phase2`
  files. Their contents were not independently reviewed. New reproductions below
  use repository synthetic helpers, not an assumed copy of that audit.

## Root causes and narrow changes

1. `src/exam_baseline/pipeline/views.py:reviewer_view` explicitly selected matrix,
   format and visual requirements but omitted `context.instructions` and
   `context.custom_requirements`. Add those two fields to the existing allowlist.
   Do not forward the raw context, question bank, evidence or raw Composer prompt.
2. `src/exam_baseline/thpt/orchestrator.py:run` compared stems with
   `casefold().strip()`. Interior whitespace and Unicode equivalents escaped the
   gate. Use the existing `core/text.py:normalized_text` for NFKC, case and
   whitespace normalization. It originally stripped terminal `.?!`; the factorial
   follow-up below reproduces and corrects that terminal-operator collision.
   This remains lexical comparison, not semantic or mathematical equivalence.
3. Native `review_issues` persisted from r1 while `solver_agreement` was replaced
   at r2, with no explicit reviewed/final revision relationship. The handoff note
   selected its correction warning from the configured revision limit rather
   than the revision actually delivered. Bind the review to r1 and construct
   final handoff metadata from the final questions and existing comparison result.

The initial proposal changes only two production files. The factorial follow-up
below changes shared `core/text.py` separately. The initial proposal overlaps the
independently justified view and duplicate lines from #60, and extends its
incomplete handoff metadata. No revert-of-#62, Solver parser/correction, admission/recovery, budgets,
SDK, tag or release changes are included. The shared native orchestrator also
serves VACT; the related VACT tests are included in regression verification.

## Contract and handoff interpretation

Native `_internal/result.json` and `dap_an_va_loi_giai.json` gain additive fields:

- `reviewed_revision`: revision actually fully reviewed (1).
- `final_revision`: delivered revision; existing `revision` is retained.
- `review_covers_final_revision`: equality of those revision identities.
- `solver_agreement`: final deterministic comparison, also included with answers.
- `final_solver_unresolved_ids`: final mismatched, ambiguous/unsolvable or
  unparsed IDs in matrix order. This uses the existing comparison semantics;
  it does not certify parser completeness, correctness or independence of a model.
- `final_review_issues`: r1 findings when r1 is final; `null` when final r2 has
  not been fully reviewed. `null` does not mean an empty or resolved issue list.
- `checks_not_performed`: full final review when r2 is final, plus LaTeX
  compilation and human review in all cases.

Original r1 `review_issues` and `_internal/revision_1/review.json` are preserved.
No r2 review file or second Reviewer call is created. `KIEM_TRA.txt` identifies
reviewed/final revisions, final unresolved IDs and checks still pending; an
unchanged r1 is no longer described as an unreviewed correction. Execution
completion continues to mean `pending_human_review`, never approval.

No provider response schema, model version, checkpoint version or tracking policy
changes. New completed runs preserve metadata on completed resume. The existing
completed-checkpoint fast path returns older reports unchanged: historical runs
without these fields are not migrated and must not be treated as newly verified.
Consumers must tolerate additive fields and distinguish `null` from `[]`.

## Reproduction and controls

`tests/issue45/test_reviewer.py` is the task-specific test path. Fixed r1/r2
synthetic Composer content and Solver responses use the repository's synthetic
question/request helpers. The fake Reviewer requests a cognitive-demand repair
independently of Solver parsing. Real orchestrators and agent serialization run;
providers are in-memory fakes, not live model substitutes represented as results.

- Generic boundary: assert the exact allowlist in the actual provider request,
  including allowed instruction, custom-requirement and matrix sentinels. Private
  course, bank stem/key/solution/metadata, evidence and raw-prompt sentinels are
  absent from the serialized Reviewer request.
- Native: no correction, r2 correction with no Solver conflicts, r2 with a
  mismatch/ambiguous/unparsed trio, and correction requested with a one-revision
  limit. Assert actual final content, r1 review binding, final unresolved IDs,
  identical metadata across saved report/answers/note, pending human review,
  unchanged call counts and completed resume without another Reviewer call.
- Native Solver sees actual student payloads without answer/solution fields or
  private Composer/statement solution sentinels.
- Cross-section duplicate controls: interior spaces, newline, decomposed accent
  and NFKC fullwidth character must reject before review/final delivery. Distinct
  `$x+1$` and `$x-1$` must still complete. Streaming may already have solved
  sections before the whole-exam duplicate gate; this proposal does not promise
  a zero-provider-call duplicate rejection.

## Inherited verification notes

This table and its setup-failure narrative were present at restart. Results not
explicitly repeated in the recovery section have not been independently rerun.

Windows Python 3.12.10, pytest 9.2.0, Ruff 0.17.6. This differs from the pinned
`.python-version` (3.11.1) and is not the CI OS/Python matrix.

| Command / stage | Observed result |
| --- | --- |
| `python -m pytest -q tests/pipeline/test_agents.py tests/thpt/test_generation.py tests/thpt/test_runtime.py` before changes | 42 passed, 2.27 s |
| `python -m pytest -q tests/issue45/test_reviewer.py --tb=line --basetemp=.pytest_cache/issue45/before-valid` before production change | 9 failed, 1 passed, 2.07 s: missing allowed fields, missing revision metadata, four missed duplicates; different-operator control passed |
| Same task-specific tests after production change (`--tb=short --basetemp=.pytest_cache/issue45/after-1`) | 10 passed, 2.09 s |
| `python -m pytest -q tests/issue45 tests/pipeline tests/thpt tests/vact --tb=short --basetemp=.pytest_cache/issue45/related` | 155 passed, 1 skipped, 25.74 s; skip: terminal TeX compiler unavailable |
| `python -m ruff check src tests scripts` | Passed |
| `python -m ruff format --check src tests scripts` | 239 files already formatted |
| `python -m pip check` | No broken requirements |
| `python scripts/check_repository.py` | No detected local artifacts or credentials in Git candidates |
| `python scripts/verify.py` (portable `verify.sh` entry point) | Compileall passed; stopped at 89 existing Ruff errors in unchanged `rag_workflow`; later checks not reached |
| `python scripts/smoke_server.py` with task-worktree `src`/root in transient `PYTHONPATH` | Mock localhost HTTP entry point: 4 questions, 36 checks passed |
| `python scripts/smoke_mas.py` with same transient local import path | Failed: packaged MAS requires CPython 3.11; current interpreter is 3.12.10 |

Failures during setup are also recorded: `rg` and `py` launcher were unavailable;
used PowerShell file search instead. First draft test incorrectly searched Solver
output schema for `answer`; fixed to inspect student questions (initially 10
failures, not valid product regression evidence). First explicit local basetemp
attempt had 10 setup errors because its parent did not exist; created the parent
and reran with a fresh path. A 101-character new source line failed Ruff and was
split before the passing lint check. First commit failed for missing Git identity;
subsequent commits used command-local existing repository author attribution,
without changing Git configuration/authentication. First smoke import resolved
the separately installed checkout; repeated with explicit task-worktree imports
and confirmed the modified orchestrator path before accepting the result.

New pytest artifacts are isolated under ignored `.pytest_cache/issue45` after
the initial default-temp runs. PowerShell created an untracked module-analysis
cache at `Microsoft/Windows/PowerShell/ModuleAnalysisCache`; it is preserved and
excluded from commits. No preexisting work or guard file was deleted.

## Review, rollback and remaining gates

Local commits separate failing reproduction tests from the application proposal.
Codex assisted the audit, tests, code and report; a member must read every changed
line before the supervisor pushes. No task-specific AI session entry was present
at restart; the recovery session records its own observations through
`tools/agent-log.sh` in `agent-log/ndmhuy.log`. The worker does not push or open a PR.

Rollback for a future authorized integrator: revert the proposal application
commit; it touches only the two source files and the final-content assertions.
Revert the separate reproduction-test commit as well if reverting behavior is
intended, since those tests deliberately enforce the new behavior. Preserve
append-only logs and this evidence; do not undo #62 or rewrite shared history.

G1 remains unapproved until the team supplies the exact approved Fixed SHA and
A tag. No G1-G5 pass is claimed. Phase 2 integration, SDK/tag/release decisions,
CI on supported interpreters/OSes, human code review and human exam inspection
remain external gates. No paid experiment, real/student data, new copyrighted
fixture, live provider/model/gateway call or authentication change was made.

## Recovery verification and receipt, 2026-11-29

### Reconciled state

Read the repository instructions, original assignment, both recovery prompts,
this untracked report, all four changed source/test files, adjacent implementation
and tests, verification scripts, CI configuration, revert history and log script
before editing. No additional scoped `AGENTS.md` was found for these paths.

`git fetch --all` succeeded. At recovery start:

- Branch: `fix/ndmhuy/p1-reviewer-20261129`.
- HEAD: `7cc00bc1d073ac4eba419dc2c72c0a0f215fe122`.
- `origin/main`: `cc4d3ff`, the #62 revert merge; dispatch baseline unchanged.
- `git rev-list --left-right --count HEAD...origin/main`: `3 0`.
- `git rev-list --left-right --count main...origin/main`: `0 10`.
- No staged or unstaged tracked changes. Untracked files were this report and
  `Microsoft/Windows/PowerShell/ModuleAnalysisCache`.

Preserved and reviewed all three existing commits:

| Commit | Role |
| --- | --- |
| `daba0f5` | Synthetic issue #45 reproductions and positive controls |
| `e1c7e75` | Two-file production proposal and final-content assertions |
| `7cc00bc` | Final conflict resolution/persistence and paused correction controls |

The final commit adds nine tests, bringing the task-specific suite to 19 tests
across `tests/issue45/test_reviewer.py` and `test_handoff_recovery.py`. These cover
all four r1 unresolved categories with/without correction and a paused r2 resume
that must reuse exactly one full r1 review. No further production or test edits
were justified by this recovery review. Only this report and the session log are
new recovery commit content. Existing protected/cache/environment content,
including `DO_NOT_DELETE.txt`, `Microsoft/`, `pip/` if present and environments,
is outside the commit scope; nothing was removed or cleaned.

### Newly observed commands and results

Commands ran from the protected worktree using the existing
`C:/ASTRA-Phase2/venv/Scripts/python.exe` (CPython 3.12.10, pytest 9.2.0).
For tests and smoke commands the child PowerShell process set only its transient
`PYTHONPATH` to this worktree's `src` and root. A here-string import diagnostic
confirmed `exam_baseline.thpt.orchestrator.__file__` resolves inside this worktree.
Fresh pytest basetemp paths were checked for absence before use; original pytest
artifacts were retained. No package install or environment replacement was used.

| Command | Newly observed result |
| --- | --- |
| In-memory baseline recipe below | Expected exit 1: **9 failed, 1 passed**, 2.03 s. Missing allowed instructions, missing revision metadata, four missed duplicate variants; distinct-operator positive control passed. |
| `python -m pytest -q tests/issue45 tests/pipeline tests/thpt tests/vact --tb=short --basetemp=.pytest_cache/issue45/recovery-03-related -o cache_dir=.pytest_cache/issue45/recovery-03-cache` | Exit 0: **164 passed, 1 skipped**, 29.52 s. All 19 issue #45 tests are included. Skip: `tests/pipeline/test_rendering.py:30`, no terminal TeX compiler. |
| `python -m ruff check src tests scripts` | Exit 0: all checks passed. |
| `python -m ruff format --check src tests scripts` | Exit 0: 240 files already formatted. |
| `python -m pip check` | Exit 0: no broken requirements. |
| `python scripts/check_repository.py` | Exit 0: no detected local artifacts or credentials in Git candidates; values were not printed. |
| `python scripts/verify.py` | Exit 1: compileall passed, then Ruff failed with 89 errors in `rag_workflow`. Format, unittest and optional Node stages were not reached. |
| `python -m ruff check rag_workflow --statistics` | Exit 1: 68 E501, 13 I001, 5 B033, 3 B905; confirms the 89-error root cause. |
| `git diff --exit-code origin/main -- rag_workflow` | Exit 0: those files are unchanged from the fetched revert baseline. |
| `python scripts/smoke_server.py` | Exit 0: mock localhost HTTP entry point, 4 questions and 36 checks passed. Server stopped by the script. |
| `python scripts/smoke_mas.py` | Exit 1: local `src/astra_mas/__init__.py:6` rejects CPython 3.12; packaged planner requires CPython 3.11. No provider request occurred. |
| `git diff --check origin/main...HEAD` before documentation commit | Exit 0. |

The baseline reproduction used the actual fetched production sources in memory
only; it did not switch branches or replace any worktree file. From PowerShell,
after setting the transient local `PYTHONPATH`, pipe this Python here-string to
`python -` (use a new ignored basetemp/cache path for another run):

```python
import importlib
import subprocess
import sys
from pathlib import Path
import pytest

root = Path.cwd()
for name, relative in (
    ('exam_baseline.pipeline.views', 'src/exam_baseline/pipeline/views.py'),
    ('exam_baseline.thpt.orchestrator', 'src/exam_baseline/thpt/orchestrator.py'),
):
    module = importlib.import_module(name)
    assert Path(module.__file__).resolve() == (root / relative).resolve()
    source = subprocess.check_output(
        ['git', 'show', 'origin/main:' + relative]
    ).decode('utf-8')
    exec(compile(source, 'origin/main:' + relative, 'exec'), module.__dict__)
sys.exit(pytest.main([
    '-q', 'tests/issue45/test_reviewer.py', '--tb=line',
    '--basetemp=.pytest_cache/issue45/recovery-03-baseline',
    '-o', 'cache_dir=.pytest_cache/issue45/recovery-03-baseline-cache',
]))
```

### Failure investigation and limits

The two inherited verification blockers reproduced independently. The aggregate
verification script checks `rag_workflow`, whereas the CI lint command checks
`src tests scripts`; this explains why scoped lint passes while that older
verification entry point fails. No lint rules were relaxed and those unrelated
files were not changed. The planner failure is an explicit interpreter guard,
consistent with `.python-version` and CI's CPython-3.11-only planner smoke step.
It is not a Reviewer regression or a live provider/network failure. No new
interpreter, compiled payload, SDK or release decision was introduced.

`rg` was again unavailable; PowerShell file search was used. An initial `python
-c` import diagnostic lost quoted labels in Windows PowerShell and failed with
`NameError`; a Python here-string corrected that diagnostic before tests. These
are setup failures, not product test results. The historical draft-test/schema,
missing-temp-parent, long-line and Git-identity failures remain inherited notes;
their failed intermediate commands were not reenacted. Current tests inspect
only the student question payload for private answer fields, fresh basetemp
paths had existing parents, and scoped lint passes.

No external provider/network error occurred during this recovery. The only
external network action was the authorized Git fetch. Providers in the tests
are synthetic in-memory fakes; the HTTP smoke uses loopback and the mock provider.
Full-suite coverage, wheel build/install, terminal TeX rendering and CI on the
supported interpreter/OS matrix were not run by this recovery. Existing
completed checkpoints are still not migrated, as described above.

This is completed local review evidence for issue #45, with explicit verification
blockers, not G1 or G1-G5 approval. Official Phase 2 remains blocked on the team's
approved exact Fixed SHA/tag A. Supervisor review and push remain pending; this
worker did not push, open a PR, merge, tag, release, alter authentication, clear
STOP, contact the team or run nested agents.

## Factorial normalization follow-up, 2026-11-29

Continued in the existing protected worktree on the same pushed WIP branch.
`git fetch --all` succeeded before inspection. Starting HEAD and upstream branch
tip were `992916b10e4080e03541b357bbf626e1a723a5c4`; no tracked changes were
present. `HEAD...origin/main` was `5 0`, and `main...origin/main` remained `0 10`.
Read `AGENTS.md`, this report, both issue #45 test files, the shared helper and
all its callers before editing. No nested `AGENTS.md` was found in the relevant
source/test/document/tool/log directories. Existing history was retained.

### Independently observed defect and change

The earlier operator-preservation claim was too broad. The shared helper ended
with `rstrip(".?!")`: Python removes any consecutive trailing characters from
that set, including factorial operators. NFKC also maps fullwidth `！` to `!`
before stripping. Import diagnostics asserted that both helper and orchestrator
resolved inside this worktree, rather than another installed checkout.

| Synthetic inputs | Before fix | After fix |
| --- | --- | --- |
| `x!` / `x` | Both `x` | `x!` / `x`, distinct |
| `x!!` / `x!` | Both `x` | `x!!` / `x!`, distinct |
| `x!.` / `x.` | Both `x` | `x!` / `x`, distinct |
| `x！` / `x` | Both `x` | `x!` / `x`, distinct |
| `$x!$` / `$x$` | Distinct already | Still distinct |
| `Synthetic x!` / `  SYNTHETIC   x！. ` | Equal | Still equal: a real lexical duplicate |

Before changing production code, the expanded tests observed **14 failures and
62 passes**. Four failures came from the actual native cross-section orchestration
path raising `ValueError("Duplicate question stems")` for distinct factorial
stems. The helper assertion now runs after orchestration, so it cannot mask that
path. Six failures covered helper boundaries; four others exposed shared caller
effects: false duplicate validation and bank warnings, accepting a changed
factorial stem as faithful reuse, and falsely requiring a bank-copy reference.

The production fix changes only `src/exam_baseline/core/text.py`: retain `!`
by reducing the trailing set to `.?`, and explain the conservative choice.
No parser, special-case native bypass, validation relaxation or other production
change was added. NFKC, case folding, whitespace collapse and existing period /
question-mark trimming remain. The native orchestrator still uses this helper.

Added 27 cases: 12 helper boundaries, eight shared caller controls and seven
native cross-section cases. Exact factorial duplicates and duplicates varying
case/whitespace/fullwidth exclamation/terminal period still reject before full
review or final exam delivery. Distinct factorial stems complete the synthetic
pipeline and remain unchanged in the saved answer artifact. Existing Unicode,
whitespace and plus/minus controls remain. Synthetic Solver/Reviewer responses
exercise the duplicate boundary; they do not establish mathematical correctness.

### Commands and observed results

All commands ran in the assigned worktree with the existing CPython 3.12.10 and
pytest 9.2.0. Test child processes used this transient PowerShell setup:

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) 'src') + [IO.Path]::PathSeparator + (Get-Location).Path
```

Every basetemp was checked absent before use. No previous artifacts were deleted.

| Exact command | Observed result |
| --- | --- |
| `python -m pytest -q tests/core/test_validation.py tests/issue45 --tb=short --basetemp=.pytest_cache/issue45/normalization-01-existing -o cache_dir=.pytest_cache/issue45/normalization-01-existing-cache` | Exit 0: **49 passed**, 4.65 s, before adding cases or changing production. |
| `python -m pytest -q tests/core/test_validation.py tests/issue45 --tb=short --basetemp=.pytest_cache/issue45/normalization-02-before -o cache_dir=.pytest_cache/issue45/normalization-02-before-cache` | Expected exit 1: **14 failed, 62 passed**, 5.91 s, new cases against unchanged production. |
| `python -m ruff format tests/core/test_validation.py tests/issue45/test_reviewer.py` | Exit 0: one file reformatted, one unchanged; only new test signatures wrapped. |
| `python -m ruff check tests/core/test_validation.py tests/issue45/test_reviewer.py` | Exit 0: all checks passed. |
| `python -m pytest -q tests/core/test_validation.py tests/issue45 --tb=short --basetemp=.pytest_cache/issue45/normalization-03-after -o cache_dir=.pytest_cache/issue45/normalization-03-after-cache` | Exit 0: **76 passed**, 5.60 s, after the helper fix. |
| `python -m pytest -q tests/core tests/baseline tests/issue45 tests/pipeline tests/thpt tests/vact tests/api/test_baseline.py tests/api/test_pipeline.py --tb=short --basetemp=.pytest_cache/issue45/normalization-04-related -o cache_dir=.pytest_cache/issue45/normalization-04-related-cache` | Exit 1: **1 failed, 320 passed, 1 skipped**, 34.75 s. The temp-path setup issue below caused the failure. |
| `python -m pytest -q tests/core tests/baseline tests/issue45 tests/pipeline tests/thpt tests/vact tests/api/test_baseline.py tests/api/test_pipeline.py --tb=short --basetemp=C:/ASTRA-Phase2/runs/issue45-normalization-20261129-04/pytest-related -o cache_dir=.pytest_cache/issue45/normalization-05-related-cache` | Exit 0: **321 passed, 1 skipped**, 30.22 s. Same selection, corrected external basetemp. |
| `python -m ruff check src tests scripts` | Exit 0: all checks passed. |
| `python -m ruff format --check src tests scripts` | Exit 0: 240 files already formatted. |
| `python scripts/check_repository.py` | Exit 0: no detected local artifacts or credentials in Git candidates. |
| `git diff --check` | Exit 0 before committing source/tests. |
| `git diff --check 992916b` | Exit 0 with the report and appended session log included. |
| `git diff --exit-code 992916b -- tests/core/test_worker_profile.py src/exam_baseline/worker_profile.py` | Exit 0: temp-path failure involves unchanged files. |

The first broader run placed pytest's `tmp_path` inside Git. An unrelated
worker-profile test then correctly refused to save its synthetic profile there:
`ValueError: Save shared credentials outside the Git checkout; import legacy
files only`. The rerun used a fresh task-owned directory whose parent existed
and whose entire ancestor chain was checked for absence of `.git`. No real
profile, tokens, configuration or other worktree was changed. No test assertion
or profile guard was weakened. Both broader runs reported the same one TeX skip
(`tests/pipeline/test_rendering.py:30`, no terminal compiler) and one Starlette
TestClient/httpx deprecation warning. API tests used in-process TestClient,
mock/replay providers and patched HTTP calls; no live service/gateway was used.

### Review receipt and remaining limits

- `b058e180fd05b5d468336eb8e41e27611737c720`: reproduction tests, with the
  failing-before-fix evidence recorded in the commit message.
- `0f78a2a0159bdfd4feefc3b91d8731d8ef2cc2f5`: shared helper fix; focused tests
  passed and related regressions subsequently passed as recorded above.
- The session entry is appended through `tools/agent-log.sh` to
  `agent-log/ndmhuy.log`, using the actual starting SHA. The script lists existing
  untracked files too; its `Microsoft/` entry does not represent an edit.

Preserving every `!` intentionally makes prose differing only by an exclamation
mark lexically distinct (`Stop!` / `Stop`), which can miss such duplicates. This
is preferable to deleting an ambiguous mathematical operator without parsing.
The helper still does not canonicalize LaTeX/plain notation (`$x!$` / `x!`) or
algebraic equivalence (`x*x` / `x^2`); tests keep these boundaries explicit.
Existing NFKC/case folding and terminal `.?` trimming do not prove that every
other mathematical distinction is preserved. General punctuation/notation parsing is
outside this narrow fix. Previously completed/failed checkpoints and saved
reports are not migrated or revalidated by this change.

This follow-up did not rerun the aggregate verification script, packaged MAS
smoke, wheel/build, full repository test suite or supported CI interpreter/OS
matrix. The earlier observed 89 unrelated RAG lint errors, CPython-3.11-only MAS
guard and missing TeX compiler remain limitations, not newly passed checks.
No G1-G5 approval, official integration result or mathematical correctness claim
is made. No real data, live product/provider/gateway, push, PR, merge, rebase,
force-push or other-worktree modification occurred. `DO_NOT_DELETE.txt` and the
untracked Microsoft cache were preserved with matching before/after SHA-256
hashes; all other preexisting untracked/ignored content was left intact.
