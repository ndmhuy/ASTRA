# Issue #43: recovered Solver correction proposal

For the supervisor and issue #43 reviewers. This is synthetic, offline review
evidence for the native THPT Solver. It does not approve G1 or any Phase 2 gate.

## Starting state and preservation

- Assignment: `C:/ASTRA-Phase2/prompts/phase-p1-solver-20261129-01.md`.
- Protected worktree: `C:/ASTRA-Phase2/repo.worktrees/ndmhuy-p1-solver-20261129`.
- Branch: `fix/ndmhuy/p1-solver-20261129`.
- Starting HEAD and freshly fetched `origin/main`:
  `cc4d3ffffc3ec0a2ab31b4a7865c2b1ade2f3302` (PR #62).
- `git fetch --all` succeeded. `git rev-list --left-right --count
  main...origin/main` returned `0 10`; `HEAD...origin/main` returned `0 0`.
  Local `main` was not changed.
  A second fetch before the evidence commit succeeded with `origin/main` still
  at `cc4d3ff`; there were no incoming commits. Tested implementation/test HEAD:
  `47b62b3041a37afad7cfc6746122e37510e09957`.
- Read AGENTS.md, the assignment, staged/unstaged/untracked changes, history,
  the interrupted worker records, PR #60 changes and follow-up `53d692b`,
  and the intentional revert before reconciling the proposal.
- Initial index was empty. Four tracked files were modified: THPT `agents.py`,
  `models.py`, `orchestrator.py`, and `tests/thpt/test_generation.py`.
  `answer_format.py` and `tests/thpt/test_p1_solver_review.py` were untracked.
  There were no task commits. All six partial files were retained, with exact
  pre-review copies under ignored `runs/p1-solver-recovery-20261129-03/partial-before-review/`.
- Preserved local directories, Microsoft/, pip/, environments and the marker.
  `DO_NOT_DELETE.txt` SHA256:
  `3fdf8a5741a7c7a2d157a079faa794366cadf66c8296f86e26ee730662531245`.
  No reset, clean, switch, discard, history rewrite or nested agent was used.

## Cause and proposed behavior

The reverted baseline's P2 parser collapsed repeated labels into a dictionary,
and fell back to four positional tokens after malformed labeled input. Thus
`a: true; b: true; c: true; c: true` could match an all-true Composer key.
ID binding happened after `Agent.run`, outside its existing contract correction.
Unknown, duplicate and reordered IDs therefore could not use that correction.
The shared happy-path provider also returned `A` for all three parts.

The reconciled application proposal is in commit `e06370d`:

- [answer_format.py](../../src/exam_baseline/thpt/answer_format.py) holds the
  shared strict P2 parser used by validation and comparison. Labeled answers
  must contain a/b/c/d exactly once; all values must parse. Partial labels,
  duplicates, contradictions, unknown labels and extra values stay unresolved.
  Exactly four bare booleans remain valid; complete labels may arrive in any order.
- [models.py](../../src/exam_baseline/thpt/models.py) checks ordered IDs against
  the supplied student questions for full, section and single-question contracts.
  [agents.py](../../src/exam_baseline/thpt/agents.py) enables P2 format validation
  on the first attempt, using the existing two-attempt contract budget.
  ID validation remains mandatory on both attempts. Exhausted ID errors reject
  the output and leave explicit stage/field reasons in `_internal/result.json`.
- A second structurally valid but unparseable answer is retained as raw evidence.
  [orchestrator.py](../../src/exam_baseline/thpt/orchestrator.py) records
  `solver_agreement.unresolved`, including `answer_format` reasons, in both the
  report and `dap_an_va_loi_giai.json`. Raw Solver status/answer/reasoning remain
  available to the teacher; `solved` in the raw record is the provider's claim.
  A trace marked `validated` on this second response means its contract passed,
  not that the answer agreed or was mathematically verified.
- Before native THPT review, an unparseable solved P1/P2/P3 entry is projected as
  `{question_id, status: "unparsed"}`, without its answer or reasoning.
  Format failure alone does not request content revision. Demonstrated mismatch,
  ambiguity and independently identified content issues still use the existing
  once-only Reviewer and at most one Composer revision.
- Final coverage gates, Composer key ownership, student view and human approval
  remain in place. The shared fixture now supplies separate P1/P2/P3 answers;
  its dependent API assertion checks that every happy-path answer matches.

Task-specific regression tests are in commit `47b62b3`,
[test_p1_solver_review.py](../../tests/thpt/test_p1_solver_review.py).
They check parser negatives/positives, repair recovery/exhaustion, immutable ID
requirements after format repair, trace statuses, key blindness on every Solver
attempt, genuine content revision, unresolved handoff and the real CLI `main()`
with an injected synthetic provider. These are proposed issue #43 changes, not
a wholesale restoration of PR #60 or its other Planner/Reviewer/runtime changes.

## Observed verification

Interpreter: `C:/ASTRA-Phase2/venv/Scripts/python.exe`, Python 3.12.10.
No dependency installation, live model/gateway call or paid experiment was run.

| Command / scope | Observed result |
| --- | --- |
| Exact `cc4d3ff` source plus current task regression file, isolated under ignored `runs/` | 29 failed, 17 passed; expected red control |
| `python -m pytest -q tests/thpt/test_p1_solver_review.py tests/thpt/test_generation.py tests/api/test_ui_jobs.py::test_retrieval_agents_teacher_approval_export_edit_and_reconnect --tb=short -p no:cacheprovider` | 56 passed, 1 deprecation warning |
| Synthetic suite command below | 581 passed, 1 skipped, 9 deselected, 7 subtests passed, 1 deprecation warning; 79.24 s |
| `python -m ruff check src tests scripts` | Passed |
| `python -m ruff format --check src tests scripts` | Passed; 240 files already formatted |
| `python -m pip check` | Passed; no broken requirements |
| `python scripts/check_repository.py` | Passed; no detected local artifacts or credentials |
| `python scripts/verify.py` (portable entry used by `scripts/verify.sh`) | Failed, exit 1: compileall passed, then 89 existing lint errors in unchanged `rag_workflow` files; later steps not reached |
| `git diff --check` and staged whitespace checks | Passed |

```powershell
python -m pytest -q --tb=short -p no:cacheprovider -k 'not StagingToanAcceptanceTests and not test_topic_prompt_uses_pinned_slot_evidence_in_web_job and not test_real_rag_through_thpt_cli_and_resume and not test_rag_curriculum_scope_is_applied_to_the_passage and not test_default_curriculum_linking_avoids_cross_topic_drift and not test_prompt_planner_grounds_slots_in_rag_and_blocks_invalid_scope and not test_orchestrator_passes_rag_scope_to_reviewer_and_gates_solver_mismatch'
```

The nine deselections access the actual pinned/staging corpus and were excluded
to honor synthetic-only scope. The skip is the existing terminal TeX compiler
test: no terminal compiler is installed. The warning is Starlette's existing
httpx TestClient deprecation. No fresh wheel build or PDF compilation was run.

For the red control, exported tracked `src/` with `git archive cc4d3ff src` into
`runs/p1-solver-recovery-20261129-03/baseline-cc4d3ff/`. In the same Python process,
prepended that `src` to `sys.path`, imported THPT orchestrator, asserted its file
was inside that export and byte-identical to `git show cc4d3ff:src/exam_baseline/thpt/orchestrator.py`,
then called `pytest.main(['-q', 'tests/thpt/test_p1_solver_review.py', '-o',
'pythonpath=.', '--tb=short', '-p', 'no:cacheprovider'])`.
Exact import provenance and failures are in ignored `baseline-exact-red.log`.

## Interrupted failures and limits

The initial dispatch's receipt says failed; its log records an agent transport
disconnect. The subsequent resume has no receipt, so it was not accepted as a
completed result. Its recorded full pytest run was **2 failed, 576 passed,
1 skipped**, plus 7 subtests. Investigation found:

1. The API integration expected P2 `needs_recheck` because the old shared provider
   returned `A`. That assertion now checks all 22 matched answers, preserving the
   same test's teacher approval/export/edit/recheck checks. It passed in this run.
2. `test_topic_prompt_uses_pinned_slot_evidence_in_web_job` exhausted the helper's
   10-second polling deadline. Inspection confirms a pinned-corpus retrieval test
   using fake model providers, not evidence of a model/gateway failure. Its timing
   root cause remains unestablished. It was deliberately deselected here; this
   report does not claim it is fixed.

This session's first broad test invocation was interrupted before completion to
add the staging-corpus class to the exclusion list; it is not a passing run.
The first baseline subprocess resolved bare `python` to a system interpreter
without pytest. A subsequent subprocess produced red results but imported the
shared editable checkout, so only the final same-process, provenance-checked
baseline run above is authoritative. No environment or installation was changed.
The first commit command failed because Git identity was unset; successful
commits used command-scoped `-c user.name`/`-c user.email` matching Huy's prior
`53d692b` identity. Authentication and persistent Git configuration were unchanged.

Official Phase 2 still requires a team-approved exact Fixed SHA and tag A.
This session establishes no G1-G5 approval, SDK/tag/release decision or live-model
quality/cost claim. Supervisor/member review remains required before any push or
PR. No push, PR, merge, tag, release, contact or STOP change was performed.

Rollback for review: revert the issue #43 implementation and test commits in
reverse order through the normal review process; do not undo PR #62 wholesale.
Keep the append-only session log and this evidence. Ignored snapshots and local
test logs remain in the protected worktree for investigation.

AI assistance: OpenAI Codex reconciled and reviewed the edits and observed the
commands above; the human supervisor has not yet reviewed every written line.
