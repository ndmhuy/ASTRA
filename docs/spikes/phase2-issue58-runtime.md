# Issue #58: offline runtime fault matrix

For ASTRA maintainers preparing the later Agentic integration. This is an isolated
**pre-gate synthetic fixture; G4 has NOT been run or passed**. It establishes executable
interface expectations, not evidence that ASTRA B implements them.

Assignment: [#58](https://github.com/ndmhuy/ASTRA/issues/58), dependencies and gates:
[#42](https://github.com/ndmhuy/ASTRA/issues/42). Starting branch was
`feat/ndmhuy/phase2-runtime-faults`, with clean tracked/untracked state and ignored
`DO_NOT_DELETE.txt`. After `git fetch --all`, HEAD and merge-base with `origin/main`
were both `962780d58f12da4d0e9aff272289fda5e1f3c27e`; `main...origin/main` was `0 0`.
The marker is preserved. No production source, flags, dependency files, or other
members' files are changed; the required append-only session log is the sole
existing file modified.

## Contracts inspected before implementation

| Existing source | Boundary used to design the fake |
| --- | --- |
| [`GenerationProvider` / `JobManager`](../../src/exam_baseline/ui/jobs.py) | Check before sends; pause permits valid in-flight output to reach a fenced checkpoint; stop cancels locally. |
| [`GenerationState`](../../src/exam_baseline/ui/generation_state.py) | Owner + execution version + live lease fence writes; versioned controls; latest workspace generation; explicit recovery and resume. |
| [`core/checkpoints.py`](../../src/exam_baseline/core/checkpoints.py) | Atomic JSON replacement; version, operation, digest, and output validation; manifest compatibility. |
| [`thpt/orchestrator.py`](../../src/exam_baseline/thpt/orchestrator.py) | Checkpoints at validated operation boundaries; request/config compatibility; interrupted attempts; completed artifact hashes. |
| [`thpt/runtime.py`](../../src/exam_baseline/thpt/runtime.py) | Distinct attempt IDs linked to operation IDs; failures/corrections are recorded separately from validated output. |
| [`SpendLedger`](../../src/exam_baseline/providers/budget.py) | Reserve before send, transactional admission by budget ID, retain unknown costs, preserve counters across restart. |
| [Recovery policy](../../src/exam_baseline/resources/agent/recovery-policy.json) | Bounded retries and leases. The fixture has its own versioned limits, not production configuration. |

The existing checkpoint, concurrency, recovery, stop, runtime, and provider-budget
tests listed below were also read and run. No production B runner/flag integration
or A/B parity contract is introduced by this spike. The parity adapter below is a
proposed comparison seam for future G2/G4 wiring.

## Fixture and restart boundary

Run from the repository root:

```text
python -m spikes.phase2_issue58_runtime
```

[`fixture.json`](../../spikes/phase2_issue58_runtime/fixture.json) versions limits,
synthetic budgets, model/tool reservation units, and identity fields. The harness
uses only Python's standard library; no install is needed. Each test creates and
cleans its own temporary directory inside the spike directory. There are no HTTP,
ASTRA, provider, SDK, gateway, model, renderer, or external tracing calls. Local
structural trace records contain synthetic identifiers only.

[`FakeCheckpoint` and `FakeRunner`](../../spikes/phase2_issue58_runtime/harness.py)
persist a whole JSON snapshot using file flush/fsync and `os.replace`. One shared
lock serializes the threaded admission test. A restarted runner reopens that file;
it does not inherit the old runner's in-memory state. Injected exceptions occur
before the durable receipt or after it, before acknowledgement to the caller.

**The supported restart boundary is a complete fake task receipt.** A response
observed before that receipt is uncertain and the entire task repeats after manual
resume. Earlier receipts are reused, and a crash after receipt repeats no send for
that task. Model/tool internal progress, SDK continuations, partial corrections,
and arbitrary tool side effects are not restored. There is no exactly-once claim:
a real tool may already have acted before a lost receipt, so integration must
require idempotency/reconciliation before permitting replay.

Recovery waits for lease expiry; opening the checkpoint does not steal a live
lease or send work. Resume checks the same job, workspace's latest job, request,
engine, role set, format, model, prompt, tools, template, output schema, and budget
ID. It increments execution version; a duplicate resume by the same new owner is
idempotent. Ownership here is an executor fence, not user authentication. Identity
and configuration comparison is deliberately strict and is not a proposal to
replace the compatibility work in #49.

Receipts bind job/task/attempt/version/owner, validate the exact synthetic response,
and include its digest. Attempts, receipts, and reservations share one snapshot.
Invalid responses and uncertain work keep their synthetic reservation. Successful
work marks the configured units reported; this does not model actual token usage,
pricing, refunds, or provider billing. Budgets are shared by ID and isolated across
IDs. Stop retains uncertain concurrency slots until their synthetic lease expires;
budget reservations survive even that expiry. Repeated work consumes another
attempt and reservation. Restart does not reset caps: a lost correction at the cap
cannot repeat, and the caller receives `attempt_cap` for teacher handoff. Repeated
invalid correction also records `attempt_cap_requires_teacher`.

## Executable matrix

All rows are assertions in [`test_matrix.py`](../../spikes/phase2_issue58_runtime/test_matrix.py).
Multiple named job IDs deliberately reuse task names to detect cross-job leakage.

| Fault or control | Required observation |
| --- | --- |
| Model and tool both in flight, then pause | New sends/reservations blocked; both valid results drain; paused only when drained. |
| Invalid model/tool result while pausing | No receipt or automatic correction; settle paused. |
| Invalid response then correction | Separate attempt IDs, same task; receipt only for valid correction. |
| Repeated invalid correction | Task attempt cap; explicit teacher reason; no extra reservation. |
| Pause during a correction | Drain only the already admitted correction. |
| Stop with model/tool in flight | No late receipt; uncertain costs/capacity retained; unrelated job succeeds after capacity expiry. |
| Crash before / after receipt, model and tool | Reopen checkpoint; repeat only uncommitted task; reuse prior receipts; assert attempt counts and ledger states. |
| Crash during final correction | Restart preserves exhausted attempt cap. |
| Lease expires before late response | Reject old owner before and after replacement claim. |
| Stop/lease replacement between response and receipt | Second ownership check rejects commit; response trace remains without receipt. |
| Resume changed identity/budget/workspace | Reject every identity field mutation before work; no state/ledger change. |
| Duplicate/stale resume, old executor | Same-owner duplicate idempotent; competing owner and old version rejected. |
| Replacement workspace job | Old job cannot resume over replacement; no sends. |
| Three threads with distinct jobs | Exactly two sends admitted at configured global cap; isolated attempts, receipts, ledger attribution. |
| Per-job concurrency and total-attempt caps | Admission rejects before any reservation or attempted-send trace. |
| Exhausted shared Chat budget and separate MAS budget | Same budget ID blocks another job; separate budget works; reopening preserves usage. |
| Foreign response/ticket/receipt; tampered digest/config/JSON | No cross-job reuse or new send; deterministic rejection. |
| Synthetic B argument off | Invoke Fixed callback once; compare complete versioned envelope; Agentic callback never invoked. |
| Parity positive/negative controls | Selected fake path reaches Agentic callback; every output-field mutation and extra field is rejected. |
| Unsupported enabled path | Explicit `effective_mode=unsupported`, export denied; neither callback invoked. |

[`parity.py`](../../spikes/phase2_issue58_runtime/parity.py) compares the entire fake
Fixed envelope: schema, job, effective mode, role modes, format, student IDs, private
answers/solutions, synthetic artifact digest, approval revision/state, and export
permission. `b_enabled` is a function argument inside this fixture only. The
synthetic digest is an envelope sentinel, not a rendered artifact hash check. This
demonstrates an offline comparison contract; **it does not establish actual B-off
parity with A**, validate an export, or approve anything.

## Observed verification, 2026-11-28

Environment: Windows PowerShell, Python 3.12.10, pytest 9.2.0, Ruff 0.17.6, existing
environment only. The repository pins Python 3.11.1; that interpreter was not used
here. No dependencies were added, installed, or updated.

```text
python -m spikes.phase2_issue58_runtime
python -m ruff check spikes/phase2_issue58_runtime
python -m ruff format --check spikes/phase2_issue58_runtime
python -m pytest -q spikes/phase2_issue58_runtime tests/thpt/test_checkpoints.py tests/thpt/test_concurrency.py tests/thpt/test_runtime.py tests/api/test_generation_recovery.py tests/api/test_stop_generation.py tests/providers/test_budget.py tests/core/test_recovery_policy.py
python scripts/check_repository.py
python scripts/verify.py
```

The standalone matrix passed **20 tests**. Scoped lint and formatting passed.
Fixture implementation: `3013886`; matrix/parity entry point: `c9cbc44`.
The combined pytest run passed **85 tests** (20 fixture + 65 existing offline
tests), with 27 subtests and one existing Starlette/httpx deprecation warning.
The same 65 existing tests passed before editing. The repository candidate scan
reported no detected local artifacts or credentials.

`scripts/verify.py` was run before editing: compilation passed, then Ruff stopped
with **89 existing findings** (68 E501, 13 I001, 5 B033, 3 B905) under
`rag_workflow`; its later formatting, unittest, and JavaScript stages did not run.
These unrelated files remain untouched. This is not a green full-repository verify.

## Remaining gates, limitations, and rollback

G4 integration depends on the exact frozen A SHA after **G1 (#52)**, then **G2
(#53)** transport/admission/SDK bridge, **G3 (#54)** Solver pilot, and the selected
role candidates (#55-57) merged on the correct post-G1 B branch. Lifecycle,
compatibility, ledger, and core-prompt changes (#48-51) must come through that A
candidate. This starting SHA is not claimed to be that frozen candidate.

This fixture does not test process termination, power loss/directory fsync,
multiple processes/checkpoint objects writing concurrently, actual provider
cancellation, lease heartbeats, upstream timeout capacity, real usage settlement,
SDK state, or production authorization. Existing offline tests exercise some
current native contracts separately; they do not supply missing B evidence.

Still NOT RUN: end-to-end B, real PDF rendering with/without images, export and
answer/solution verification, approval/hash binding through production paths,
V-ACT passage closure, other formats/subjects/roles, live or paid calls, benchmarks,
and production capability/flag rollback. Only the synthetic scope in the table has
evidence. Future G4 must record actual mode/role/format, pinned manifests and SHA,
remaining limits, and the actual mechanism to disable selected roles for new jobs.

To stop using this spike, stop invoking its module. It has no runtime hook and
adds no production flag to turn off. To roll back committed code, revert the named
fixture/test commits (`git revert c9cbc44 3013886`) through normal review,
preserving the append-only agent log and recording that this report is superseded.
Do not remove this protected worktree or its marker. No push or PR is part of this
assignment. AI assistance: Codex wrote and locally verified the fixture and this
report; human review remains required before any future push.
