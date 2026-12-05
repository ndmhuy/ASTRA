# ASTRA CT presentation — master slide plan (draft)

Status: plan only, no slides built, nothing uploaded. Source files: `01-exam-modeling.md`, `02-input-processing.md`, `03-mutation-augmentation.md` (full slide wording lives there). Rules and story spine: `../ASTRA-CT-BRIEF-AND-PLAN.md`. Slide text is English and mentions ASTRA only.

## 1. Order of the whole talk

| Part | Content | Source | Status |
|---|---|---|---|
| A | Problem definition: plain-language problem, Request → Receive, formal Given/Find, input/output abstraction | Group1 deck + opening files | Exists, being fixed per teacher feedback |
| B1 | Pattern recognition (three patterns) → Abstraction → coarse workflow → decomposition into five cores | Group1 deck | Exists, being fixed |
| C1 | Core 1 **Exam modeling** | `01` (9 slides) | Draft plan done |
| C2 | Core 2 **Input processing** | `02` (12 slides) | Draft plan done |
| C3 | Core 3 **Planning and knowledge retrieval** | Not drafted | Needs a plan |
| C4 | **Question diversity: mutation and LLM augmentation** (feeds the writer, so it sits before the pipeline) | `03` (12 slides) | Draft plan done |
| C5 | Core 4 **Generation and verification pipeline + benchmarks** | Your written material (one-shot → separate roles → parallel → old loop → targeted loop) | Needs a plan; your most important section |
| C6 | Core 5 **Wrapper: workspace and chatbot** | Your three chat decisions | Needs a plan |
| D | Failure cases, limits, conclusion | Your notes | Needs a plan |

Before each core, one **map slide** repeats the five-core diagram with the current core highlighted, and one sentence: "From the previous core we have X; this core answers Y."

## 2. Slide count and proposed cut

The three drafted sections hold 33 slides. That is too many for one talk. Proposed split: keep the main line short, move the rest to backup.

| Section | Main line | Backup |
|---|---|---|
| Exam modeling | E1 patterns, E3 keep/ignore, E4 object model, E6 three types, E8 traced example (5) | E2 exam families, E5 nested shape, E7 recipe detail, E9 recap |
| Input processing | S2 obvious option, S3 why it fails, S4–S5 patterns, S7 unified form, S8 routed process, S9 worked example, S10 history (8) | S1 locator, S6 keep/ignore, S11 trade-offs, S12 recap |
| Diversity | 1 copy pattern, 2 teachers' pattern, 3 three choices, 6 obvious option, 7 picker, 8 example, 10 augmentation, 12 limits (8) | 4 compatibility, 5 sub-problems, 9 earlier attempt numbers, 11 checks |

Main line about 21 slides for these three, plus the pipeline and benchmarks. You decide the final cut.

## 3. Same shape in every core

Each core follows one pattern so a reader always knows where they are: **Map → Obvious option and why not → Observed patterns (patterns only) → Abstraction (keep/ignore) → Algorithm and worked example → Evidence and honest limits → Link to next core.** Pattern slides contain only observed sentences. Solutions start on the next slide.

## 4. Decisions fixed so far

1. Exam modeling uses **Template Method + Factory Method** (one checklist for authoring a question, with the right author chosen per question type). Strategy appears only as the rejected alternative. The nested paper/section/group/question shape is described in plain words, not named as a pattern.
2. Diversity is described **as it really works**: authored reasoning cards; a replayable picker that prefers the least-used (reasoning, setting, rule) combination; topic and level fixed by the exam plan. It is not a free mix of context, thinking and content.
3. No measured diversity benefit is claimed anywhere. Augmentation is shown as a design plus a catalogue and checks, not a result.
4. No savings claim for input processing: no experiment compares one-call with routed reading.
5. Benchmark claims keep their counts: 98.5% (65/66) is three 22-question calculus papers; the parallel run had 0 false alarms, the sequential run 2; one wrong question escaped in both.

## 5. Open items, merged and de-duplicated

**Needed from you (blocks slide wording)**
1. Exam modeling E1/E2: keep six patterns or cut to three? Which subjects' counts on E2? Exact rule for short-answer length, and where it is written (no public source found).
2. Running example for the whole talk: Chemistry "organic only", or Math?
3. Does ASTRA's own repository contain the reasoning-card picker? If not, slide 9 must say it was built and measured in an earlier effort. Keep or drop the two measured numbers there (64/64 vs 57/64; 5 → 15 families, which is confounded)?
4. Do you have a real ASTRA output screen showing varied questions or the brief? Otherwise the diversity example stays labelled "constructed".
5. Is augmentation running in the app, or only a design plus a data-building process? (History shows only the latter.)
6. Is the "30 samples" option rejected by reasoning only, or tested? (One lab run: writer input 8.6k → 30.7k tokens.)
7. Input processing: patterns P7–P10 come from development history, not teacher interviews. Keep them, and say so?

**Still to plan (not yet drafted)**: planning and retrieval; the pipeline and benchmark story (including the committee pattern, the four context/model cases, and a fact-checked outside pattern); the wrapper/chatbot decisions; failure cases; conclusion.

## 6. Claims that must not go on slides until sourced

- "The more instructions, the more the AI copies": your observation, say "observed during development".
- Universal 4-character limit for short answers; per-subject question counts and true/false scoring (only secondary sources found).
- Outside patterns from well-known companies: only Anthropic's routing definition, FrugalGPT (abstract only), Self-Instruct, Evol-Instruct and MetaMath were checked. The same-model blind spot claim and the "keep saying refine" loop are still unsourced.
- Frequency words in the input patterns ("often", "usually") have no counts behind them.

## 7. Next steps

1. You answer the seven items in §5.
2. Draft plans for planning/retrieval, pipeline + benchmarks, wrapper, and failure cases, with the same shape (can run as parallel agents).
3. Fix the final cut (§2), then write slide text in the shared deck, one owner per core.
4. Cold-read review of the whole order before the final pass.
