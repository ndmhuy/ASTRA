# ASTRA CT final presentation: Section 2, Input Processing (slide plan, not slides)

Status: draft plan for review. No pptx, no Google edits, not committed.
Slide text is English and ASTRA-only. Evidence labels: **[measured]**, **[user notes]**, **[history-derived]**, **[design proposal]**, **[needs source]**.
Rules applied (from the brief): every slide has a title that says what it is for, a one-sentence "from previous slide", a takeaway, a link to the next slide; Pattern slides contain only observed patterns (subject + frequency + verb + object); non-technical wording; a small locator map whenever the diagram grows.
Framing note: the input processor and planner were brought into ASTRA intact (user clarification). Earlier development of that module is legitimate design history, but it is not proof of a live ASTRA end-to-end run. Slides say "development records of the input-and-planning subsystem adopted by ASTRA".

Flow: Pillar 1 Decomposition (S1-S3), Pillar 2 Pattern Recognition (S4-S5), Pillar 3 Abstraction (S6-S7), Pillar 4 Algorithmic Design (S8-S12).

---

## S1. Zooming in: what exactly is the Input Processing sub-problem?
**Pillar:** 1 Decomposition. **Evidence:** user notes.
**From previous slide:** The workflow is Teacher input, Process input, Create exam, Return; this slide zooms into "Process input".
**Body:**
- Locator map (small): the four-box workflow with "Process input" highlighted.
- Plain restatement: "A teacher gives us a request and a pile of files. Before any question can be written, we must work out what the teacher is asking for, what each file is for, and what in those files can be trusted."
- Running example (kept for the whole section): the request "High-school Chemistry, organic chemistry only", plus three files: (a) a photographed exam matrix, (b) a sample paper PDF, (c) a 200-page textbook PDF.
**Visual:** left, the workflow strip with the highlighted box; right, a "teacher's desk" with the request and the three file cards (photo, PDF, big PDF).
**Takeaway:** Input processing means turning a messy desk into something the exam planner can rely on.
**Next:** The easiest idea is to hand the whole desk to one large AI. Let us test it.

## S2. The obvious option: give everything to one large language model (LLM)
**Pillar:** 1 Decomposition. **Evidence:** user notes (the option and its drawbacks are the user's own); no controlled one-call input experiment was run, so no failure rate is claimed.
**From previous slide:** We know the desk; the first idea is one LLM call that reads all of it.
**Body:** Diagram: request + 3 files, one box "One LLM", one output. Caption: "Simple to build. Tempting."
**Visual:** the three file cards funnelling into one box, a question mark on the output.
**Takeaway:** This is the first idea anyone would try, and we tried to take it seriously.
**Next:** Applying it to our example shows where it breaks.

## S3. Why the obvious option does not hold up (with our Chemistry example)
**Pillar:** 1 Decomposition. **Evidence:** user notes (the five drawbacks); example contents are illustrative; cost statements are reasoning, not measured savings.
**From previous slide:** One LLM call looks simple; here are five ways it fails on our example.
**Body (table: drawback / what it looks like in our example):**
1. Large files: the 200-page textbook is mostly chapters the teacher did not ask for.
2. Noise and inaccuracy: scans contain stray text, blurred cells, and sample questions with their own mistakes.
3. Cost: every page is paid for, including pages that do not matter.
4. Hard to structure: a table photo becomes a paragraph; rows, counts and question groups are flattened.
5. Different jobs: the matrix says what must be on the exam, the sample paper shows the form, the textbook gives facts. Inside one prompt they blur, so a sample paper's inorganic question can be copied as if it were a rule.
**Visual:** the same three cards with a role tag each (REQUIREMENT / EXAMPLE / KNOWLEDGE) and red marks where each fails.
**Takeaway (punchline):** "We were not wrong to try this. It just does not hold up."
**Next:** If one reader does not work, what do real teacher inputs actually look like? We observed them.
**Optional beat:** one sentence that this option was considered and rejected on design grounds, not benchmarked.

## S4. Pattern recognition, part 1: what the files are for
**Pillar:** 2 Pattern Recognition (patterns only, no solutions). **Evidence:** user notes (P1-P3), history-derived (P4).
**From previous slide:** Looking across many teacher uploads, we saw the same roles repeat.
**Body (each is one plain sentence):**
- P1. Teachers often upload an exam matrix to say how many questions each topic and level must have.
- P2. Teachers usually upload a sample paper to show what a question looks like.
- P3. Teachers often upload a textbook or notes that cover far more than the requested lesson.
- P4. Teachers often upload the same file type (PDF) for all three jobs.
**Visual:** three columns by job, each with a PDF icon in P4's row. No arrows, no solutions.
**Takeaway:** Content role is one axis: what the material is for.
**Next:** Files also differ in a second way: how hard they are to read.

## S5. Pattern recognition, part 2: how hard the files are to read
**Pillar:** 2 Pattern Recognition. **Evidence:** P5-P6 user notes; P7-P10 history-derived (observed during module development; each is recorded in commits, see provenance table). Counts marked "needs source" for frequency words.
**From previous slide:** The second axis is reading difficulty.
**Body:**
- P5. Matrices usually arrive as tables, and sometimes as photographs.
- P6. Image files usually need more interpretation than files that already contain text.
- P7. Scanned PDFs sometimes look readable because a repeated scanner footer fools a whole-document text count.
- P8. Matrix headers often merge cells, so one heading can cover several columns, and a code like "competency 3" can look like a question number.
- P9. Batches of photos often come back partly read.
- P10. Whole textbooks often exceed what can be read for one task.
**Visual:** a 2 x 2 grid of the running example: role (matrix / sample / reference) down, readability (clean text / scan or complex layout) across, with our three files placed in cells. Caption: "Extension alone cannot tell these apart: a text PDF and a scanned PDF are both .pdf."
**Takeaway:** Two independent axes: what a file is for, and how hard its content is to recover.
**Next:** What should we keep and what can we ignore once we know this?

## S6. Abstraction: what we keep and what we ignore
**Pillar:** 3 Abstraction. **Evidence:** user notes (the original deck says "normalise all file formats into one unified exam matrix and text corpus", surface file formats are noise); the exact keep list is a design proposal.
**From previous slide:** Two axes show which differences matter and which do not.
**Body (two-column table):**
- Ignore (noise): the file extension, fonts and layout styling, subject labels, pages outside the requested scope.
- Keep: the role of each file, matrix row addresses (which question, which topic and level), the source and page of every excerpt, how completely each file was read, and anything unresolved.
**Visual:** a funnel: three raw files in, small labelled cards out. Strike-through on "extension".
**Takeaway:** The exam planner does not need our files; it needs requirements, evidence and honest flags.
**Next:** What does the single shared shape look like?

## S7. Abstraction: one unified representation for every input
**Pillar:** 3 Abstraction. **Evidence:** design proposal (conceptual, not captured ASTRA output).
**From previous slide:** We now fix the shape every input is converted into.
**Body:** Four containers handed to planning: (1) Requirements (addressed rows: topic, level, count), (2) Style examples (form only, never rules), (3) Knowledge excerpts (with source and page), (4) Findings (what was unread, conflicting or estimated). Plain note: "unknown stays unknown; an estimate is labelled as an estimate."
**Visual:** four labelled boxes with the planner receiving them; same shape whether the source was a CSV, a photo or a textbook.
**Takeaway:** Different inputs, one shape: and uncertainty travels with the content.
**Next:** Now the algorithm that fills these containers.

## S8. Algorithmic design: a routed, step-by-step reading process
**Pillar:** 4 Algorithmic Design. **Evidence:** design proposal grounded in history (steps map to commits H01-H15, E01-E06 in provenance).
**From previous slide:** Fill the four containers with the cheapest reader that is reliable enough.
**Body (numbered):**
1. Inventory: record each file and what the teacher called it.
2. Provisional role: teacher's label plus a quick look at visible cues; if they disagree, keep the role uncertain.
3. Choose the reader by readability: direct text/table reading first; OCR (text recognition from images) or visual reading only for pages that need it; a bounded language-model step only where interpretation is unavoidable.
4. Extract by role: matrix rows with addresses; style features; reference passages with page locators.
5. Check scope and conflicts: keep only requested lessons; conflicting claims at one address are quarantined, not first-wins.
6. Hand off the four containers to planning.
**Visual:** flow with a branching reader step (cheap path wide, expensive path narrow); locator map in a corner.
**Takeaway:** Expensive reading is used only where cheap reading cannot recover the structure.
**Next:** Walk the running example through it.
**Aside (well-known pattern):** This is the "routing" workflow: "Routing classifies an input and directs it to a specialized followup task" (Anthropic, "Building effective agents", Dec 2024, https://www.anthropic.com/engineering/building-effective-agents; verified). The same source mentions sending easy questions to smaller, cheaper models. A related research idea, trying cheaper models first and escalating (FrugalGPT, Chen, Zaharia, Zou, 2023, arXiv:2305.05176; reported up to 98% cost reduction at matched accuracy on their benchmarks; I verified the abstract only). Use as inspiration, not as ASTRA evidence.

## S9. Worked example: the Chemistry "organic only" request
**Pillar:** 4. **Evidence:** conceptual (not observed ASTRA output); must be captioned as such.
**From previous slide:** Same algorithm applied to the three files.
**Body (table):** Matrix photo (scan, requirement): 12 items recovered, Q08 level blurred, flagged. Sample paper (text PDF, example): form and one grouped question recorded, its inorganic question is not a requirement. Textbook (text PDF, knowledge): only organic chapters selected with page locators; the rest ignored. Output: the four containers, with "Q08 level: unknown (candidate estimate: medium, provisional)".
**Visual:** left: three cards; middle: the reader each took (direct, visual, direct); right: filled containers, the Q08 cell highlighted.
**Takeaway:** The blurred cell stays unknown; we never invent what the matrix did not say.
**Next:** Did this design actually come out of experience? Here is how it evolved.

## S10. How we got here: what we tried, what failed (iteration history)
**Pillar:** 4. **Evidence:** history-derived (module development records, hashes only in provenance table). Caption: "Development records of the input-and-planning subsystem adopted by ASTRA. Not a live ASTRA benchmark."
**From previous slide:** The algorithm is the end of a sequence of failures.
**Body:** Table below (neutral wording). Slide shows 5 to 6 rows only; the rest in notes.
**Visual:** a timeline with failure marks and the lesson each produced.
**Takeaway:** Each failure moved the design from "read everything" toward "read selectively and say what was not read".
**Next:** Which decisions are the trade-offs, and what does each cost?

### Iteration-history table (neutral)
| # | Period | What an earlier attempt did | What failed or was found lacking | What changed / lesson |
|---|---|---|---|---|
| 1 | Aug 2026 | Treated images as direct input to a vision model; scanned PDFs without text were turned into page images | Early, whole-file thinking: workable but costly and opaque | Keep reading text where text exists; use images only where needed |
| 2 | Sep 2026 | Imported matrix files: first considered "reference only" (teacher retypes numbers) vs "parse and trust" | Trusting a mis-parsed matrix gives a paper that passes its own check against numbers nobody wrote; a topic word containing "total" made a real row vanish | A file-derived matrix is proposed, then confirmed by a person; header words matched as whole cells |
| 3 | Sep 2026 | A converted file with no content returned silently | Empty looked like success | Every result carries a status and reason (ok / degraded / empty) |
| 4 | Sep 2026 | Judged a PDF as a scan by one whole-document average | A repeated scanner footer made a page-image PDF look readable | Judge each page, discount repeated footer text, detect legacy font encodings |
| 5 | Oct 2026 | Optional model reading for unreadable pages; spreadsheets and slides as text | Edge formats, rotated photos | Broaden readers, keep them opt-in |
| 6 | Oct 30 2026 | Reading a reference was separate from using it in a plan | Text blobs could not be tied to the current inputs | Hash-bound sources, explicit truncation findings, source-bound plans |
| 7 | Nov 14-15 2026 | Matrix path kept summary totals | Recorded replay: earlier path retained 8 application items; revised path preserved 40 addressed answer units (different unit labels, not a "5x") | Preserve row addresses, never substitute totals |
| 8 | Nov 15 2026 | Source policy by defaults and native extraction | Default topics could stand in for missing source facts | Automatic source policy with receipts; fixed matrix demands stay fixed |
| 9 | Nov 15-16 2026 | Several images read in one loop | Ten per-image results returned in four batches, six readable, four partial; the scope step then timed out | Batching, checkpoints, neighbouring-context re-reads; partial stays partial |
| 10 | Nov 16 2026 | Whole-book local indexing | A 199-page index completed (one OCR retry), but requested scope was still unproven | Owner narrowed admission to smaller inputs with explicit lesson membership |
| 11 | Nov 16 2026 | Unknown source facts blocked the plan and published unrelated default topics | Blocking plus defaults was worse than flagging | Intake gaps become flags; planning continues from the teacher's scope |
| 12 | Nov 20-24 2026 | Word fallback, merged headers, competency codes | Maths silently lost; one merged heading read as several columns; digits in codes read as question numbers | Typed warnings; grouped-header handling; annotations separated from counts |
| 13 | Nov 23 2026 | First-row-wins on contradictory matrix rows | A scalar total could restore a rejected claim | Quarantine conflicting claims, carry findings forward |

## S11. Trade-offs and evidence: what this design buys and what it costs
**Pillar:** 4. **Evidence:** mixed. Measured items limited to the records above; no comparative cost/accuracy numbers exist for "one-call vs routed".
**From previous slide:** Every decision above had a price.
**Body (table: decision / benefit / cost / evidence):**
- Route by role and readability / cheaper, auditable / more code, classifier can be wrong, so role stays "provisional" when uncertain / history-derived.
- Keep findings instead of blocking / the plan always completes / a plan can look ready with unread items; mitigated by labelled unknowns / history-derived (Nov 16 decision) and wrapper separately blocks missing topic or requirement cells.
- Narrow to small inputs / reliable scoping / no whole-book support / owner decision.
- Person confirms file-derived matrices / no silent mis-parse / one extra click / history-derived.
- Evidence we still need: a matched comparison (one-call vs routed) on held-out files with human-checked fields; calls, tokens, time, cost reported by role and reading condition. **[needs measurement; do not claim savings]**
**Visual:** two-column "gains / costs" table with an "evidence" badge per row.
**Takeaway:** The choice is justified by observed failures, and the missing comparison is stated honestly.
**Next:** Hand-off to planning.

## S12. Section recap and link to the next sub-problem
**Pillar:** 4. **Evidence:** summary.
**Body:** One line each: Decomposition (desk of files; one-LLM fails), Pattern (role, readability), Abstraction (four containers), Algorithm (routed reading with flags). Bridge: "Now the planner must turn these requirements and evidence into a plan for each question."
**Visual:** the section's four pillars as a strip, with the locator map re-highlighting "Create exam: planning".
**Takeaway:** Input processing gives the planner requirements, evidence and honest flags.
**Next:** Exam Planning and Knowledge Retrieval.

---

## Small scattered patterns to weave in (for speaker notes)
- "Propose, then confirm": a file-derived spec is shown to a person before it becomes binding (S10 row 2).
- "Fail visibly": every read returns status plus reason, not silence.
- "Cheapest reliable reader first" (routing, S8).
- "Triage" analogy for non-technical readers: sort the inbox by urgency and difficulty before handing it to a specialist [needs source if cited as a named pattern].

## Open questions for the user
1. May the Chemistry example use a blurred Q08 difficulty cell, or do you prefer a real mix from a real teacher's request?
2. Do you want S3 to say explicitly that the one-call option was never benchmarked, or keep it as "considered and rejected by reasoning"?
3. P7-P10 come from development records, not teacher interviews. Keep them in Pattern Recognition, or move them to the history slide?
4. Is it acceptable to show 8 to 40 (items to addressed units) with the unit labels, or drop the numbers?
5. Should Anthropic routing / FrugalGPT appear on the slide or only in notes?
6. Should S10 show 6 rows (my suggestion) or all 13?
7. Do you want a teacher-confirmation step shown in S8? Current design has it only for file-derived matrices.

## Claims I could not verify
- That a single-LLM input call is measurably worse or costlier than the routed route: no experiment exists.
- Frequency words ("often", "usually", "sometimes") in P1-P10: no counts exist; need a tally or soften wording.
- "Triage" as a named respected pattern: not checked.
- FrugalGPT figures: seen via the abstract and summaries only; Anthropic quote verified from the page text.
- Whether ASTRA's web upload path invokes the full routed algorithm: stored history says entry paths differ; not verified live.
- Old private runs (10 images, 199 pages, 8 vs 40) were not re-run; taken from committed checkpoints.

---

## Private provenance (do not show; verify only)
Source repo: /Users/huynguyen/Lecturing_Source (the earlier product). Module snapshot adopted by ASTRA: 4cd3a7dc59.
| Slide / row | Commit | Date | Note |
|---|---|---|---|
| S10 r1 | 6469f3706 | 2026-08-21 | Images and no-text PDFs rasterized for vision |
| S10 r2 | ab6986144, 20fdecb3d, ef70715cb | 2026-09-02 | Matrix proposed, never applied; "total" substring bug; header words |
| S10 r3 | 9127f4f0f | 2026-09-26 | Empty result gets a reason |
| S10 r4 | 1db337048 | 2026-09-28 | Per-page PDF quality; footer trap |
| S10 r5 | 22ef21c33, 8ab4ae0b0 | 2026-10-05 | xlsx/pptx as text; opt-in model read (later wording removed e1bd84260, 2026-11-12) |
| S10 r6 | 311dda858, ce1b13e02, ec8d66a98, bfb40e35d | 2026-10-30 | Source-bound plan, hashed reference intake |
| S10 r7 | dd331c58d | 2026-11-14 | 8 items vs 40 addressed units (SH12-MATRIX-FIDELITY-20261114.md:3-5,22-27) |
| S10 r8 | a4c0bd018, 94855c566, 165945aef, 6bc18e547 | 2026-11-15 | Source policy, scoped packets, visual path (WIP) |
| S10 r9 | 3bd166655 (impl), 32447b02f (observation), a06bcdd8a, 52c6639a5 | 2026-11-15/16 | 10 results, 4 partial, timeout |
| S10 r10 | 3907f8fce, 29b0ff498 | 2026-11-16 | 199 pages indexed; narrowed admission |
| S10 r11 | f1e86571c | 2026-11-16 | Findings are flags, plan always completes |
| S10 r12 | 4a86bab0d, 301a204c5, 28722811e, 4eef94c25, 9194f3bf3 | 2026-11-20 to 24 | Math loss, merged headers, competency codes |
| S10 r13 | af011afde | 2026-11-23 | Conflict quarantine |
| S11 | 7a6b26ebb | 2026-11-17 | Empty matrix template refused |
| ASTRA adoption | fd2d9ec, 7c01e06, 03c3714 (ASTRA repo) | 2026-11-27 | Bundle pins 4cd3a7dc59; wrapper blocks missing cells |
Detail: docs/slides/ASTRA-CT-input-development/history-evidence.md.
