# Issue #47: math and visual-reference review

Local review handoff for ASTRA maintainers, 2026-11-29, FAMILY-PC. Synthetic,
offline issue work only. This is not an official Phase 2 run or a G1 pass.

Base: `cc4d3ffffc3ec0a2ab31b4a7865c2b1ade2f3302`, confirmed by
`git fetch --all` and `git rev-parse HEAD origin/main` before edits. Both SHAs
matched; `git rev-list --left-right --count main...origin/main` returned `0 10`.
Local main and every other worktree were preserved. Assigned protected branch:
`fix/ndmhuy/p1-render-20261129`. Implementation commit: `3528279`.
The final `git fetch --all` again resolved `origin/main` to the same base SHA.

Evidence reviewed: current source, issue snapshot, and
`git diff 9d0dec0^1 9d0dec0 -- src/exam_baseline/thpt/content.py src/exam_baseline/thpt/models.py`.
PR #60 (`9d0dec0`) was reverted by #62, including revert `a5377fc`.
Its normalization extraction and wider field traversal informed hypotheses;
the independent failing fixtures below justify this patch. No cherry-pick or
wholesale restoration occurred. The named dated handoff attachment is not in
the tracked checkout and was not used as observed runtime evidence.

The fix shares `normalize_choice_content` between `choice_latex` and contract
choice runs. It adds math delimiters before each output path escapes/splits
content. Literal prose stays unescaped in rich runs. Rich parsing also respects
escaped dollar signs. `Question` now runs the existing visual guard on stem,
all four choices, and all four true/false statements. Existing exact drawing-ID
binding still rejects missing, extra or incorrect bindings at rendering.

No schema version changes. Bare mathematical choices now produce math runs;
derived content hashes can consequently change when bundles are rebuilt.
Malformed questions previously accepted because references appeared only in a
choice or statement now fail validation with `missing_illustration_request`.
The guard checks known reference phrases and a nonblank request; it does not
establish that a drawing semantically depicts the requested content.

Commands and observed results (PowerShell, Python 3.12.10):

| Command | Observed result |
| --- | --- |
| `python -m pytest tests/thpt/test_content.py tests/thpt/test_visuals.py -q` before edits | 48 passed in 0.35s |
| `python -m pytest tests/thpt/test_issue47.py -q --tb=line` with new fixtures and unchanged production code | 22 failed, 19 passed in 4.65s |
| `python -m pytest tests/thpt/test_content.py tests/thpt/test_visuals.py tests/thpt/test_issue47.py -q` after fix | 89 passed in 4.84s |
| `python -m pytest tests/thpt tests/api/test_ui_subjects.py tests/api/test_ui_preview.py tests/api/test_word_export.py -q` | 166 passed in 46.24s; one Starlette/httpx deprecation warning |
| `python -m ruff check src tests scripts` | All checks passed |
| `python -m ruff format --check src tests scripts` | 240 files already formatted |
| `python scripts/check_repository.py` | Git candidates contain no detected local artifacts or credentials |
| `python scripts/verify.py` | compileall passed; stopped at 89 existing lint errors in unchanged `rag_workflow` files; later verifier stages not run |
| `git diff --check` | No errors |

The new fixtures construct questions and full contract bundles directly, without
Planner or Solver. Controls cover bare/explicit formulas, visible numeric-set
braces, Vietnamese/Unicode, tilde, literal backslash, percent and escaped dollars;
both schemas validate. Each student field rejects absent/blank requests and
accepts a bound valid TikZ figure; missing/wrong drawing IDs fail. Self-contained
triangle data passes without a drawing. Private explanations stay out of the
student bundle and TeX. Existing offline API tests cover approval and exports.

Real layout command, exit 0:

```powershell
python -m scripts.issue47_render_smoke --output runs/issue47-layout --compiler runs/issue47-toolchain/offline-xelatex.cmd
```

The ignored local wrapper used for that command was:

```bat
@echo off
setlocal
set "MIKTEX_LOG_DIR=%~dp0logs"
set "MIKTEX_USERDATA=%~dp0data"
set "MIKTEX_USERCONFIG=%~dp0config"
set "TEXMFCACHE=%~dp0cache"
"C:\Users\Ngdho\AppData\Local\Programs\MiKTeX\miktex\bin\x64\xelatex.exe" -disable-installer %*
exit /b %errorlevel%
```

Toolchain: MiKTeX-XeTeX 4.16 (MiKTeX 25.12), using the installed packages and
Times New Roman; the real `render` and `compile_document` paths ran. Compilation
uses two passes, `-no-shell-escape`, and this wrapper disables package installation.
No toolchain download was performed. pytest 9.2.0, Ruff 0.17.6, pydantic 2.14.4,
pypdf 6.21.4, PDFium binding 5.15.2, Pillow 12.3.0.

Ignored artifacts retained in this protected worktree:

- `runs/issue47-layout/receipt.json`: hashes and layout warnings.
- `runs/issue47-layout/{without-figure,with-figure}/fixture.{tex,pdf,log}`,
  `compile.log`, `extracted.txt`, and `page-{1,2,3}.png`: both cases compiled to
  three pages. All six page images were visually inspected. No overfull boxes or
  missing glyphs were reported; each case reports ten underfull-box warnings.
- `runs/issue47-layout/student-paper.json` and `teacher-key.json`: synthetic
  contract examples, separate from the 22-question native math layout fixtures.
- `runs/issue47-layout/baseline-check.json`: both TeX sources are byte-identical
  using base main's `choice_latex`, loaded in memory with `git show`.
  Reproduction: `python -c "import runpy; runpy.run_path('runs/issue47-baseline-check.py', run_name='__main__')"`.

TeX SHA-256, without figure:
`371827fb9d2b3d489d7d08006fb916d31a6627147e9d981866fe64df2818b981`;
with figure: `055050add119ecb8bb09dc50b29f15103108b8ccb2b5476ca8b315b2a0aa14a9`.
The with-figure layout splits P1 question 11's stem from its choices between
pages 1 and 2. Identical baseline TeX establishes that this layout limitation
predates the patch. These are layout fixtures, not verified exam content.
Browser rich-run layout and other OS/Python/compiler combinations were not run.
Generated PDFs/images/build files are deliberately uncommitted. Untracked
PowerShell `Microsoft/Windows/PowerShell/ModuleAnalysisCache` and MiKTeX
`AppData/Roaming/MiKTeX/` caches appeared during tool discovery/compilation;
they were preserved without staging or cleanup.

OPT-01 remains a concrete G1 decision, not an implemented acceptance claim.
The native section path already bypasses Illustrator for zero targets. Direct
`Orchestrator.illustrate` with no targets still invokes its callback once with
`requests=[]` (observed with a fake callback in `baseline-check.json`), affecting
the subject/nonstreaming path. No consistent skipped event/resume contract was
established here. Recommendation for team review: keep OPT-01 deferred unless
the agreed A cohort needs it, then specify zero-call/skipped-event/resume
expectations together. No runtime or STOP behavior changed in this patch.

Next decision: team review of this isolated fix, OPT-01 inclusion/deferment,
and treatment of the existing page-break limitation. Official Phase 2 remains
blocked on the team-approved Fixed SHA and A tag. No team decision was made,
so `docs/DECISIONS.md` was not appended. Roll back the functional change with
`git revert 3528279` on a review branch; no shared-history rewriting is needed.
No push, PR, merge, tag, publication, live provider, paid benchmark, external
message or authentication change occurred. Local commits identify Codex using
per-command Git identity because this worktree had no configured author; they
carry the required Codex coauthor trailer. The member must review the diff
before any future push.
