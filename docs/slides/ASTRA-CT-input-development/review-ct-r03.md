# R03 CT review — pages 6–14

Reviewed `ASTRA-CT-working/R03-visible-first14.md` against `R03-pending.pdf`, including the rendered workflow/decomposition/zoom/routing diagrams on PDF pages 6, 7, 8 and 12. Page numbers below are current slide/PDF positions, not the footer codes.

**Verdict: the requested reasoning sequence works. One sentence-level CT fix remains on page 10; no reordering, new component or additional slide is needed.**

## Material finding

**Page 10 — “Recognizing Input Roles and Reading Complexity.”** The table supports two useful axes, but the highlighted pattern sentence says documents “often differ.” That names variation rather than the recurring relationship used to derive page 12. This is the one point where the central pattern → decision link still needs to be stated explicitly.

**Minimal fix:** replace that sentence with:

> Across matrices, samples and references, we repeatedly encounter the same two recovery cases: directly recoverable text/structure, or content needing bounded layout/visual interpretation. Preserve each document’s role in either case.

This keeps the existing table and makes the reason for the two routes explicit. It does not claim that a file extension determines the route or that every difficult file can be read completely.

## Confirmed

- **6 → 7 → 8:** abstraction is followed by a coarse algorithm, then decomposition on the **same workflow**, then an input zoom. Page 7 explains why reading, planning and verification differ; the shared model and wrapper explain the two cross-cutting responsibilities. The diagram and closing sentence prevent interpreting the five responsibilities as five sequential calls.
- **9 → 10 → 12:** the raw-files/one-LLM shortcut has a concrete objection: mixed document authority and uneven recovery effort. Roles and reading conditions then motivate the route. With the sentence fix above, this is a design argument rather than a feature inventory.
- **11:** the original development history is appropriately evidence about the input/planning subsystem adopted intact. There is no reason to discard that history or demand a separate implementation. Page 8 correctly describes a logical boundary inside the black box.
- **12 → 13:** the evidence packet retains identity, role, coverage and findings. The unread Q08 value remains unknown; “medium” is separately attributed to the teacher request as a provisional plan value. Candidate planning is not presented as complete source reading, and partial reading is not automatically equated with an unusable candidate.
- **14:** evaluation follows from the proposed route: compare matched inputs, preserve role/reading/status fidelity first, then measure efficiency. It does not present the proposed comparison as an already demonstrated saving.

Titles and descriptions explain why the next piece is needed. No other-project attribution is introduced in the reviewed classroom pages. Group 1 needs no change for this review. Only the page-10 sentence above is requested; slides and source material were not edited.
