# Exam Modeling — slide plan (draft, 1 December 2026)

Scope: plan only. No pptx, no Drive edits, not committed. English slide text. ASTRA only.
Flow follows the four pillars in order: Pattern recognition (E1-E2), Abstraction (E3-E4), Decomposition (E5-E6), Algorithmic design (E7-E8), then a recap (E9).
Evidence legend: measured / from the user's notes / design proposal / needs source.

## Design-pattern decision (justify before the slides)

What an exam model must do: (a) hold a nested paper; (b) treat three question types through one interface; (c) let each type have its own authoring recipe; (d) let the exam profile decide which types are legal.

| Option | Where it fits | Where it falls short for us | Verdict |
|---|---|---|---|
| Composite | Paper -> section -> group -> question, whole and parts treated alike | Says nothing about how each type is authored | KEEP, for structure (decomposition) |
| Factory Method | One place decides which kind of question to create from a slot's type | Creates objects only; does not fix the order of authoring steps | KEEP, as the "pick the right author" step |
| Template Method | Same ordered skeleton for every type (frame, draft, key, self-check); each type overrides only the steps that differ | Fixes the skeleton at design time, so a type that needs a different order is awkward; more steps make it harder to maintain | BEST FIT for "how a question is produced", because all three types really do follow the same order of steps |
| Strategy | Swap a whole algorithm per type or per profile | Each recipe is rewritten whole; shared steps get duplicated | Strong alternative; use if a profile must swap a recipe at run time |
| Abstract Factory | A matched family of objects per exam | Over-engineered: we have one family | Reject |
| One big switch on type | Quick to write | Every new type or profile edits the same code; invalid mixes found late | Rejected obvious option |

**DECIDED by the user (2026-12-01): Template Method + Factory Method. Strategy is dropped from the story (mention only as the rejected alternative). Composite is not a chosen pattern: describe the nested paper/section/group/question shape in plain words ("nested folders") and do not name it as a pattern on the slides.**

Original recommendation (superseded where it differs): Composite for the shape, Factory Method to choose, Template Method for the shared authoring order. The earlier fragment used Strategy; Template Method is proposed here because our three types share a skeleton, and the open question list asks the user to confirm. Plain-language names for non-technical readers: "nested folders" (Composite), "the right author for the job" (Factory Method), "one checklist, different details" (Template Method).
Source for definitions: refactoring.guru/design-patterns/template-method (skeleton in a base class, steps overridden by subclasses; Factory Method is a specialization and can be a step inside Template Method); SourceMaking Template Method page (Strategy changes one object's logic; Template Method changes the structure of a whole class). Earlier-fragment source: Microsoft MSDN Magazine, July 2005 (Composite, Strategy).

## Running example (one example through the section)

Chemistry paper, organic only. Shared passage: "A sample contains ethanoic acid, CH3COOH." Three question types over it:
- MCQ: "Which functional group is in CH3COOH?" A. hydroxyl B. carbonyl only C. carboxyl (correct) D. amine. Distractors: A traps "sees OH, stops reading"; B traps "sees C=O, ignores OH"; D traps "confuses N and O groups". Constructed, not measured.
- True/false group (4 statements a-d about the sample), e.g. "It turns blue litmus red": true.
- Short numeric: "Molar mass of CH3COOH in g/mol (round to integer)": 60.
Optional Math alternative (already approved in earlier notes): f(x)=x^3, f'(2): correct 12; 8 evaluates f; 6 uses 3x; 4 drops the 3. All constructed.

---

## E1 — Pattern recognition: how exams are built, as observed

- Pillar: 1 Pattern recognition. Evidence: from the user's notes (original pattern 3); the two new patterns are needs source / constructed.
- From previous slide: The coarse workflow showed that every later step needs one shared description of an exam, so first we look at what real exams repeat.
- Title: "Patterns we observe in how exams are put together"
- Body (ONLY observed statements, S + frequency + V + O; no solutions):
  1. Exam papers always divide their questions into sections.
  2. Exam papers frequently place several questions under one shared passage or stimulus.
  3. Exam papers usually mix a few fixed question types: multiple choice, true/false groups, short numeric answers.
  4. Each question type always carries a different answer shape (one letter, four yes/no decisions, one number).
  5. Exam authors often write wrong options that copy a typical reasoning mistake.
  6. Each exam family (THPTQG, V-ACT) always fixes which types may appear, how many questions, and how long.
- Beyond the opening patterns: the opening trio said questions "use standard formats and groupings" in one line. Here that line is unpacked into six separate, checkable observations about structure, types, answer shapes and wrong options.
- Visual: three real-looking exam page crops (constructed) with colored highlights: a section header, a passage with two questions, a true/false block. Caption labels the highlight, no arrows, no solutions.
- Takeaway: An exam is repeated structure plus a few repeated question types.
- Next: E2 gives one concrete exam so the patterns can be seen in a single place.
- Measurement note: counts per exam family can be taken from official sample papers (see Open questions).

## E2 — Pattern recognition: the same patterns in one exam family

- Pillar: 1. Evidence: official format facts (public sources); counts per subject from the search result below need source check.
- From previous slide: The six patterns were general; this slide shows they hold in two real exam families.
- Title: "What THPTQG and V-ACT papers repeat"
- Body: table, observed facts only.
  | Observation | THPTQG (2025 format) | V-ACT 2026 |
  | Question types per paper | Up to three objective types (multiple choice, true/false, short answer); language and history differ | Multiple choice only |
  | Questions per paper | Fixed by subject (e.g. Chemistry 18 + 4 + 6; history has no short-answer part per search result; verify) | 120, all multiple choice |
  | Options | MCQ 4 options, 1 correct; true/false has 4 statements | 4 choices, 1 correct |
  | Short answer | A final numeric response, not an essay | Not used |
  | Repeats across papers | Layout, counts, duration | Layout, counts, 150 minutes |
- Visual: two stacked "paper skeleton" bars, THPTQG (three colored blocks) and V-ACT (one long block), same legend.
- Takeaway: Both families repeat their skeleton; they differ in which types they allow.
- Next: E3 asks what we must keep and what we can ignore, to describe all of this.
- Note: the "up to 4-character short answer" rule appears in the user's brief but I could not find an official source (see unverified list). Show it only as "a length rule that depends on the exam profile".

## E3 — Abstraction: what we keep and what we ignore about an exam

- Pillar: 2 Abstraction. Evidence: design proposal, built on the user's notes (data specification, patterns).
- From previous slide: The observed patterns say structure and type repeat, wording and layout do not.
- Title: "What an exam model keeps, and what it ignores"
- Body: two-column table.
  | Keep (it changes how we generate or check) | Ignore (it does not) |
  | Section order, question counts, score weights | Fonts, page layout, numbering style |
  | Which questions share a passage | Exact wording of one old question |
  | Question type and its answer shape | The file format it came from |
  | Which wrong option targets which reasoning error | Colors, logos, headers |
  | Source links, visuals, key link, review and approval state | Anything not needed to produce or check a question |
- Visual: a funnel: a photo of a real exam page on the left, a clean "skeleton" card on the right; the ignored items fall away.
- Takeaway: Keep the relationships and answer rules; drop the surface.
- Next: E4 turns "keep" into a small set of object kinds.
- Ties to the user's notes: matrix addresses, groups, visuals, key links, approval state must not be flattened to plain strings.

## E4 — Abstraction: the exam as a small family of objects

- Pillar: 2. Evidence: design proposal; field list from the user's data specification (from the user's notes); names are conceptual, not verified implementation types.
- From previous slide: Now the kept items need a shape that every question type can share.
- Title: "One shared question contract, three answer shapes"
- Body: shared contract (plain words): identity, section, group, topic, difficulty, score, stem, visual, source links, type, answer. Table of answer shapes:
  | Type | What the author writes | What the key holds |
  | Multiple choice | Stem + 4 options (a-d) | One letter |
  | True/false group | Stem + 4 statements (a-d) | Four true/false values |
  | Short numeric | Stem only | One number (length/format rule from the exam profile) |
- Class sketch for the visual (no code): an abstract "Question" box with three children "MultipleChoice", "TrueFalseGroup", "ShortNumeric"; an "ExamPaper" box holding "Section" boxes holding "Group or Question".
- Visual: UML-like but plain-language boxes: "Paper contains Sections; a Section contains Questions or Groups; every Question has a Type and a Key".
- Takeaway: Every question looks the same from outside; only its answer shape differs.
- Next: E5 breaks the paper into levels.

## E5 — Decomposition: from a paper down to its parts

- Pillar: 3 Decomposition. Evidence: from the user's notes (data spec: group = pair of format and array of questions); Composite analogy is a design proposal.
- From previous slide: The contract is the unit; now we place units inside a paper.
- Title: "Breaking an exam into levels"
- Body: Paper -> Sections -> Question groups -> Questions -> Parts (an option, a statement, or a numeric answer). Rule: a group never splits (shared passage stays with its questions); a part is addressed by question + position (e.g. Q2-statement b).
- Plain explanation of Composite: "nested folders: you can count, check or print a whole section the same way you do one question."
- Compare obvious vs ours: Obvious: a flat list of questions. Fails: loses sections, shared passages, partial scoring of a true/false group. Ours: nested levels; the passage lives once at group level.
- Visual: tree diagram with the Chemistry paper: Paper > Section I (MCQ) > Group "ethanoic acid passage" > Q1 (MCQ, parts a-d) ; Section II (T/F) > Q2 (parts a-d); Section III > Q3 (one number).
- Takeaway: Structure lives in the nesting, so the whole paper and one option are handled the same way.
- Next: E6 splits the leaves by question type.
- Note: whether the app already implements this exact nesting is not verified; label "proposed model".

## E6 — Decomposition: three question types, three ways to author

- Pillar: 3. Evidence: official format facts (public); authoring steps are a design proposal; distractor guidance from teaching literature (Waterloo guide).
- From previous slide: The leaves are not alike; split them by type.
- Title: "Each question type has its own way of being written"
- Body: table.
  | Type | Author must produce | Typical trap to design for | Check |
  | MCQ (4 options, 1 correct) | 1 correct + 3 distractors, each from a plausible reasoning error | Two options both correct; a distractor nobody would pick | Exactly one option matches the key |
  | True/false group | 4 independent statements, mixed truth | All four obviously true; statements depending on each other | Each statement judged on its own |
  | Short numeric | A question whose answer is one number | Several valid forms (0.5 vs 1/2); unit or rounding missing | Number fits the profile's length and format rule |
- Compare obvious: one generic "write a question" step for all types fails because a rule right for one type (one correct option) is wrong for another (four separate truths).
- Visual: three columns with a miniature of each answer sheet (bubbles A-D; four T/F toggles; a row of number boxes).
- Takeaway: The type decides what "a correct question" means.
- Next: E7 shows how one common procedure still serves all three.

## E7 — Algorithmic design: one checklist, a different recipe per type

- Pillar: 4 Algorithmic design. Evidence: design proposal; no benchmark for this schema.
- From previous slide: Types differ in details, but the order of work is the same.
- Title: "The same steps for every question; each type fills them in its own way"
- Body: common steps: (1) read the slot (type, topic, level, score, group) (2) pick the right author for the type (3) draft stem and answer parts (4) build the key (5) check the type's own rule (6) hand over to the shared review. Table of which steps differ:
  | Step | MCQ | True/false | Short numeric |
  | Draft parts | 1 correct + 3 error-targeted distractors | 4 statements, mixed truth | None (stem only) |
  | Key | One letter | Four values | One number |
  | Check | Exactly one option matches | Each statement judged separately | Fits the profile's format |
- Pattern explanation: "Template Method = a fixed checklist where each type may rewrite only the lines that differ. Factory Method = the clerk who hands the slot to the right author."
- Compare with alternatives: Strategy (swap a full recipe; duplicates the common lines), big switch (editing one place for every change), Composite (shape only). Ours: Template Method + Factory Method.
- Visual: horizontal 6-step ribbon; steps 3, 4, 5 are highlighted and split into three colored lanes (one per type); steps 1, 2, 6 are one shared block.
- Takeaway: Share the order of work, specialize only the steps that differ.
- Next: E8 follows one Chemistry question through it.

## E8 — Algorithmic design: one question traced end to end

- Pillar: 4. Evidence: constructed example (not an ASTRA output, not a measured frequency); derived from public teaching guidance on plausible distractors.
- From previous slide: A concrete trace shows the checklist doing real work.
- Title: "One Chemistry multiple-choice question through the checklist"
- Body: Slot: MCQ, organic, level medium, group "ethanoic acid". Draft: "Which functional group is in CH3COOH?" Key C (carboxyl). Distractors with the error they target: A hydroxyl (stops after seeing OH), B carbonyl only (ignores OH), D amine (mixes up N and O groups). Check: exactly one option matches; each distractor has a stated error; options are of similar length and form. Result: passes, or goes back to the draft step with the failed rule named.
- Visual: the question card in the center, with arrows to a small "why this option is wrong" label under each distractor, and a row of green/red check marks along the bottom.
- Takeaway: A designed question can explain why each wrong option is wrong, which makes it checkable.
- Next: E9 summarizes and hands the model to Input Processing.

## E9 — Recap: what exam modeling gives the rest of the system

- Pillar: all four (summary). Evidence: design proposal.
- From previous slide: We went from observed exam patterns to a question that can be checked.
- Title: "Exam modeling in one picture"
- Body: four rows, one per pillar: Patterns (what exams repeat) -> Abstraction (keep structure, type, answer shape) -> Decomposition (paper to parts, three types) -> Algorithm (one checklist, per-type steps). One sentence on what the next parts receive: Input Processing fills the model; Generation fills and checks it.
- Obvious vs ours (summary): one flat list and one generic prompt vs nested paper + common contract + type-specific steps.
- Visual: the paper tree on the left; the six-step ribbon on the right; a bracket labelled "shared by all later parts".
- Takeaway: Model the exam once; everything else reads and writes it.
- Next: Input Processing.
- Evidence note: no benchmark exists for the model itself; downstream pipeline results belong to later sections.

---

## Open questions for the user

1. Pattern choice: is Template Method + Factory Method (with Composite for shape) acceptable, replacing the earlier Strategy framing? Or keep Strategy to match the earlier fragment (E7 would swap one name)?
2. Short answer: what is the exact rule in your design (the "character limit")? Is it per profile (e.g. 4 characters in THPTQG) and where is it written (code or notes)?
3. Which subjects' real counts (Chemistry 18/4/6, Math 12/4/6) should appear in E2? Do you want the table per subject or one example?
4. Is the Chemistry running example fine, or use the Math derivative example (E8 can swap)?
5. Is "parts" (option, statement, numeric answer) the right word for the lowest level, or do you prefer "answer slots"?
6. Do you want the six patterns trimmed to three on E1 to keep the slide light?
7. Should T/F scoring (0.1/0.25/0.5/1) be shown? It depends on part-level modeling and may need a source.

## Claims I could not verify

- "Short answer is limited to 4 characters": no official source found in my search; do not state as a universal rule.
- Per-subject question counts (Chemistry 18+4+6, Math 12+4+6, History 24 and no part III): from a secondary news summary of the Ministry's decision, not the decision text; check Decision 764/QD-BGDDT or the sample papers.
- T/F scoring (0.1 / 0.25 / 0.5 / 1 point): secondary sources only.
- Frequency words in E1 ("often", "usually", "always") are qualitative; the "always" in observations 1 and 6 needs a check against official sample papers across subjects.
- Distractor error targets are constructed, not measured student error rates.
- Whether ASTRA's code already implements the nested paper, the shared contract or any named pattern: not verified; all pattern names are analogy and proposal.
- Search gave Template Method vs Strategy and Factory Method claims (refactoring.guru, sourcemaking.com); I did not find a Composite source in this search, so Composite rests on the earlier MSDN 2005 citation.
