# Issue #56: offline Illustrator preview fixtures

This spike is for the Phase 2 implementer/reviewer of [public issue #56](https://github.com/ndmhuy/ASTRA/issues/56).
It supplies **pre-G1 offline evidence only**. Agentic is not enabled; G1 integration
and G2/G3/G4 acceptance have not been established. No production code or dependency changed.

Work started on `feat/ndmhuy/phase2-illustrator`, with HEAD and merge base both
`962780d58f12da4d0e9aff272289fda5e1f3c27e`. After `git fetch --all`, local
`main...origin/main` was `0 0`; the tree was clean except ignored `DO_NOT_DELETE.txt`.

## Inspected boundaries and proposed seam

Read the existing [VisualSpec](../../src/exam_baseline/draft/models.py), legacy
[Pillow renderer](../../src/exam_baseline/draft/rendering.py), native
[Illustrator/view binding](../../src/exam_baseline/pipeline/views.py),
[syntax gate](../../src/exam_baseline/pipeline/rendering/syntax.py), and optional
[compiler](../../src/exam_baseline/pipeline/rendering/compiler.py) before implementation.
The compiler was inspected only; the spike never calls it.

The THPT path is [IllustratorAgent](../../src/exam_baseline/thpt/agents.py) to
[VariationTable/render_variation_table](../../src/exam_baseline/thpt/variation_table.py)
to [student_view/render_parts](../../src/exam_baseline/thpt/rendering.py).
[Orchestrator](../../src/exam_baseline/thpt/orchestrator.py) skips Illustrator for empty
streamed sections; its ordinary `illustrate` path still calls the agent with an empty
requests list. The pipeline's empty-spec test also expects a provider call. This spike
adds its own empty-target short circuit; it makes no claim that all production paths skip.

[render_preview](../../spikes/phase2_issue56_illustrator/preview.py) validates a versioned
request containing zero or one selected fixture ID. The registry is trusted code-owned
synthetic data. It reuses the existing spec models, native variation-table generator and
syntax validator. Versioned local contracts also describe policy, layout, renderer result,
vision observation and receipt. No production import points back into `spikes/`.

Only label spacing can be repaired. Specs, assumptions and student stems stay fixed;
coordinate mismatches and AB/BC perpendicularity failures defer without changing givens.
An existing student-view projection with a private answer/solution is tested before and
after preview. Neither key enters the target, vision input or repair proposal.

## Offline observations and receipts

The fake renderer creates a 64 by 48 PGM swatch in memory, with synthetic label boxes
and a digest stamp binding source and scene metadata. **It does not compile or interpret
TikZ, draw a faithful variation table, or extract geometry from pixels.** Coordinate and
dot-product checks use its synthetic scene metadata; fake vision returns scripted findings.
The table source itself comes unchanged from the native deterministic generator.

Code issues a receipt only after nonempty rendered bytes pass the size cap. Each receipt
records its explicit `offline-fake-renderer-v1` issuer, fresh run ID, selected target,
attempt, target hash, source-plus-layout hash and actual artifact hash. A valid observation
requires a receipt. A receipt can accompany a defer: rendering alone does not establish
correctness. These receipts prove fixture execution only, and are not signed runner evidence.
Callers cannot supply a receipt or choose a file path, raw TeX, shell option or answer field.

| Synthetic case | Observation |
| --- | --- |
| Valid table / geometry | `valid_preview`, one post-render receipt |
| Invalid spec / unknown or excessive targets | `defer: invalid_input`, no rendering |
| Empty targets | `skipped: empty_targets`, zero renderer/vision/repair calls |
| Compile / render failure | Explicit defer, no receipt |
| Overlap fixed by spacing | Two renders, one repair, final valid preview |
| Persistent overlap | Defer with `repair_exhausted`, at most two renders |
| Wrong coordinates / relation | Explicit diagnostics and defer, no math repair |
| Unsupported vision | Defer after rendering, zero vision calls |
| Fake renderer / vision timeout | Explicit defer; no receipt for renderer timeout |

## Caps, dependencies and limits

`Policy` version `issue56-offline-v1` caps repairs at one (or zero), source at 8,000
characters, artifact at 4,096 bytes, and canvas at 64 by 48. Thus there are at most two
render calls, two fake vision calls and one repair proposal per invocation. IDs are at
most 32 ASCII characters; student stems 200 characters; assumptions four entries of at
most 100 characters. Native tables retain their existing 2–7 point/label restrictions;
geometry is restricted to three labeled points and at most three segments. Layout spacing
is an integer in 1–8. Nonfinite coordinates and unsupported TeX labels fail validation.

The 100 ms timeout setting is passed to fake vision; timeout outcomes are injected,
without sleeping. This is **not measured cancellation or an OS CPU/memory/time sandbox**.
The fake runner has no filesystem/process/network capability in its implementation;
tests deny common file, subprocess and socket entry points during all scenarios.
No external TeX, shell escape, real images/exams, live provider/gateway or tracing is used.
No model is ever invoked, including empty targets. No generated artifact is written to disk.

Uses the standard library, the repository's existing Pydantic and pytest, and its native
spec/syntax modules; no installation or dependency changes were made. Observed environment:
Windows, Python 3.12.10, Pydantic 2.14.4, pytest 9.2.0, Ruff 0.17.6. Repository
`.python-version` requests 3.11.1; that interpreter was not tested in this session.
This spike does not validate arbitrary mathematics, real table layout, image-provider
transport, renderer isolation, export approval, feature flags or the A/B routing boundary.
Integration remains dependent on G2 runner and G3 Solver work (#53/#54), explicit
authorization, and separate real-render/vision evidence. Human review remains required.

## Recorded commands and results

Run from the repository root with the existing environment; no paid/model calls:

```powershell
$env:PYTHONPATH = (Resolve-Path src).Path
python -m spikes.phase2_issue56_illustrator.preview
python -m pytest -q spikes/phase2_issue56_illustrator
python -m pytest -q spikes/phase2_issue56_illustrator tests/thpt/test_variation_table.py tests/thpt/test_visuals.py tests/pipeline/test_agents.py tests/providers/test_vision.py tests/pipeline/test_rendering.py -k 'not native_tex_compiles'
python -m compileall -q spikes/phase2_issue56_illustrator
python -m ruff check spikes/phase2_issue56_illustrator
python -m ruff format --check spikes/phase2_issue56_illustrator
python scripts/check_repository.py
python scripts/verify.py
git diff --check
```

The source-path setting is required here because the shared environment's editable install
points at another checkout. The final CLI and combined pytest run explicitly used this
worktree's `src`; the imported `exam_baseline.__file__` path was checked before execution.

The CLI ran all 13 cases and printed versioned observations/receipts to stdout. Spike
tests: **39 passed**. Combined checks: **66 passed, 1 deselected** (external-TeX compilation
explicitly excluded). Before editing, the same existing test selection without the spike
had **27 passed, 1 deselected**. Positive controls include native table signs/arrows,
clean geometry, actual receipt byte hashes and issuance order, a successful spacing repair,
and unchanged production student projection/private key. Negative controls reject receipt
injection, unsafe labels, arbitrary paths, math-changing repairs and resource overruns.

Scoped compile/lint/format, repository artifact/credential guard and whitespace checks
passed. `scripts/verify.py` fails identically before and after at **89 existing Ruff errors
under `rag_workflow/`** (imports, line lengths and missing `zip(strict=...)`). Its compile
step passed; subsequent format/unittest/JavaScript stages were not reached. The complete
repository suite, external compilation, live calls and G1–G4 gates were not run.

## Rollback and handoff

Nothing is wired into production or packaged by `pyproject.toml`; production rollback is
unnecessary. To withdraw the spike later, revert its local commit through a reviewed change;
retain append-only agent-log history. Preserve `DO_NOT_DELETE.txt`. No push, PR, merge,
deployment, feature enablement or team decision is part of this assignment. The local
commit includes the Codex declaration and an appended `agent-log/ndmhuy.log` entry.
