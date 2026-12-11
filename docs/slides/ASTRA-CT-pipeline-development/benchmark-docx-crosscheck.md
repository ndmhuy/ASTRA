# Supplied benchmark DOCX cross-check

Date: 2026-12-01. Status: **simplified six-slide fragment saved and frozen for immediate integration; structural read-back passed; visual rendering not verified**. Latest SHA-256: `f13e94550ca4743d3a3be1823feaf2dae838eb77a6857b150b49debc14c8cb45`. Scope: existing ASTRA evidence only. No new model benchmarks, provider calls, fetches or Drive writes.

## Findings that change the presentation

1. **Suite A and Suite B do not measure the same work.** The new DOCX explicitly states that Haiku Suite B runs through PDF, while Opus Suite A pipeline timings begin after Composer and reuse three frozen drafts. The Opus baseline ends at the format validator. Keep these boundaries visible; do not rank the models using these clocks.
2. **Zero false positives is not zero errors.** The final Haiku 5.5 parallel v2 row reports 65/66 correct, zero correct items falsely flagged, and its one wrong item unflagged. Sequential v2 has two false positives, so FP = 0 applies only to the final parallel row.
3. **The quoted cross-model percentages are not recovered from the displayed rows.** For example, D0 Sequence L0 lists Opus at 68,455 tokens / 137.9 seconds and Haiku 5.5 at 70,540 tokens / 193.1 seconds. The first numbers are lower, rather than 33–52% more tokens and 11–39% slower. Because Opus excludes Composer, this also does not establish an opposite speed/cost ranking.
4. **“Wins all four tiers” overstates the result.** The narrow accuracy target is met, but one error remains silent. Checkpoint continuation prevents a first-attempt no-timeout reliability claim, and the document has no matched Opus v2 arm or complete priced-usage ledger.

## Source identities

- **D0 — New supplied DOCX:** `/Users/huynguyen/Downloads/ASTRA · 4-Agent Pipeline Evolution (Haiku 4.5 · Haiku 5.5 · Opus 5.5) (1).docx`. SHA-256: `dcef4b5dc0e4ef365f4f7b185a82f9a9cb0a215307fe9d6e8c6884cfbb38926b`. Direct OOXML inspection found 442 paragraphs and seven tables. The supplied readable extract is `benchmark-supplied-docx.txt`, SHA-256 `5e586a5d5b3de1bcfdd04328365cb2032e0d91c95434386d7cc374227ecdc216`.
- **R1 — Pinned ASTRA empirical report:** commit `e1d7af28c484116124a9e56282f30056df086212`, path `docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md`, blob `f153b81fae32b5daa46c66fe00ab0fcd17b49271`. This report supports the Haiku figures, with the conditions in `verified-benchmark-table.md`. Its full raw receipts are referenced on a Windows drive outside Git and were unavailable locally.
- **S2 — Measured runtime source:** `3cd28cd9bfcc3d5ab4294601ddc1ad041038c7b4`, the runtime named in R1. Relevant files are `src/exam_baseline/thpt/orchestrator.py`, `rendering.py` and `agents.py`.
- **A0 — Opus primary report named by D0:** `ASTRA-benchmark-5-cau-hinh-opus55.md`. This exact report was not located in supplied local ASTRA/Downloads files or existing reachable ASTRA Git paths. Opus values remain identified user-supplied evidence, not measurements independently checked against A0.
- **Public-research boundary:** root-owned `PUBLIC-CLAIM-CHECK.md`. Structured same-model Self-Refine, generic/random prompting and ASTRA's old extra-Solver/warning-union loop are separate mechanisms. No universal different-model rule or numerical ASTRA inference is imported from public research.

“Supported” below means that the statement is present in a pinned report or directly visible in pinned source. It does not mean new execution or independent academic regrading.

## Detailed claim ledger

| DOCX location | Cross-check | Decision for slides |
|---|---|---|
| Measurement Scope / Suite B | **Supported by R1 :3–5,91.** Three seeds 101/202/303, each 22 top-level calculus questions; 66 per configuration. Time includes PDF. | E2–E5 attach the denominator and clock. These are three papers, not 66 runs or 1,000+ questions. |
| Measurement Scope / Suite A | **Qualified, supplied-only.** Opus medium pipeline is post-Composer on frozen drafts D1–D3. Baseline reaches the format-validator boundary. A0 is missing locally. | E6 shows separate start points. No shared speed/cost ranking or Opus baseline PDF-timing claim. |
| Table 1 / Part 0 | **Supported as project criteria.** Format/PDF gate, ≥95% accuracy target, zero regressions, detection/false alarms, then efficiency. | E1 uses stepped tiers and labels these as policy, not measured performance. |
| Tables 2–3 / historical Haiku 5.5 | **Supported by R1 :77,79.** Baseline 50/66 → Sequence L0 58/66; 7/8 remaining wrong items flagged; nine correct items flagged. | E2 uses an editable correct-count chart and a small verification table. The comparison changes roles, prompts and checks together. |
| Parts 2–3 / baseline detection and independence | **Qualified.** A baseline without an independent Solver has detector metrics N/A. S2 verifies omitted keys/private solutions, not probabilistically independent errors or a controlled bias effect. | E2 uses N/A. No claim that role separation alone caused the gain. |
| Part 4 / 39–45% speed reduction across models | **Qualified.** Arithmetic can describe each row pair, but Opus starts after Composer. S2 also shows Solver overlap already exists at Composer concurrency one. Sequential mode alone carries earlier stems. | E5 uses only within-v2 Suite B: 223.8 → 186.2 seconds, 16.8% lower. It displays the scheduling/context caveat. |
| Table 6 / Haiku historical loop | **Supported by R1 :79,81,83,85.** Haiku 5.5 Sequence 58 → 52/66 and Parallel 54 → 46/66; respective false positives 9 → 19 and 5 → 18. | E3 shows before/after columns with zero axis. This is not a generic/random-feedback benchmark. |
| Table 6 / Opus Sequence L1 | **Qualified, supplied-only.** Two of three frozen drafts completed; 39/44, five original errors; D2 reportedly timed out at 240 seconds. | No repair-driven accuracy gain is inferred from the completion-conditional 88.6%. Do not silently retain the 66 denominator. |
| Part 5 / sole cause of old-loop failure | **Not isolated.** R1 documents a mechanism explanation and six groups of v2 changes; no single-factor ablation or original per-run trace was available. | E3 compares implementation histories and explains the routing rationale. |
| Table 7 / targeted v2 | **Supported by R1 :54–70.** Sequence 55 → 65/66; Parallel 63 → 65/66; zero observed regressions over six paper runs. The +12 fixes span 132 item observations, not one 66-item arm. | E3 reports the bounded observation. Historical/v2 contracts differ. |
| Part 6 / “guaranteeing 0 regressions” | **Too strong.** Locking untouched items does not prove every changed candidate will remain correct or every initial label is accurate. | Preserve the policy; say “zero observed regressions” in this sample. |
| Final conclusion 1–2 / FP = 0 | **Overstated.** R1 :57 gives final parallel 65 correct + one wrong, wrong flagged 0/1, FP 0. Sequential final :56 has FP 2. | E4 displays 65/66 correct, 0/65 correct falsely flagged and 1/1 wrong unflagged. |
| Final conclusion 2 / zero timeouts | **Not established by completed rows.** Both seed-101 v2 runs resumed checkpoints (R1 :65,68,101). Failure-inclusive timing/cost coverage and first-attempt reliability remain unproven. | No blanket zero-timeout claim. |
| Final conclusion 3 / model and effort superiority | **Not established.** No matched Opus v2 arm; different frozen/generated questions and stage coverage. Opus medium is supplied; Haiku effort is unrecorded in R1. | E6 retains Haiku 5.5 v2 as the current measured candidate, without a universal model/effort ranking. |
| Final conclusion 3 / 33–52% tokens, 11–39% slower, “far lower cost” | **Not supported by the shown rows or fair coverage.** See the numeric example above. Token composition, cache/reasoning usage, prices and failed-attempt billing are incomplete. | Token counts remain reported resource counts. No cash-cost winner. |
| Missing factorial and large-sample claims | **Still missing.** The new DOCX supplies no verification-context × model 2×2, >1,000-question inventory, batch-30 error-rate ledger, or single-item small-model sufficiency study. | Preserve the separate not-found entries in `pipeline-claim-audit.md`; do not add invented cells or aggregate reused rows into new samples. |

Format/PDF success means passing the reported checks, not proof that every academic or numeric uniqueness constraint passed. R1 itself records equivalent/nonunique options among the remaining errors. A hard-gate criterion is not evidence that the current validator implements every intended check.

## Six-slide editable decision fragment

| ID | Layout | Message and evidence |
|---|---|---|
| E1 | Four large priority lines | Usable file → correct keys → useful checks → efficient runs. D0 table 1, ranks 1–7; targets only. |
| E2 | Large native horizontal bar chart | Visible: 50/66 one-shot vs 58/66 separated roles, with 3 × 22 calculus questions and combined-architecture condition. Full detection/FP/timing details retained in notes. R1 §3.3 :77,79. |
| E3 | Native before/after columns, two sequential histories | Visible: old loop 58 → 52; targeted repair 55 → 65, each out of 66. Historical/v2 contracts differ. Parallel histories, FP pairs and all source rows remain in notes. R1 §§3.1–3.3. |
| E4 | Three large unboxed outcomes | Visible: **65/66 correct, 0 false alarms, 1 missed error**. Denominators and exact residual item retained in notes. R1 §3.1 :57; §5 :102. |
| E5 | Two large timing bars + 16.8% | 223.8 vs 186.2 seconds; both 65/66. Through-PDF clock, three papers and existing Solver overlap stay visible. Full runtime qualifications remain in notes. |
| E6 | Two plain measurement-boundary columns | Haiku full paper → PDF vs Opus starts after Composer; 65/66 vs fixed 53/66 are explicitly different conditions. Full token, effort, missing-report and cost limits remain in notes. |

The latest `WRITING-CONTRACT.md` override removes redundant locators, boxes, small source captions and repeated conclusions. Each slide now has one main message, an explicit connecting subtitle, a large chart or key words/numbers, and a readable scope/denominator condition. Full citations, earlier numbers, conclusions, transitions and qualifications remain in slide notes and the reproducible companion `evaluation-notes-source.json`. The fragment uses the supplied template via `../ASTRA-CT-opening-r05/template_helpers.py`. It contains **three native editable charts with embedded workbooks, no tables, and native text**. No slide body is a raster screenshot.

This is the evaluation chapter. The process diagrams show timing boundaries and dependencies; they do not replace the complete four-role/context derivation or the separate algorithm/repair chapter.

## Build, checks and remaining visual review

Rebuild locally:

```sh
/private/tmp/astra-ct-pptx-venv/bin/python docs/slides/ASTRA-CT-pipeline-development/build_evaluation.py
```

Owned outputs: `build_evaluation.py`, `evaluation-notes-source.json`, `evaluation-fragment.pptx`, `evaluation-fragment.receipt.json`, and this cross-check. The receipt records source hashes, exact output hash, six slide titles, source rows, native-object counts and bounds checks. The simplified saved file was reopened successfully and all six source-note ledgers were read back. It is frozen for integration; review does not block use of this saved fragment.

Local headless LibreOffice PDF conversion of the first draft exited **134** and produced no PDF. The template owner independently documents the same renderer failure on the template and pilot decks. The simplified fragment has **no claimed visual-render pass**. Root owns the integrated render/cold review; it may patch the deck after immediate integration.

No shared PPTX, source DOCX, template or Drive file was modified. Preserve native chart and embedded-workbook relationships during integration.
