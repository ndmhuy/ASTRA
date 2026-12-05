# Section 04 - Knowledge retrieval and planner, with diversity (slide plan)

Status: DRAFT PLAN, not slides. English slide text. Product name on slides: ASTRA only; earlier work is called "an earlier attempt". Evidence labels: **measured**, **user's notes**, **history-derived**, **design proposal**, **needs source**.
This section is the second sub-core of "Generation and verification pipeline": (a) the multi-agent pipeline (planned elsewhere) and (b) this one, KNOWLEDGE RETRIEVAL AND PLANNER, merged with the diversity step (old section 03).

## The one flow (why the parts belong together)

1. One simple prompt cannot satisfy a matrix and a format, so we need a **plan with one row per question slot** (the planner).
2. Each row needs its own knowledge, so the planner is tied to **retrieval per slot**.
3. A plan that is this tight, plus excerpts that contain sample questions, makes Composer copy the sample. So the plan needs a **diversity step**: the same slot row gets a "brief" chosen by **mutation**.
4. Mutation needs a supply of well-described briefs from few real papers, so **LLM augmentation** supplies them.

The connecting sentence used on the slides: "A tighter plan fixes what must be tested, and it also makes copying easier. So after the plan decides WHAT, a second step decides HOW this question is told."

Pillar order inside each half is explicit: **pattern -> reasoning (why the pattern implies the mechanism) -> mechanism**. Pattern slides contain only observed plain sentences. Reasoning slides are marked REASONING.

## Questions used (all "constructed example" unless stated; every number hand-checked)

| Tag | Question (English) | Answer / check |
|---|---|---|
| **Q1 (running)** | "An urn holds 3 red and 2 blue balls. Two balls are drawn one after the other, and each ball is put back before the next draw. What is the probability that both are red? A. 9/25  B. 6/25  C. 3/10  D. 4/25" | A. (3/5)^2 = 9/25. B = 3/5 x 2/5 = 6/25 (one red then one blue). C = 3/5 x 2/4 = 6/20 = 3/10 (forgot the ball is put back). D = (2/5)^2 = 4/25 (both blue). |
| **Q1-sample** | Sample-paper question: "An urn holds 4 red and 1 blue ball... both red?" | (4/5)^2 = 16/25. Used to show "only the numbers changed". |
| **Q1-A** (brief A: factory, break the data apart, multiplication rule) | "A box holds 5 items, 3 pass inspection and 2 fail. An inspector tests two items, returning each one after testing. Probability both pass?" | (3/5)^2 = 9/25 |
| **Q1-B** (brief B: laboratory, complement rule) | "A lab shelf has 5 vials, 3 labelled correctly and 2 not. A student picks a vial twice, returning it each time. Probability that at least one picked vial is mislabelled?" | 1 - (3/5)^2 = 1 - 9/25 = 16/25 |
| **Q1-inv** (inverse of Q1: hide the count of red) | "An urn holds r red and 2 blue balls. Two balls are drawn, each put back before the next draw. The probability that both are red is 9/25. Find r." | (r/(r+2))^2 = 9/25, r/(r+2) = 3/5 (positive root), 5r = 3r + 6, r = 3. Check: (3/5)^2 = 9/25. |
| **Q2** (second simple one) | "A rectangular board is 2 m wide and 1.5 m tall. How long is the diagonal?" | sqrt(4 + 2.25) = sqrt(6.25) = 2.5 m |
| **Q2-inv** | "The diagonal of a rectangular board is 2.5 m and its height is 1.5 m. Find its width." | sqrt(6.25 - 2.25) = sqrt(4) = 2 m |

Quantities for the A,B,C,D -> I picture (Q1): A = number of red balls (3), B = number of blue balls (2), C = number of draws (2), D = "put back" (yes), I = probability of both red (9/25). Hide A, give B, C, D, I, ask for A = Q1-inv. Slot row for Q1 in the plan: see slide 6.

---

## Slide 1 - Where we are

- **Pillar:** map (before pillar 1). **Evidence:** design (structure from the master plan and the pipeline BRIEF).
- **From previous:** Input processing returned a usable matrix and reference text; now we ask how each question gets planned and fed.
- **Body:** five-core diagram, core 3 highlighted, Create Exam opened into two boxes: "Planner and knowledge retrieval" (this section, highlighted) and "Generation and verification" (next section). Inside the highlighted box, four small steps in order: Plan -> Retrieve -> Vary -> hand to Composer. One sentence: "From input processing we have a matrix and sources; this core decides what each question must contain, finds its knowledge, and decides how it will be told."
- **Question used:** none; the Q1 icon (urn) sits at the end as the running example.
- **Visual:** 5-core strip + zoom into Create Exam, as in the pipeline fragment.
- **Takeaway:** This core turns a matrix into one prepared job per question.
- **Next:** Why not just prompt Composer with the matrix?
- **Evidence status:** design proposal (layout only).

## Slide 2 - Obvious option 1: one prompt, plus a pile of sample papers

- **Pillar:** 3 Decomposition (the starting point we reject). **Evidence:** measured (one-shot benchmark) + history-derived (one token figure) + user's notes (reasoning); the matrix-miss failure itself is NOT measured (see claims list).
- **From previous:** We need each question to match the matrix and format.
- **Body:**
  - "Option 1 (first sight): give Composer the request and many sample papers, and ask for the whole exam in one go."
  - Example job for the slot: Part I, probability, application level, multiple choice. We hand over many sample papers; Composer picks the nearest sample question and rewrites it (Q1-sample -> Q1).
  - What the measured one-shot runs show (three 22-question THPT calculus papers per model): all three Haiku 4.5 and Haiku 5.5 papers passed format and PDF checks, but only 48/66 (72.7%) and 50/66 (75.8%) questions were correct, and none of the 16-18 wrong ones were flagged. Opus 5.5 passed format in only 1 of 3 papers (one paper had wrong objective IDs in Part II; one placed choices on true/false items).
  - The user's own reasons for not piling samples (30 for 10 questions): more tokens, dependence on a big data supply, and the AI may still repeat because 30 samples are not enough variety.
  - One lab data point from an earlier attempt: adding a full reference paper to the writer's input raised its input from about 8,600 to about 30,700 tokens; questions changed a few situations but still followed the reference's model and numbers.
- **Question used:** Q1 (target) next to Q1-sample (4 red, 1 blue, answer 16/25), so the audience sees "same steps, other numbers".
- **Visual:** left, a stack of sample papers feeding one box "Composer"; right, the three bars 72.7 / 75.8 / 81.8 (n=1) labelled "correct, format passed", with the Opus format 1/3 marked in red.
- **Takeaway:** A bare prompt can pass the format check and still be wrong, and a pile of samples costs tokens without controlling content.
- **Next:** What if we give it retrieved knowledge instead of whole papers?
- **Evidence status:** measured (one-shot rows, from the user's benchmark notes) / history-derived (8.6k to 30.7k, single run) / design (Q1 narrative is constructed).
- **Caution on slide:** do NOT state "one-shot fails the matrix". The data show one-shot fails accuracy always and format only for Opus. If the user wants the matrix-miss claim, it needs a test (open question 1).

## Slide 3 - Obvious option 2: retrieve broadly (embedding or hybrid search)

- **Pillar:** 3 Decomposition. **Evidence:** measured (retrieval benchmark, user-supplied report).
- **From previous:** Pile of samples is wasteful; retrieve only what is relevant.
- **Body:**
  - "Option 2: search the library for passages near the topic and hand over the top results (flat search)."
  - What was measured: on 64 queries, the share of expected references found in the top five was 89.7% (hybrid), 86.4% (embedding), 84.1% (keyword BM25). All four methods still accepted 3 of 14 out-of-scope queries.
  - On 40 THPT math question slots, flat hybrid retrieval returned curriculum items that matched the expected topic only 45.7% of the time, and covered 1 of the 4 expected reference components (25%): curriculum knowledge, question patterns, examples, common mistakes.
  - Why it still misses the plan: search ranks passages by closeness to a topic wording. It does not know the slot's type, level, points, shared stimulus or the neighbouring slots.
- **Question used:** Q1. Flat search for "probability with replacement" returns a theory paragraph and a without-replacement example (the 3/10 case). It misses the "common mistakes" component that would explain why C is wrong. (Constructed illustration of the 1/4 coverage figure; label "constructed".)
- **Visual:** a four-box checklist (knowledge, patterns, examples, mistakes); flat search lights up 1 of 4, with the Q1 example under it.
- **Takeaway:** More retrieved text is not the same as the right retrieved text, and neither knows the exam format.
- **Next:** What do the exam, the matrix and the sources have in common that we can use?
- **Evidence status:** measured (denominators: 64 queries; 40 slots with 31 positives for the precision metric; 14 out-of-scope; 4 components). User's claim "very large context, high tokens" for embedding retrieval is NOT supported by the numbers we have (the user's RAG_BENCHMARK_SUMMARY.md gives only the top_k sweep: context 137 to 1,533 characters for k=1 to 10; the earlier 269 / 8,588 character figures are unverified and removed). Do not put "very large" on a flat-search slide. See open question 2.

## Slide 4 - Pattern: what we observe about exam questions and sources

- **Pillar:** 1 Pattern recognition (patterns only). **Evidence:** user's notes (verbatim: standard structures, explicit boundaries) + design.
- **From previous:** Both obvious options ignore how exams are built.
- **Body (plain sentences, subject + frequency + verb + object; no solutions):**
  1. "Teachers reuse standard structures: layouts, question counts and durations repeat from one THPT or V-ACT exam to the next."
  2. "Exam matrices usually fix, for every question, its topic, level, type and points."
  3. "Most questions follow one of three formats: multiple choice, true/false groups and short answers."
  4. "Some questions share one passage or stimulus, so they must be written together."
  5. "Source papers and curriculum pages usually have clear boundaries: a passage, a question, a worked example."
  6. "A passage that matches a topic's words often leaves out a condition the question needs (for example, whether a drawn ball is put back)."
- **Question used:** Q1 for sentence 6 (the "put back" condition).
- **Visual:** a three-column table "Observation / Consequence / (blank until next slide)", only the first two filled.
- **Takeaway:** An exam is a fixed set of jobs, each with its own knowledge needs.
- **Next:** What do we keep and ignore when we describe a job?
- **Evidence status:** sentences 1, 3, 5 user's notes; 2 and 4 design/observed in matrix inputs (frequency words have no counts); 6 design (constructed illustration; the planning fragment P2 treats it as synthetic).

## Slide 5 - Abstraction: a question is a slot

- **Pillar:** 2 Abstraction. **Evidence:** user's notes (verbatim: "parameterized slots constrained by curriculum scope").
- **From previous:** Observed jobs have the same parts.
- **Body:** Keep for each slot: part, order, type, topic, level, points, shared-stimulus link, teacher requirements, curriculum unit IDs, and the source excerpts for this slot. Ignore: the subject label, the file type of sources, the sample's wording. Because each slot is a self-contained job, slots can be written in parallel, except that questions sharing a stimulus stay together.
- **Question used:** Q1 drawn as one card with the fields filled in (see slide 6 row Q5).
- **Visual:** a "keep / ignore" two-column table with the Q1 slot card.
- **Takeaway:** A slot is the smallest unit we can plan, retrieve for, write and check.
- **Next:** The slot table: the plan itself.
- **Evidence status:** user's notes; field names confirmed by code inspection of the Composer input (part, ids, topic, objective, level, statement levels, curriculum unit IDs, requirements).

## Slide 6 - Option 3 (our plan): one row per question slot

- **Pillar:** 4 Algorithmic design. **Evidence:** design proposal for the table as a whole; field set code-inspected; row contents are constructed.
- **From previous:** We keep slots; now make them a table.
- **Body:** "The planner turns the matrix into a table with one row per slot. Composer receives its section's rows, not a paragraph of advice." Example excerpt of the table for one paper (THPT math: 12 multiple choice at 0.25 = 3.0 points, 4 true/false groups at 1.0 = 4.0, 6 short answers at 0.5 = 3.0, total 10.0; point values should be checked against ASTRA's format data in section 01):

  | Slot | Type | Topic | Level | Points | Shared stimulus | Source excerpts for this slot | Teacher requirement |
  |---|---|---|---|---|---|---|---|
  | I.5 (this is Q1) | Multiple choice, 1 correct, 3 distractors | Probability with replacement | Application | 0.25 | none | Rule: independent draws multiply; common mistakes: forgetting replacement, ordered vs unordered | none |
  | I.6 | Multiple choice | Integral of a power function | Understanding | 0.25 | none | Basic integration rules; one example | none |
  | II.2 | True/false group (a to d) | Function monotonicity | Mixed, per statement | 1.0 | graph | curriculum unit + question pattern | "no graph reading in (d)" |
  | III.4 | Short answer | Volume by integration | Application | 0.5 | none | volume formula, worked example | "answer is a number" |

  Row check (arithmetic): 12 x 0.25 + 4 x 1.0 + 6 x 0.5 = 3 + 4 + 3 = 10.
- **Question used:** Q1 in row I.5 (and the four options named in the "Source excerpts" cell as the traps the excerpt should explain: C = forgot replacement).
- **Visual:** the table with row I.5 highlighted; to the right the resulting Composer job card: "write I.5 so that option C traps 'forgot replacement'".
- **Takeaway:** The plan is what makes "right format, right matrix" checkable: every row can be compared with the output.
- **Next:** Where does each row's knowledge come from?
- **Evidence status:** design proposal for the full table; field set code-inspected (history: slot fields exist in the Composer input). The automated step that fills the table from a free-form request is partly branch-only in history; say "design" unless the user confirms it is in the shipped app (open question 3).

## Slide 7 - Retrieval per slot: topic first, packs, and boundaries

- **Pillar:** 4 Algorithmic design. **Evidence:** user's notes + measured (see slide 8).
- **From previous:** Each row needs source excerpts.
- **Body (steps, plain words):**
  1. Take the slot's topic (the teacher need not give subject, grade or chapter: search both curriculum and past-exam collections by topic).
  2. Cut sources at natural boundaries (a passage, a question), not at fixed lengths, so a condition stays with its example.
  3. Gather a "topic pack" for the slot: curriculum knowledge, question patterns, examples, common mistakes.
  4. Attach the pack and its source address to the row, so the question can later cite where its knowledge came from.
- **Question used:** Q1: the pack for "probability with replacement" contains the independence rule (9/25), one worked example, and the common mistake behind option C (3/10).
- **Visual:** left the row I.5; arrow to "Library: curriculum + past exams"; arrow back carrying four tiles (knowledge, pattern, example, mistake) with a source tag.
- **Takeaway:** Retrieval is done for a slot, not for a topic in general.
- **Next:** How much better is it? (evidence)
- **Evidence status:** user's notes (boundary rationale; not measured as a chunking ablation); design.

## Slide 8 - Evidence: retrieval

- **Pillar:** evidence (algorithmic design, test). **Evidence:** measured; user-supplied; keep denominators.
- **From previous:** Does it work?
- **Body (table, with what each count is):**

  | Question | Result | What was counted |
  |---|---|---|
  | Can teachers name only the topic? | Old label-required search: 1/31 hits (27 missing subject, 3 missing grade); topic-first: 31/31 hits | 31 topic-only queries, same corpus, hybrid ranking, top 5. With its original labelled wording the old version also scored 31/31, so the gain is "no labels needed", not a higher ceiling |
  | Which search method? | Hybrid 89.7%, embedding 86.4%, BM25 84.1% | 64 queries, expected references in top 5; out-of-scope: all methods accepted 3 of 14 |
  | Packs vs flat search? | Curriculum precision 45.7% -> 90.3%; expected components 25% -> 100% (1/4 -> 4/4) | 40 THPT math slots (31 positives for precision); FPAR (false-positive rate on out-of-curriculum requests) 1.000 -> 0.125; aspect coverage 0.250 -> 1.000 (source: user's RAG_BENCHMARK_SUMMARY.md, E-R2) |
- **Question used:** Q1: before/after of the slot's retrieved set (flat: theory only, 1 of 4 components; pack: all 4, including the mistake behind C) - constructed illustration of the 25% -> 100% figure.
- **Visual:** three small bar pairs with the counts under each; a caption "retrieval measure, not exam correctness".
- **Takeaway:** Topic-first search removes a barrier; packs give a fuller job packet at the price of more context.
- **Next:** Does the fuller packet improve the exam?
- **Evidence status:** measured (user-supplied; I did not replay). Flag: the pack comparison differs in more than packs (context size is part of it).

## Slide 9 - Evidence and limits: does retrieval improve generated drafts?

- **Pillar:** evidence + limits. **Evidence:** measured (user-supplied).
- **From previous:** Better references; better exam?
- **Body:** Across 12 live runs, retrieval raised average Blind Solver agreement on the 12 multiple-choice questions from 11.67 to 12.00 and raised source provenance coverage from 0% to 100%, at an average extra 21,290 Composer tokens per exam. A blinded automated judge scored difficulty alignment 80.68% -> 84.85%. Only 3 of 12 runs reached final export and only one pair completed under both conditions (agreement 17 -> 20 of 22). Six of nine failures involved the Solver's short-answer contract. Limits: strongest evidence is traceability and multiple-choice agreement; end-to-end reliability is not shown. Failure case: a "polynomial only" math request failed because the corpus lacked that topic, not because retrieval ranked badly.
- **Question used:** Q1 with a provenance tag shown on the output: "Knowledge from: independence rule, Source address X" (constructed; user may replace with a real app screen).
- **Visual:** two stat tiles (11.67 -> 12.00; 0% -> 100%) with a grey tile "+21,290 tokens" and an amber banner "3 of 12 reached export".
- **Takeaway:** Retrieval buys traceability and a little multiple-choice agreement; it costs tokens and does not by itself make exams reliable.
- **Next:** The plan is now tight; what happens to the questions?
- **Evidence status:** measured; scope notes as above.

## Slide 10 - Pattern: when Composer is given more, it copies more

- **Pillar:** 1 Pattern recognition (patterns only). **Evidence:** user's notes (observed during development; not measured).
- **From previous:** Slots and packs give Composer a lot of exact material.
- **Body (plain sentences only):**
  1. "Composer often stays very close to a sample question: it keeps the steps and changes the numbers."
  2. "Composer usually follows the sample more closely when we give it more instructions."
  3. "An exam written this way often looks different on the surface and the same underneath."
- **Question used:** Q1-sample (4 red, 1 blue, 16/25) beside Q1 (3 red, 2 blue, 9/25): "Only the numbers changed."
- **Visual:** two-column strip of the two questions with the same step list under both: "put back, so independent; multiply".
- **Takeaway:** Quality instructions and variety pull in opposite directions.
- **Next:** Why does our own plan make this worse, and what is the obvious fix?
- **Evidence status:** user's notes. Say "observed during development", not a general law. No frequency counts exist.

## Slide 11 - REASONING: a tight plan invites copying; more samples do not fix it

- **Pillar:** 3 Decomposition (reasoning + obvious option). **Evidence:** user's notes + design reasoning.
- **From previous:** Pattern 10.
- **Body:** The planner makes every constraint tighter (topic, level, type, evidence). Tight constraints plus excerpts that contain example questions leave Composer little room except to copy. Obvious fix: load more samples (30 for 10 questions). Rejected for the user's three reasons (tokens, large data, still repeats) and one more: with only a few real papers there are not 30 distinct samples to load. So the problem splits in two: A, how to make Composer choose different ways to tell a question without losing the plan; B, where the different ways come from when real papers are few.
- **Question used:** Q1. "Slot I.5 says: probability, with replacement, application. The excerpt says the same. The shortest path is the sample's steps."
- **Visual:** left a funnel "more rules -> narrower output"; right a tree: root "Diverse questions" -> A "Spread of choices" -> mutation; B "Supply of choices" -> augmentation.
- **Takeaway:** The plan decides WHAT is asked; a second step must decide HOW it is told.
- **Next:** What do teachers do to avoid copying?
- **Evidence status:** user's notes (30-for-10 reasoning; the history token figure is slide 2); the "tight plan invites copying" link is design reasoning, not measured.

## Slide 12 - Pattern: how teachers make questions

- **Pillar:** 1 Pattern recognition (mutation side; patterns only). **Evidence:** user's notes.
- **From previous:** Teachers face the same blank page.
- **Body (plain sentences):**
  1. "Teachers usually combine three things: their experience of how questions are written, a real-world setting, and a content."
  2. "Teachers often choose from a small list of settings (laboratory, classroom, home), a small list of ways of thinking (break the data apart, connect several parts) and a small list of contents."
  3. "Teachers rarely copy a sample; they choose a combination and then write."
- **Question used:** Q1 reworded by two teachers' choices: factory (Q1-A) and laboratory (Q1-B).
- **Visual:** three short lists side by side with a teacher icon picking one from each.
- **Takeaway:** Variety comes from choices, not from the sample.
- **Next:** What do we keep when we describe a question?
- **Evidence status:** user's notes.

## Slide 13 - Abstraction: a question is a (reasoning, setting, rule) choice

- **Pillar:** 2 Abstraction. **Evidence:** design (FACT-CHECKED in section 03 against the implemented picker).
- **From previous:** Teachers choose from lists.
- **Body:** We describe a question by three choices: the **kind of reasoning** it demands, the **setting** it is told in, and the **rule** that makes it work. **Topic and level come from the plan row and are not varied.** Kept: reasoning, setting, rule. Ignored: exact wording, numbers, names, layout. Two questions with the same triple but different numbers are the same variant. Each reasoning card carries its own allowed settings, so combinations always make sense (a laboratory with a distance problem, not a history setting with an optimisation task).
- **Question used:** Q1 triple: (connect several parts / break the data apart, factory or laboratory, independence rule or complement rule). Q1 and Q1-sample have the same triple, so they count as one variant; Q1-A and Q1-B have different triples.
- **Visual:** a three-column table with one row highlighted, a locked bar on top "Topic and level: set by the plan", and a grey box "Ignored: wording, numbers, names".
- **Takeaway:** Once a question is a triple, variety means choosing different triples.
- **Next:** Why is choosing triples enough to give many questions?
- **Evidence status:** design; the triple is the real picker's key (code-inspected in the earlier effort); the plan's wording of "kept/ignored" is from the user's notes.

## Slide 14 - REASONING (scaling): a few small lists make many briefs

- **Pillar:** reasoning between pattern (slide 12) and mechanism (slide 15). **Evidence:** arithmetic (hand-checked) + literature check; NO measured diversity gain.
- **From previous:** Questions are triples.
- **Body:**
  - Why the pattern implies the mechanism: teachers pick one value from each small list. If the lists are independent, the number of possible briefs is the **product** of the list sizes, while samples add one at a time.
  - Counts (illustrative sizes): 4 reasoning families x 5 settings x 3 rules = 60 briefs (4 x 5 = 20; 20 x 3 = 60). Authoring cost: 4 + 5 + 3 = 12 list entries. Thirty samples give at most 30 questions, and each needs its own paper.
  - With compatibility (each reasoning allows only 3 of the 5 settings): 4 x 3 x 3 = 36 briefs, still more than 30 samples.
  - Adding one more list of 3 values (say, 3 representations) multiplies 60 by 3 = 180; adding one more sample adds 1.
  - What this does and does not show: it shows how many different briefs can exist; it does not show that teachers see more variety in the final exam (not measured).
  - Outside reference (verified existence only): Persona Hub (Ge et al., 2024, arXiv 2406.20094) scales synthetic data diversity by steering generation with a large collection of personas as perspectives, rather than by adding more seed examples. Our use is a small, hand-written, compatible set instead of a large collection; do not claim it computes combinations.
- **Question used:** Q1: the 36 (or 60) briefs for slot I.5, with two filled in (Q1-A, Q1-B).
- **Visual:** a small multiplication picture: three stacks of cards (4, 5, 3) feeding "60", beside a single column of 30 sample papers feeding "30".
- **Takeaway:** Variety grows by multiplying small lists, so writing a few lists beats collecting many samples.
- **Next:** Which brief does the planner assign to which slot?
- **Evidence status:** arithmetic hand-checked; Persona Hub idea verified from its arXiv abstract page via web search (reading limited to the abstract-level summary); no measured diversity claim.

## Slide 15 - Mechanism: the plan assigns a brief to each slot

- **Pillar:** 4 Algorithmic design (mutation). **Evidence:** design + history-derived (picker implemented in an earlier effort; offline coverage measured there).
- **From previous:** 36 to 60 briefs exist per slot.
- **Body (steps):**
  1. The plan fixes each application-level slot's topic and level (the picker is opt-in per exam and covers application-level cells).
  2. For each slot, choose one authored reasoning card and one of its allowed settings, preferring the least-used (reasoning, setting, rule) combination so far, and varying reasoning within one paper. Ties are broken by a seed, so a run can be replayed.
  3. The choice becomes a short brief: the reasoning required, the shortcut to avoid, the constraints, the setting; for multiple choice, the common mistakes the wrong options should trap.
  4. Composer writes inside the brief, keeping topic and level.
  - Offline check (earlier effort, no AI call): across 128 consecutive draws, keeping usage history reached all 64 cards; resetting each time reached 57 of 64. This says the picker spreads over the pool, not that teachers see better variety.
- **Question used:** Slot I.5 receives brief A -> Q1-A (factory, break data apart, multiplication rule: 9/25) in paper 1, and brief B -> Q1-B (laboratory, complement rule: 16/25) in paper 2. Same slot, topic and level.
- **Visual:** flow Plan row -> Picker (with a "seed" dial and the usage history) -> Brief card -> Composer -> question; two example outputs side by side.
- **Takeaway:** The variety is decided before writing, by a rule that can be replayed.
- **Next:** Where do the lists of reasoning, settings and rules come from?
- **Evidence status:** design + history-derived; replayability and 64/64 vs 57/64 from the handoff note (not rerun); whether this code is in ASTRA's own repository is open (see section 03 open question 1).
- **Caveat:** Q1-B changes the rule from multiplication to complement. The slot's objective must allow both ("probability with replacement"); otherwise brief B needs a plan authorisation (open question 5).

## Slide 16 - Pattern: how questions are made from other questions

- **Pillar:** 1 Pattern recognition (augmentation side; patterns only). **Evidence:** user's notes.
- **From previous:** We have the picker; its lists must be filled.
- **Body (plain sentences):**
  1. "Teachers usually build a question from a source question by asking the same thing in the other direction: the forward question gives the data and asks the result; the inverse question gives the result and asks for one datum."
  2. "Teachers often hide one given quantity and ask students to find it."
  3. "Teachers often keep the structure and change the setting or the viewpoint."
  4. "A single question can usually be made in more than ten ways."
  5. "Real sample papers are few, and writing down each question's reasoning, setting and rule by hand takes a long time."
- **Question used:** Q2 and Q2-inv (rectangle diagonal 2.5 m; hide width, find 2 m) as the simplest picture of "hide one quantity". Q1 is held back for slide 18.
- **Visual:** a source question in the centre with arrows labelled forward, inverse, changed setting; Q2 / Q2-inv shown as the inverse pair.
- **Takeaway:** The ways to make questions are themselves a pattern.
- **Next:** Why can an LLM apply that pattern for us?
- **Evidence status:** user's notes (patterns 1 to 4 are from the user's text; ten-plus ways is the user's number; sentence 5 is from the user's subproblem statement).

## Slide 17 - REASONING: a transformation is a rule, so an LLM can apply it

- **Pillar:** reasoning between pattern (16) and mechanism (18). **Evidence:** design reasoning; no measured benefit.
- **From previous:** Questions are made by transformations; real papers are few.
- **Body:** Because "hide one quantity and ask for it" does not depend on the topic, it can be applied to any real question. Abstracting every real question by hand into (reasoning, setting, rule) is heavy work; asking an LLM to apply a named transformation to a real question is cheaper to draft, but a draft may be wrong, so it has to be checked before it enters the pool. Each transformation turns one real question into a new brief-plus-question for the same topic, level and rule family: that is how a small set of real papers grows the lists of slide 14.
- **Question used:** Q2 -> Q2-inv: the transformation keeps topic (Pythagoras), level and rule, and changes only what is asked.
- **Visual:** a row "real question -> named transformation -> new candidate -> check -> pool".
- **Takeaway:** Transformations are topic-free, so one pattern yields many candidates from few papers.
- **Next:** The worked mechanism and its checks.
- **Evidence status:** design reasoning (user's notes for the approach).

## Slide 18 - Mechanism: LLM augmentation by hiding one quantity (A,B,C,D -> I)

- **Pillar:** 4 Algorithmic design. **Evidence:** design proposal; history shows a technique catalogue and similarity check at data-building time, not inside the app.
- **From previous:** Transformations can be applied by an LLM.
- **Body:**
  - Source question has inputs A, B, C, D and a result I. The augmenter hides A, gives B, C, D and I, and asks for A.
  - Source Q1: A = red balls (3), B = blue balls (2), C = number of draws (2), D = ball put back (yes), I = P(both red) = 9/25.
  - Candidate Q1-inv: "An urn holds r red and 2 blue balls. Two balls are drawn, each put back before the next draw. The probability that both are red is 9/25. Find r." Answer r = 3: (r/(r+2))^2 = 9/25, r/(r+2) = 3/5, 5r = 3r + 6, r = 3.
  - Same pattern with the simpler Q2 -> Q2-inv (diagonal 2.5, height 1.5, width 2).
  - Checks before the candidate is kept: (1) it is different enough from the source after hiding numbers; (2) answer recomputed independently and the answer is unique (here the negative root of r/(r+2) is rejected); (3) the plan authorises the changed objective; (4) a person reviews; (5) store source and transformation name.
  - Not a safe variant: removing "put back" gives 3/10 and changes the method (it needs the plan to authorise).
- **Question used:** Q1 -> Q1-inv (and Q2 -> Q2-inv as the one-glance version).
- **Visual:** the source card with four input boxes A,B,C,D and an output box I; arrow to a second card where A is greyed as "?" and I is filled; below, a four-gate strip with a reject arrow back to "propose".
- **Takeaway:** The LLM drafts, the checks decide.
- **Next:** What is known, what is not, and where it goes next.
- **Evidence status:** design proposal; arithmetic hand-checked; effort saving not measured.

## Slide 19 - Known pattern, honest limits, future test

- **Pillar:** 4 (limits). **Evidence:** verified sources + measured limits + needs a future test.
- **From previous:** The mechanism exists on paper and in an earlier attempt.
- **Body:**
  - Known pattern (verified by arXiv abstract pages): Self-Instruct (arXiv 2212.10560) bootstraps new tasks from a small seed set of 175 hand-written tasks and filters invalid or too-similar ones; Evol-Instruct (2304.12244) rewrites instructions step by step into new, harder ones; MetaMath (2309.12284) rewrites math questions from multiple perspectives; Persona Hub (2406.20094) varies perspective with many personas. Our use differs: fixed topic and level, a small hand-made compatible set, and checks on every answer.
  - What we know: topic-first search 1/31 -> 31/31; packs 45.7% -> 90.3% precision; picker covers 64/64 vs 57/64 (offline, earlier effort).
  - What we do not know: no measured gain in teacher-visible variety; no measured saving from augmentation; copy pattern is observed, not counted.
  - Trade-offs: curated lists and compatibility rules by hand; some candidates rejected; extra review time.
  - Future test: same plan, same sources, compare no-brief / brief / brief + augmentation on accepted variants, distinct reasoning families, near-duplicates and review time.
- **Question used:** Q1 across the whole chain: slot row (6) -> pack (7) -> brief (15) -> Q1-A / Q1-B (15) -> Q1-inv (18). One strip of five small cards.
- **Visual:** left "lineage" strip of the four cited works; right two-column "We know / We do not know".
- **Takeaway:** Principled and partly measured; diversity benefit unproven.
- **Next:** Generation and verification: Composer receives the row, pack and brief.
- **Evidence status:** verified (arXiv); measured; needs future test.

## Slide 20 (backup) - Recap

- **Pillar:** recap. **From previous:** all above. **Body:** one-line per pillar: patterns (exams are slots; copying), abstraction (slot row; triple), decomposition (plan, retrieve, vary, supply), algorithm (table, packs, picker, augmentation). **Question:** Q1 chain. **Visual:** four-step strip. **Takeaway:** One prepared job per question. **Next:** pipeline section. **Evidence status:** summary.

---

## Recommended main line vs backup

| Main line (12) | Backup |
|---|---|
| 1 map, 2 obvious option 1, 3 obvious option 2, 4 patterns, 6 slot table, 8 retrieval evidence, 10 copy pattern, 11 reasoning link, 13 triple, 14 scaling reasoning, 15 picker, 18 augmentation mechanism | 5 slot abstraction (merge into 6), 7 per-slot retrieval steps, 9 live ablation (cite one line inside 8), 12 teacher pattern (merge into 13), 16 augmentation pattern (keep if time: it is the pattern slide for 17-18), 17 reasoning (merge into 18), 19 limits (keep as final slide), 20 recap |

If a hard cut to about 10 slides: 1, 2, 3, 6, 8, 10, 14, 15, 18, 19.

## Which slides of 03-mutation-augmentation.md are merged, moved or dropped

| 03 slide | Fate | Now |
|---|---|---|
| 1 Pattern: more instructions, copying | Merged and moved | Slide 10 (patterns only) with the tight-plan link on 11 |
| 2 Pattern: teachers do not write from samples | Merged | Slide 12 (mutation patterns) + slide 16 (augmentation patterns) |
| 3 Abstraction: dimensions | Kept | Slide 13 |
| 4 Abstraction: compatible dimensions | Merged into 13 | Compatibility sentence in 13; the grid becomes backup visual |
| 5 Decomposition: two sub-problems | Merged | Slide 11 (tree) |
| 6 Obvious option: 30 samples | Merged | Slides 2 (token figure) and 11 (reasoning) |
| 7 Design: mutation assigns one value | Kept | Slide 15 |
| 8 Running example (laboratory board, 2.5 m) | Replaced and moved | Q2 now appears as the second simple question (slides 16-18); the running example is Q1 |
| 9 Earlier attempt and numbers | Merged | Slide 15 (64/64 vs 57/64) and slide 19; the 5-to-15 pilot is dropped (confounded) unless the user asks |
| 10 Augmentation from real questions | Kept, reordered | Slides 16 (pattern), 17 (reasoning), 18 (mechanism) |
| 11 Augmentation checks | Merged | Slide 18 |
| 12 Known pattern, limits | Merged | Slide 19 |

New in this section: slides 1-9 (map, option ladder, retrieval, slot table, retrieval evidence), 14 (scaling reasoning), 17 (augmentation reasoning).

## Open questions for the user

1. Did you ever measure the sample-dump or bare-prompt option against the matrix? Our measured one-shot numbers show format passing 3/3 for Haiku and 1/3 for Opus, and accuracy 72.7% to 81.8%. We cannot say "samples break the matrix" without a test; do you want a quick demonstration run, or should slide 2 stay as "accuracy and format failures, one-shot"?
2. You described embedding retrieval as "very large context, high tokens". The measured flat result is 45.7% curriculum precision, 1 of 4 components and FPAR 1.000; the summary does not support a 'very large context' claim for flat retrieval. Which do you want on slide 3: the measured flat numbers (recommended)?
3. Is the planner's table generation (request to slot rows) part of ASTRA's shipped app, or a design? The history shows the slot fields in the Composer input, and the adapter that fills them from a free-form request as branch-only.
4. Point values and counts for the sample table (12 / 4 / 6 questions at 0.25 / 1.0 / 0.5): confirm against section 01.
5. Brief B (complement rule) changes the question's objective from "both red" to "at least one blue". Is that within the slot's authorised objective, or should we use a rule that keeps the objective?
6. Is the picker in ASTRA's own repo? If not, slide 15 says it was built in an earlier effort.
7. Show augmentation as a design plus a data-building process (recommended), or as running in the app?
8. Do you have a real app screen showing a plan table, a topic pack or a provenance tag? Otherwise all example rows stay "constructed".

## Claims I could not verify

- "More instructions make Composer copy more": the user's observation; no measurement found.
- That a sample pile breaks the matrix: no measurement found (only accuracy and Opus format failures).
- Persona Hub: I confirmed the paper's title, authors and stated idea (personas as perspectives, scaling diverse synthetic data) from web search results; I did not read the paper's methodology, so I make no claim about combinatorial scaling inside it.
- Self-Instruct: the "175 seed tasks" and filtering are from the arXiv abstract pages (confirmed again by search). The statement that more diverse seeds yield more diverse tasks appeared in a search summary of the supplement; not confirmed in full text, so I did not use it on a slide.
- Anthropic "Building effective agents": already verified by the caller per the task; I did not reopen it here, and I did not add a planner-specific quote from it (a short "orchestrator-workers" or "prompt chaining" mention would need a fresh check).
- All benchmark numbers (1/31 -> 31/31; 89.7/86.4/84.1; 45.7 -> 90.3; 25 -> 100; 11.67 -> 12.00; +21,290 tokens; 64/64 vs 57/64; 8.6k -> 30.7k) come from the user's notes or earlier handoffs; I did not replay them. The ASTRA benchmark report files were not found on this machine, so I could not re-read the original tables.
- The two web searches were quick standard searches; no source other than arXiv listings was opened.
- The 10-point arithmetic for the sample table is hand-checked but the format counts themselves are unverified against ASTRA's data spec.
