# ASTRA CT deck: handoff (2026-12-01, ~12:30 ICT)

## Who and what
Huy (team "Trial and Success", CS252 Computational Thinking final). Shared Google deck `1sPzqs363Ec1qVTZEq3Un9nrPxAGABvmjoHUoz-Xd4lA` ("ASTRA_Final_Classroom_EN", 720x405pt). Edited via the Google Slides MCP (update_presentation, read_slide_page, read_slide_page_thumbnail, read_presentation with field masks).
Huy owns: exam modeling (1a), input processing (1b), planner/retrieval/diversity + mutation + augmentation (2), generation/verification pipeline thinking (3). Teammates own everything else (benchmark block `h7c0ebb8ea1bded7d_21_*`, dividers `_22_375` REASONING and `_22_384` BENCHMARK, chatbot `_81_*`, conclusion `_12_540`). Never touch their slides.

## Rules (from Huy)
- English slides; say ASTRA only, never "Lecturing". Abstract, non-technical, plain words.
- Four CT pillars; keep Huy's reasoning chain; a concrete exam-question example for every option/mechanism; benchmarks with denominators and caveats.
- Pattern slides = table Pattern | Consequence | Solution. Pattern cell = one complete ordinary sentence with real content (subject + frequency word + verb + object, <=18 words; "usually", not "always"). Consequence/Solution <=10 words.
- Latest ask: SIMPLIFY (title + <=~30 words, tables <=4 rows).
- Five components: 1 Input intake and exam modeling, 2 Knowledge retrieval, 3 Generation pipeline and verification, 4 Review and export, 5 Workspace and chatbot.

## What happened
Most of my built slides (`em_*`, `ip_*`, `pl_*`, `pp_s01`-`pp_s05`) vanished from the deck between about 11:53 and 11:54:55 ICT on 2026-12-01 (log timestamps 04:53 / 04:54:55 UTC). Cause unknown (teammate delete or version restore). Only `pp_s06`-`pp_s12` remain, interleaved with the benchmark slides. Huy said they will restore from Google Version history themselves (pick a version about 11:45-11:52 ICT, or "Make a copy" and copy slides across, since restoring overwrites teammates' later work).
All rebuild agents were stopped. Leftover slides at the end of the deck may exist: `em2_s0, em2_s1, em2_s3, em2_s4` (finished, not verified by me), and partial `ip3_*`, `pl3_*`, `mu3_*`, `pp3_*`. If Huy restores, these disappear; otherwise read the deck, view each, keep or delete.

## Next steps
1. Ask Huy whether the restore worked. Read the deck (`slides.objectId`) to see what exists.
2. If restored: view every slide (thumbnails), apply SIMPLIFY and the pattern-sentence rule; fixes known: name the three formats on the pattern slide (old `pl_s4`), add "usually" (old `pl_s16`).
3. If not restored: rebuild from the plan files below, one agent per section, ids with new prefixes, create at the end of the deck, then reorder myself.
4. Final order: REASONING divider -> components 1, 2 -> BENCHMARK divider -> pipeline slides interleaved with the teammates' benchmark slides. `updateSlidesPosition` insertionIndex is relative to the pre-move order and breaks if a teammate inserts slides, so re-read before each move.
5. Do not trust agent reports; view every slide after any edit.

## Files (all in this repo, docs/slides/)
- `ASTRA-CT-BRIEF-AND-PLAN.md`: 10 rules, spine.
- `ASTRA-CT-draft-plan/00-MASTER-PLAN.md`, `01-exam-modeling.md` (Template Method + Factory Method, plain names), `02-input-processing.md`, `03-mutation-augmentation.md` (real seeded picker, least-used reasoning/setting/rule; augmentation = design + catalogue, no measured benefit), `04-planner-retrieval-diversity.md` (numbers match `/Users/huynguyen/Downloads/RAG_BENCHMARK_SUMMARY.md`), `05-pipeline-user-input.md` (Huy's verbatim pipeline instructions), `05-pipeline-generation-verification.md` (agent draft, unreviewed).
- `ASTRA-CT-pipeline-development/verified-benchmark-table.md`: verified numbers (one-shot Haiku 4.5 48/66, Haiku 5.5 50/66; sequential 58/66; targeted loop v2 65/66 = 98.5%, 0 regressions; sequential 223.8 s vs parallel 186.2 s; one wrong item escaped in both final configs).
- Full transcript: `/Users/huynguyen/.claude/projects/-Users-huynguyen-Lecturing-Source/a62278f0-8e37-457f-a929-826a507172e5.jsonl`.

## Open questions for Huy (unanswered)
Diversity in component 2 vs 3; keep S6 slide; Opus row on slides; Chemistry vs Math running example; six vs three patterns in E1; whether the picker code is in ASTRA's repo and whether to keep slide-9 numbers; real ASTRA output screen available?

---
# Update after Huy's restore (2026-12-01)

## Deck state after restore (revision mg5wwjCsXvdcow)
Back: `em_s6`, `em_s8` (exam modeling, only 2 of 6), `ip_s0,s2,s3,s4,s5,s5b,s7,s8,s9,s10` (input), `pl_s1..s19` (planner/retrieval/diversity, 15 slides), `pp_s01..s12` (pipeline, interleaved with teammate benchmark slides `_21_91`, `_21_96`, ...). Still missing: exam-modeling map, patterns table, keep/ignore, contract (old `em_s0, em_s1, em_s3, em_s4`). The rebuilt `em2_*` slides did not survive the restore. Rebuild these 4 from `ASTRA-CT-draft-plan/01-exam-modeling.md` (E1, E3, E4/E5, E6).
Slides were NOT yet simplified, and the pattern sentences were NOT yet fixed (pl_s4 name three formats; pl_s16 "usually"). Do these next.

## Pillar rule (Huy: reasoning must be tied to the four pillars)
Every section is one chain: **Pattern recognition -> Abstraction -> Decomposition -> Algorithmic design**, and each slide must say which pillar it serves (small tag in the corner, e.g. "Pattern recognition", plus the arrow chain on the section's first slide). Meaning in plain words:
- Pattern recognition: what keeps repeating (observed sentence) -> consequence -> solution.
- Abstraction: what we keep vs ignore (keep/ignore slides, one unified form).
- Decomposition: split into parts/roles (five components; Composer, Blind Solver, Illustrator, Reviewer; planner vs pipeline; slot).
- Algorithmic design: the ordered steps and a worked example (picker, routed reading, Input -> Composer -> ... , fetch-decode-execute).
Per section: Exam modeling = pattern (exam families share one shape) -> abstraction (keep/ignore) -> decomposition (paper/section/group/question) -> algorithm (checklist + right author). Input = patterns P1-P10 -> unified form -> routed reading -> worked example. Component 2 = patterns (copying, teachers' patterns) -> slot abstraction -> planner/retriever/picker decomposition -> picker/augmentation algorithm. Pipeline = patterns (one-shot fails; "refine" loop; committee) -> role abstraction -> agents decomposition -> Input->Composer->Solver->Reviewer algorithm, CPU analogy. Reject any slide that has no pillar tag or only names a technique.

## How to work (procedure)
1. Read `ASTRA-CT-BRIEF-AND-PLAN.md`, `ASTRA-CT-draft-plan/00-MASTER-PLAN.md`, then the section plan; read `ASTRA-CT-revision-inputs/VERBATIM-USER-INPUTS.md` (Huy's own words, must stay) and `SOURCE-OF-TRUTH.md`.
2. Read deck: `read_presentation` with fields ["revisionId","slides.objectId"]; per slide `read_slide_page` and `read_slide_page_thumbnail`. Always use narrow field masks.
3. Edit only own ids (`em_`, `ip_`, `pl_`, `pp_`). Use `update_presentation` batchUpdate (replaceAllText with pageObjectIds only works for pages; for single shapes use deleteText + insertText on the shapeId; createSlide with explicit objectId and insertionIndex).
4. Re-read before every `updateSlidesPosition` (indexes shift when teammates insert slides).
5. After each edit view the thumbnail; a transient "Document not found" means retry, not failure.
6. Simplify: title + <=~30 words, tables <=4 rows, pattern cell = one full sentence (<=18 words, subject + "usually/often" + verb + object), consequence/solution <=10 words, 14-16 pt body.
7. Parallel agents: one per section, new id prefix, create at deck end, orchestrator reorders. Agent reports are not evidence; view slides yourself.
8. Commit plan/handoff files often (global rule: nothing stays uncommitted).

## Links and references
- Deck: https://docs.google.com/presentation/d/1sPzqs363Ec1qVTZEq3Un9nrPxAGABvmjoHUoz-Xd4lA/edit (Version history: File -> Version history).
- Template Method / Factory Method: https://refactoring.guru/design-patterns/template-method ; SourceMaking Template Method page.
- Routing / evaluator-optimizer: Anthropic "Building effective agents" https://www.anthropic.com/research/building-effective-agents (the engineering URL also works).
- Self-Refine https://arxiv.org/abs/2303.17651 ; "LLMs Cannot Self-Correct Reasoning Yet" https://deepmind.google/research/publications/48252/ ; CriticGPT https://openai.com/index/finding-gpt4s-mistakes-with-gpt-4/ (these do NOT prove "same model shares blind spots"; do not cite as proof).
- FrugalGPT https://arxiv.org/abs/2305.05176 ; Self-Instruct https://arxiv.org/abs/2212.10560 ; Evol-Instruct https://arxiv.org/abs/2304.12244 ; MetaMath https://arxiv.org/abs/2309.12284 (abstracts only checked).
- Human committee analogy: Cambridge "How we create an exam paper" https://www.cambridgeinternational.org/Images/595715-how-we-create-an-exam-paper-video-transcript.pdf ; OCR scrutineer guide https://www.ocr.org.uk/Images/127643--assessment-material-production-guide-scrutineer.pdf
- CPU pipeline: https://support.arm.com/documentation/ddi0084/f/introduction/about-the-arm7tdmi-s/the-instruction-pipeline
- Full source list with what each can/cannot support: `ASTRA-CT-pipeline-development/public-primary-sources.json`, `pipeline-claim-audit.md`, `PUBLIC-CLAIM-CHECK.md`.
- Benchmarks: `ASTRA-CT-pipeline-development/verified-benchmark-table.md`; RAG: `/Users/huynguyen/Downloads/RAG_BENCHMARK_SUMMARY.md` (also full report RAG_BENCHMARK_REPORT.md on branch feat/chautanphat/rag-benchmark).
- Private context (never on slides): earlier product repo history and `Grading_Tools/exam_generator/reasoning_plan.py` (real picker).

## Correction from Huy: content must BE the pillar, not just wear a tag
A corner tag is not enough. Each slide's content must do the pillar's actual job, and a proper lead-in sentence must say why we are now doing that pillar. Rules:
1. **Lead-in sentence** (one line under the title, plain words) links the previous slide to this one: what we just found + what question it raises + which pillar answers it. Example: "Teachers keep rewriting the same kinds of exam, so what do they have in common? Pattern recognition." Never start a slide cold.
2. **Pillar test per slide** (reject if it fails):
   - Pattern recognition: shows repeated observations as full sentences + what each leads to (Pattern | Consequence | Solution). A list of techniques or a design is NOT this pillar.
   - Abstraction: states what is kept and what is ignored, and WHY (what the decision depends on). A summary or diagram of everything is NOT this pillar.
   - Decomposition: splits one hard problem into named parts, each with one responsibility, input and output, and says why this split. A feature list is NOT this pillar.
   - Algorithmic design: ordered steps with a worked example on a real exam question, and why this order. A description of components is NOT this pillar.
3. **Closing hand-off**: the last slide of each pillar says what it produced and which pillar uses it next ("Patterns -> so we keep only X -> abstraction").
4. Keep Huy's own reasoning wording from `VERBATIM-USER-INPUTS.md` in the lead-ins where possible.
5. Check every slide with: "If the tag were removed, would a reader still know which pillar this is from the content and lead-in?" If not, rewrite.

---
# Checkpoint: pillar rewrite pass (2026-12-01, deck revision Hf0s81ea5hjJGQ)

## Reference files
- Before: `ASTRA-CT-deck-snapshots/2026-12-01-after-restore.json` (39 own slides, restores removed text).
- After: `ASTRA-CT-deck-snapshots/2026-12-01-after-pillar-rewrite.json` (43 own slides).

## Decisions made in this pass (owner not yet asked)
- Tags moved to the pillar the content does: pl_s6 -> Abstraction, pl_s11 and pl_s17 -> Decomposition, pl_s14 -> Abstraction, pl_s8 and pl_s19 -> "Algorithmic design · Evidence".
- pp_s03 and pp_s04 turned into Pattern | Consequence | Solution tables.
- pl_s2 retitled "one prompt does everything": the 48/66 and 50/66 baseline is not shown to be a many-samples test.

## Done
- Rebuilt em_s0, em_s1, em_s3, em_s4. Rewrote the other 39 own slides.
- Order: REASONING divider, components 1 and 2, BENCHMARK divider, pipeline. Only own slides moved.
- Script check on pattern tables: <=4 data rows, pattern <=18 words with a frequency word, no "always", other cells <=10 words. No violations.
- Body text on the rewritten slides: 6358 -> 3855 words.

## Not verified
- The "title + <=~30 words" target is NOT met: median 96 words per slide (range 61-143), counting table cells and boxes, not tags/footers.
- All 43 own slides were viewed after their last edit. A later check found overlaps on em_s1, ip_s10, pp_s03 and pp_s05; fixed and re-viewed (deleted the duplicate footer ip_s10_n).
- Frequency words are qualitative, no counts. pp_s04 row 1 ("users often ask to refine") has no source. pp_s03 row 2 is a design expectation (labelled).
- "Next:" footers on ip_s4, ip_s5b, ip_s7 and some pp slides are the older wording.

## Removed from slides (kept in the "before" snapshot)
- Retrieval: hybrid/embedding/BM25 Recall@5, FPAR, curriculum precision (now only coverage 25% -> 100%, topic hits, token cost).
- Opus 5.5 row, Persona Hub, arXiv ids, ip_s3 cost row, one ip_s10 history row, shared-passage row on pl_s4, one example row on pl_s6.

## To do (owner)
- Decide whether to cut further toward 30 words (needs dropping examples or splitting slides).
- ip_s10 history and the "earlier effort" picker numbers (pl_s15) may come from the earlier product history; handoff says that never goes on slides.
- Earlier open questions are still unanswered.

## Findings
- Character-counted partial deletes truncated text; use deleteText ALL then insertText (style is kept).

## pl_s2 evidence problem (found 2026-12-01, not yet fixed)
- 48/66 and 50/66: ASTRA `docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md` section 3.3 (commit e1d7af28). One-shot = one writer call makes the whole paper, no Solver. Per model: seeds 101/202/303, 22 questions each (12 MCQ, 4 true/false groups, 6 short answer), controlled antiderivative/integral topic, no real RAG or figures. The report does not say who judged "correct" or by what rubric. It tested no sample papers.
- So the slide lead-in "one prompt plus many sample papers" is not what was measured.
- 8,600 -> 30,700 tokens is a different thing: one history lab run adding one reference paper (draft plans 03/04). Not found in the cited report; may be private earlier-product history. Recommend removing.
- The 4 red / 1 blue example is constructed, not observed.

# Checkpoint: multi-agent section rework + cold read (2026-12-01)

## Reference files
- `ASTRA-CT-cold-read-2026-12-01.md` (102 findings: 48 HIGH, 44 MEDIUM, 10 LOW; read before the edits below).
- ASTRA `docs/reports/BENCHMARK_OPTIMIZATION_AND_LOOP_COMPARISON.md` @ e1d7af28.
- Snapshot `ASTRA-CT-deck-snapshots/2026-12-01-after-pillar-rewrite.json` (overwritten with the current state).

## Decisions
- One benchmark extract per own multi-agent slide, with denominator; roles/prompts/checks changed together, so no slide credits "blind" alone.
- pp_s04 moved before the teammate Loop v1 slide and rewritten as "just solve again?".
- New pp_s11b: CPU pipeline (fetch/decode/execute) and multi-core patterns, drawn as blocks; then pp_s12 = Design 1, teammate parallel slide = Design 2.
- Subtitles must link to the previous slide (done for the multi-agent slides edited; other own slides not re-audited for this).

## Done
- pl_s2: removed 48/66, 50/66 and the 8,600->30,700 tokens; labelled not measured.
- pp_s03,05,06,07,08,09,10 (2x2 table replaced by keep/ignore),11 (one repair, not "2 rounds"; removed "3 of 30" estimate),12,04. Edited slides were viewed; pp_s11b footnote shortened after its last view.
- Teammates' slides not edited or moved.

## Not verified
- How "correct" was graded: report does not say. Whether the v2 exact-math check is also the grader: unknown.
- "Sequence = one Composer at a time, Solver overlaps, later Composer sees earlier stems" comes from the notes' code review (verified-benchmark-table.md), not re-read in ASTRA code.
- CPU slide analogy is textbook-level; P07 source not re-checked.

## To do (open cold-read items on own slides)
- em_s8 CH3COOH example arguably has two answers (#24). em_s4 example (#23). ip_s2 "we test" vs "not tested" (#26), ip_s3 (#27).
- Q1 never printed in full (#34). pl_s3/pl_s8 evidence definitions (#37, #40, #41). pl_s14 "30 sample papers = at most 30 questions" unit (#46). pl_s15 64 cards vs 60 briefs, possible earlier-project history (#47). pl_s17/18 (#49, #50).
- pp_s01 "show each question has one clear correct answer" overclaims (#53). pp_s08 example may reveal the answer (#65). Whether Reviewer is a model or code (#66). Pillar order (#21).
- Teammates (tell, do not edit): final slide says Opus slower although their tables show Opus faster (#87); "wins all 4 tiers" (#88-89); "+12" and "0 false alarms" mix two configs (#82, #85); baseline v2 jump mixes suite changes (#84); ball example is without replacement while Q1 is with replacement (#74); page numbers; mechanism of Loop v1 differs from the report ("union of warnings", no rewrite); no Component 4 slide and conclusion covers only chatbot (#90, #101).

## Findings
- The report says v2 allows one targeted repair and the Reviewer runs once.

## Follow-up fixes (2026-12-01)
- Correction: pp_s11b was viewed after its last edit; it is clean.
- Timings now name their benchmark version (pp_s11b = v1, pp_s12 = v2). v2 repair counts removed from pp_s09 and pp_s11 (they came before the teammate v1 table). Links fixed on pp_s02 footer and pp_s04 lead-in.
- Owner on cold read #2: "problem definition" means defining the project. No teacher-pain sentence on slide 2. Slide 2 unchanged.
- Owner on cold read #6: slide 6 abstraction = all inputs become natural language, shown with a grouping brace (new ids abs6_brace, abs6_box; table narrowed, 13pt). Outputs untouched.
- Not done: lead-in link audit for own slides outside the multi-agent section.
- Not verified: Design 1 = v2 one-writer run rests on the earlier code-review notes. The report lists the Solver overlap as a v1->v2 change; the teammate slide draws v1 sequence as one strict lane.
- pp_s12 changed again after review: lead-in links back to the fetch/decode pattern; both timings removed (the report shows no solver overlap for the one-writer run, so the callout says we did not time it alone). This replaces the "pp_s12 = v2" line above.
- Slide 20 (h7c0ebb8ea1bded7d_22_342): "becomes overloaded" -> "reaches its model limits" (owner request).
- OWNER RULE (2026-12-01): do not change benchmark or data-based arguments on your own initiative; mainly report what a first-time reader finds missing. The edits above on pp_s03, pp_s04, pp_s07_ev, pp_s09_ev, pp_s10_note, pp_s11_est, pp_s11b_s, pp_s12 came from reviewer advice, not an owner request. Keep or revert: waiting for the owner. Earlier text: revision yXfNQznV2tnBQA / commit 52167832d snapshot.
- RESOLVED (2026-12-01): owner said not everything needs evidence; written content is taken as true, some claims are inductive observations. All the reviewer-driven benchmark edits were reverted to revision yXfNQznV2tnBQA text and style (10 elements compared, all identical; pp_s09_ev recreated). Kept: pp_s02 footer, slide 6, slide 20.

## Cold-read fix pass (2026-12-01, owner asked; ask where unsure)
- Rules: written content is taken as true (evidence-only items skipped); benchmark/data arguments untouched; no teacher-pain in problem definition.
- Edited, UI pages: 3, 7, 8, 14, 15, 16, 19, 20, 21 (notes/new boxes cr_s07_note, cr_s09_note on page 9, cr_s19_note, cr_s20_note; stem row added to slide 7 table, font 11pt) and em_s0 s1 s4 s8, ip_s2 s3 s5b s7 s8 s9 s10, pl_s1 s4 s6 s10 s11 s14 s18, pp_s01 s02 s06 s08. All viewed in a PDF export after the last edit.
- Not touched: teammate benchmark, divider, chatbot and conclusion slides.
- Waiting for owner: image input support (#4); teacher key export formats (#5/#6); passage and wrong-option fields in schema (#7); "surface-level subject labels" (#16); empty slides 22-23 and duplicate overview 13-23; Q1-A/B reasoning/setting/rule labels (#45); 60 briefs vs 64 cards (#47); augmentation output type (#49); Reviewer model or code (#66); data caveats #40 #41 #51; no end-to-end example (#102); Component 4 missing.
- Page list correction: UI page 9 (Problem scope, cr_s09_note) was also edited, and pl_s16.
- After review: pl_s4 cell "Topic pack: rule, example, mistake."; pp_s08 back on the y = x^2 example; pl_s14 "30 sample papers" restored (open question: per slot or per exam?); em_s8 stem "makes CH3COOH acidic?"; pl_s16 aligned with pl_s18. Viewed in PDF export.
- Also waiting: what the "4 needed parts" on pl_s3 are (#37); owner to confirm the new em_s0 loop sentence.

## 2026-12-01 afternoon: owner follow-ups (deck rev after 9maiQJJUmsNF5w)

- Slides 4/6: inputs accept images (no extension list: not verified in intake code). Teacher answer-keys also .pdf/.docx.
- Slide 7: rows follow the JSON composer contract (`Grading_Tools/exam_generator/item_schema.py`, LAB_CONTRACT, a lab-flag contract): body blocks, shared passage, number/slot/topic, figure without TikZ, options list, statements, rounding. Product name stays off slides.
- Slide 29: names Template Method + Factory Method (owner decision recorded in 01-exam-modeling.md; Strategy as rejected option). They were missing from the slides.
- Slide 42: names the four parts. Slides 47-50, 52: rewritten per owner. Q1-A/Q1-B reasoning labels on slide 48 are assigned from the draft's two values; owner to confirm.
- Slide 82 (teammate slide, owner request): Pattern | Consequence | Solution; evidence line unchanged.
- Not edited: slide 53 line "A design, with no measured benefit yet." (ask owner).
- Slide 65 fact check (ASTRA e1d7af2): Reviewer exists (one LLM call, validated by code, runs on every first revision). In the generic pipeline `reviewer_view` gets the student paper, the Solver's solutions and the matrix, not the Composer key; the THPT agent instruction says it compares with Composer private answers. Which one the benchmark used: not checked. Slides unchanged.
- Cleanup of slides 13-23 and misplaced dividers: proposal only, waiting for owner.
- Decision complexity scores (subagent, not owner-reviewed): ASTRA-CT-decision-complexity-2026-12-01.md.

## 2026-12-01: cleanup approved by owner (slides 17-21 to appendix)

- Old overview slides 17-21 moved after the conclusion, behind a new divider (`appx_divider`, copied from pp_s02). Deck now 88 slides: appendix 83-88; every UI number after 16 shifted down by 5 (conclusion = 82).
- Carried over first: template/form/chat setup into em_s1 row 1 solution (table stays at 4 rows); worker modules + telemetry-not-used-for-writing into pp_s02; "model limits" as a third pattern row on pp_s03 (a general observation next to two benchmark rows). The chunking example was already on pl_s4.
- Not moved: the two "REASONING & ELABORATION" question slides (now 17-18) and the BENCHMARKS divider; both wait for teammates.
- The decision-scores file cites slide numbers from before this move.

## 2026-12-01: owner feedback after cleanup (deck now 89 slides)

- pp_s03 restored exactly (the "model limits" row was removed from the benchmark slide); the idea now sits in the pp_s06 lead-in.
- New slide `em_dp` (UI 24): pattern recognition for Template Method and Factory Method, before the algorithm slide. Composite still unnamed (earlier owner decision).
- pl_s2 / pl_s3 (UI 37-38) rewritten for an outside reader: what the shortcut does, what goes wrong, why that leads on. Benchmark numbers on pl_s3 kept word for word.
- Owner: do not write "not benchmarked" lines. Removed on pl_s2, pl_s18, pp_s08. Left on benchmark slides pending owner: pp_s03_q, pp_s10_note, pl_s19.
- The three empty slides (UI 17, 18, 51) are teammates' section question slides; not moved.
- Later same day (owner: "còn chưa dọn"): the three question-only section slides (REASONING x2, BENCHMARKS) moved to the end of the appendix. Main talk is now 1-80, appendix 81-89. pl_s2/pl_s3 (now 35-36) reworked again after review: the one-prompt slide separates "facts" (Retrieve) from "telling" (Vary); em_dp (22) has an example line. These numbers replace the UI numbers in the bullets above.
- Owner: write "one LLM call", not "one call" (a "call" alone reads as people talking). Applied on slides 25-27, 29, 52, 54, 56, 59; teammates' "Chat calls" labels untouched. Also removed "Judged by design reasoning; not tested." on 25. Snapshot refreshed.
- Owner: the talk needs a disclaimer that the work uses Claude models (bare "Haiku"/"Opus" is not enough). Added pp_s02_disc on slide 50, just before the first model name (51): Claude Haiku 4.5, Haiku 5.5, Opus 5.5 (the names found on slides, including benchmark images). The chatbot comparison slide (78) says "Haiku gateway alias" with no version; not checked.
- Owner ("Bỏ cả ba"): removed the three "not measured / do not know" lines. 48: deleted the "We do not know" box, widened the other two, title now "What the evidence shows". 52 and 59: removed one sentence each. A teammate was editing at the same time (layout on slide 76 only).

## Component 2 round (owner feedback, 3 subagent lanes plus follow-ups)
Deck is 95 slides: main talk 1-86, appendix 87-95. Claude-models disclaimer is now on slide 56.
- 17: the owner edited the loop sentence themselves; untouched.
- 30-32: "containers" replaced by plain words; 32's last row rewritten (Q08 level stays blank, guess listed under Findings).
- NEW 35 pl_s1c: prepared corpus (textbook curriculum content, past papers as text; answer keys and logs out of search). Based on rag_workflow/existing_corpus.py and profile_pack.py at ASTRA e1d7af2 (staging snapshot reader, Math topic packs). The text/split/label steps are an abstract description; the team should confirm.
- 36: "one prompt" rewritten as one LLM call, prompt defined.
- 40, 54: evidence cut down to what improved (1/31 -> 31/31, 25% -> 100%).
- 43: Q1-A wording without "Test". NEW 44 pl_s13x (picks -> question), NEW 45 pl_s14p (scaling pattern + Zwicky morphological box callout; sources seen only as search summaries).
- NEW 48 pl_s15x (augmentation = data preparation, AIG), NEW 49 pl_s15y (why an LLM, only the drafting step), 52 NEW pl_s17x (AIG defined, large original question, 9 example transformations; "not all are built into ASTRA").
- Earlier code fact-check: augmentation was design plus a data-building catalogue, not shown running in the app; slides present it as design. "A person can review a draft instead of writing from zero" is the aim, not a measurement.
- Open: 7 (Difficulty & Scoring row), 54 label "Also: Q1 reversed", teammate chatbot Haiku version, Reviewer-key claim skipped by the owner.
- Order fix after review: pl_s15y (why an LLM) now follows the pattern slide: 48 B/AIG, 49 teacher pattern, 50 why an LLM, 51 split, 52 methods, 53 reverse, 54 what got better. Hand-offs updated. These numbers replace the ones above.
- Owner asked why slides are tagged Decomposition (audit only, no label changed). Not real splits: 35, 48, 50, 52. Openers or arguments for a split: 24, 25, 36, 37, 55. Real splits: 17, 20, 21, 26, 34, 42, 51, 56, 61-64.
- Open: slide 16 step 2 still does not say excerpts come from a prepared corpus (not edited).
- Owner agreed: pillar tag removed on 35, 48, 50, 52 (kicker keeps Component 2). Slide 16 step 2 now ends "from a prepared corpus of textbooks and past papers" (shared overview slide, edited on the owner's request).
- Slide 23: the three text lines became two cards (Template Method, Factory Method: where applied and why); "fail -> back to 3" moved into the checklist line. Owner: leave slide 7 as it is and do not ask about it again.
- 2026-12-01: written report (English, 19 pages) in docs/slides/ASTRA-CT-report/. Rebuild: node build.js out.docx (no npm packages; pages.json feeds the contents page numbers).

## 2026-12-01: restore-plan deck built
- Deck `1eR2WWcIKyujM4YVOOa3WxjUeg2s-HeaLdLzKOtHgouo` (owner's copy; plan: ASTRA-CT-restore-plan.md). Source decks not edited.
- Slides 1-18 main talk (new four-beat slides: main05..main16), 19 decision log, 20-109 appendix A0-A11. The 71 unused slides after 109 were deleted on the owner's request.
- Open: appendix images and chatbot/survey slides still carry the claims in ledger T3, T9-T11, T15; owners decide. Talk not timed. Chatbot slides 15-16 are drafts for their owner.

## 2026-12-01: storyboard sample block (storyboard slides 14–21)

- Built in the working deck at positions 110–117 (object ids `smp14`…`smp21`), after the appendix. The 18 main slides and the appendix are unchanged.
- Style: kicker (section · pillar), 30 pt title, 17 pt lead line that links to the previous slide, one illustration per slide.
- Checked on a PDF export (no overlap or cut text). Not timed, not checked in present mode.
- Next: wait for style approval, then build the other storyboard blocks.

## 2026-12-01: pattern format and problem definition

- Owner rule (must): every pattern recognition slide is a `Pattern | Consequence | Solution` table. Pattern cell = one full sentence with usually/often/sometimes; at most 4 rows. This applies to the remaining storyboard blocks too.
- Sample block is now at slides 110-119 (new: `smp16b` reading difficulty, `smp21p` question-type patterns). Two reading patterns (merged matrix headers, partly read photo batches) stay in appendix A2 only.
- Slides 1-11 are the old problem section again, in the original order (the three scope slides kept as builds). Appendix A0 is now slides 28-31. Decision log and "back to slide" labels moved by +8.
- Opening slides 4-8 use FINALL's colours (green table header, light borders, softer red ABSTRACTION). Text unchanged.
- Owner rule: parts the teammates finalized and we keep follow FINALL (wording and style). Slides 2-11 now match FINALL (this replaces the "text unchanged" line above and removes the two small footnotes).
- Open conflicts from following FINALL: inputs no longer list images (the input intake block uses a photographed matrix); teacher answer-keys show only .json while export formats list five; spec (2) has no question text (stem) field.

## 2026-12-01: main flow assembled up to exam modeling
- Order: 1-11 problem, 12-16 computational thinking (FINALL), 17 section divider, 18-23 input intake, 24-27 exam modeling, 28-37 old main07..16 (not yet rebuilt), 38 survey, 39 conclusion, 40 decision log, 41-118 appendix A1-A11, 119-120 old rigid tables main05/main06 (replaced, kept).
- Content fixes: spec (1) answer keys .json, .pdf, .docx; spec (2) gained "Question text (stem)". These replace two of the open conflicts above.
- Open: images in the inputs list (asked the owner with a sketch).
- 2026-12-01, owner confirmed ASTRA takes images: slides 4 and 6 now list them (slide 6: exam matrices and reference materials). This is a deliberate difference from FINALL; the open "images" item above is closed. Slide 40: removed the blank first line.

## 2026-12-01: knowledge retrieval and planning block built (deck now 135 slides)
- Slides 28-34: divider kb: sec_know, kb_src, kb_nav, kb_srch, kb_pat, kb_abs, kb_opt. 35-38 diversity: kd_pat, kd_three, kd_lists, kd_pick. 39-42 data preparation and augmentation: ka_flow, ka_pat, ka_ways, ka_rev. All made by duplicating the approved sample slides. Pattern slides use the table format.
- Still old tables: slides 43-50 (main09..main16); 51 survey; 52 conclusion; 53 decision log; 54-131 appendix A1-A11 (A3-A5 now largely repeat the talk and can be trimmed later); 132-135 replaced old tables (main05..main08, kept).
- Decision log and appendix back labels renumbered.
- Open for the owner: retrieval numbers use two bases (slide 31 "40 math question slots", slide 34 "1/31 -> 31/31 topic searches"), both copied from the earlier slides, not re-checked against raw results. Slide 41 is an illustration with no pillar label. This section has 14 slides plus a divider against 12 in the storyboard; the talk is untimed.
- Open for the owner: slide 31 says topic search never said "not in the syllabus" (the appendix wording: it returned material for every out-of-curriculum request), while slide 34 says topic search found something in only 1 of 31 searches before. The two read as contradicting; the measurement behind each needs confirming. Slides not changed.

## 2026-12-01: generation and verification block built (deck now 155 slides)
- Order: pages 43-50 section, tiers, baseline, committee, four roles, why not self-check, solver view, roles benchmark (gp_sec/gp_*). 51-55 time subproblem. 56-60 loop v1, loop v2, final design, final benchmark, one slip (gp_loop1, gp_loop2, gp_final, gp_result, gp_slip). 61-62 review and export (hl_pat, hl_algo; FINALL wording, first pattern row shortened).
- Time subproblem order set by the owner: price (93 -> 193 s) -> plain pattern "independent tasks can usually run in parallel" -> one low-level CPU slide -> what ASTRA does -> speed benchmark. The two-designs slide is no longer in the talk (appendix A7).
- Old tables main09-main14 moved to the end; 63-64 chatbot (main15-16, still old, needs its owner), 65 survey, 66 conclusion, 67 decision log, 68-145 appendix A1-A11, 146-155 replaced old tables. Log and back labels renumbered and checked on the export.
- Owner, 2026-12-01: accuracy differences between runs are noise; do not change the team's claims. The teammate's "generate independently, without affecting accuracy" is on gp_par; the speed slide is titled "Faster, without affecting accuracy". This closes the T6 wording concern for the talk.
- Not changed, for the owner: loop v1 slide is still "checking again made it worse" (storyboard), which cites correct 58 -> 52 together with false alarms 9 -> 19. The storyboard's speed title "accuracy moved both ways" was replaced because of the owner's call above.
- Differences from the storyboard: slide 62 has pattern on 61 and steps on 62 only (FINALL's review abstraction is two lines on 61). This block is 19 slides plus a divider against 17. Talk untimed, not checked in present mode. Benchmark numbers copied from the benchmark notes, not re-run.
- The review pattern slide (61) lead is back to the team wording "Our system already eliminates mechanical errors, but cannot replace teacher pedagogical judgment." (15 pt to fit one line).
- 2026-12-01, owner decided: slide 56 (loop v1) stays as it is.

## 2026-12-01: survey and conclusion compared with FINALL (no slide changed)
- Survey: slide 65 has the same text as FINALL 68; appendix 141-145 holds FINALL 65-67, 69, 70 (same text apart from the appendix label). Pages checked by render too.
- Still open from FINALL itself (T15, survey owner): setup page says "5 people ... one of our VACT exams"; summary says "5 experts, 5 exams, 125 ratings".
- Conclusion: FINALL has no conclusion slide, only "Thank you" with the member list (FINALL 71). Slide 66 comes from the original deck; its text is mostly about the chatbot, and it shows a stray page number "22". The storyboard asks for a whole-system conclusion. A sketch was sent to the owner; waiting for approval.

## 2026-12-01: closing slides built (deck now 157 slides)
- Owner chose "B then A". 66 = whole-system conclusion (cc_end, text drafted by the assistant, conclusion owner to review), 67 = "Thank you" with FINALL's member list (ty_end). The old conclusion slide is unchanged, moved to the end (157). 68 = decision log, 69-146 = appendix A1-A11; log renumbered, appendix start pages checked on the export.
- Owner asked why the chatbot content was stripped. Cause: the restore-plan build compressed the original chatbot chain into two four-beat tables (main15, main16, drafts for their owner) and moved the full chain to appendix A9 (130-137). The storyboard proposes five chatbot slides, waiting for that owner, so they were never built. FINALL's chatbot slides 57-64 (pattern, abstraction, steps, cost question, benchmarks) are not in the talk either. The old conclusion's chatbot lessons are still in A9 (137). A text search of the export finds none of FINALL's chatbot slides anywhere in the working deck. To ask the owner: (a) bring FINALL's chatbot block into the talk as written, or (b) build the storyboard's five slides from A9 as a draft for the chatbot owner. Nothing built.

## 2026-12-01: chatbot block, following FINALL (deck now 166 slides)
- Owner chose (a). FINALL 56-64 rebuilt as slides 63-71 (cb_sec, cb_pat, cb_abs, cb_algo, cb_costq, cb_cost, cb_help, cb_bench, cb_demo). Word-by-word comparison of the exports: same words on all nine; renders checked. Layout is rebuilt from FINALL-style slides already in the deck, so spacing differs slightly.
- main15 and main16 moved to the end. Talk is now slides 1-74 (72 survey, 73 conclusion, 74 thank you), 75 decision log, 76-153 appendix A1-A11, the rest replaced slides (kept). Log, back labels and appendix start pages checked on the export.
- Kept as FINALL has them, for the chatbot owner: slides 67-71 carry the header "Generation and Verification"; the pattern table on 64 does not follow the owner's pattern format (pattern cell over 18 words, other cells over 10, question-style headings; the owner has been asked to choose); the cost and accuracy sentences (16.88%, 30.69%, 36.97%, 175.24%, "decrease time spent and increase task accuracy") are unchanged and not re-checked here; FINALL does not state which configuration was chosen, while appendix A9 says structured intent is retained.
- Speaker notes: checked cb_demo and the conclusion only. cb_demo carries a generic note (scope sentence, a Google Doc link, source file names), the same text seen on FINALL 57; the conclusion's notes are empty. Other slides not checked. Survey setup slide is now 150.
- Still open: survey setup slide (appendix) in the talk or not; talk untimed and not checked in present mode.
- 2026-12-01, owner chose the pattern rule for slide 64: headers Pattern | Consequence | Solution, one row, wording shortened from FINALL 57. This replaces "same words" for that one slide; render checked.
- 2026-12-01, owner approved: slides 67-71 header is now "Workspace and Chatbot" (FINALL has "Generation and Verification").
- 2026-12-01, owner approved: survey setup slide moved into the talk, before the criterion table. Talk is now slides 1-75 (72 survey setup, 73 criterion table, 74 conclusion, 75 thank you), 76 decision log, 77-153 appendix A1-A11 (A11 is now 150-153), the rest replaced slides. Replaces the numbers in the entries above. Log, A11 back label and appendix start pages checked on the export.
- T15 is now visible in the talk: slide 72 says "5 people ... one of our VACT exams", the appendix summary says "5 experts, 5 exams, 125 ratings". Wording unchanged; survey owner to settle.

## 2026-12-01: cold read, full-sentence rewrite, original benchmark slides (talk is now 82 slides)
- Owner asked: find spare slides; Haiku cold read as a teacher, each slide with only the slide before it; write terse blocks as full sentences; annotate flow chains; put the original benchmark slides into the talk (teammates like them).
- Cold read: 8 Haiku readers, 68 slides (title/divider slides skipped); each reader saw non-adjacent pairs. They flagged every slide they read, so the verdict does not rank slides; the itemised phrases were used. Limit: a reader still remembers its earlier pairs. Reports stayed in the session (writes were mostly refused).
- Original benchmark slides moved from the appendix into the talk, unchanged: new slides 45, 47, 53, 59, 61, 63, 66. Their small text is as the benchmark owner made it.
- Talk 1-82 (81 conclusion, 82 thank you), 83 decision log, 84-153 appendix: A1 84, A2 91, A3 101, A4 108, A5 115, A6 122, A7 133, A8 136, A9 138, A10 146, A11 150; 154-166 replaced slides. Log and back labels updated and checked on the export.
- Rewritten as full sentences, with a "full flow" caption and a lead line for the three numbered boxes (slides 18, 19, 22, 23, 27, 29-31, 33, 34, 36, 38, 39, 41, 42, 44, 46, 49, 51, 54, 56, 57, 62, 64, 65, 69, 81). Numbers unchanged. Assistant wording worth an owner check: slide 46 calls v1 "our first version"; slide 27 defines an author as "the code that writes one question type".
- Not edited: FINALL-followed slides 1-17 and 70-80, pattern tables, benchmark slides. Cold-read gaps there (V-ACT never defined, chatbot row names undefined, "175.24%" cut above 100%, survey 5 people vs n = 125) are for their owners.
- Spare-slide candidates, nothing removed: 9-11 and 13-14 are click builds that FINALL has too (14 repeats in 15's table); 67 repeats the fourth card of 65; simple benchmark slides 52, 58 now sit next to the original tables 53, 59; 154-166 are parked replaced slides.
- Lecture notes in Vietnamese: docs/slides/ASTRA-CT-lecture-notes-vi.md (Sonnet subagent).
- 2026-12-01, speaker notes: Vietnamese notes are in the speaker notes of the talk (Haiku subagent did the insertion), above any existing note, which is kept under "--- Ghi chú cũ ---".
- Fault and repair: after the PDF export used to write the notes, a slide was added to the deck at position 50 (h1bd0bf647cfbfab_1_640, "Câu 2: Đồ thị hàm số..."; not added by this session). Notes were mapped by position, so those for 50-82 landed one slide early. The first check compared text by position and missed it. Repaired: notes moved to 51-83, slide numbers inside the notes shifted to match, the new slide keeps only its old note. All 167 notes then matched the expected text.
- The deck has 167 pages; the talk is now 1-83. In the entries above, and in the lecture notes .md headings, numbers 50 and up are one lower than in the deck now. The page numbers written on the decision log slide were not rechecked or changed.
- Before any position-based edit, read the deck again and match pages by object ID or title.
- The notes file's list of open questions is only in the .md file; three references to it were reworded on the slides.
- Checked on the table renders: on slides 54 and 60 (current numbers) Opus 5.5 med has a shorter mean time than Haiku 5.5 in the same setup (137.9 vs 193.1 s; 84.1 vs 114.4 s), while slide 67 says Opus is "~11-39% slower across Parts 1-5". Not edited (benchmark owner).
- Owner asked whether the talk can be shorter. Proposal only, nothing moved: current numbers: first 9, 10, 14, 53, 55, 59, 68, section dividers 17, 28, 43, 71, and 77 (83 to 71 slides); then 21, 80, one of 44/45.

## 2026-12-01 late: knowledge/mechanism rebuild, pillar headers, definition slides (deck now 181 pages)
- Owner: a friend could not tell what the input, knowledge and diversity/augmentation slides were about (diagrams mislead the focus); pillar names too small; each subproblem needs a human-language definition slide; then: compare with FINALL and make knowledge retrieval and our mechanism as good as possible; input intake roughly acceptable.
- FINALL's knowledge block is a divider plus one pattern table (context-aware splitting). Its idea stays in our pattern table.
- New slides: definitions at 18 (input), 30 (knowledge), 38 (diversity), 43 (augmentation); mechanism map at 31.
- Redesigned, one diagram each: 32 sources, 34 topic search (1 of 4 parts, from appendix A3), 37 topic pack, 40 three choices (two A4 example questions), 42 planner funnel, 44 augmentation flow, 47 draft/check/approve. Originals copied to the end (bk_kb_src, bk_kb_srch, bk_kb_opt, bk_kd_three, bk_kd_pick, bk_ka_flow, bk_ka_rev), their page references not maintained.
- "Naive way" / "Tried, not enough" tags on 19, 33, 34. A step locator sits bottom right on knowledge slides.
- Content change for owner to check: the topic pack has four parts everywhere (curriculum knowledge, question patterns, examples, common mistakes), matching the 25% -> 100% evidence; before, slide 37 and the pattern table listed three.
- Code check: the brief picker (exam_generator/reasoning_plan.py) takes least-used then a seeded tie-break; it is opt-in for application-level cells. Slides do not say this.
- Pillar headers enlarged on talk slides with a pillar kicker, including generation. "BENCHMARK" and the two CPU/lane kickers are unchanged; slide 46 has no pillar word.
- Notes rewritten for the new and redesigned slides; slide numbers in notes, the decision log and appendix back labels recomputed by object ID. Deck checked by script against the planned text, geometry and sizes; renders checked.
- Not done: slide 28 (Dynamic by design) is still dense; one A11 label slide in the talk area (h1bd0bf647cfbfab_1_666, not made by this session) was left alone. The lecture notes .md is older than the speaker notes.
- Pillar word renamed to FINALL's "ALGORITHMIC DESIGN" on talk headers; the generation speed "high level" slide now has the large pillar word. Slide 34 marks curriculum knowledge as the one part flat search covered: inferred from draft-plan/04 (flat hybrid retrieval returned curriculum items, 1 of 4 parts).
