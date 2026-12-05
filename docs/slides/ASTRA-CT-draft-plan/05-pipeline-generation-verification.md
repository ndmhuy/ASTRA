# Component 3 — Generation pipeline and verification (slide plan)

Status: plan written 2026-12-01; main line built in the shared deck (objectIds `pp_s01` to `pp_s15`). Wording authority: `05-pipeline-user-input.md`. Evidence: `../ASTRA-CT-pipeline-development/verified-benchmark-table.md` (ASTRA report, three 22-question calculus papers per configuration, denominator 66; raw receipts not available locally). ASTRA only. Pattern slides use Pattern | Consequence | Solution; pattern cells are plain observed sentences (subject + frequency + verb + object).

Running example (constructed, hand-checked): "Solve x^2 = 9. A. 3  B. -3  C. 9  D. 0." The author intended x > 0 and keyed A, but the printed question never says x > 0. Used by Composer, Solver, Illustrator (parabola y = x^2 and line y = 9) and Reviewer.

## Recommended main line (15 slides)

| # | Title | From previous | Body | Visual | Takeaway | Next | Pillar | Evidence status |
|---|---|---|---|---|---|---|---|---|
| 1 | Map: five components, this one writes and checks the exam | Planner and retrieval have produced a plan and sources. | Five boxes in team order, component 3 highlighted. "Answers: how do we turn a plan into questions we can trust?" | Five-box row | The exam must be written and then proven checkable. | Split the component. | Decomposition | n/a |
| 2 | Decomposition: planner (covered) and the writing-and-checking pipeline | The component is too large to treat as one block. | Two boxes: Planner/retrieval (covered in component 2) and Pipeline (this section). Pipeline input = plan + sources; output = paper + key + flags. | Two boxes, arrow | Now we study the second box only. | First obvious option. | Decomposition | n/a |
| 3 | First sight: one model, one call, one prompt (not used) | The pipeline gets a plan and sources. | Table of historical one-shot baseline: Haiku 4.5 48/66 (72.7%), Haiku 5.5 50/66 (75.8%). Risks (design reasons, not diagnosed per item): too much context, format drift, no independent check. Opus 5.5 passed format 1/3 (supplied row, not independently verified). | Table | One call gives a paper, not a checked paper. We do not use it. | Second obvious option. | Pattern recognition | Verified from report; Opus row unverified |
| 4 | Second option: keep telling the model "Not good", "Refine", "Make no mistakes" (not used) | One call is not enough, so a person keeps prompting. | Table: idea (a loop that injects such prompts); literature (Self-Refine uses structured self-feedback, ~20% average gain on its tasks; "Cannot Self-Correct Reasoning Yet" finds intrinsic self-correction can degrade reasoning); ASTRA old loop v1 (extra blind solve + warning union) regressed 4 to 12 questions, false alarms up to 18-19. Costly. | Table | Generic prompting is costly and our own loop v1 got worse. | The committee pattern. | Pattern recognition | Literature checked by search (abstracts only); generic-prompt loop itself never run by ASTRA: stated as considered, not tested |
| 5 | Pattern: a formal exam paper is made by a committee | Neither option separates responsibilities. | Pattern / Consequence / Solution table (3 rows). Functions: author/composer, illustrator, independent solver, reviewer/auditor, hand-off to a human when stuck. | Table | Separate the jobs, then give each only what it needs. | Composer. | Pattern recognition | Cambridge and OCR documents (bounded to formal papers) |
| 6 | Composer: writes the questions and proposed key | Roles are split; first, the author. | Input chips: template, structure, curriculum content, source excerpts, rules, output schema. Why each chip exists. Example: slot "solve x^2=9", key A (intends x>0). | Agent box + chips | Composer knows the answer, so it cannot be its own judge. | Solver. | Decomposition | Source-traced (runtime pin); constructed example |
| 7 | Blind Solver: sees only what a student sees | Composer wrote a key. | Chips: printed stem, options, shared passage and drawing. Withheld: key, solution, slot objectives, sources. Example: without x>0, A and B are both valid, status "ambiguous". | Agent box + chips + withheld bar | The solver tests the printed question, not the author's intention. | Illustrator. | Decomposition | Source-traced; constructed example |
| 8 | Illustrator: turns a drawing request into real figure code | Some questions need a figure the solver must also see. | Chips: question ID, stem, drawing description. Withheld: key, solution, matrix. Example: parabola y=x^2 and line y=9. Drawing is built before the solve. | Agent box + chips | Draw first, so the solver sees the same figure the student sees. | Reviewer. | Decomposition | Source-traced; constructed example |
| 9 | Reviewer: decides whose fault a disagreement is | Writer and solver may disagree. | Chips: paper, drawings, requirements, writer key, solver result. Output: approved or needs revision, issue with target composer / solver / unknown. Example: both A and B valid, target = Composer. | Agent box + chips + routing | A mismatch is evidence, not proof the writer was wrong. | Why not the same view. | Decomposition | Source-traced |
| 10 | What makes Composer and Solver different? | The Composer must know the answer; the Solver must not. | Convention: do not let a model grade itself (self-preference bias, MT-Bench; Panickssery 2024). We do not rely on a different model. Four-case table: same/different context x same/different model, all "not measured". User's observation: different role context matters most. | 2x2 table | Different information and instructions, not different brand. | Why batches need a solver. | Abstraction | Literature checked; 2x2 not measured; user observation unverified |
| 11 | Why a batch needs a solver | One question is easy; a whole paper is not. | Haiku 5.5 usually enough for one question (design hypothesis, not measured). User estimate ~10% flawed items in a batch of 30 (unverified). Solver = sweeper + hallucination guard. Rule: agree = likely correct; disagree = review; after 2 rounds, human. | Flow chart | Cheap and independent sweep beats trusting the writer. | Algorithm. | Algorithm design | Estimate unverified; seq L0 flagged 7/8 wrong items (58/66, historical) |
| 12 | Algorithm: Input -> Compose -> Draw -> Solve -> Review, then overlap like a CPU pipeline | The steps depend on each other inside one section. | Sequential row vs overlapped schedule across sections A, B, C (equal-duration slots, illustrative). Analogy: fetch-decode-execute overlap raises throughput, not one item's latency. | Timing diagram | Overlap independent sections; keep each section's order. | Evidence. | Algorithm design | Analogy checked (textbook-style sources); schedule illustrative |
| 13 | Evidence 1: baseline, sequential, parallel, old loop | We need numbers for each design step. | Table (Haiku 5.5, historical, /66): baseline 50; sequential L0 58 (7/8 wrong flagged); parallel L0 54 (11/12); old loop seq 52, parallel 46. | Table | More checking helped; the old loop hurt. | Targeted loop. | Evidence | Verified from report; protocols differ |
| 14 | Evidence 2: the targeted repair loop | The old loop added warnings without attribution. | Rules: solver fault -> re-solve only; writer fault -> repair only that item and re-check; unflagged items locked. Result v2: sequential 55 -> 65/66, parallel 63 -> 65/66, 0 regressions, 98.5%. Time 223.8 s vs 186.2 s (-16.8%). | Rules + table | Fix only what is flagged; lock the rest. | Limits. | Evidence | Verified from report; time is configuration comparison |
| 15 | Limits and honest caveats | Results are good but narrow. | Three 22-question calculus papers per configuration; one wrong item escaped in both final configs; protocols differ across runs; no RAG or visual track; 10% and 2x2 not measured; raw receipts not local. | Table | Strong evidence for the design, not a guarantee for every exam. | Review and export (component 4). | Evidence | n/a |

## Backup slides

B1 agent overview diagram (Planner -> five roles -> deterministic checks -> teacher); B2 per-seed repair details (seed 303 sequential +10); B3 one-vs-two solver pilot (slide-reported 24/24 both, 6 vs 12 calls; no primary ledger); B4 literature details; B5 token and cost lower bounds; B6 V-ACT adapter (shared passages).

## Committee pattern table (slide 5)

| Pattern | Consequence | Solution |
|---|---|---|
| A formal exam board usually has an author write each question and a mark scheme. | One person sees only their own view. | Composer writes questions and proposed keys. |
| A subject expert often sits the paper as a candidate before seeing the mark scheme. | Missing conditions are found only from the student's view. | Blind Solver sees only the printed paper. |
| A reviewer typically revises and approves the paper, and a person decides when stuck. | Disputes need an owner. | Reviewer locates the fault; unresolved items go to the teacher. Illustrator draws required figures. |

## Open questions

1. Keep Opus 5.5 format row (1/3) on slide 3, or keep it in notes only (supplied, no primary report)?
2. Is the ~10% / batch 30 estimate to be shown as "our estimate" on slide 11, or removed?
3. Is a real 4-case experiment planned? If not, the 2x2 stays "not measured".
4. Should the old loop v1 be shown with its model-by-model regressions or only Haiku 5.5 (-6)?
5. Subject for running example: Math (used) or Chemistry.

## Claims I could not verify

- Any Anthropic or OpenAI statement that the same model must not evaluate itself. Searches found self-preference bias (MT-Bench, Panickssery et al.) but no vendor rule; OpenAI CriticGPT is a same-family critic.
- Composer error about 10% at 30 questions over 1000+ questions: user estimate, no matching record.
- "Small model is enough for one question": no controlled test.
- "Agree means about 98% correct": no conditional-accuracy table.
- Any measured context x model 2x2 result.
- The generic "Not good, Refine" loop as an experiment: never run by ASTRA; v1 loop is a different mechanism.
- Opus 5.5 rows: supplied, no raw report.
- Verified by search (abstracts only): Self-Refine (arXiv 2303.17651, same model for generation, feedback and refinement, about 20% average absolute gain on its 7 tasks); Huang et al. 2023 (arXiv 2310.01798, intrinsic self-correction struggles, sometimes degrades); Zheng et al. 2023 (arXiv 2306.05685, self-enhancement bias among those studied); Panickssery et al. 2024 (arXiv 2404.13076, models favour their own outputs); pipelining overlaps different instructions and raises throughput, not single-instruction latency (course slides crediting Patterson, and an ARM manual).
