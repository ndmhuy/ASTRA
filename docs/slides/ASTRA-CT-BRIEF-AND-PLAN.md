# ASTRA presentation: your thinking, and the plan for the shared template

Slide content is English. Nothing in the slides may refer to any other project. This brief is for you and your team.

## 1. What you have asked for, in ten rules

1. **Your reasoning chain comes first.** Keep your own ideas and wording. Do not replace them with feature lists, role lists or benchmark tables.
2. **Every slide has a title that says what the slide is for.** Examples: "Decomposition of what, coming from where". Under the title, one plain sentence says what was concluded from the previous slide.
3. **Every slide has a closing line (the takeaway) and a link to the next one.** The reader should never have to guess.
4. **A "Pattern" slide contains only patterns.** A pattern is something we observed. Each is one ordinary sentence: subject + how often + verb + object. The solution goes on the next slide.
5. **Abstract and not technical.** A reader who is not technical must understand it. Use diagrams and tables, but explain each in words.
6. **Show the thinking as a comparison.** First the obvious option, then why it fails, then the pattern we observed, then the smarter choice, then the evidence.
7. **Evidence for every decision.** Numbers, with what was counted, and an honest limit next to each strong result.
8. **Great examples help.** Use one running example (the Chemistry "organic only" request, or the Math sample) and real app screens as proof.
9. **Revise the old deck first (using the teacher's feedback photos), then add the new features.** Do not rewrite what you wrote.
10. **When the diagram gets big, show a small map of where we are.**

## 2. The story spine you decided

**A. Problem definition**
- A1. Plain-language problem for teachers: what the app does, with a Request → Receive example.
- A2. Formal version: Given… produce… subject to…, with Input on the left and Output on the right. Inputs are split into two kinds: from the teacher, and from the app (approved corpus and preprocessed data). This split is already the first decomposition.
- A3. Abstraction of inputs and outputs: show the real file types first, then generalise.

**B. How we solve it (Computational Thinking)**
1. Pattern recognition: three patterns. Exam writing is combining knowledge inside fairly fixed templates.
2. From pattern to abstraction. Decide what we keep and what we ignore.
3. A coarse workflow: teacher input → process input → make exam → return.
4. Decomposition on that workflow into five cores:
   1. Exam modeling (shared by all)
   2. Input processing
   3. Planning and knowledge retrieval
   4. Generation and verification pipeline
   5. Wrapper (workspace, chatbot)
5. Zoom into each core. Each core follows the same shape: the sub-problem in plain words → obvious option → why it is not enough → patterns observed → our design → proof.

## 3. The smart decisions to show, and what is still missing for each

| Core | Obvious option we reject | Pattern we observed | Our decision | Proof you have | Gap |
|---|---|---|---|---|---|
| Input processing | One big AI reads every file | Files differ in role (matrix, sample paper, reference) and in how hard they are to read (an image is harder than text) | Sort each file by role and difficulty, then route it to the right reading step | Commit history of this module | I have not yet checked that the history lines up with the claims. A history-search worker is needed |
| Exam modeling | One shape for all questions | Three question types, each with its own way to build it. Example: a 4-option question has 1 correct answer and 3 wrong ones that each trap a common mistake | Treat a question as a "slot" with a type, the way a design pattern treats a family of objects with a common interface | Data spec you wrote | Your note says "think about OOP pattern". Candidate: Factory Method or Strategy (one interface, a different recipe per type). Choose and justify before slides |
| Diversity (mutation) | Put 30 sample questions in so the AI writes 10 | The AI copies the samples more closely the more instructions it gets | Preassign a "packet" (context + reasoning style + topic), e.g. laboratory + connect many facts + geometry | Your examples | No measured effect yet. Say so. Need history of what was tried |
| LLM augmentation | Extract features from real papers by hand | Few real papers, a question can be made in 10+ ways (forward, inverse, change of context) | Let the AI rewrite real questions with these transformations | Examples to create | Need before/after sample questions. No claimed benefit unless measured |
| Multi-agent pipeline | One AI writes everything in one call | A committee exists before every real exam. When a person keeps typing "refine it, make no mistakes", it is costly | Separate roles: Composer, Blind Solver, Illustrator, Reviewer, with one repair loop | Benchmark report (see §4) | Fact-check items in §4 |
| Chatbot | The AI works out how to use the app | Users phrase things in endless ways, but the app has a finite list of actions | A finite action list, then meaning first, then scenario study | Your three decisions | Real data from the app history is missing. "Simulated" numbers must be labeled as such |
| Failure cases | — | — | Case 1 (polynomial-only request) shows the problem was the corpus, not retrieval | Your analysis | Cases 2 and 3 are empty. Fill or remove |

## 4. Checks I recommend before numbers go on slides

- **Same-model blind spot.** You plan to cite Anthropic and OpenAI. I have not looked this up. We need a source before it appears on a slide.
- **"Keep saying 'not good, refine'" loop.** This is your observation. Say "observed in typical use", or find a source.
- **Fetch → Decode → Execute.** The CPU analogy is correct, but draw it only if each stage clearly maps onto ours (draft and draw first, then solve).
- **"About 10% wrong per 30-question batch".** This is a claim, not a measurement. Either measure it or label it as an estimate.
- **Four-way test (same/different context × same/different model).** Slides should show it only if you have numbers for all four. Otherwise say which ones were tested.
- **v2 numbers.** Your own text says "0 false alarms", but the table shows 2 false alarms for the sequential run and 0 for the parallel one. One wrong question also escaped flagging in both. Say "0 in the parallel run".
- **Scope of 98.5%.** It covers three 22-question calculus papers only. It is not all subjects or V-ACT.
- **Opus.** It was run only once at the old settings, and the Opus 5.5 sequential row mixes 2 and 3 drafts. Keep Opus in a note, not as a headline.
- **Retrieval replay (1 of 31 vs 31 of 31).** It is user-supplied. Say so on the slide.

## 5. What is wrong with the current shared deck (my honest read)

I read the text of the shared Google deck only. It is the 41-slide "Final Classroom" version: slides 17–23 have no text, and it follows the old order (benchmarks after design) instead of your story. I did not compare it to the 47-slide working file on Drive, so these are what the files say, not what I saw on screen.

- Problem, pattern and abstraction come before the pipeline, but the pipeline is shown as stages with no thinking chain.
- The chat decisions are presented as a design list. Your three decisions (finite action list, meaning before action, study the problem before patching) should come with Before/After and the trade-off.
- Pattern slides mix the pattern and its solution.

## 6. Plan for the shared template (multiple people editing)

**Before anyone edits (me and you, ~1 hour)**
1. You approve this brief. Fix the spine and the five-core names.
2. Agree the slide contract: title = purpose, one-line "from the previous slide", takeaway line, link to next, small map when needed.
3. Freeze the rules in §1 as a one-page style sheet and give it to teammates. The two skills already in `skills/` (`ct-presentation-design`, `ct-presentation-review`) are the draft.

**Phase 1: fix the old part (the teacher's feedback)**
- Opening, patterns, abstraction, decomposition, and the original slides 7–8, 11, 19–20, 23, per `RECONCILED-READING.md` §4. Done by whoever owns that part of the shared deck.

**Phase 2: one owner per core, working in parallel (one pass each)**
| Owner | Core | First task |
|---|---|---|
| A | Exam modeling | Choose the design pattern, draw the question family |
| B | Input processing | Search commit history, build the "obvious option vs ours" comparison |
| C | Planning + retrieval | One slide each: why topic-first and why Topic Packs, with the evidence you already hold |
| D | Generation + verification | The committee story, then agent by agent, then the benchmarks (fact-check §4 first) |
| E | Wrapper / chatbot | Three decisions as Before/After; real screen examples |
| F | Diversity + augmentation | Examples first, evidence only if measured |

Each owner stays inside their own slides in the shared doc. Nobody reorders slides without the coordinator.

**Phase 3: review (do not skip)**
- Cold read: someone who has never seen the project reads from slide 1 and says what they understood.
- Teacher-perspective read, evidence read (does each number have its count and limit?).
- Fix, then re-run the cold read on the final order.

**Phase 4: finish**
- A 3-slide recap: problem → decisions → proof.
- Speaker notes, rehearsal, Q&A backup slides for detailed benchmark tables.

## 7. Decisions I need from you

1. **Which file is the base.** The shared Google deck, or the 47-slide `ASTRA-CT-Working-EN.pptx` on Drive? I will not merge both.
2. **The design pattern for exam modeling** (Factory Method vs Strategy). I suggest Factory Method for "one interface, three recipes".
3. **Whether Opus stays on the slides** or moves to the notes. I suggest notes.
4. **Whether I should read the 47-slide working file and the full shared deck on screen** and write a slide-by-slide fix list.

Source records: `docs/slides/ASTRA-CT-revision-inputs/` (your verbatim messages, the teacher-feedback audit and the reconciled reading) and `docs/slides/ASTRA-CT-working/WORKING-STATUS.md`.
