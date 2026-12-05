# R03 evidence fact review — slides 11–14

**Date:** 1 December 2026. **Verdict:** No material factual correction needed in the visible copy on slides 11–14. Two localized speaker-note corrections are needed. The actual R03 copy controls this review, not an earlier input-section draft. The adopted module's original history is valid; no separate ASTRA-only timeline is required.

**Audited artifacts:** `../ASTRA-CT-working/R03-visible-first14.md`, SHA-256 `f4f35e3c71a4d1cbbb5f4b8a7bee98a611d051febcba67ee71fc6f01fe7a07d6`; `../ASTRA-CT-working/R03-pending.pptx`, SHA-256 `73375b3cf2ec65548d5549aced736507adb892bbbf1939623fe6a05a011fff79`. PPTX notes were followed through each slide's actual notes relationship, rather than inferred from notes-part numbers.

## Material note corrections

**M1 — Slides 11–12 have empty notes; slide 11 promises commit details there.** The linked parts `ppt/notesSlides/notesSlide9.xml` and `notesSlide10.xml` contain no text. Supply the source notes below. Keep these qualifications in notes; the visible history/algorithm need no expanded disclaimer.

- **Slide 11:** “Recorded module development, not a live end-to-end score. `dd331c58d`, `SH12-MATRIX-FIDELITY-20261114.md:3–5,22–27`: forty addressed answer units and outcomes survived the revised offline replay, with provider calls refused. `32447b02f`, `INTAKE-WORK-QUEUE-20261115.md:61–82`: the 16 November observation returned ten image results through four batches; four stayed partial and the resolver timed out. `3907f8fce`, `BOOK-INTAKE-20261116.md:64–80,90–96`: 199 pages were locally indexed after one OCR retry, but semantic scope was unresolved. `29b0ff498` records the subsequent smaller-input policy.”
- **Slide 12:** “The evidence packet may support candidate planning while retaining source gaps. `f1e86571c` made intake findings nonblocking flags in the original planner. The standalone wrapper at `7c01e06:src/astra_mas/runtime.py:73–96` blocks missing cell topics/requirements. Neither candidate readiness nor filled fields certifies complete source reading; there is no verified universal stop for every unread reference.”

**M2 — Slides 13–14 retain notes for different topics.** Slide 13's linked `notesSlide11.xml` still says “Focus on Composer and Retriever” and discusses MatrixRetriever, introduced as “Slide 11 Notes.” Slide 14's `notesSlide12.xml` discusses retrieval metrics/targets from `eval.py` (Hit@5, MRR, Passage Hit, Gap Accuracy and Source Validity), introduced as “Slide 12 Notes.” Replace those stale notes: slide 13 should explain the conceptual source-unknown versus provisional estimate; slide 14 should describe a proposed matched-input evaluation. Do not imply that this input-processor comparison has already produced retrieval benchmark results.

## Visible-copy checks

| Claim | Result |
| --- | --- |
| Forty addressed units | Correct. It does not say forty questions. No percentage or performance multiplier is claimed. |
| Ten image replies / four partial / resolver timeout | Correct at the historical module-observation boundary. Cite `32447b02f` for the observation; `3bd166655` is the earlier implementation. |
| 199 indexed pages / scope unresolved | Correct. Index completion is distinct from semantic comprehension, and the next admission decision is separately evidenced. |
| Findings versus readiness | Correct. Slides 11–12 explicitly separate continued candidate planning, unknown source values, estimates and required-field checks. The former unconditional-completeness implication is absent. |
| Medium-difficulty candidate example | Correct as a conceptual proposal. The teacher explicitly requests medium difficulty; Q08's source value remains unknown and the proposed value is labelled as an estimate from the overall request. No claim is made that the blurred matrix cell was read. |
| Evaluation | Correctly prospective. The failure conditions preserve roles, source uncertainty and the distinction between ready-shaped plans and complete reading. |

Full commit hashes and source-repository paths are in `history-evidence.md`, H01/H06/H09–H11 and section 11. Only this owned review was written; no PPTX or source edits were made.
