# Independent CT lecturer review — full R06

Date: 1 December 2026. Computational Thinking (CT) lecturer perspective. **All 47 slides were read in presentation order**, including speaker notes and all five native charts' cached categories/values. This is a content/reasoning review, not a claim of rendered visual QA or a fresh benchmark/regrading.

## Reviewed artifact and authority

- Deck: `docs/slides/ASTRA-CT-working/R06-pending.pptx`, 47 slides. SHA-256: `4871418f7d597d3e950a7125576078a00fd05034b19b5b962c2ccdc9b49f7443`. Slide numbers below are the actual 1-based presentation order, not source-fragment numbers.
- Read first: `../ASTRA-CT-opening-r05/WRITING-CONTRACT.md`, including the latest observation-only Pattern Recognition and simplify/publish overrides.
- Method: `../ASTRA-CT-final/skills/ct-presentation-review/SKILL.md`; the writing contract overrides the skill wherever necessary. In particular, an observation leads to a decision on a later page, not by putting the decision on the Pattern Recognition page.
- Course-source audit consulted: `../ASTRA-CT-revision-inputs/audit-02-user-intent-ct.md` for the observation/abstraction distinction and `audit-03-evidence-decomposition.md`, especially §§6–8, for functional responsibilities, dependencies and artifact handoffs. The course PDFs were not independently reopened in this review.
- Also inspected: `R06-manifest.json` and the four-slide `../ASTRA-CT-opening-r05/exam-model-fragment.pptx` to distinguish a missing integrated chapter from an absent draft.

**Integration status:** R06 is already published and simplification is underway. These are five prioritized patch findings against the pinned R06 snapshot. They do not ask root to hold integration, publication or other completed sections. No deck, build script, shared status or Drive file was changed by this review.

## The five blockers, with the smallest concrete fixes

### B1 — Pattern Recognition still mixes observation with inference, and the local input patterns are not actually stated

**Priority:** P1. **Slides:** 7 and 14. **Status:** open in pinned R06; later simplified fragments not adjudicated here.

Slide 7 does contain the requested three complete recurring statements: “Exam authors often reuse…”, “Users frequently upload…” and “Questions commonly use…”. Preserve them. The problem is the central **“SYNTHESIZE KNOWLEDGE”** command and the move toward reusable rules on the same observation page. The synthesis relationship can remain an observation, but an imperative about what to build cannot.

Slide 14 is the clearer breach. Its body mainly labels categories—MATRIX/SAMPLE/REFERENCE and READABLE/COMPLEX—and asks classification questions. Its takeaway, **“Role tells us how to use content; reading condition tells us how much interpretation it needs”**, is the design inference. The ordinary-frequency pattern statements exist in the notes, not on the slide. A listener should not have to convert a taxonomy into an observation or obtain the reasoning from the presenter.

**Smallest fix:** replace, rather than add boxes. On slide 7 retain the three observations and change the central imperative to an observed synthesis sentence, e.g. “Exam authors commonly combine subject knowledge within recurring paper and question structures.” Move the instruction to derive reusable rules to slide 8's introduction.

On slide 14 make these two sentences the visible core:

> Users often supply matrices to set requirements, sample papers to illustrate form, and references to supply subject knowledge.
>
> Useful content commonly arrives as recoverable text or tables, or as scans, formulas and complex layouts.

Use “a native PDF matrix / a scanned PDF matrix” only as an example of recurrence. Move the “Role tells us…” inference to slide 16, where the branching algorithm belongs. These are qualitative observations, not measured frequency claims.

**Closure check:** slides 7 and 14 contain recurring observations and examples only; routing, representation choices and design implications appear on the subsequent inference/algorithm pages.

### B2 — The required Exam Modeling zoom is missing from the assembled deck

**Priority:** P1. **Slides:** 5, 11–12; absence checked across 1–47. **Status:** open in pinned R06.

Slide 5 supplies useful conceptual record fields. Slide 11 correctly makes the Exam Model shared rather than a serial call. But the deck then enters Input Processing and never develops the modeling responsibility. A field list does not explain the relationship structure or the behavior that depends on a selected exam profile.

Consequently the assembled deck does not teach the contract's required paper → sections → optional shared-stimulus groups → questions model; a profile choosing legal formats; or the distinction between a common question contract and format-specific generation/checking. It also omits the designed distractor example. This matters because an audience sees MCQ, true/false and short-answer types without the explicit boundary that V-ACT is a 120-MCQ profile, not a paper containing every listed type.

**Smallest fix:** integrate the already completed four-slide `exam-model-fragment.pptx` after slide 11 and before current slide 12; update the two neighboring transitions. Its four pages already cover the shared-passage hierarchy, profiles, common contract versus format strategies, and derivative MCQ with plausible error targets. There is no need to author a competing chapter. Root may simplify that fragment while retaining those four conceptual obligations. Keep Composite/Strategy as explanatory analogies, with proposed-model status visible; do not turn them into claims about implemented classes.

**Closure check:** a reader can explain both **what is connected** and **what behavior changes by format/profile**, including why shared material cannot be flattened or split.

### B3 — The repair evidence compares an old mechanism that the visible narrative never defines

**Priority:** P1. **Slides:** 27, 33 and 38. **Status:** open in pinned R06.

Slide 27 clearly depicts generic “make it better” reprompting and labels it illustrative. Slide 33 explains fault attribution and targeted repair. Slide 38 then compares v1/v2 histories and says **“The reported old loop declined”**, but the visible deck never explains that the measured v1 loop was **an additional Blind Solver pass with combined warnings**. That definition is in the notes only.

This invites the wrong decision-to-evidence link: readers may interpret the v1 decline as a test of slide 27's generic reprompting. They are different mechanisms. The numerical histories can remain; the missing ingredient is the definition of the thing being compared, not another result table.

**Smallest fix:** replace the four-line false-positive mini-list on slide 38 with two short mechanism descriptions, retaining its main native chart:

> v1: another blind solve; combine the warnings.
>
> v2: attribute the defect; re-solve or rewrite that item, then repeat affected checks.

Keep the existing statement that historical and v2 contracts differ. The notes correctly say multiple contracts/checks changed together; the visible conclusion must not claim that attribution alone caused the improvement. Explicitly distinguish v1 from generic reprompting in one phrase. Move the displaced false-positive detail to the notes; slide 39 already explains the important residual-error tradeoff.

**Closure check:** the audience can distinguish one-shot generation, illustrative generic reprompting, measured extra-Solver/warning-union v1, and targeted v2 without speaker-only definitions.

### B4 — Planning's decisive WHY remains in the notes instead of the visible argument

**Priority:** P2. **Slides:** 11 and 20. **Status:** open in pinned R06.

The decomposition overview gives the purposes of the responsibilities, and slide 20 shows a sensible plan: I.1 uses direct probability and I.2 a complement with the same stimulus. But “plan coverage before asking AI to write” is presented as a rule. The visible slide does not show what the obvious topic-to-writer alternative fails to make checkable. Its notes do: passing a whole topic and sample directly gives no explicit coverage target.

This is a local reasoning gap, not a demand for a new architecture or benchmark. It is especially noticeable because the Input Processing chapter explicitly considers its obvious alternative before deriving a route.

**Smallest fix:** replace slide 20's repeated “Create Exam opens here” description with a two-line explanation tied to its existing illustration:

> A topic-only request leaves the intended spread of operations implicit. Assign I.1 a direct calculation and I.2 a complement so coverage can be checked before wording is written.

Label the comparison as design rationale. Preserve the shared experiment and the explicit rule not to split its questions away from their stimulus. No additional chart, box or empirical claim is necessary.

**Closure check:** a listener can state why planning is a separate responsibility and identify its output—addressed objectives and dependencies—before the writer constructs the actual questions.

### B5 — Two cross-section transitions point to content that does not follow

**Priority:** P2. **Slides:** 19→20→26 and 46→47. **Status:** open in pinned R06.

Slide 19 asks **“Could one model generate the entire paper and key in one call?”** The next six slides instead develop planning/retrieval; the question is answered only at slide 26. Slide 20 also says “Create Exam opens here” immediately after slide 19 has opened it. This is a fragment handoff, not a problem with the planning-before-writing order.

At the other end, slide 46 promises **“Next: place these decisions on the whole problem tree and close the CT improvement loop.”** Slide 47 is the team roster/thank-you page. The promised synthesis is absent.

**Smallest fix:** change slide 19's next question to “First, how do we allocate coverage and evidence before drafting?” Keep the one-call question at slide 26. B4's replacement description removes slide 20's duplicate opening.

For the ending, replace slide 46's forward promise with a short actual closing statement, for example:

> Across the five responsibilities, ASTRA preserves requirements, shared dependencies and evidence for review. Recurring structures guide the model; explicit handoffs guide execution; checks expose remaining uncertainty.

This closes the existing sequence without demanding another slide during simplification. If root already has a completed whole-problem-tree synthesis, insert it before the roster and retain the transition instead.

**Closure check:** every visible “next” lands on the immediately following section, and the last substantive slide closes the argument rather than advertising an absent page.

## Full-sequence check record

The following records coverage and strengths worth preserving; it does not add further blockers.

| Actual slides | Lecturer check |
| --- | --- |
| 1–2 | Cover and human problem are clear. Request/Receive is explicitly a prepared Mathematics fixture, not a live generation receipt. |
| 3–5 | Teacher/application origins stay separate; formal Given/Produce/Subject-to and conceptual types are present. A linked question/key model is explicit. B2 concerns the missing later modeling explanation, not removal of these types. |
| 6 | Keep/set-aside boundary is purpose-dependent; originals remain available. It preserves groups, visuals, sources, review/version and approval rather than flattening everything to text. |
| 7–9 | Three global frequency statements and their relationship exist. B1 applies to observation-only presentation. Abstraction pages 8–9 retain useful rules/links and set aside wording/file mechanics for a stated purpose. |
| 10–11 | Coarse Input → Process Input → Create Exam → Return is coherent. Create Exam is closed here. Shared model and spanning wrapper are correctly distinguished from serial calls. Functional purposes are named; B2/B4 identify the missing local explanations. |
| 12–18 | Input subproblem, rejected raw-file shortcut, historical safeguards, branching reader, Q08 unknown and proposed evaluation form a useful chain. B1 concerns slide 14. An estimate never becomes recovered matrix content. No reader-superiority benchmark is claimed. |
| 19–21 | Planning precedes production; conditions and shared stimulus stay with selected evidence. B4/B5 address the visible rationale and handoff wording. |
| 22–23 | Search comparison preserves the fair 31/31 labeled baseline. Topic Pack precision chart is 45.7→90.32%, with 31 eligible cases distinguished from 40 total. Context growth and false admission are disclosed; retrieval precision is not exam accuracy. |
| 24–25 | Variation changes compatible reasoning/task/condition dimensions; objective changes need plan permission. Worked probabilities and inverse r=3 are consistent. LLM candidates require checks, and labor/diversity gains are explicitly unmeasured. |
| 26–28 | One-shot, generic reprompting and committee-inspired job separation are understandable. The 50/66 baseline is scoped; generic prompting is not falsely called a located experiment. |
| 29–33 | Expected jobs, context fields and reasons, withheld information and outputs are explained. Solver keeps legitimate student givens; hidden x>0 gives a concrete ambiguity example. Reviewer investigates rather than automatically blaming Writer. |
| 34–35 | Algorithm exposes compose → required visuals → solve, intact work units, whole-paper barrier and bounded repair. Overlap is illustrative; shared material is not split and CPU slots are not runtime seconds. |
| 36–38 | Criteria precede results. Charts show 50→58/66 and distinct 58→52, 54→46, 55→65, 63→65 histories. Narrow reported evidence is retained; B3 supplies the missing mechanism definition. |
| 39 | Excellent denominator separation: 65/66 correct; 0/65 falsely flagged correct items; 1/1 wrong item silent. Do not simplify this into “zero errors.” |
| 40–41 | 223.8→186.2 seconds is a reported 16.8% latency reduction, with scheduling/context confounds disclosed. Frozen-draft Opus and full-flow Haiku remain distinct; no universal model or dollar-cost winner is asserted. |
| 42–44 | Return, review, edit/version, recheck, approval and export stay distinct. Shared revision/state and late-result ownership are explicit; wrapper is not another generation step. |
| 45–46 | Five command examples support intent before action. Finite action library, semantic interpretation and scenario-informed development preserve all three chatbot decisions. Offline 197 entries and eight-call live phase are not presented as language accuracy or completed exam writes. B5 concerns the ending transition. |
| 47 | Closing roster; no substantive synthesis follows slide 46. |

## Handoff

Patch B1/B2/B3 first; B4/B5 are small wording/handoff repairs that can travel with the same simplification pass. Continue integrating completed fragments immediately. After integration, re-read the changed pages plus their immediate neighbors and the actual final page order. Findings remain open until the assembled successor deck, rather than a fragment alone, demonstrates closure. This report does not certify a successor revision or visual readability.
