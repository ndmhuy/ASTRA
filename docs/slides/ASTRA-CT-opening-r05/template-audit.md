# ASTRA r05 — supplied template audit and handoff

Date: 1 December 2026. Owner scope: template helpers, metadata comparison, and owned preservation pilots. No shared presentation, Drive file, product code, or Git state was changed.

## Authority and actual template

Read `BRIEF.md`, the full original user record and reconciled reading, the three prior source audits, and the actual `/Users/huynguyen/Downloads/astra-ct-template.pptx`. Applied the local `ct-presentation-design` and `ct-presentation-review` guidance to the helper and preservation checks. The template controls visual conventions; original/shared ASTRA content and the latest user instructions control the narrative.

- Template SHA-256: `f2be5b8b838678863d198e81d96eaab643af97f23a177145655e1a3a077a70c1`.
- Nineteen example slides; one original master; thirteen named layouts.
- Native slide size: `12192000 × 6858000` EMU, or 13⅓ × 7½ inches, 16:9.
- Theme name: **ASTRA CT**. Major Latin font Cambria; minor Latin font Calibri.
- Core document title: **ASTRA CT slide template**; creator **Team Trial and Success**. Its old package-company/course metadata is not authority over the newly supplied course code; see `metadata-delta.md`.

## Visual rules copied from the actual template

| Role | Actual convention |
|---|---|
| Slide title | Cambria Bold, 30 pt; x 0.6 in, y 0.5 in; pillar title region 9.3 in wide; neutral title region 12.13 in wide; title box 1.1 in high. No terminal full stop. |
| Section heading | Cambria Bold, 20 pt. |
| Body | Calibri, normally 16 pt; template instruction says never below 14 pt. |
| Table/caption | Calibri, normally 12 pt; minimum 11 pt. New helper tables default to 14 pt. |
| Spacing | 0.6-in outer margins; 0.3-in related-block gaps; 0.5-in section gaps. |
| Pillar badge | Native layout supplies the coloured chip, text and glyph; retain both words/glyph and colour. Do not replace it with a generic green badge. |
| Footer | ASTRA CT footer, native slide-number field, and L1–L5 meter convention. |
| Connection | Explicit connecting sentence, visible conclusion, transition. The template's “Line of thought” device supplies a precedent. |

The template's own sample slides contain some 10/13-pt runs despite its stated minimums. They are not a reason to copy undersized text into new content. Template sample charts and placeholders are design examples, not ASTRA measurements.

| Semantic role | Dark text / divider | Mid chip / header | Tint background |
|---|---|---|---|
| Problem definition | `881337` | `BE123C` | `FCE5EA` |
| Decomposition | `1E3A8A` | `1D4ED8` | `E6EDFC` |
| Pattern recognition | `064E3B` | `0B7A5E` | `E1F3EC` |
| Abstraction | `78350F` | `B45309` | `FCEEDB` |
| Algorithmic design | `4C1D95` | `6D28D9` | `ECE6FA` |
| Doing / neutral | `1E293B` | `475569` | `ECEFF3` |

Shared neutrals: ink `0F172A`, secondary `475569`, white `FFFFFF`, pale `F1F5F9`, rules `CBD5E1`. Use white on Mid, Dark on Tint. The template specifically warns against Mid text on Tint, especially Abstraction.

Actual layouts: `DEFAULT`, `COVER`, `NEUTRAL`, `PILLAR_PROBLEM`, `DIVIDER_PROBLEM`, `PILLAR_DECOMP`, `DIVIDER_DECOMP`, `PILLAR_PATTERN`, `DIVIDER_PATTERN`, `PILLAR_ABSTRACT`, `DIVIDER_ABSTRACT`, `PILLAR_ALGO`, `DIVIDER_ALGO`.

## Reusable helper — ready for Formal and Patterns authors

`template_helpers.py` loads the actual supplied template, retaining its real master/layout/theme objects. It removes the nineteen example slides only from the new in-memory fragment, never from the supplied file. New text, tables, panels, arrows and notes remain native editable PowerPoint objects.

Use the existing interpreter:

```sh
/private/tmp/astra-ct-pptx-venv/bin/python your_author_script.py
```

```python
import sys
sys.path.insert(0, 'docs/slides/ASTRA-CT-opening-r05')
from template_helpers import *

prs = new_presentation()
slide = add_slide(
    prs, 'A precise title', 'A sentence connecting the preceding idea.',
    pillar='problem', level='L1', slide_number='A.II',
    takeaway='One clear conclusion.', transition='The next question follows.',
    notes='Source and conceptual-versus-observed status go here.')
add_text(slide, 'Editable body text', .6, 2.0, 12.13, 1.0, size=16)
save(prs, 'an-owned-fragment.pptx')
```

Other helpers: `pillar_style`, `get_layout`, `add_shape`, `add_panel`, `add_table`, `add_arrow`, `add_notes(append=True)`, `add_footer`, `add_takeaway`, `check_bounds`. Coordinates are inches; font sizes are points. Pillar aliases include `decomp`, `patterns`, `abstract`, `algo`.

Reserve y 1.95–5.95 for primary content, y 6.05 for the 16-pt conclusion, y 6.60 for the 14-pt transition, and y 6.98 for footer/level. Tables are actual PowerPoint tables. Avoid a dense schema crammed into the conclusion band; retain detailed conceptual types on additional slides or in notes.

`template-pilot/helper-pilot.pptx` was built and reopened successfully. Its title, description, table, conclusion, transition, footer, notes, and inherited badge are native objects; bounds checks pass. Rendered typography is still subject to the integration renderer.

## Generic existing-deck applicator

`apply_template.py` accepts an arbitrary current source and uses presentation relationships to read slide order. It does not assume Group1 slide IDs, R03 numbering, or a 32-slide count. Both `--source` and `--output` are mandatory to avoid accidentally adapting an obsolete default. `--expected-source-sha256` pins a collaborator snapshot; the source and template are rechecked before saving.

```sh
/private/tmp/astra-ct-pptx-venv/bin/python \
  docs/slides/ASTRA-CT-opening-r05/apply_template.py \
  --source docs/slides/ASTRA-CT-working/snapshots/R05-current-collaborator.pptx \
  --expected-source-sha256 68e9bc979e065337d9242cff5e0756a9078619c6de648842b719d0ec1c2ed370 \
  --output docs/slides/ASTRA-CT-opening-r05/template-pilot/R05-current-template-adapted.pptx
```

The applicator imports the actual template's master/layout/theme dependency graph under `ppt/r05Template/`. Existing slides already carry native template-like frames; six content-only layout adapters prevent inherited tags/footer/title ornaments from being drawn twice. The untouched full template layouts also remain available in the output. Original master/layout parts are retained.

It changes only layout associations and narrowly normalizes explicit Arial/Aptos body fonts to Calibri and title fonts to Cambria. It preserves existing text sizes, geometry and purposeful colour differences rather than reflowing the entire shared deck. `--preserve-slide-xml` additionally leaves each original slide XML byte-for-byte unchanged. New author fragments use the fuller title/description/conclusion conventions above; the applicator does not invent missing narrative components.

### Preservation pilots and results

| Input / owned output | Confirmed result |
|---|---|
| R03, 32 slides → `template-pilot/R03-template-adapted.pptx` | 32 slides; all 1,019 native shapes retained; 32 notes slides; 66 notes/master relationship parts byte-identical; 4 protected media/chart/comment parts byte-identical. |
| Stable collaborator snapshot, 33 slides → `template-pilot/R05-current-template-adapted.pptx` | Source SHA exactly `68e9bc979e065337d9242cff5e0756a9078619c6de648842b719d0ec1c2ed370`; 33 slides, 1,033 native shapes and 33 notes slides; original text/shape IDs/types/geometry retained; 68 notes/master relationship parts byte-identical; 6 protected media/chart/comment parts byte-identical. |

For both outputs: no original package part removed; imported dependencies resolve; ZIP integrity passes; actual saved text is read back; notes/media are compared after reopening the saved ZIP. Companion `.receipt.json` files record the source, template, output hashes, selected layouts and font-property changes per slide. These are preservation checks, not content approval or a benchmark replay.

The latest pilot output SHA is `c183986fedd462ab0d9dd30c16e07e715b0fcfda56f30978e406441fb910d8a4`.

## Benchmark notes, remaining review, and integration boundary

The latest requirement makes supplied benchmark backing mandatory. The input record at `../ASTRA-CT-pipeline-development/benchmark-supplied-docx.txt` begins by separating Suite B end-to-end measurements from Suite A post-Composer/frozen-draft measurements. Preserve that distinction, hard-gate hierarchy, denominators, partial completion and caveats when the content owner integrates it. This applicator preserves every supplied notes part; it does not replace benchmark sources or promote targets/fixtures into results.

An isolated-profile LibreOffice conversion was attempted for the actual template and both pilot kinds. The process aborted with return code `-6` and produced no PDF. Thus **visual rendering is not claimed as passed**. Root has been notified and owns the renderer/cold review. Check the inherited badge/number fields, long titles, the Arial-to-Calibri changes, and dense original tables in the final rendered deck.

The 33-slide pilot intentionally preserves existing wording, including target-population assumptions and any unresolved claims. It is not the approved r05 narrative and must not be published directly. Root will rebase by titles/semantic checks, replace only reviewed opening fragments, preserve collaborator changes, and apply current metadata separately. All pilots stay in this owned directory; no shared Drive or main pending script was modified.

## Bounded neighboring-author cross-check

Read the available Formal/IO Markdown draft through its F4 representation diagram; the Patterns draft was not yet present at this check. No peer-owned file was changed.

- **Confirmed:** Formal/IO distinguishes users/exam authors from the example teacher, separates APP inputs, retains the conceptual question/key types and export-list discrepancy, and does not claim the schema was benchmarked.
- **Unresolved visual requirement, medium:** its F1 planned diagram places USER and APP on opposite sides of a central contract with outputs below. The user's requirement is INPUT on the left and OUTPUT on the right. Recommend both input origins on the left, contract/process central, outputs on the right; root was notified before integration.
- **Notation integration caution:** Formal/IO uses `K` for application knowledge, consistent with Group1. The newly supplied formal evidence slide uses `K` for answer keys. Do not merge those two meanings without an explicit local definition or distinct notation. This is an integration issue, not a reason to replace the user's substantive fields.
- **Rendered review pending:** the detailed Markdown is not evidence that all fields fit readable visible slides. Root's renderer must inspect the native formal fragment, especially long type rows and its conclusion/transition bands.
