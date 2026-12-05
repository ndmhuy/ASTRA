# ASTRA opening r05 — Exam Modeling zoom

Date: 1 December 2026. Owner lane: Exam Modeling. English-only ASTRA content. This is a 4-slide editable fragment to insert after the coarse decomposition and before Input Processing.

## Scope and evidence boundary

This zoom explains why the proposed exam model needs explicit types, scope profiles, shared groups and format-specific strategies. It uses the public primary evidence listed in `exam-modeling-public-evidence.md`: the 2005 MSDN article for the **Composite** and **Strategy** design analogies; the Ministry's 2025 structure notice for the three objective formats, four-statement true/false and short-answer distinction; the official VNU-HCM CETQA 2026 introduction for a 120-question, 150-minute MCQ exam; the official sample instructions for four choices and one correct answer; and Waterloo's teaching guide for plausible misconception-targeted distractors.

Those public sources support official format facts and explain the design analogies. They do not prove that ASTRA currently implements the proposed GoF-like hierarchy, a `QuestionStrategy` interface, or any particular runtime type names. The slide body marks these as **PROPOSED MODEL** where needed. No benchmark result is invented for Exam Modeling. The supplied pipeline benchmark is about later generation/verification configurations and does not measure this schema.

The user-facing population remains **users/exam authors**. A teacher, reviewer or approver may occupy a role in a workflow, but the model is not restricted to teachers. `V-ACT 2026 = 120 MCQ` is a scope/format fact from the official introduction, not a claim that every exam uses all three THPT objective formats.

## M1 — One exam is a structured object, not a bag of questions

**Connecting description.** The coarse workflow needs a shared model before input can be processed or a question can be generated.

**Core idea.** A paper is a composite: a whole contains sections; a section can contain ordinary questions or a shared-stimulus group; each question keeps its identity, format and links. “Composite-inspired” is a design analogy for treating a whole and its parts consistently, not a claim about an ASTRA class hierarchy.

**Concrete passage illustration.**

> **Shared passage:** “A laboratory sample contains ethanoic acid. The author asks users to identify the functional group and interpret the titration result.”

This one passage can support a group with Q1 (functional group) and Q2 (titration interpretation). The group boundary and passage link belong in the model; copying the passage into two unrelated questions would lose that relationship. The passage is constructed for explanation and is not an official sample or application output.

**Proposed logical shape.** `Paper → Section → SharedStimulusGroup? → Question`. A paper also carries exam-family/profile constraints and a canonical question/key relationship. A section may contain direct questions or grouped questions; it must not be inferred that every question is independent.

**Why this decision.** A flat array makes shared passages, section boundaries and later review links easy to lose. The composite analogy gives the model a stable place for those relationships before format-specific behavior is chosen.

**Takeaway.** Model the relationships that make a paper an exam, not only the list of stems.

**Transition.** Once the structure is explicit, scope profiles must decide which formats and rules are allowed in that paper.

**Notes.** Proposal: `Paper`, `Section`, `SharedStimulusGroup`, `Question` are conceptual names for this slide, not verified ASTRA runtime types. Source: public Composite analogy in the cited MSDN article; original user data specification requires sections, groups, question identity, visuals, scores, sources and key links. No benchmark claim.

## M2 — Scope profiles decide what a paper may contain

**Connecting description.** Structure alone is not enough: the same question record must obey the selected exam family's allowed formats and constraints.

**Scope profile.** A profile is the rule set selected for one paper: allowed question formats, section shapes, timing, scoring, option/statement rules and answer encoding. It is a proposal for organizing constraints, not a verified implementation contract.

| Profile example | Publicly grounded format facts | Modeling consequence |
| --- | --- | --- |
| **THPT 2025 objective formats** | The Ministry notice describes up to three objective formats; language exams use MCQ; true/false has four statements; short-answer is a final response rather than an essay. | A profile can allow different formats and attach their own structural and answer rules. It must not force all three formats into every paper. |
| **V-ACT 2026** | VNU-HCM's official introduction describes a 120-question, 150-minute, paper-based MCQ exam; the official sample instructions use four choices with one correct answer per question. | The V-ACT profile is `120 MCQ`, not a mixture of MCQ, true/false and short-answer. Its count and timing are profile data, not universal defaults. |
| **User-created or other supported profile** | The current source set does not establish a universal format. | Keep the profile explicit; do not invent a short-answer character limit or borrow THPT rules into another profile. |

**Why this decision.** If allowed formats are hidden in question code, invalid combinations are discovered late and the model quietly assumes one exam shape. A profile makes scope visible before generation and gives later checks a named rule set.

**Takeaway.** The paper chooses a profile; the profile chooses which question behavior is legal.

**Transition.** Different legal formats can still share one question contract if their generation and checking strategies remain explicit.

**Notes.** Official facts are sourced in `exam-modeling-public-evidence.md`; they are not ASTRA benchmark results. “Scope profile” and its fields are a proposed model. Keep V-ACT 2026 as 120 MCQ, and do not imply all exam profiles use all three THPT formats.

## M3 — One question contract, different format strategies

**Connecting description.** The model should share identity and provenance while allowing each format to generate and check its own answer shape.

**Proposed common contract.**

`QuestionContract = { id, section, group?, topic, level, score, stem, visual?, source_links, format, answer_shape }`

Every question carries the same purpose-level fields: where it belongs, what it tests, how it is scored, and what source/group/visual relationships it has. The contract does not force one answer encoding.

**Strategy analogy.** In the cited Strategy design analogy, the caller selects a compatible algorithm. Here the selected profile chooses a format strategy. This is a conceptual analogy, not evidence of a current ASTRA class or interface.

```text
QuestionContract
       │ selected by profile.format
       ├── MCQStrategy       → four options; exactly one correct key
       ├── TrueFalseStrategy  → four independent statements; four truth values
       └── ShortNumericStrategy → profile-specific numeric encoding/length rule
```

**Per-strategy responsibilities.**

- `MCQStrategy`: generate a stem and four options, then check that exactly one option satisfies the intended answer and that distractors remain plausible.
- `TrueFalseStrategy`: generate four separately addressable statements and check each truth value; four statements are not four separate questions.
- `ShortNumericStrategy`: generate one numeric response and check the selected profile's encoding and character/length rule. There is no universal four-character rule across all subjects or profiles.

**Why this decision.** One contract prevents identity/provenance drift; format strategies prevent a generic generator from applying MCQ assumptions to true/false or short numeric answers. The design rationale is proposed and unbenchmarked in this lane.

**Takeaway.** Share the question's identity and evidence; specialize the behavior that creates and checks its answer.

**Transition.** A concrete MCQ shows why the answer strategy needs designed checks rather than a list of four arbitrary choices.

**Notes.** The common contract and strategy names are proposed conceptual types. Public Strategy evidence supports the caller-selected-algorithm analogy only. Official format facts and the short-answer boundary are in `exam-modeling-public-evidence.md`. No implementation or benchmark result is claimed.

## M4 — A designed MCQ makes its checks visible

**Connecting description.** The format strategy becomes understandable when one question, its error-target distractors and its checks are shown together.

**Constructed illustration — not observed student frequency, not ASTRA output.**

> **MCQ:** If `f(x) = x³`, what is `f′(2)`?  
> **A.** 8  **B.** 6  **C.** 4  **D.** 12

Correct answer: **D. 12**, because `f′(x) = 3x²` and `f′(2) = 12`.

| Option | Designed error target | Check the strategy can perform |
| --- | --- | --- |
| A — 8 | Evaluating `f(2)` instead of differentiating | Substitute the derivative result and reject the mismatch. |
| B — 6 | Using `3x` instead of `3x²` | Re-derive the derivative from the stem. |
| C — 4 | Omitting the coefficient 3 | Re-derive and compare the exact numeric answer. |
| D — 12 | Correct derivative and substitution | Confirm exactly one option matches. |

The distractor rationales are deliberately constructed from plausible reasoning errors, following the cited teaching guidance; they are not claims about how often students make these errors. The exact-one-correct rule is grounded in the official VNU-HCM sample instruction. A future check can also test the question's type, option count, answer shape, score, source links and group membership.

**Takeaway.** A type-specific strategy makes a question's intended reasoning, error targets and validation boundary inspectable.

**Transition.** The model now gives Input Processing and the later Create Exam zoom a stable contract to populate and verify.

**Notes.** The derivative question, answer and distractor explanations are constructed solely for this slide. Waterloo supports plausible/conceptual distractors as guidance; it does not provide these frequencies. The official VNU-HCM sample supports four choices and one correct answer. This slide demonstrates a proposed check, not an executed ASTRA validation.

## Cross-check with neighboring fragments

The Patterns/Abstraction draft ends by making Exam Modeling a shared representation and explicitly warns that a common schema does not make grouped questions independent. M1 preserves that boundary and turns it into the paper/section/group/question relationship. The Formal/IO draft uses `K` for application knowledge and `AnswerKey` for the linked key; this fragment uses the same convention. M2 keeps V-ACT 2026 as 120 MCQ and avoids implying all profiles support all three objective formats. M3 keeps the Create Exam internals closed at the opening level; the later Planner/Retrieval and Generation/Verification zoom can consume this contract.

## Build and review status

The fragment is generated from `/Users/huynguyen/Downloads/astra-ct-template.pptx` via `template_helpers.py`. It uses native editable shapes, tables, connectors and notes. No Drive write, product code change, benchmark run or implementation claim is made. The builder performs package, bounds, notes and narrative-component checks; visual rendering is attempted separately when the local office converter is available.
