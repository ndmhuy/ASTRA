# Phase 2 issue #58: independent G4 recovery and parity audit

For the G4 integrator and the separate runtime fault-harness worker. This is an
evidence map and proposed synthetic verification plan, not a harness implementation.
**G4 is not passed. G1 completeness was not assessed and is not claimed.**

- Observed on FAMILY-PC, Windows PowerShell, 2026-11-28 (Asia/Bangkok).
- Baseline: `962780d58f12da4d0e9aff272289fda5e1f3c27e` (`origin/main` after
  `git fetch --all`); `git rev-list --left-right --count main...origin/main` was `0 0`.
- Own protected worktree: `C:\ASTRA-Phase2\repo.worktrees\ndmhuy-phase2-g4-parity-audit`;
  branch `spike/ndmhuy/phase2-g4-audit`. Existing five-line `DO_NOT_DELETE.txt` read;
  initial tracked/untracked status clean. All source anchors below refer to baseline.
- Scope: tracked baseline only. No other worker worktree inspected or changed, no
  nested agents, no production edits, real data, push, merge, PR, or publication.
  Fetch was the only external network operation. Tests used synthetic providers,
  synthetic retrieval, MockTransport and in-process TestClient.
- Issue #58/G4 acceptance text and Phase 2 integration changes were not fetched.
  No tracked Phase 2 SDK mode/feature-flag implementation or G4 specification was
  found in `src`, `tests`, `docs`, `.env.example`, or `plan.md`. Thus the proposed
  matrix below needs reconciliation with the authoritative issue and integrated SHA.

## Existing evidence at the baseline

“Observed” below means the named existing test passed in this session. Passing a
component test does not establish the broader fault scenario in the last column.

| Boundary | Implementation and exact lines | Existing test evidence | Remaining G4 question |
| --- | --- | --- | --- |
| Versioned controls | [contracts.py](../../src/exam_baseline/ui/contracts.py#L183) 183–185; [routes_ui.py](../../src/exam_baseline/api/routes_ui.py#L195) 195–213; [generation_state.py](../../src/exam_baseline/ui/generation_state.py#L117) 117–213 | Observed [test_generation_recovery.py](../../tests/api/test_generation_recovery.py#L119) 119–188 and [test_stop_generation.py](../../tests/api/test_stop_generation.py#L274) 274–309: stale controls, replacement workspace, duplicate resume, same job/new execution version | Simultaneous stop/pause/resume from separate managers; cancellation before durable initialization |
| Ownership and recovery | [generation_state.py](../../src/exam_baseline/ui/generation_state.py#L54) 54–94, 242–299; [jobs.py](../../src/exam_baseline/ui/jobs.py#L676) 676–694: claim and heartbeat | Observed [test_generation_recovery.py](../../tests/api/test_generation_recovery.py#L138) 138–174: fake-clock expired lease, duplicate claim and old-owner write rejected | Lease loss while a real operation returns; heartbeat failure; two-process restart overlap |
| Paused restart | [jobs.py](../../src/exam_baseline/ui/jobs.py#L575) 575–601, 786–842, 903–908; [generation_state.py](../../src/exam_baseline/ui/generation_state.py#L273) 273–299: no automatic inference on recovery | Observed [test_generation_recovery.py](../../tests/api/test_generation_recovery.py#L32) 32–116: pause in-flight, persist P1/P2, reopen app, manually resume P3 without repeating saved Composer/Solver work | Test's “abandoned” variant edits a durable record, rather than killing a process; no power-loss evidence |
| Stop and late results | [jobs.py](../../src/exam_baseline/ui/jobs.py#L636) 636–656; [storage.py](../../src/exam_baseline/ui/storage.py#L489) 489–519: cancellation, ownership and publication checks | Observed [test_stop_generation.py](../../tests/api/test_stop_generation.py#L16) 16–98, 118–247: late regeneration reply, late generation reply, three parallel Composers, stop before save | Equivalent late results at Illustrator, Solver, Reviewer, rendering and contract-bundle publication |
| Pause/drain distinction | [jobs.py](../../src/exam_baseline/ui/jobs.py#L494) 494–499; [thpt/orchestrator.py](../../src/exam_baseline/thpt/orchestrator.py#L353) 353–370, 447–459: validated response saved before pause check, but sibling tasks cancelled on any raised boundary | Observed single Composer in-flight pause at [test_generation_recovery.py](../../tests/api/test_generation_recovery.py#L44) 44–79 | Does pause promise to drain every admitted sibling? No concurrent multi-response drain assertion found |
| Shutdown | [api/app.py](../../src/exam_baseline/api/app.py#L44) 44–66; [jobs.py](../../src/exam_baseline/ui/jobs.py#L2291) 2291–2296; [preview.py](../../src/exam_baseline/ui/preview.py#L155) 155–159: cancel and gather, no explicit drain deadline | TestClient exits run shutdown indirectly | No targeted bound for cancellation-resistant provider or compiler thread; no explicit intake-draining state |
| Response checkpoint integrity | [checkpoints.py](../../src/exam_baseline/core/checkpoints.py#L24) 24–47, 51–92: fsync/temp/replace, manifest, operation/output digest and Pydantic restore | Observed [test_checkpoints.py](../../tests/thpt/test_checkpoints.py#L19) 19–68: one saved section reused; provider configuration and completed-output tampering rejected | Partial write, disk full/replace failure, malformed operation file, missing indexed file, DB/file crash windows |
| Checkpoint identity | [thpt/orchestrator.py](../../src/exam_baseline/thpt/orchestrator.py#L248) 248–286, 305–351: request/provider/engine/template manifest; role/revision/input/prompt/schema/template operation fingerprint | Observed [test_generation.py](../../tests/thpt/test_generation.py#L164) 164–196: correction resume reuses Reviewer and prior sections, rejects changed request | New Phase 2 effective implementation/mode must participate in identity; model/config checks alone do not establish it |
| Retry ownership | [recovery.py](../../src/exam_baseline/core/recovery.py#L23) 23–56; [recovery-policy.json](../../src/exam_baseline/resources/agent/recovery-policy.json#L1) 1–9; [thpt/runtime.py](../../src/exam_baseline/thpt/runtime.py#L42) 42–121 | Observed [test_recovery_policy.py](../../tests/core/test_recovery_policy.py#L44) 44–140: HTTP classification, two attempts/one operation, uncertain deadline, chat retry ownership; [test_runtime.py](../../tests/thpt/test_runtime.py#L171) 171–213: bounded backoff/quota | Cross-layer attempt total after SDK integration; timeout/abort uncertainty preserved at every role |
| Retry state across restart | [jobs.py](../../src/exam_baseline/ui/jobs.py#L789) 789–819, 965–974; [generation_state.py](../../src/exam_baseline/ui/generation_state.py#L180) 180–208 | Observed [test_generation_recovery.py](../../tests/api/test_generation_recovery.py#L191) 191–237: pause interrupts backoff; persisted Retry-After returns 429; manual retry completes same job | Stop during backoff, wall-clock change, uncertain failure after a durable sibling checkpoint |
| Final publication | [jobs.py](../../src/exam_baseline/ui/jobs.py#L987) 987–1016; [storage.py](../../src/exam_baseline/ui/storage.py#L471) 471–558; [exam_source.py](../../src/exam_baseline/ui/exam_source.py#L18) 18–54 | Observed [test_stop_generation.py](../../tests/api/test_stop_generation.py#L219) 219–271 and [test_ui_jobs.py](../../tests/api/test_ui_jobs.py#L362) 362–395: cancellation fences version creation, old workspace preserved, interrupted source recovered | Kill between source replacement and DB commit; bundled JSON/assets are outside that source rollback protocol |
| Approval/export binding | [jobs.py](../../src/exam_baseline/ui/jobs.py#L1886) 1886–1938, 2196–2275; [preview.py](../../src/exam_baseline/ui/preview.py#L29) 29–55, 138–153: revision/content hash, source hash, cached PDF hash | Observed [test_ui_jobs.py](../../tests/api/test_ui_jobs.py#L531) 531–630 and 761–779; [test_ui_question_approval.py](../../tests/api/test_ui_question_approval.py#L8) 8–132; [test_ui_preview.py](../../tests/api/test_ui_preview.py#L51) 51–129: edit invalidation, stale binding/source/PDF rejection, restart cache | Same guarantees after fault/resume and for tampered JSON contents retaining their declared binding |
| JSON contract binding | [contract_artifacts.py](../../src/exam_baseline/thpt/contract_artifacts.py#L186) 186–239; [jobs.py](../../src/exam_baseline/ui/jobs.py#L1055) 1055–1133 | Observed [test_ui_subjects.py](../../tests/api/test_ui_subjects.py#L120) 120–265, 269–345: student/key IDs, revision, content hash, no key sentinel in student paper; edit/restore/fork | Read-time full paper digest, teacher-key digest, pair atomicity and stop during thread publication |
| Separate generic pipeline | [pipeline/orchestration/orchestrator.py](../../src/exam_baseline/pipeline/orchestration/orchestrator.py#L31) 31–61; [pipeline/runtime.py](../../src/exam_baseline/pipeline/runtime.py#L43) 43–106 | Observed [test_orchestrator.py](../../tests/pipeline/test_orchestrator.py#L189) 189–239: source tampering, failed compile, timeout without retry, 503 without retry | This engine has no UI lease/checkpoint/control API; its evidence cannot stand in for native UI recovery |

## Effective modes and flag-off parity

The actual baseline selection order matters more than requested configuration:

| Existing selector | Effective behavior | Evidence and limitation |
| --- | --- | --- |
| Injected UI providers | `JobManager.provider_scope` uses the injected dictionary first | [jobs.py](../../src/exam_baseline/ui/jobs.py#L533) 533–553; standard `fixture_app` injects Scripted providers at [test_ui_jobs.py](../../tests/api/test_ui_jobs.py#L76) 76–87. This bypasses transport selection, so it cannot prove flag-off transport parity |
| Runner/demo/native | Custom runner takes precedence; demo requires no runner and `demo_mode`; otherwise request family selects native orchestrator | [jobs.py](../../src/exam_baseline/ui/jobs.py#L705) 705–770, 777–842. Record the chosen path, not only `demoMode` |
| MAS transport | `EXAM_PROVIDER=worker_mas` **or** `ASTRA_MAS_TRANSPORT=worker` selects MAS; forwarding false returns a provider that raises `mas_forwarding_disabled`; with neither selector set, `configured_worker_mas` returns `None` | [worker_mas.py](../../src/exam_baseline/providers/worker_mas.py#L107) 107–131. A local boolean is insufficient to enable forwarding; [test_worker_mas.py](../../tests/providers/test_worker_mas.py#L20) 20–43 observed. Disabled forwarding is not a successful legacy fallback |
| UI health | `providerConfigured` only checks `settings.provider`, not injected providers or MAS profile override | [routes_ui.py](../../src/exam_baseline/api/routes_ui.py#L145) 145–154. Health alone does not prove effective provider/mode |
| Generic pipeline injection | `PipelineAgents` can replace a role without rewriting orchestration | [test_wiring.py](../../tests/pipeline/test_wiring.py#L12) 12–25 observed: deterministic empty Illustrator, calls exactly Composer/Solver/Reviewer. This is an extension seam, not Phase 2 flag-off evidence |
| Phase 2 modes/flags | Names, defaults, fallback policy and effective-mode persistence unavailable at this baseline | Searches found no role mode/SDK selection in the audited configuration, native UI or pipeline paths. No baseline-vs-integrated flag-off comparison was executed |

Native UI and generic pipeline also have different existing retry behavior:
native THPT permits two transport attempts for non-Reviewer roles, while generic
pipeline's 503 test expects one. Native role schema repair is separate and can add
another call ([agents.py](../../src/exam_baseline/thpt/agents.py#L108) 108–160).
Parity must preserve each entry point's policy and count all actual attempts.

## Uncovered cases and actions

These are audit findings, not newly reproduced fault-harness results. `P1` means
resolve before G4 sign-off; `P2` means explicitly cover or exclude from G4 scope.

| ID / priority | Specific failure case and basis | Action / required observation |
| --- | --- | --- |
| A1 / P1 | On this host, deep pytest paths caused real checkpoint `FileNotFoundError`. A failed API case's destination was 261 characters; report had `active_stage=composer`, `active_part=P1`, `error_type=FileNotFoundError`. Same suite passed with shorter temp root | Keep audit artifacts under short worktree-local paths; separately reproduce production-length job roots and capture WinError/path length. Do not dismiss the long-root failure or claim it fixed |
| A2 / P1 | `JobManager.close()` cancels then awaits every task with no deadline. Cancellation-resistant provider may hold shutdown indefinitely; preview compiler uses `to_thread` ([preview.py](../../src/exam_baseline/ui/preview.py#L84) 84–114) | Agree drain/abort deadline and intake behavior; exercise cooperative and resistant providers plus running compiler; assert no stale publication and eventual lease/manual recovery |
| A3 / P1 | Pause after one parallel task returns raises at checkpoint boundary; `gather` cancels other siblings (orchestrator 353–370, 447–459). Existing pause test has only one Composer in-flight | Hold three roles/parts, request pause, release in controlled orders; assert which admitted outputs persist, no new work admitted, truthful paused/progress state. Define whether full drain is required |
| A4 / P1 | Missing operation file can replay: orchestrator 327–351 restores only when `is_file()`; no comparison against the persisted SQLite checkpoint index at generation_state 253–270 | Remove one indexed synthetic checkpoint, resume, and require fail-closed or an explicitly accepted manual replay policy. Count provider calls; distinguish missing file from corrupt existing file |
| A5 / P1 | File checkpoint then DB index is not a cross-resource transaction: generation_state 248–271 writes file before DB update/commit | Kill/fail before replace, after replace, before index commit and after commit. On restart assert no invalid reuse, no silent lost checkpoint, accurate completedOperations/items, and bounded calls |
| A6 / P1 | Contract JSON read verifies only declared `(examId, revision, contentHash)` ([jobs.py](../../src/exam_baseline/ui/jobs.py#L1098) 1098–1117). It does not recompute student body digest or bind teacher-key bytes. Source/PDF tamper tests do not cover this | Mutate a synthetic student stem and teacher answer while retaining binding fields; approve/export must reject changed bytes. Add pair integrity expectations; inspection finding, not exploited in this session |
| A7 / P1 | Contract writer updates teacher/student files sequentially in snapshot and root, with no group commit; `to_thread(write_bundle)` precedes final active-generation check (jobs 999–1007, 1084–1088; contract_artifacts 227–239) | Stop/kill between each pair replacement and during assets/thread completion. DB version/workspace/approval must stay consistent; identify uncommitted root artifacts and prevent their export/use |
| A8 / P1 | Phase 2 implementation mode is absent from baseline checkpoint manifest and health; changing same-class role internals may not invalidate old saved responses | Integrator supplies requested/effective role modes and version identifiers; verify manifest compatibility on restart and explicit rejection for mode/schema/provider changes, before any provider call |
| A9 / P1 | Current suite checks stop at Composer and pre-save, but not each role or late thread completion | Consume the separate fault harness at Illustrator/Solver/Reviewer/render/export boundaries; after stop assert stable cancellation, no downstream calls, no version promotion, original approval/artifact bytes unchanged |
| A10 / P2 | Lease tests use one store/fake clock, not two live processes; per-job approval/export locks are process-local (jobs 518–519) | State one-process support boundary. If overlapping executors are in G4, test heartbeat loss, expired ownership, duplicate resume/approval/edit across managers and stale owner checkpoint/publication rejection |
| A11 / P1 | No all-flags-off integrated run against baseline; existing suites are single-version regression tests | Run the same synthetic fixtures/controls on pinned baseline and integrated SHA with every new flag explicitly off and then omitted; compare normalized artifacts, wire schemas, call counts, statuses and approval/export outcomes |
| A12 / P2 | `/v2/exams/generate` returns draft TeX with a human-review header ([routes_pipeline.py](../../src/exam_baseline/api/routes_pipeline.py#L54) 54–66); UI export requires approval. Draft preview also permits unapproved PDF viewing | Agree which endpoints count as draft handoff versus approved export; preserve this distinction in parity assertions and assess G4 export scope explicitly |

## Commands and exact observed results

Interpreter: `C:\ASTRA-Phase2\venv\Scripts\python.exe`, CPython **3.12.10**.
Repository `.python-version` is **3.11.1**; pinned-version verification remains open.
Installed versions observed: pytest 9.2.0, FastAPI 0.165.0, Pydantic 2.14.4,
httpx 0.29.0. No install/update was performed. `rg` was unavailable, so searches
used `git ls-files`, `git grep -n` and numbered PowerShell file reads.

All execution below stayed in this protected worktree. The local ignored wrapper
`.pytest_cache/g4-offline.py` only guards existing tests; it adds no fault cases.
Its exact behavior is reproducible with this body (not a production change):

```python
import os, socket, sys
sys.dont_write_bytecode = True
for key in list(os.environ):
    if key.startswith(("EXAM_", "ASTRA_AGENT_", "ASTRA_MAS_")):
        os.environ.pop(key)
os.environ["ASTRA_AGENT_ENABLED"] = "false"
os.environ["ASTRA_MAS_TRANSPORT"] = "disabled"
blocked = []
def deny_network(*args, **kwargs):
    blocked.append("network")
    raise AssertionError("G4 audit: network access prohibited")
original_connect = socket.socket.connect
original_connect_ex = socket.socket.connect_ex
def local_connect(self, address):
    if isinstance(address, tuple) and address[0] in ("127.0.0.1", "::1"):
        return original_connect(self, address)
    return deny_network()
def local_connect_ex(self, address):
    if isinstance(address, tuple) and address[0] in ("127.0.0.1", "::1"):
        return original_connect_ex(self, address)
    return deny_network()
socket.socket.connect = local_connect
socket.socket.connect_ex = local_connect_ex
socket.create_connection = deny_network
socket.getaddrinfo = deny_network
import httpx, pytest
httpx.HTTPTransport.handle_request = deny_network
httpx.AsyncHTTPTransport.handle_async_request = deny_network
print("AUDIT: Python", sys.version.split()[0],
      "| HTTP, DNS, external sockets blocked; Windows asyncio loopback allowed",
      flush=True)
result = pytest.main(sys.argv[1:])
print("AUDIT: blocked application/external network attempts:", len(blocked), flush=True)
raise SystemExit(result)
```

Windows asyncio needs internal loopback socket pairs. Application HTTP transports,
DNS, `create_connection` and non-loopback socket connections remained blocked;
MockTransport/TestClient do not use external HTTP. No child compiler was executed
by the selected fixture tests; preview tests generate synthetic blank PDFs.

```powershell
New-Item -ItemType Directory -Path .pytest_cache -Force | Out-Null
New-Item -ItemType Directory -Path tmp -Force | Out-Null
python .pytest_cache/g4-offline.py -q --tb=short -p no:cacheprovider --basetemp=tmp/g4 --junitxml=.pytest_cache/g4-run3.xml tests/core/test_recovery_policy.py tests/thpt/test_checkpoints.py tests/thpt/test_runtime.py tests/api/test_generation_recovery.py tests/api/test_stop_generation.py tests/api/test_ui_question_approval.py tests/api/test_ui_preview.py tests/api/test_ui_jobs.py::test_retrieval_agents_teacher_approval_export_edit_and_reconnect tests/api/test_ui_jobs.py::test_restore_returns_previous_exam_as_new_unapproved_revision tests/api/test_ui_jobs.py::test_tampered_student_artifact_cannot_be_approved tests/api/test_ui_jobs.py::test_exam_version_persists_legacy_baseline_and_recovers_interrupted_source tests/api/test_ui_jobs.py::test_targeted_regeneration_keeps_ids_invalidates_approval_and_has_no_second_reviewer
python .pytest_cache/g4-offline.py -q --tb=short -p no:cacheprovider --basetemp=tmp/g4p --junitxml=.pytest_cache/g4-run4.xml tests/pipeline/test_orchestrator.py tests/pipeline/test_wiring.py tests/providers/test_worker_mas.py tests/api/test_mas_worker_transport.py tests/thpt/test_generation.py::test_resume_after_correction_failure_reuses_review_and_prior_sections tests/api/test_ui_subjects.py::test_subject_review_preview_and_export tests/api/test_ui_subjects.py::test_contract_artifacts_follow_restored_and_forked_versions
```

The XML and output files are ignored local evidence, not committed artifacts.
For a rerun, use a fresh short `--basetemp` child; pytest clears the specified
directory, so never point it at a worktree root or another worker's path.

| Run | Exact result | Meaning |
| --- | --- | --- |
| Initial inline guard, missing `.pytest_cache` parent, `--basetemp=.pytest_cache/g4-audit-run1` | 22 failed, 3 passed, 44 errors, 12 warnings in 5.54s; exit 1 | Invalid audit setup: missing temp parent and overly broad socket block breaking asyncio; not product evidence |
| Corrected guard, `--basetemp=.pytest_cache/g4-audit-run2` | 25 failed, 44 passed, 1 warning in 30.64s; exit 1; 0 blocked network attempts | Deep-root checkpoint failure described in A1. Four event waits failed before boundary reached; remaining failures expected completed status but saw failed |
| Same 69 selected tests, short root `tmp/g4` | **69 passed**, 1 warning in **26.22s**; exit 0; **0 blocked network attempts** | Native lifecycle/recovery, runtime, approval, preview and five selected UI regressions |
| Additional selections, short root `tmp/g4p` | **36 passed**, 1 warning in **22.53s**; exit 0; **0 blocked network attempts** | 18 pipeline orchestrator, 1 injection seam, 8 MAS provider, 1 mocked MAS UI, 1 correction resume and 7 subject contract tests |

The passing runs total **105 existing synthetic tests**. Each warning was the
Starlette TestClient/httpx deprecation warning. No skips were reported. They do
not establish natural-language accuracy, real transport admission, TeX rendering
quality, power-loss durability, a Phase 2 mode's correctness or flag-off parity.
Full repository verification, frontend/browser tests, actual compiler/export
rendering and CPython 3.11.1 were **not run**. No G4 acceptance execution occurred.

## Synthetic integration verification plan for G4

Use the separate issue #58 fault harness and role fixtures when available. This
audit does not create another injector or implement their production seams.

1. **Freeze inputs and scope.** Record baseline and integrated SHAs, issue gate
   criteria, interpreter/dependency versions, OS, short local output paths,
   fixture hashes and every requested/effective role mode. Obtain final flag
   names/defaults and supported entry points from the integrator. Fail the plan
   if those records are absent; do not infer G1 status from G4 fixtures.
2. **Establish paired controls.** Run the commands above on the pinned baseline
   and integrated build with identical synthetic request/retrieval/provider
   responses. First all new flags omitted, then all explicitly off. Use fresh
   isolated output roots and fixed identities/clocks where the harness supports
   them. Block external HTTP/DNS; injected MockTransport is the transport seam.
3. **Compare meaningful parity.** Require exact schema versions, stable question
   IDs/order/count, student/teacher separation, content/source/artifact hashes
   for deterministic bytes, review/correction limits and provider attempt counts.
   Compare lifecycle transitions, stale/idempotent HTTP outcomes, workspace
   promotion, approval invalidation and export rejections. Normalize only UUIDs,
   timestamps, elapsed times, absolute paths and attempt IDs; preserve relational
   IDs and hash equality, uncertainty, error categories and retry ownership.
4. **Run the role/control matrix.** At before-send, in-flight, response validation,
   checkpoint replace/index and final publication, test stop, pause, shutdown
   and restart. Cover Composer concurrency 1 and 3, Illustrator, section Solver,
   Reviewer, correction revision, preview and contract writer. Capture harness
   barrier reached, release order and exact call count; a missed barrier is an
   invalid run, not a passing cancellation assertion.
5. **Exercise transport outcomes synthetically.** Supply 400/401/403/404,
   retryable 429 with Retry-After, daily quota 429, 500/502/503, uncertain
   timeout/disconnect, malformed JSON/schema and late response after cancellation.
   Verify bounded attempts per existing engine, one retry owner, durable cooldown,
   no automatic replay of uncertain outcomes and no downstream work after stop.
   Do not route these cases to a live Worker, gateway or model.
6. **Inspect durable invariants after every fault.** Reopen the real local SQLite
   store and files through a fresh app. Check job ID/version/owner/lease, checkpoint
   digest/index, progress and manual-resume requirement. A saved operation is reused
   without a new call; incompatible/corrupt/missing indexed data follows an agreed
   fail-closed policy. Confirm one final version at most, no cancelled workspace
   promotion and old published exam preserved. Kill-process scenarios require
   separate observed evidence; record actual kill point and lease clock.
7. **Bind review to resulting bytes.** Complete only via explicit resume, then
   test unapproved export rejection, approve current revision/hash, export, edit
   or regenerate, reject stale approval/export, restore/fork and reject inherited
   approval. Mutate TeX, PDF, student JSON, teacher JSON and figure bytes separately.
   Keep a distinct draft-preview assertion. A synthetic blank PDF proves boundary
   mechanics only; actual TeX/visual review needs its own offline compiler run.
8. **Evaluate enabled modes after parity.** For each supported mode and mixed role
   configuration, repeat the fault cases relevant to its seam; restart with changed
   mode/provider/prompt/schema/template and assert compatibility rejection before
   calls. Missing SDK/dependency or unsupported combinations must fail visibly or
   use a documented fallback whose effective mode is recorded. Do not label silent
   fallback as enabled-mode success.
9. **Attach reviewable evidence.** Produce a per-case record of SHA, fixture hash,
   requested/effective modes, barrier, control, expected/actual HTTP/state sequence,
   attempts by role/operation, durable digests, approval/export outcome, result and
   uncertainty. Use synthetic artifacts only. Sign-off requires the authoritative
   matrix complete with failures resolved or explicitly excluded by the gate owner.

## Blocked gates and handoff

- **G4 remains open:** authoritative acceptance criteria, integrated Phase 2 SHA,
  effective-mode/flag contract, paired flag-off evidence, and the separate fault
  harness's observed role/control matrix are unavailable here.
- **Recovery/drain/export sign-off remains open:** A2–A9 lack integrated fault
  evidence; A1 is an observed path-dependent baseline failure, not repaired by this
  audit. Multi-process scope (A10) and draft/export scope (A12) need explicit bounds.
- **Environment/rendering evidence remains open:** no pinned CPython 3.11.1 run,
  actual TeX compilation, browser acceptance, real transport or real model run.
  Live calls were outside authorization and are unnecessary for this synthetic plan.
- **G1 remains unassessed.** These component results neither complete G1 nor pass G4.
- Integrator should consume this map with the separate harness results; retain the
  initial failed runs and limitations alongside the 105 passing test observations.
