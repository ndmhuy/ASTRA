# Issue 57: offline Reviewer issue and recheck fixtures

For ASTRA implementers/reviewers: this is **pre-G1 synthetic offline evidence** for
[issue #57](https://github.com/ndmhuy/ASTRA/issues/57), not a gate acceptance or an
Agentic integration. Run from the repository root:

```powershell
python -m spikes.phase2_issue57_reviewer
python -m pytest -q spikes/phase2_issue57_reviewer
```

Session base: `962780d58f12da4d0e9aff272289fda5e1f3c27e`. After `git fetch --all`,
HEAD, `origin/main` and merge base matched that SHA, `main...origin/main` was `0 0`,
branch was `feat/ndmhuy/phase2-reviewer`, and the tree was clean with the ignored
`DO_NOT_DELETE.txt` marker present. That marker and existing files are preserved.
Only the spike, this document and the required append-only AI log change.

## Contract and policy boundary

Inspected before implementation:

- [`ReviewIssue` / `ReviewReport`](../../src/exam_baseline/pipeline/contracts.py),
  [validation](../../src/exam_baseline/pipeline/agents/validation.py) and
  [student/reviewer views](../../src/exam_baseline/pipeline/views.py).
- [Artifact storage](../../src/exam_baseline/pipeline/orchestration/artifacts.py),
  [revision loop](../../src/exam_baseline/pipeline/orchestration/orchestrator.py),
  [agent tests](../../tests/pipeline/test_agents.py),
  [orchestrator tests](../../tests/pipeline/test_orchestrator.py) and
  [approval tests](../../tests/api/test_ui_question_approval.py).

The existing issue carries role, question/visual IDs, severity and prose evidence;
the report supplies revision/artifact/solution binding. The current runner performs
one full Reviewer pass, allows one Composer callback, and hands r2 to a human.
That production behavior and pilot full-review policy remain the baseline.

[`TypedIssue`](../../spikes/phase2_issue57_reviewer/reviewer.py) subclasses the real
`ReviewIssue`. Its adapter adds `reviewer-spike-v1`, issue ID, exact revision/hash,
target ID/field/current value, observation or hypothesis, snapshot evidence with
read dependencies, repair owner and a structured acceptance condition. Nested
records reject extra fields and coercion; boundaries also revalidate copied models.
This slice permits Composer-owned passage/question fields only. Solver responses
are independent proof requests, not permission to repair writer fields.

Spike hashes cover sorted compact JSON including the local schema and revision;
object hashes omit the enclosing revision. These hashes are local fixture identities,
not replacements for production's merged-LaTeX or solution-book hashes. The adapter
uses a synthetic `ReviewReport`; its zero solution hash is an explicit fixture
placeholder, not evidence of a validated production solution book.

## Observed scenario and controls

[`fixtures.py`](../../spikes/phase2_issue57_reviewer/fixtures.py) invents r1/r2:
`p1.text` changes from `2,3,4` to `2,3,5`; `q1.answer` changes from `8` to `10`.
The permitted repair fields are explicit. A diff outside them is rejected.
Dependency edges are versioned in the spike: passage text → dependent stems →
answers, and passage reference → stem. Closure uses both revisions' graphs.

The CLI observed:

| Evidence | Result |
| --- | --- |
| Changed fields | `p1.text`, `q1.answer` |
| Recheck scope | Changed fields plus `q1.stem`, `q2.stem`, `q2.answer` |
| Unrelated q3 object hash | Preserved: `fbcdba4b3da4de67220df69a59e86f64f20421facfb4124fd4f89302a9851076` |
| Dependent r1 evidence | q1/q2 invalidated; retained q3 snapshot keeps its **old** binding |
| Seeded fake r1 review/approval | Both cleared for r2; never promoted to the new hash |
| Composer agrees with q1 key | Unresolved; a role claim supplies no independent proof |
| Solver's scripted q1 total | Acceptance supported only after code recomputes `2+3+5` |
| Unchanged q2 key `9` | Rechecked through passage closure; unresolved against total `10` |
| Missing evidence / exhausted three-response parent budget | `defer_human_review` |
| Altered receipt | Rejected as forged/foreign |

Every outcome requires human review. `supported` means this fixture's acceptance
condition has evidence; it grants no review approval, export permission or gate status.
Hypotheses cannot become supported through equality/role agreement alone. Proof
supports only the exact synthetic addition prompt and integer-list passage; other
wording or unparsable data defers. A wrong-value response is rejected and leaves the
disagreement unresolved.

The local fake ledger binds complete receipt bytes to the issue contents, artifact,
request hash, role, field, value and scope. Tests include genuine receipts applied
to a different ledger, scope, issue or revision, as well as mutated receipts. It is
not a signature system or a production broker. Mock parent→child requests allow one
hop and one response per child, share a finite parent counter, forbid self/nested
delegation and reject every tool request. The Solver projection contains only binding,
target, stem and passage; sentinel tests check key/acceptance isolation. No child
agent, SDK, provider, network request or publishing capability exists in the spike.

## Verification recorded on 2026-11-28

Windows PowerShell; available Python **3.12.10**, pytest **9.2.0**, Ruff **0.17.6**.
The repo's `.python-version` is **3.11.1**; that interpreter was not run here.
No packages were installed and dependency files are unchanged.

| Command | Observed result |
| --- | --- |
| `python -m spikes.phase2_issue57_reviewer` | Exit 0; scenario above |
| `python -m pytest -q spikes/phase2_issue57_reviewer` | **62 passed** |
| `python -m ruff check spikes/phase2_issue57_reviewer` | Passed |
| `python -m ruff format --check spikes/phase2_issue57_reviewer` | Five files formatted correctly |
| `python -m pytest -q tests/pipeline tests/draft tests/core tests/api/test_ui_question_approval.py tests/architecture tests/tooling` | **137 passed, 1 skipped**; no terminal TeX compiler; one Starlette/httpx deprecation warning |
| `python scripts/verify.py` | Compile step passed; stopped at **89 existing Ruff errors** in unchanged `rag_workflow` files; later steps did not run |
| `python -m ruff check rag_workflow tests scripts --output-format concise --statistics` | 68 E501, 13 I001, 5 B033, 3 B905; 89 total |
| `python -m ruff check src tests scripts --output-format concise --statistics` | Passed |
| `python -m ruff format --check src tests scripts` | Passed; 238 files |
| `python scripts/check_repository.py` | No detected local artifacts or credentials |

No separate pre-edit test run is claimed. Existing source/test/verification files
are byte-identical to the supplied base; the existing offline tests above ran after
the addition. Initial prototype failures (test package collection, copied-model
validation and an overbroad privacy assertion) were corrected before these results.
The spike is outside default pytest `testpaths`, so run its explicit command.

## Limits, dependencies and rollback

This is one in-memory r1→r2 transition, with scripted strings and fake receipts.
It has no persistence, concurrency, real authentication, token/time/cost accounting,
visual inspection or arbitrary-exam proof. Structural object changes are rejected.
Dependency rules cover this passage slice only. Retained old-binding snapshots are
historical observations, not valid new-hash review evidence. Recheck planning and
per-issue evidence do not constitute complete-paper review coverage.

Runtime dependencies are the repository's existing Pydantic and contract modules;
tests use its existing pytest/Ruff environment. Future integration depends on an
accepted immutable Fixed SHA from [#52](https://github.com/ndmhuy/ASTRA/issues/52),
guarded runner/admission/broker from [#53](https://github.com/ndmhuy/ASTRA/issues/53),
and Solver evidence from [#54](https://github.com/ndmhuy/ASTRA/issues/54). Targeted
repair needs its own reviewed policy version; full review stays the pilot policy.
No G1–G5 completion, quality uplift, production activation, live model/gateway call,
real data, PDF/render verification, push or PR is claimed.

Rollback: use `git revert --no-commit <sha>` for the reported local commit, preserve
the appended session-log entry, and commit the code/document reversal separately.
No configuration migration, dependency rollback or service
restart is needed. The protected worktree and marker must remain in place.

AI assistance: OpenAI Codex implemented and checked this synthetic fixture; the
required session entry is appended through `tools/agent-log.sh`. Human line review
before any later push remains required by AGENTS.md.
