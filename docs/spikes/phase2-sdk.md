# Phase 2 offline SDK/runner spike (#53)

For ASTRA reviewers evaluating a provisional SDK choice. This is synthetic, offline
evidence from 2026-11-28, resumed after a worker transport failure. **G1 has no
approved Fixed SHA supplied to this assignment; G2 live validation is not passed.**
No production route, import, dependency declaration, or runtime default was changed.

## Observed checkout and environment

- Worktree: `C:/ASTRA-Phase2/repo.worktrees/ndmhuy-phase2-sdk`.
- Branch: `spike/ndmhuy/phase2-sdk`; resumed HEAD:
  `577b14f9ebb9042d8c92a98d9b39fbdfacb05c13` (setup log only).
- Fetched base, `main`, and `origin/main`:
  `962780d58f12da4d0e9aff272289fda5e1f3c27e`; `main...origin/main` was `0 0`.
- Implementation commit: `fb8688f` (the report/session-log commit follows it).
- CPython **3.12.10**, Windows AMD64; optional **pydantic-ai-slim 1.65.0**,
  pydantic-graph 1.65.0, Pydantic 2.14.4, httpx 0.29.0;
  pytest 9.2.0 and Ruff 0.17.6.
- `.python-version` requests **3.11.1**. This run used the existing 3.12.10
  interpreters; 3.11.1 compatibility was **not run**. The spike needs Python 3.11+
  for `asyncio.timeout`. Production language/dependency files remain unchanged.

The initial inventory covered every worktree file, including ignored environments
and generated artifacts. The six existing spike implementation files and the SDK
requirement were continued. `DO_NOT_DELETE.txt`, `.venv-sdk`, `.local`, the pip cache,
and other existing artifacts were preserved. No branch switch, cleanup, or reset
was performed. The pre-existing untracked `pip/cache/` files remain outside commits.
PowerShell also generated an untracked `Microsoft/Windows/PowerShell/ModuleAnalysisCache`
during the resumed session; it is preserved locally and excluded from the named commits.

## Recommendation and evidence boundary

Provisionally continue with **PydanticAI** for a later opt-in integration prototype.
Its real `Agent`, `FunctionModel`, tool schemas, typed output union, tool return
messages, and request limits ran locally. ASTRA still owns admission, billing
reservation, receipt validation, and publication policy.

| Candidate | Evaluation in this spike |
| --- | --- |
| PydanticAI 1.65.0 | Executed with a real SDK `FunctionModel`, two callable tools, and `Finish \| Defer`. The SDK handles the actual tool/observation loop. |
| OpenAI Agents SDK | Second candidate, source/docs review only; not installed or executed. Its abstract `Model.get_response` can host a fake provider; tracing is enabled by default and would need explicit disabling before any run. No claim of equivalent runtime evidence. |
| LangGraph | Not needed for this bounded Solver loop. Revisit only if durable graph routing, checkpoints, or cross-role orchestration require it. Not executed. |

Sources inspected: PydanticAI's installed 1.65.0 interfaces
([testing reference](https://ai.pydantic.dev/testing/)); OpenAI Agents SDK public
[model interface](https://github.com/openai/openai-agents-python/blob/main/src/agents/models/interface.py)
and [tracing documentation](https://openai.github.io/openai-agents-python/tracing/).
The latter public source/docs were fetched on 2026-11-28 and are unpinned reference
material. This is a recommendation, not an approved team ADR or SDK bake-off result.

## Runnable deliverables

From the repository root in PowerShell, use the existing optional environment:

```powershell
$sdk = '.venv-sdk/Scripts/python.exe'
& $sdk -m pip install -r requirements-sdk.txt -r spikes/phase2_sdk/requirements-test.txt
& $sdk -m spikes.phase2_sdk
& $sdk -m pytest -q spikes/phase2_sdk/test_spike.py --confcutdir=spikes
& $sdk -m ruff check spikes
& $sdk -m ruff format --check spikes
& $sdk -m compileall -q spikes
```

The existing SDK installation was retained; this resumed session installed only
the pinned optional verification tools into `.venv-sdk`. No controller environment
was installed into or modified. A fresh checkout needs its own ignored Python 3.11+
virtual environment before the commands above. SDK transitive dependencies are
recorded above, but this is not a complete transitive lock.

Observed demo output (each trace here is an in-memory record):

| Synthetic input | Model actions | Physical fake requests | Typed result |
| --- | --- | ---: | --- |
| `14` | Finish | 1 | Finish |
| `2+3*4` | calculate_rational, check_candidate_root, Finish | 3 | Finish |
| `2+3*5` | calculate_rational, Defer | 2 | Defer |

The fake model is scripted: an even numerator requests a candidate check; an odd
one defers. This rule demonstrates control flow, not mathematical correctness or
LLM capability. A positive-control test keeps the **same issued task and initial
tool choice**, substitutes a different synthetic observation, and observes the next
model action change from checking a candidate to Defer. This is multi-turn evidence
beyond tool-shaped final JSON. The root tool substitutes a rational candidate into
an expression containing `x`; the demo checks `x-(issued expression)`.

## Contracts and the fake integration seam

[`contracts.py`](../../spikes/phase2_sdk/contracts.py) defines strict, frozen task
data, including schema version, job/task/request IDs, Solver role, revision, input,
scope, policy, immutable allowlist and limits. The model supplies tool arguments and
typed actions; it cannot update the captured server task. Receipt references are
random code-issued IDs. The server book binds each to the task fingerprint,
operation and observation hash. Unknown, foreign, changed-revision/input/policy
receipts are rejected. Finish accepts an initial task receipt for direct completion
or a successful candidate-check receipt; a receipt is not proof of answer quality.

[`math_tools.py`](../../spikes/phase2_sdk/math_tools.py) uses `ast.parse` and exact
`Fraction` arithmetic; it never evaluates arbitrary Python. Only integer constants,
unary signs, arithmetic, bounded powers and the candidate variable `x` are allowed.
Argument characters, AST nodes/depth, numerator/denominator bits, exponent and
evaluation time have versioned task limits. SDK argument schemas reject extra fields
and oversize strings. SDK closures additionally bind expressions to the issued task.
The arithmetic core is deterministic; its wrapper issues the observation receipt.

[`boundary.py`](../../spikes/phase2_sdk/boundary.py) is **fake**, with in-memory
leases, attempt reservations, a timeout and local request records. Every physical
fake model request enters it, including the explicit retry control. SDK model/tool
validation and output retries are set to zero; tests observe one request on malformed
tool arguments, unknown tools and malformed output, with no repair request. Both
the SDK and fake boundary enforce request caps, including released attempts.
`instrument=False` disables SDK instrumentation; no exporter is configured.
Tests deny socket connections except Windows asyncio's internal socket-pair setup.

| Simulated event | Local outcome | Reservation |
| --- | --- | --- |
| 429 | error, status 429 | released |
| 503 | error, status 503 | retained |
| Pre-send failure | error | released |
| Timeout before send | timeout | released |
| Timeout after send | unknown | retained |
| Cancellation | cancellation propagates | retained after send; released before send |
| Lost lease after send | lost_lease; stale result discarded | retained |
| Admission/request-limit denial | typed denial with no send | none |

Production [`Admission`](../../src/exam_baseline/agent/admission.py) admits local
UI turns by workspace/IP and replay fingerprint; it does not expose a fenced lease
for each physical SDK request. [`ChatCompletionsProvider`](../../src/exam_baseline/providers/chat_completions.py)
and [`SpendLedger`](../../src/exam_baseline/providers/budget.py) reserve/settle a
single completion, with uncertain cost retained, but do not wire an SDK tool loop
through that turn-admission API. They were read, along with their contracts/tests.
The spike mirrors these semantics honestly; it does **not** demonstrate production
admission, gateway, durable budgeting, distributed fencing, or billed-token accounting.

## Observed verification and remaining requirements

| Command | Result |
| --- | --- |
| `.venv-sdk/Scripts/python.exe -m pytest -q spikes/phase2_sdk/test_spike.py --confcutdir=spikes` | **44 passed** |
| `.venv-sdk/Scripts/python.exe -m spikes.phase2_sdk` | All three demo scenarios completed and their assertions passed |
| Optional environment: `-m ruff check spikes`, `-m ruff format --check spikes`, `-m compileall -q spikes` | Passed; 8 Python files |
| Optional environment: `-m pip check` | No broken requirements |
| `C:/ASTRA-Phase2/venv/Scripts/python.exe -X utf8 -m pytest -q tests/providers --tb=short` | **86 passed**, one existing Starlette/httpx deprecation warning |
| `C:/ASTRA-Phase2/venv/Scripts/python.exe -X utf8 -m unittest discover -s tests -v` | **61 passed** |
| `C:/ASTRA-Phase2/venv/Scripts/python.exe -X utf8 scripts/verify.py` | Compile passed; stopped at **89 pre-existing Ruff findings in 14 unchanged files** under `rag_workflow`: 13 I001, 68 E501, 5 B033, 3 B905 |
| No-SDK API import and real baseline CLI `--offline` | API created (9 routes); CLI HTTP 200, `status: success` |

For the no-SDK check, `PYTHONPATH` pointed to this worktree's `src`, the controller
Python reported `find_spec('pydantic_ai') is None`, and `create_app(Settings.for_offline())`
imported successfully. The actual command was
`C:/ASTRA-Phase2/venv/Scripts/python.exe -X utf8 -m exam_baseline.baseline.cli --offline --output-dir runs/phase2-sdk-resume-production-smoke`.
The ignored output contains `request.json`, `response.json` and `ket_qua.md`.
Unittest output and a machine-readable lint inventory are preserved under
`.pytest_cache/phase2-sdk-baseline-*`. Production/test/script files have no diff
against the resumed HEAD; the global verification failure was not repaired in this spike.

Remaining gaps: Python 3.11.1 execution, a complete dependency lock, persistent and
distributed receipt/lease/budget behavior, real transport retry accounting, and
real-model quality/latency/cost are unverified. Math deadlines are cooperative
checks around bounded operations, not process-level hard timeouts. Root candidate
and expression evaluations each receive the evaluation cap. Tool argument schemas
cap each expression at 240 characters, so adding the demo equation wrapper can
reject an input near that boundary. Direct Finish is deliberately permitted and
requires later domain validation and teacher approval before any export.

G1 still requires the human-approved exact Fixed SHA and integration on that
baseline. G2 requires a separate, explicitly authorized opt-in live validation with
the real admission/reservation seam, all physical requests accounted for, and
external tracing disabled. **No product/gateway call, live probe, push, PR, merge,
official gate approval, or team SDK decision occurred here.**

Rollback for a future reviewed integration is to omit this isolated spike directory,
`requirements-sdk.txt`, and this report; production has no activation to undo.
Keep protected local environments and artifacts until their owner authorizes cleanup.
The implementation/test commit is 1,124 added lines, larger than the 300-400 line
review guideline; later integration should split contracts/math, boundary, and SDK
wiring/tests into separately reviewable changes. Codex assisted; a human still needs
to review and understand the changes before any future publication.
