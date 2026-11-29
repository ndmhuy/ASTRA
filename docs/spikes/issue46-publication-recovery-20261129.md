# Issue #46: publication recovery and review evidence

This is an offline recovery report for the supervisor and the Issue #46 reviewer,
dated 2026-11-29 (Asia/Bangkok). It proposes VAL-01 and HARD-01 changes for review.
It does not approve G1 or any other gate. Official Phase 2 still requires the
team-approved Fixed SHA and tag A.

## Assignment and recovered state

- Assignment: `C:/ASTRA-Phase2/prompts/phase-p1-publish-20261129-01.md`.
- Worktree: `C:/ASTRA-Phase2/repo.worktrees/ndmhuy-p1-publish-20261129`.
- Branch: `fix/ndmhuy/p1-publish-20261129`; kept throughout recovery.
- Start/base: `cc4d3ffffc3ec0a2ab31b4a7865c2b1ade2f3302`, the PR #62 merge.
  The initial `git fetch --all` succeeded; `HEAD...origin/main` had no drift.
  `git rev-list --left-right --count main...origin/main` returned `0 10`:
  the separate local `main` reference was behind by ten commits.
- The starting index was empty. Four tracked files contained partial edits:
  `src/exam_baseline/thpt/contract_artifacts.py`,
  `src/exam_baseline/ui/jobs.py`, `tests/api/test_ui_jobs.py`, and
  `tests/api/test_ui_vact.py`. Two untracked Issue #46 test modules also existed.
  All six files were read and reconciled, rather than discarded or replaced.
- The original run directory has an exit-1 receipt and a failed turn; the resumed
  worker has no receipt and ends with an uncompleted test command. Neither is
  evidence that the partial fix passed. Recovery used their completed command
  records, pytest cache, and existing synthetic SQLite receipts as diagnostics.
- PR #60 (`9d0dec0`) and the PR #62 revert (`a5377fc`, merged as `cc4d3ff`)
  were inspected. The verification-publication hunk is a narrow re-proposal of
  the Issue #46 behavior from #60, with fresh regression evidence. This does not
  restore its other application changes or treat its CI as G1 approval.
- The assignment's named two-phase handoff ZIP was not found in the checked
  `shared`, `tmp`, or `prompts` locations. The supplied authoritative issue
  snapshot, actual source, Git history, and local run evidence guided this work.

## Root causes and proposed behavior

`JobManager.verify_question` originally replaced Solver results with
`store.save`. UI verification was recomputed from those results, but the contract
paper, its hash, and its approved revision were unchanged. Thus the same approved
revision could show different UI and exported verification states. Saving also
updated that revision's database snapshot instead of creating a new version.

The proposed publication policy is **reapproval after a public verdict changes**:

1. Compare the old and new public verification status for the selected question.
2. For a changed status, increment the revision, clear whole-exam approval and
   that question's approval, and use the existing `_save_version` publication
   path. Unaffected question approvals retain their question-content binding.
3. The THPT contract hash covers the new revision and verification projection.
   Native math/V-ACT use a verification-status fingerprint in their binding.
4. Keep the old snapshot and its approval attached to the old revision. Stale
   approval requests fail; export requires approval of the current binding.
5. When the public status is unchanged, save Solver evidence without creating a
   revision, changing the hash, rewriting artifact snapshots, or clearing
   approval. Tests exercise this with changed reasoning and after restart.

There is no new override mechanism or team decision. Existing per-question
approval still requires a reason for an unmatched answer. Existing whole-exam
teacher approval remains the export gate, including for flagged questions.

`JobManager._contract_file` originally checked only the three binding fields in
the requested JSON file. A body or private answer could change while keeping
those fields. It also returned a path that the HTTP response reopened later.

`contract_artifacts.read_bundle` now validates both v1 schemas and their binding,
recomputes the canonical student-paper digest, and compares the private key with
the key projection reconstructed from the persisted revision's raw questions.
Private answers remain outside the public paper hash. Package/version reads,
contract assets, whole-exam approval, and export use this validation. A changed
pair returns `409 artifact_changed`; JSON downloads serve the validated bytes.

## Reviewable commits and files

- `96035cf`: `fix(api): publish verification changes as exam revisions`.
  Changes the verification publication hunk in `ui/jobs.py`, adds
  `tests/api/test_issue46_verification_publication.py`, and updates the specific
  math/V-ACT test expectations that previously encoded stale approval behavior.
- `3e99950f16bb766897c2bc44de92d7fc4a133421`:
  `fix(api): validate saved publication bundles before export`.
  Adds `read_bundle` in `thpt/contract_artifacts.py`, connects approval/export
  validation in `ui/jobs.py`, and adds
  `tests/api/test_issue46_snapshot_integrity.py`.

These shared source files and existing tests had other contributors; their
changes need explicit reviewer attention. Their unrelated logic was retained.
The first ordinary commit attempt failed because no Git author identity was
configured. Successful local commits use per-command `user.name=Codex` and
`user.email=codex@openai.com`, plus the requested Codex coauthor trailer. No Git
identity configuration or authentication was changed.

## Observed verification

Runtime: existing `C:/ASTRA-Phase2/venv`, CPython **3.12.10**, pytest **9.2.0**.
No dependency installs were performed. The repository's `.python-version` is
3.11.1; its other CI Python versions were not exercised here.

The initial inherited-work check ran the two Issue #46 modules plus
`test_ui_jobs.py::test_retrieval_agents_teacher_approval_export_edit_and_reconnect`
and `test_ui_vact.py::test_vact_catalog_evaluate_generate_package_edit_approve_and_export`,
with `python -m pytest -q ... --basetemp tmp/i46c1 --tb=short`:
**14 passed**, one dependency deprecation warning, 53.38 seconds.

After adding stronger assertions and two download-race cases, the red control
loaded only the original `cc4d3ff` methods into an isolated Python process:

```python
# Executed through `python -`; no checkout or source-file replacement.
import ast
import pathlib
import subprocess
import sys
import pytest

sys.path.insert(0, str(pathlib.Path("src").resolve()))
from exam_baseline.ui import jobs

source = subprocess.check_output(
    ["git", "show", "cc4d3ff:src/exam_baseline/ui/jobs.py"]
).decode("utf-8")
cls = next(n for n in ast.parse(source).body
           if isinstance(n, ast.ClassDef) and n.name == "JobManager")
for method in ("verify_question", "_contract_file", "approve", "export"):
    node = next(n for n in cls.body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                and n.name == method)
    namespace = {}
    exec(compile(ast.Module(body=[node], type_ignores=[]), "baseline", "exec"),
         vars(jobs), namespace)
    setattr(jobs.JobManager, method, namespace[method])
sys.exit(pytest.main([
    "-q", "tests/api/test_issue46_verification_publication.py",
    "tests/api/test_issue46_snapshot_integrity.py",
    "--basetemp", "tmp/i46red", "--tb=line",
]))
```

Observed: **13 failed, 1 passed**, 16.99 seconds, expected exit 1. The original
methods failed revision, mutation, and post-validation download assertions;
the intact snapshot/restart control passed. The executed wrapper additionally
confirmed both working source-file digests were unchanged before/after pytest.
Use a new, short `--basetemp` path when reproducing: pytest removes an existing
base directory. All recovery runs used fresh paths and preserved prior runs.

The final green command was:

```powershell
python -m pytest -q tests/api/test_issue46_verification_publication.py tests/api/test_issue46_snapshot_integrity.py tests/api/test_ui_jobs.py tests/api/test_ui_question_approval.py tests/api/test_ui_subjects.py tests/api/test_ui_preview.py tests/api/test_word_export.py tests/api/test_ui_vact.py -k 'not test_topic_prompt_uses_pinned_slot_evidence_in_web_job' --basetemp tmp/i46all --tb=short
```

Observed: **51 passed, 1 deselected**, 112.08 seconds, exit 0. One warning:
Starlette's deprecated use of httpx in TestClient. All providers were explicit
synthetic replays/mock providers; the corpus-backed test was deselected.

Positive controls cover pending-to-verified and verified-to-flagged transitions,
current UI/contract/export agreement, fresh teacher approval, unchanged old
snapshot bytes, historical approvals, unchanged verdicts across restart, and
student-artifact exclusion of the synthetic private-key marker. Ten mutations
cover body/schema/binding/private-field changes and malformed teacher-key JSON
or types. Each rejects package/version reads, JSON downloads, student
TeX/PDF/Word/Markdown export, and whole-exam approval. Restoring the intact bytes
restores the original approved package and student/teacher JSON export.

Additional commands:

| Command | Observed result |
| --- | --- |
| `python -m pip check` | Exit 0; no broken requirements |
| `python -m ruff check src tests scripts` | Exit 0 |
| `python -m ruff format --check src tests scripts` | Exit 0; 240 files formatted |
| `python scripts/check_repository.py` | Exit 0; no detected local artifacts or credentials among Git candidates |
| `git diff --check` | Exit 0 |
| `python scripts/smoke_server.py`, temporary `PYTHONPATH` set to this worktree's `src` | Exit 0; real localhost Uvicorn entrypoint, mock provider, 4 synthetic questions and 36 checks passed |
| `& 'C:/Program Files/Git/bin/bash.exe' scripts/verify.sh` | Exit 1; compileall passed, Ruff stopped on 89 unchanged RAG lint errors; subsequent legacy steps did not run |

An intermediate legacy-check run also found one new E501 in an expanded test
assertion (90 errors total). That line was fixed; the rerun returned the 89
unchanged RAG errors. `git diff cc4d3ff -- rag_workflow` was empty. These existing
errors were not suppressed or broadened into this issue's patch.

## Prior failures and limits

- A completed prior run reproduced the missing revision increment directly:
  one failure, 6.91 seconds. Another short-path run reproduced ten integrity
  failures with the intact control passing, 50.32 seconds.
- Long temporary paths produced setup errors, including a companion run with
  1 pass/37 setup errors. Subsequent runs had 11 failures and 32 failures/6
  passes; diagnostic traceback reached `core/checkpoints.py:atomic_json` and
  `os.replace` with Windows `WinError 3` on a deeply nested checkpoint path.
  Short fresh paths let the replay jobs run. This is a Windows path-length
  limitation observed in diagnostics, not evidence that those assertions passed.
- The previous broader short-path run had 37 passes and one failure:
  `test_topic_prompt_uses_pinned_slot_evidence_in_web_job` timed out after its
  ten-second terminal-state wait. Its preserved SQLite receipt now says
  `completed`, no error, stage 6. This establishes eventual completion, not a
  passing rerun. It was not rerun because it reads the pinned real corpus.
- Full pytest/coverage, the CI version matrix, actual TeX compilation, a built
  wheel, MAS/official Phase 2 probes, and live providers/gateways were not run.
  No accuracy, cost target, or G1-G5 success is claimed.

## Compatibility, rollback, and remaining gates

There is no schema-version or database migration. Intact v1 snapshots retain
their bindings and approvals. Integrity assumes the persisted job/version store
is trusted; coordinated modification of that store and its artifacts is outside
this digest check. Historical states already made inconsistent by the old bug
are not automatically reconstructed or reapproved. There is no new historical
export endpoint; historical reads retain their approvals, and current approved
snapshots still export after restart. Cross-resource crash/fault injection was
not performed.

Rollback is a reviewer decision: revert the two focused code commits in reverse
order on a review branch, preserving append-only logs and this evidence. No
rollback command was executed here. Such a rollback reintroduces the recorded
verification/integrity defects; retaining newer revision files needs no format
downgrade.

The supervisor still needs to review every changed line, decide whether to push
and open the Issue #46 PR, and obtain the required independent approval. The
team-approved Fixed SHA/tag A gate remains open before official Phase 2 work.
No push, PR, merge, tag, release, team decision, or nested agent was performed.

`DO_NOT_DELETE.txt` was preserved (SHA-256
`dc1013c6314b9b37605e6ed968bcd550102e3d78627d3d8bb6c2ee9ee857473f`).
Microsoft/PowerShell cache files, any pip/environment directories, and existing
ignored work were left in place and excluded from commits. The final handoff
message records the final documentation/log commit and residual Git status.
