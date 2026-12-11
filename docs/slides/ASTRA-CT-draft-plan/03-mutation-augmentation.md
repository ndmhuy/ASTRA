# Section 03 - Question diversity: mutation and LLM-augmented data (slide plan)

Status: DRAFT PLAN, not slides. English slide text. Product name on slides: ASTRA only. Evidence labels used below: **measured**, **user's notes**, **history-derived**, **design proposal**, **needs source**.

Honesty rule for this section: the user said "do not invent measured diversity benefits". No controlled experiment comparing "with packets" vs "without packets" exists in the user's materials. History contains one blind-rated lab pilot and one offline coverage simulation (slides 9 and 10). Both are labelled with their limits and are optional for the user to cite.

Flow: 4 CT pillars in order. Slides 1-2 Pattern recognition; 3-4 Abstraction; 5-6 Decomposition; 7-12 Algorithmic design.

---

## Slide 1 - Pattern: more instructions make the AI copy the sample

- **Pillar:** 1 Pattern recognition. **Evidence:** user's notes (observed use; not measured).
- **From previous slide:** Section 02 ended with a plan that tells the writer what to ask; now we ask whether the writer then varies its questions.
- **Purpose of slide:** state the first observed pattern in plain sentences.
- **Body (final wording):**
  1. "Composer often stays very close to the sample question: it keeps the structure and swaps the numbers."
  2. "The more instructions we give Composer, the more closely it tends to follow the sample." (observed while building; not measured)
  3. "An exam made this way looks different on the surface and the same underneath."
- **Visual:** two-column strip. Left: sample question "Urn: 3 red, 2 blue, draw twice with replacement, P(both red)?" Right: "AI output" with 4 red, 1 blue, same steps. Caption "Only the numbers changed."
- **Takeaway:** Quality instructions and variety pull in opposite directions.
- **Next:** What do human teachers do differently?
- **Note for user:** pattern 2 is your observation. Say "observed in our development"; it is not a general law.

## Slide 2 - Pattern: teachers do not write from samples alone

- **Pillar:** 1 Pattern recognition. **Evidence:** user's notes.
- **From previous:** The AI copies samples; do teachers?
- **Purpose:** state the second pattern and the third (a question can be made many ways).
- **Body:**
  1. "Teachers usually combine three things: experience of how questions are written, a chosen real-world context, and a chosen content."
  2. "Teachers rarely copy a sample; they pick a setting (laboratory, classroom, home), a way of thinking (break the data apart, connect several parts) and a topic (algebra, optimisation, geometry)."
  3. "A single question can usually be made in more than ten ways: forward (given data, ask the result), inverse (given the result, ask the data), changed viewpoint or context, and others."
- **Visual:** one question in the centre with arrows to three variants: forward, inverse, new context (constructed example, slide 10).
- **Takeaway:** Variety comes from choices a teacher makes, not from the sample itself.
- **Next:** What is the smallest description that captures those choices?

## Slide 3 - Abstraction: a question is a combination of dimensions

- **Pillar:** 2 Abstraction. **Evidence:** user's notes + design proposal.
- **From previous:** Teachers make three kinds of choices.
- **Purpose:** show what we keep and what we ignore.
- **FACT CHECK (2026-12-01, from the implemented picker, `reasoning_plan.py`):** the dimensions the system actually varies and counts are **(reasoning family, real-world context, rule)**. The topic and level come from the exam matrix cell and are NOT varied. So the user's "content" dimension (algebra, geometry...) is really the slot's fixed topic, not a mutated choice. Use this wording on slides; the earlier (context, thinking direction, content) wording was from memory.
- **Body:** "We describe a question by three choices: the kind of reasoning it demands, the real-world setting it is told in, and the rule that makes it work. The topic and level are already fixed by the exam plan."
  - Kept: reasoning family (e.g. connect several parts into one model; break the given data apart), context (laboratory, classroom, home...), rule (the principle that connects the parts, e.g. Pythagoras), plus the slot's fixed topic and level.
  - Ignored for this purpose: the sample's exact wording, numbers, names, and layout.
  - Two questions with the same (family, context, rule) but different numbers are the same variant of the idea; changing only numbers does not make a new variant.
- **Visual:** a three-column table (reasoning / setting / rule) with 3 sample values per column, a highlighted row "connect several parts + laboratory + right-triangle distance". A locked bar on top: "Topic and level: set by the exam plan". Small grey box "Ignored: wording, numbers, names".
- **Takeaway:** Once a question is a tuple, variety becomes choosing different tuples.
- **Next:** Which tuples may be combined?

## Slide 4 - Abstraction: only compatible dimensions are combined

- **Pillar:** 2 Abstraction. **Evidence:** user's notes (correlation) + design proposal.
- **From previous:** Dimensions can be combined; not every combination makes sense.
- **FACT:** compatibility is authored on each reasoning card: a card names the contexts it allows (and, for some designs, a specific scenario). The picker may only choose a context from the card's own list.
- **Body:** "Some combinations make sense (a laboratory board and a distance problem); others do not (a history setting with an optimisation task). Each reasoning pattern carries its own list of allowed settings, so the brief always makes sense. The topic and level set by the exam plan never change."
- **Visual:** a compatibility grid, ticks for allowed cells, crosses for blocked ones, with the plan's topic and level shown as a locked bar on top.
- **Takeaway:** Mutation is controlled combination, not a free mix.
- **Next:** Split the problem.
- **Distinguish (add as a callout):** this is semantic mutation (the idea of the question changes). It is not shuffling question order or option order, which ASTRA also does for exam codes, and which does not change what is asked.

## Slide 5 - Decomposition: two sub-problems

- **Pillar:** 3 Decomposition. **Evidence:** user's notes.
- **From previous:** We have a representation; what stops us from using it?
- **Body:**
  - Sub-problem A, generation: how do we make Composer choose different tuples without losing the quality instructions?
  - Sub-problem B, data: where do the values of each dimension come from when we have few sample papers to learn from?
- **Visual:** a tree: root "Diverse questions" -> A "Spread of choices" and B "Supply of dimension values" with one arrow B -> A.
- **Takeaway:** A is solved by assigning a packet; B is solved by augmentation.
- **Next:** What was the obvious option for A?

## Slide 6 - Decomposition: the obvious option, and why not

- **Pillar:** 3 Decomposition. **Evidence:** user's notes (reasoning) + history-derived (one data point).
- **From previous:** Sub-problem A.
- **Body:** Obvious option: load many sample questions, e.g. 30 samples to make 10 questions. We rejected it for three reasons from the user's notes: it costs more input, it depends on a large data supply we do not have, and the AI may still repeat because 30 samples are not enough variety.
  - History-derived data point (optional, one run): in a lab trial, adding a full reference paper to the writer's input raised its input from about 8,600 to about 30,700 tokens (cache included). The questions changed a few situations, but kept following the reference model and numbers.
- **Visual:** left "30 samples -> 10 questions" with a token bar growing; right "1 packet -> 1 question".
- **Takeaway:** More examples cost more and do not widen the choices.
- **Next:** The alternative we chose (also compare with the table at the end).
- **Caveat on slide:** single lab run, small model setting, not a controlled comparison.

## Slide 7 - Design: mutation assigns one value per dimension

- **Pillar:** 4 Algorithmic design. **Evidence:** user's notes + design proposal; history shows the implemented form in slide 9.
- **From previous:** Replace "Composer picks" with "the plan picks".
- **Body (steps, plain words):**
  1. The exam plan fixes each application-level slot's topic and level. (Fact: the picker is switched on per exam and covers application-level cells.)
  2. For each slot, the system chooses one authored reasoning card and one of its allowed settings, preferring the (reasoning, setting, rule) combination used least so far; it also tries to keep different reasoning families within one paper. Ties are broken by a seed, so a run can be replayed.
  3. The choice becomes a short brief for that slot: the reasoning required, the shortcut to avoid, the constraints, and the setting. For multiple-choice slots the card also lists the common mistakes the wrong options should trap.
  4. Composer writes the question inside the brief, keeping the topic and level.
- **Visual:** flow diagram: Plan slot -> Packet picker (dimension lists on the side) -> Composer -> question. Show "random seed" as a small dial feeding the picker so a run can be replayed.
- **Takeaway:** The variety is decided before writing, by a rule that can be replayed.
- **Next:** What does this look like on a real slot?

## Slide 8 - Running example: one packet, one question, one output

- **Pillar:** 4. **Evidence:** user's example (constructed, not a recorded run).
- **From previous:** A worked packet.
- **Body:**
  - Slot: Geometry, application level.
  - Brief (constructed from the real card fields: reasoning, setting, shortcut to avoid): reasoning "connect several parts into one model", setting "laboratory", shortcut to avoid "guessing the answer from the picture".
  - What Composer might write (constructed illustration): "In a school laboratory a board is a rectangle 2 m wide and 1.5 m tall. A sensor sits at the lower-left corner; a cable must reach the upper-right corner. How long is the cable?" Then the student must connect the board (rectangle) to the distance (line) to the right triangle; answer 2.5 m (checked: 1.5-2-2.5 right triangle).
  - Same slot, another packet: "home + decompose the given data + geometry" gives a different story with the same learning goal.
- **Visual:** left packet card; middle drawing of the board with the diagonal; right "What the teacher sees": question text, answer, step-by-step solution, and "Packet used" tag.
- **Takeaway:** The packet changes the setting and the thinking, not the topic or level.
- **Next:** Where do the values come from?
- **Caption required:** "Constructed example; ASTRA's real output screen should be pasted here by the user if a real run exists."

## Slide 9 - What an earlier attempt tried and what it showed

- **Pillar:** 4. **Evidence:** history-derived (do not name the earlier product).
- **From previous:** Has this ever been built?
- **Body (neutral):**
  - Attempt 1: add authored construction notes per question type, one per slot, best match by topic. Result: notes helped structure, but the same notes tended to repeat across exams.
  - Attempt 2: choose the notes by seeded random order among topic-compatible ones. Same seed gives the same choice, which lets us replay a run.
  - Attempt 3: a card for each reasoning family with its allowed contexts; the picker prefers the least-used family, context and rule so far, and ties are broken by the seed. Only compatible families and contexts are used.
  - Offline check (measured, no AI call): across 128 consecutive draws, keeping the usage history reached all 64 cards; resetting the seed each time reached only 57 of 64.
  - Lab trial (history-derived, single blind rating, confounded): on a pair of papers, a blind rater counted 5 distinct families and contexts before and 15 after, with the card set also enlarged at the same time. This does not isolate the picker.
- **Visual:** a 3-step timeline; below it a bar showing 57/64 vs 64/64.
- **Takeaway:** The picker covers more of the pool; whether teachers see better variety is not yet measured.
- **Next:** The data side.
- **Note:** the 5-to-15 figure is optional; recommend citing only as "a pilot observation".

## Slide 10 - Data supply: LLM augmentation from real questions

- **Pillar:** 4 (sub-problem B). **Evidence:** user's notes + design proposal; history confirms the transformation catalogue.
- **From previous:** Few real papers; hand-extracting dimensions is slow.
- **Body:** "Take a real question, ask an LLM to apply a known transformation, and keep the same packet with a different question." Transformations:
  - Forward -> inverse: given the result, ask for the data.
  - Changed viewpoint or context: same structure in a new setting.
  - Changed target, added condition, changed representation (table vs graph), multi-stage, threshold comparison, counter-example.
  - Changing numbers or names alone is not a new variant.
- **Worked example (constructed; answers hand-checked):**
  - Source: urn with 3 red and 2 blue balls, draw twice with replacement. P(both red) = (3/5)^2 = 9/25.
  - Inverse: "An urn has 5 balls, r are red. Two draws with replacement give P(both red) = 9/25. Find r." (r/5)^2 = 9/25 gives r = 3.
  - Changed target: "at least one blue" = 1 - 9/25 = 16/25.
  - Changed context: a quality check on 5 items, 3 of them good, same method, new story.
  - Not a safe variant: removing replacement gives 3/10 and changes the method; it needs a plan that authorises the change.
- **Visual:** one source card in the middle with four arrows to variant cards, each with a check mark "answer recomputed".
- **Takeaway:** One real question yields several packets of data.
- **Next:** How do we trust the generated variants?

## Slide 11 - Augmentation procedure and its checks

- **Pillar:** 4. **Evidence:** history-derived (checks existed in the data process) + design proposal.
- **From previous:** An LLM proposes variants; what keeps them honest?
- **Body (steps):** pick a source question -> propose a variant with a named transformation -> reject if too similar to the source (similar wording after hiding numbers) -> solve independently and compare answers -> a person reviews before it is kept -> store with its source and transformation name.
  - For subjects that need real sources (history, geography data, quoted law), only the question and presentation change; the source text and figures stay real and are cited.
  - Principle: the LLM drafts; checks decide.
- **Visual:** pipeline with four gates and a reject arrow back to "propose".
- **Takeaway:** Automate drafting, not the definition of valid.
- **Next:** Where this idea is used elsewhere, then limits.

## Slide 12 - A known pattern, trade-offs and honest limits

- **Pillar:** 4. **Evidence:** needs source for general claims; sources verified below.
- **Body:**
  - Known pattern: language models are used to expand a small seed set of examples. Self-Instruct (Wang et al., 2022) generates new tasks from a small seed set and filters invalid or too-similar ones. Evol-Instruct (Xu et al., 2023) rewrites instructions step by step into new, harder ones. MetaMath (Yu et al., 2023) bootstraps new math questions by rewriting existing ones from several perspectives. Our use differs: we augment for a fixed topic and level and verify the answers.
  - Trade-offs: needs curated lists of dimensions and allowed combinations; some generated variants will be rejected; extra review time.
  - Limits: no measured claim that exams are more diverse or better; compatibility rules are hand-made; the picker only spreads the pool, it cannot make Composer write a good question.
  - Future test: same plan, same sources, compare no-packet / packet / packet + augmentation on accepted variants, distinct reasoning families, near-duplicates, and review time.
- **Visual:** left a small "lineage" strip of the three cited works; right a two-column "What we know / What we do not know".
- **Takeaway:** Useful, principled, and not yet proven.
- **Next:** Section 04 (generation and verification pipeline).

---

## Alternatives tried or considered

| Alternative | What it does | Pro | Con / why not | Status |
|---|---|---|---|---|
| Load many samples (30 for 10) | More examples in context | Simple | More tokens, needs large data, still repeats; one lab run: input ~8.6k to ~30.7k tokens, situations only partly changed | Rejected (user's reasoning; one history data point) |
| Let Composer choose freely | Instruction text asks for variety | No extra machinery | Composer drifts to the sample | Observed failure (user's notes) |
| Best-match authored construction notes | One note per slot | Gave structure | Same notes recur across exams | Early attempt (history) |
| Seeded order among compatible notes | Random but replayable | Variation, replayable | Only picks from the existing pool | Tried (history) |
| Least-used family/context/rule picker with seed tie-break | Balanced coverage | 64/64 vs 57/64 coverage offline | Needs card data; exact variety seen by teachers not measured | Chosen direction (history; design) |
| Shuffle questions/options | Reorder only | Needed for exam codes | Not semantic variety | Different purpose |
| Hand-write all variants | Full control | Highest quality | Slow, few papers | Not scalable (user's notes) |
| LLM augmentation with checks | Draft variants by transformation | Cuts drafting effort | Needs verification; effort saving not measured | Chosen (user's design) |

## Private provenance (not for slides; do not show product or repo name)

| Item | Date | Reference | Used for |
|---|---|---|---|
| Authored construction notes per slot | 2026-11-06 | commit a24da3f70, Grading_Tools/exam_generator/profile_guidance.py | Slide 9 attempt 1 |
| Seeded selection of compatible notes | 2026-11-08 | commits 8e4dd80f7, e19aabea2 | Slide 9 attempt 2 |
| Reasoning cards, least-used picker, seed tie-break | 2026-11-10 | commit 1ccd9b394 (and port be9558ef1), reasoning_plan.py | Slide 7, 9 attempt 3 |
| Cross-paper rotation and 5-to-15 pilot note, K10 full-reference test, 8,648 to 30,673 tokens | 2026-11-10 | commit f97e40171, docs/release/toan-haiku-context-handoff-2026-11-10.md | Slides 6, 9 |
| 128 draws, 64/64 vs 57/64; 35 families with at least 2 author variants | 2026-11-11 | commit e05dbdf50, Grading_Tools/docs/data/TOAN-PREPILOT-20261111.md; tests in test_profile_prepilot.py | Slide 9 |
| Context proposal experiment (full catalogue) | 2026-11-09 | commit 566a64c62, docs/release/toan-context-proposal-2026-11-09.md | Slide 6 |
| Variant preview and rotation | 2026-11-11 | commit 52b6ec802 | Slide 9 |
| Copy measure kept audit-only | 2026-11-06 | commits 8d49b8142, 7974ec752 | Not on slides (resemblance to a reference is not a teacher flag) |
| Technique catalogue (13 transformations) and similarity reject at 0.80 | 2026-11-29 | docs/audits/2026-11-29-handoff/02_DATA_AUDIT.md section 2.1-2.2 | Slides 10, 11 |
| Real-source augmentation rule | 2026-11-23 | commits ed2e684bc, de6a277a0; docs/plans/DESIGN-2026-11-23-passage-source.md 3A/3B | Slide 11 |
| Matrix-topic "synthesis" step (a different thing; do not confuse) | 2026-11-02 | commit 2dfebd2c7 | Excluded |
| User's own words | n/a | docs/slides/ASTRA-CT-revision-inputs/VERBATIM-USER-INPUTS.md lines ~855-882 | Authority for slides 1-5, 7, 10 |
| Prior fragment | n/a | docs/slides/ASTRA-CT-planning-development/planning-story.md P5, P6 | Urn example arithmetic |

## Open questions for the user

1. RESOLVED by the user on 2026-12-01: describe the mechanism as it really is (a replayable picker over authored reasoning cards, varying reasoning/setting/rule; topic and level fixed by the plan). Remaining check: whether that code is part of ASTRA's own repo; if not, slide 9 must say it was built and measured in an earlier effort.
2. May I cite the 5-to-15 pilot observation and the 64/64 vs 57/64 offline coverage? Both come from an earlier effort and have limits; if they are not ASTRA evidence, drop slide 9's numbers.
3. Do you have a real ASTRA output screen showing the packet or varied questions for slide 8? Otherwise it stays labelled as constructed.
4. Which three or four dimension values do you want on slides 3-4, and which pairs are forbidden?
5. Is the 30-samples option rejected from reasoning only, or did you test it? Slide 6's token figure is one lab run.
6. Should augmentation be shown as already running or as a design? The history has a technique catalogue and similarity check at data-building time, not inside the app.

## Claims I could not verify

- "The more instructions, the more the AI copies" is the user's observation; no source or measurement found.
- No measured diversity benefit of packets or augmentation was found; none is claimed.
- The 5-to-15 figure: a single blind-rated lab pilot, with the card set also enlarged; not replayed here.
- The 128-draw coverage figure comes from the handoff note; I did not rerun it.
- The 8,648 to 30,673 token figure: a single lab run from the handoff note; not replayed.
- Literature: I opened the arXiv abstract pages for Self-Instruct (2212.10560), WizardLM / Evol-Instruct (2304.12244) and MetaMath (2309.12284). The MetaMath abstract page confirmed rewriting questions from multiple perspectives; I did not confirm that it specifically uses backward (inverse) questions, so do not claim that. I did not search for taxonomy-guided data work; add only after a source check.
- The ten-plus ways to make a question is the user's pattern; the catalogue in the history lists 13 techniques, but that is an internal list, not a source.
