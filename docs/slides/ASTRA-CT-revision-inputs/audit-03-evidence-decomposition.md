# Audit 03 — ASTRA evidence and functional decomposition

Date: 2026-12-01. Scope: source audit, native screenshot extraction, and handoffs for the requested revision. No presentation has been edited.

## 1. Authority and material actually inspected

The revision baseline is `/Users/huynguyen/Downloads/Group1.pptx`, including its speaker notes. `/Users/huynguyen/Downloads/ASTRA_Final_Classroom_EN.pptx` is evidence and assets only. Its narrative, four-stage diagram, three selected patterns, and benchmark emphasis do not replace the user's original line of thought.

Read in full:

- [SOURCE-OF-TRUTH.md](SOURCE-OF-TRUTH.md).
- [VERBATIM-USER-INPUTS.md](VERBATIM-USER-INPUTS.md), all 1,074 lines, including the original specifications, five-component workflow, context notes, mutation and augmentation reasoning, chatbot decisions, and latest corrections. User inputs 9 and 10 govern the current structure and baseline.
- All 23 original Group1 slides and their notes; all 23 NEW classroom slides and their notes. The NEW visible text was also checked against [its existing extraction](ASTRA_Final_Classroom_EN-extracted.md).
- The actual 11-page `/Users/huynguyen/Downloads/Slide03-Mastering_Decomposition (1).pdf`: text from every page and a rendered contact sheet. The unnumbered-copy filename `Slide03-Mastering_Decomposition.pdf` has identical bytes.
- The three teacher-feedback photographs: `IMG_6D3141A53BB1-3.jpeg`, `IMG_6D3141A53BB1-2.jpeg`, and `IMG_6D3141A53BB1-1.jpeg`, viewed directly.
- Every extracted NEW-deck image at its original pixel dimensions.

Also inspected, within the user's bounded follow-up: the overview/context-assembly and synthetic-handoff sections of `/Users/huynguyen/Documents/ASTRA/tmp/astra-workflow-delivery-2026-11-30-reviewed/docs/slides/astra-workflow-inventory.md`, especially lines 276–310. The source illustration was copied exactly as an evidence asset. This audit did not repeat that inventory's implementation research or runtime checks.

No application implementation, other-project development history, primary benchmark report, or linked online document was independently inspected. The ASTRA inventory's source findings are attributed findings, not a new code audit. Report titles and online links in slide notes are attributions, not independently inspected experimental records.

Source fingerprints:

| Source | SHA-256 |
|---|---|
| Original Group1.pptx | `8414b2eaf503336360ee8ceafccb1df1aa8cae42bea75dbd2e03df8de31deee6` |
| NEW ASTRA_Final_Classroom_EN.pptx | `ca8779a3c419d2cca00b118b5f2346376210648621b59bbbc94aa441c058f223` |
| Mastering Decomposition PDF, either copy | `8940dd591a47f242173a12b6edb3c1b230ab652f7aed70ec176d77b6cadbffde` |
| Supplied ASTRA workflow inventory | `c853338bdd8e329031e3af540b1ac76d6598c47983cd10d6a9ef7077b9b08741` |

## 2. The evidence boundary that must travel with the assets

NEW slide 3's notes describe the brief capture as the real ASTRA interface and explicitly say that the subsequent screens use a **prepared demo fixture** with the same exam structure. They also say that **no model call was made to create these captures**. Notes on slides 4–6 repeat the fixture status. This is the deck's provenance disclosure; the screenshots alone cannot establish how they were produced.

Consequently, the images demonstrate visible interface content and provide an illustrative input/output pair. They do not document a live generation run, a completed Blind Solver call, a successful approval/export transition, or measured product reliability. Slide captions and alt text may assert more than the pixels establish; the audit distinguishes those sources below.

The screenshots contain Vietnamese UI and exam text. Keep those original pixels. English captions and explanations can translate their meaning without presenting an altered image as a native capture.

## 3. Native screenshot inventory

Five PNG assets were extracted byte-for-byte from the NEW PPTX into [evidence-assets](evidence-assets/). They total 418,571 bytes. No image was resized, recropped, translated, redrawn, or recompressed. The deck contains no other embedded media files apart from a directory entry. These are already cropped views of the app or its output, not full-window captures.

[manifest.json](evidence-assets/manifest.json) records each package part, source slide, relationship ID, original picture description, byte count, dimensions, hash, slide transform, and slide crop. All five slide crop rectangles are zero; that does not restore content outside the embedded images.

| ID / native file | NEW slide; pixels | What is actually visible | What it does not establish |
|---|---|---|---|
| E1 — [new-slide03-image-3-1.png](evidence-assets/new-slide03-image-3-1.png) | 3; 1457 × 443 | Template/detailed composition choices, document-type selector, attach control, options, submit icon, and a brief asking for THPT Mathematics, 22 questions, 90 minutes, medium difficulty. | No attachment is shown as uploaded or read. No matrix extraction, clarification, curriculum lookup, model call, or resulting action is visible. No chatbot pane is shown. |
| E2 — [new-slide04-image-4-1.png](evidence-assets/new-slide04-image-4-1.png) | 4; 1582 × 838 | Draft header labels 90 minutes and 22 questions; section labels show 12 MCQ, 4 true/false questions, and 6 short-answer questions. The first two MCQs and their options are visible. | The crop does not inventory all 22 questions, establish their difficulty or curriculum coverage, show their generation, or demonstrate a complete teacher key. Four true/false questions must not be mistaken for four individual statements. |
| E3 — [new-slide05-image-5-1.png](evidence-assets/new-slide05-image-5-1.png) | 5; 1579 × 749 | Question 1, proposed answer B, a worked derivative explanation, a needs-cross-check state, and an explicit message that no independent result is available. Edit, recheck, and approve controls are visible. | It does not show Composer/Solver agreement, a disagreement diagnosis, a successful repair, or an executed button. It is especially unsuitable as proof that independent verification has completed. |
| E4 — [new-slide06-image-6-1.png](evidence-assets/new-slide06-image-6-1.png) | 6; 1696 × 112 | A draft warning asking the teacher to check before approval, revision 1, a reported three-page count, and an open-PDF link. | A banner does not prove that approval is enforced by execution, that editing invalidates approval, that the PDF is current, or that download succeeds. Three pages are reported, not all inspected in this image. |
| E5 — [new-slide06-image-6-2.png](evidence-assets/new-slide06-image-6-2.png) | 6; 1690 × 849 | A mathematics practice-paper PDF preview with 90-minute timing, a three-page label, paper code 1034, and the same first two questions/options as E2. | Only a page excerpt is visible. It does not establish complete rendering, every section, an answer-key PDF, other export formats, or official examination provenance. The practice-paper heading is not evidence of an official paper. |

The repeated first question and answer options in E2, E3, and E5 provide a useful visual connection between paper, review, and PDF views. Matching visible content is not a recording of the transitions between those views.

A separate asset, [composer-scoped-packet-illustration.json](evidence-assets/composer-scoped-packet-illustration.json), preserves the inventory's exact synthetic Composer excerpt, including its original string values. It is not a sixth screenshot or captured model request. Its source location, hash, omissions, and synthetic status are recorded separately in the manifest.

## 4. Teacher feedback mapped to available evidence

Slide numbers in this section refer to **original Group1**, as the photographs do.

| Teacher request | Evidence available | Audit finding and handoff |
|---|---|---|
| Give a friendly 3–4-line problem statement with the problem, input, output, and a corresponding example. | E1 brief; E2 paper; E3 review; E4–E5 preview. | A paired example is available. Caption it as a prepared demonstration rather than the recorded result of submitting E1. Keep the problem statement before the formal specification, as the user requests. |
| Show input/output formats and computational representations under formal specification. | Original user tables; NEW slide 8's example matrix; E1, E2, E5. | UI images illustrate surfaces, not types or successful conversion. Retain teacher inputs separately from application corpus/preprocessed inputs. Preserve structured matrices, question groups, visuals, keys, and approval state; do not claim all information is merely natural language. |
| Explain how a pattern leads to a solution; original slides 7–8 need the connection. | Original committee analogy and task descriptions; verbatim generation section; NEW slides 10–11. | Carry the derivation: drafting and independent checking require different information and judgments, so separate those responsibilities and define their contracts. A role list alone does not supply that explanation. E3 shows why a proposed key and an independent result are different states, not that the independent solve succeeded. |
| Original slide 11: explain “Composer receives focused context,” with an example or screenshot. | Original slide 11 and notes; verbatim context/mutation reasoning; NEW slide 12; the supplied inventory's exact synthetic Composer excerpt. | A concrete source illustration is available: part, selected slot, requirements, selected reference/evidence text, and feedback. This partly satisfies the request for an example. No extracted image shows an actual Composer request or selected packet. E3 is a downstream solution, not Composer input. Label the synthetic excerpt explicitly. |
| Original slide 19: show examples/screenshots for UI decisions. | E1 task-oriented setup; E2 section organization; E3 visible uncertainty and actions; E4 draft status. | These illustrate design choices. They do not verify the persona claims, low technical confidence, age/eyesight distribution, impatience, reduced abandonment, or usability improvement. No asset shows animation or live pipeline progress. Large readable text in a crop is not an accessibility measurement. |
| Explain how progress feedback relates to decomposition; merely putting a CT label in a corner earns no credit. | Course PDF pages 3 and 5; original slide 19. | Showing progress is a UI behavior. Decomposition is the split into meaningful operations or phases whose status can be reported. Explain that relationship if retained. The static assets do not demonstrate progress reporting itself. |
| Original slide 20: show why the decomposition follows the stated user pattern. | Verbatim chatbot decisions; original slide 20; NEW slide 13. | Users express goals in many ways while ASTRA supports a finite action set. Preserve the reasoning toward interpretation, supported-action selection, validation, and execution. Explain each handoff; do not equate every arrow with decomposition. No screenshot here demonstrates chat interpretation or successful execution. |
| Original slide 23: the Pattern column does not read as patterns; provide algorithm examples/screenshots for the final column. | Original user observations; NEW slides 10–13; the concrete item in E2–E3. | Use ordinary recurring-observation sentences, followed by retained representation and an explicit operation/decision. The worked example in section 7 below connects an actual item and its visible state to the intended checking algorithm. Do not reuse vague phrases such as “pipeline order” as evidence of a pattern. |

### Focused Composer context: source illustration available, captured request missing

The original statement has substance worth retaining. Group1 slide 11 links a teacher's accumulated knowledge of exam forms to approved Question/Topic Profiles and selective context loading. The verbatim material adds the exam specification, writing instructions, and relevant knowledge, and later explains the danger of overloading Composer with examples and instructions.

A faithful explanation therefore distinguishes:

1. **What must be written:** the settled slot/section requirements and relevant constraints.
2. **What knowledge may be used:** selected curriculum/source excerpts with their identities and scope.
3. **How the item should be constructed:** relevant exemplar structure and, where applicable to the user's later account, a compatible context/reasoning/topic instruction packet.

The three-part explanation above derives from the original inputs. The supplied ASTRA inventory now adds a concrete, narrower source illustration. Its “Illustrative model handoff excerpts” section explicitly labels the packet **synthetic, not a model call or recorded output**. The exact excerpt is preserved in the separate JSON asset. Its contents, explained in English, are:

| Packet field | Exact identity or English explanation of the supplied value |
|---|---|
| `part` | `P1` |
| `slots` | One isolated illustrative slot, ID `P1-1`, part `P1`; topic “Derivatives”; objective “Calculate the derivative of a function”; level tag `NB`; empty `statement_levels` and `curriculum_unit_ids`. The full request requires all 22 ordered slots. |
| `requirements` | One requirement: “Special topic: derivatives.” |
| `reference_material` | Two literal placeholder entries: “Synthetic selected reference text.” and “Synthetic per-slot evidence text.” These are not retrieved source passages. |
| `feedback` | `null`, illustrating an initial packet without prior feedback. |
| Deliberately omitted from this excerpt | `reference_exam` and `output_schema`; omission from the illustration does not mean omission from the real call. Role/system instructions are separate from this JSON user payload. |

The inventory reports that ordinary composition selects the current part's slots, filters part-tagged references, and appends matching slot evidence; targeted correction further restricts the selected question IDs. It reports that source metadata remains on the Request while the appended evidence string is `RagPassage.text`. These are the supplied inventory's source findings, not behavior newly executed here. Its main/branch distinction must remain intact; branch-only `mas_context` is not silently added to this main-path excerpt.

The inventory's matching synthetic output asks for the derivative of `f(x) = x²`, with answer A, `2x`. E3 instead shows a cubic local-minimum question with proposed answer B. **Do not pair these different examples as one run**, even if both use the first-question position.

“Focused” means relevant to the assigned task; it does not automatically mean fewer tokens. The user's structured-retrieval account explicitly says that more complete Topic Packs can have substantially longer context.

For later evidence collection, the missing artifact is an actual recorded ASTRA packet paired with its resulting question and source identities. That collection is outside this audit. The synthetic example fills an explanation gap, not an empirical one.

## 5. Disposition of all 23 NEW slides

This inventory establishes what can be borrowed as evidence without adopting the NEW deck's story.

| NEW slide | Useful material | Status against the original input |
|---|---|---|
| 1 — ASTRA title | Product identity and short premise. | Framing only; no proof of behavior. |
| 2 — Ready-to-use exam | Brief → checking → paper/key illustration. | Compatible with the task, but the user's explicit application-input branch and required opening sequence still govern. |
| 3 — Brief | E1. | Visible supplied request; notes disclose the capture method. |
| 4 — Draft | E2. | Prepared fixture; visible counts and questions, not a full run. |
| 5 — Review | E3. | Prepared fixture with missing independent result. |
| 6 — Preview | E4–E5. | Prepared fixture and draft preview; not approved export evidence. |
| 7 — Three patterns | Structure, document boundaries, possible errors. | Related observations exist in the original material, but this selected trio is not automatically the user's final three opening patterns. Preserve the synthesis-with-stable-templates reasoning. |
| 8 — Slot matrix | A clear representation example. | Notes explicitly say the three rows do not reproduce the archived demo questions. Do not match illustrative Q04/Q02/Q01 topics to captured items as if measured. |
| 9 — Four stages | Named artifact handoffs and shared exam state. | A process view. The latest five functional subproblems supersede this grouping; Exam Modeling must remain visible and the wrapper crosses stages. |
| 10 — Parallel drafting and blind solving | Section-level schedule and separation of key from student-facing paper. | Algorithm illustration consistent with original prose. No screenshot/run trace establishes actual scheduling or isolation. |
| 11 — Targeted repair | Keep, rerun Solver, or repair writing according to suspected cause. | Preserves the original decision. One pass is the reported benchmark setting, not a universal limit for every historical/proposed workflow. |
| 12 — Retrieval | Slot → rank → Topic Pack → Composer. | Useful explanation of the intended context handoff; no actual pack is shown. The separate inventory supplies a synthetic scoped-packet example, not another screenshot. |
| 13 — Workspace actions | Finite library, existing handlers, state validation. | Supports part of the original chatbot reasoning. It does not fully present the semantic intermediate representation or scenario-dataset decision; retain those in the later handoff. |
| 14 — Iterations | One-shot, label-dependent retrieval, undirected checking. | All three have counterparts in the verbatim original input. They do not cover or supersede the separate input-processing, mutation, and augmentation reasoning. |
| 15 — MAS results | 63/66 → 65/66 and zero observed regressions. | Consistent with the user's supplied v2 parallel table. A reported three-paper observation, not a result established by the screenshots or independently reproduced here. |
| 16 — Retrieval results | Curriculum precision and aspect coverage comparisons. | Those four percentages appear in the original material. The out-of-scope row has separate report-dependent denominators not supplied in the original excerpt; do not conflate it with the original 3/14 out-of-scope result from another retrieval test. |
| 17 — Chat results | 79 passed, 4 failed, 13 blocked, 24 not run; 79/83 graded. | Additional deck-attributed evidence. The initial reasoning supports scenario-based development, but not these numerical results by itself. The paired task comparison is controlled, not a teacher usability study. |
| 18 — Limits | Remaining academic, end-to-end, and teacher-interaction questions. | The 3/12 live completion boundary is already in the original input. Keep the limits with their associated claims rather than making them the opening story. |
| 19 — Conclusion | Teacher retains approval authority. | A design objective; the fixture is still unapproved and does not demonstrate enforcement. |
| 20 — Timing matrix | Historical one-shot and v2 comparison. | Values largely restate the user's supplied table. Keep historical/v2 contracts and token lower bounds distinct; this is not a matched causal test of one design change. |
| 21 — One versus two solvers | Six completed text-only pairs from ten attempts. | Additional pilot attributed only by the NEW deck/notes in this audit. Distinguish it from the original old-loop experiment; they ask different questions and use different fixtures. No primary pilot record was inspected. |
| 22 — Live retrieval | Provenance, agreement, difficulty signal, completion limits. | Corresponds to the supplied original live-retrieval summary. Agreement and automated judging are not independently labeled academic correctness. |
| 23 — Replay/live chat | 19/40 local routing and two graded live frames from six scheduled attempts. | Additional deck-attributed replay/pilot figures; no primary record inspected. They do not prove the original semantic-layer or dataset decision caused a reliability improvement. |

## 6. What the actual Decomposition PDF permits us to say

| PDF page | Course definition | Consequence for this revision |
|---|---|---|
| 2 | Break a complex problem into smaller, manageable, understandable parts. | Say what complexity each split removes and what each part receives/produces. Naming roles or listing features is insufficient. |
| 3 | Structural decomposition separates architecture units; functional decomposition separates operations or business-logic responsibilities. | The user's five-way outline is primarily functional. The workspace also has a structural aspect. Do not call the whole overview a sequential pipeline just because boxes have numbers. |
| 4 | Data-driven decomposition separates data states or input/output types; object-oriented decomposition separates autonomous data-and-behavior entities. | Separating teacher/app inputs and raw files/slots/keys can be described as a data-oriented supporting view. A matrix table or agent name alone does not demonstrate object-oriented decomposition. |
| 5 | Temporal decomposition organizes execution phases over time. | Draft → solve → compare → bounded repair is a temporal/algorithmic view inside the functional generation responsibility. It does not replace the five top-level functions. |
| 6 | Stop when the subtask has one responsibility, is understandable, and can be developed/optimized/unit-tested independently. | The five headings are still large branches, especially Generation/Verification and Product Wrapper. Do not claim they are all atomic leaves. Explain narrower contracts when analyzing each branch later. Independence here supports testing against an agreed input/output contract; it does not require zero data dependencies. |
| 7 | A ride-sharing example separates responsibilities. | Methodological example only, not ASTRA product evidence. |
| 8–9 | Discussion prompts, including alternative internet layer counts. | No prescribed number of ASTRA layers follows from these pages. Five is the user's functional choice. |
| 10 | Activity, use-case, sequence, class, and state diagrams communicate different relationships. | Choose a functional tree for the five responsibilities, an artifact flow for handoffs, and a sequence/state view only when explaining execution. Every edge needs a meaning. |

Page 1 is the title and page 11 closes the course deck; neither supplies additional ASTRA evidence. The course does not say that simply applying all four CT labels proves a solution.

## 7. Bounded algorithm examples using the supplied material

These are explanations for the teacher's requested examples, **not records of executed algorithms**.

### 7.1 From a concrete brief to a structured check

E1's English translation is: “Create a THPT Mathematics exam with 22 questions, 90 minutes, and medium difficulty.” E2 labels the output as 12 MCQ + 4 true/false questions + 6 short-answer questions. The basic numerical check is `12 + 4 + 6 = 22`.

The reasoning chain is: recurring exam structures → retain section types and counts in the exam model → represent a per-request plan → check the draft against that plan. The crop demonstrates the labels, not that an actual validator counted all items or that the questions satisfy medium difficulty. The 22/90 values belong to this example, not every supported exam.

### 7.2 From one displayed question to verification and teacher review

The visible question is about the local minimum of `y = x³ − 3x² + 2`. The displayed proposed answer is B, `(2, −2)`. Its explanation computes `y′ = 3x² − 6x`, finds critical points 0 and 2, and identifies the sign change at 2. This makes the example understandable without replacing the user's content.

The intended algorithm from the original input is:

1. Composer provides the student-facing question and a separate proposed key/explanation.
2. Blind Solver receives the question without Composer's answer or solution.
3. Reviewer compares the independent result with the proposed key and checks the reasoning; code handles structural checks.
4. An agreement is one review signal. A mismatch needs attribution: suspected Solver fault → rerun that solve; clear writing fault → repair that item and independently recheck it. Preserve unaffected items and apply the applicable bounded repair setting.
5. Teacher receives the resulting review state and retains the approval decision.

E3 is visibly **before an independent comparison is available**. It therefore supports the example “proposed answer plus explicit uncertainty,” not the branch “Solver agreed.” E4 shows draft revision status; it does not prove the later approval transition.

### 7.3 From a teacher goal to an action

The original chatbot example distinguishes five intentions about the same answer: **show it, recheck it, explain how to edit it, edit it, and do not edit it**. These have similar words but different desired effects.

The retained chain is: varied wording → semantic goal and relevant workspace state → a supported action from the finite Instruction Library → validation/required confirmation → existing handler → result summary. This gives an actual reason for separating interpretation from execution. NEW slide 13 can illustrate the action flow, but none of the five screenshots shows these five requests being interpreted or executed.

## 8. Handoffs for the user's latest five subproblems

These handoffs preserve responsibilities from the original material while using the latest grouping. Artifact names below are explanatory labels, not assertions about an implemented API or schema. The opening sequence remains: Problem Definition → input/output abstraction → patterns and their relationships → retained representations → functional decomposition.

### 1. Exam Modeling

**Original reasoning to retain:** Group1 slides 2–4 and 9; verbatim input/output tables and the three intake patterns (lines 647–677). Repeated section structures, response formats, groupings, and scoring constraints allow a common model whose values vary by request.

**Responsibility and handoff:** Define what an exam, question/group, visual, key, explanation, source reference, review signal, and teacher approval mean. Supply the representation and constraints used by Input Processing, Planning, Generation/Verification, and the wrapper. Retain the user's IDs, sections, topics, difficulty, scoring, optional visual object, MCQ/TF options, short-answer value types, and distinction between solver agreement and teacher approval.

**Evidence and limit:** NEW slide 8 is an illustrative slot representation; E2/E3 illustrate concrete question/key/review surfaces. Neither proves an implemented schema. Do not erase grouping or visual semantics by reducing every input to text. Section/topic/difficulty rows in slide 8 are not the captured paper's verified matrix.

**Connection to the next question:** Given that model, how can different teacher inputs be interpreted faithfully enough to populate it?

### 2. Input Processing

**Original reasoning to retain:** Verbatim intake section, raw format tables, and Group1 slides 5 and 10. Teachers may supply prompts, matrices, and reference files through different setup routes; the intended information is more stable than its file container. Preserve the user's multi-step input-processing decision for later explanation.

**Responsibility and handoff:** Receive teacher inputs, identify their roles, extract the relevant content while retaining structure/provenance, and normalize interpreted requirements and findings for planning under the model. Keep application-provided corpus, profiles, templates, and metadata visibly separate from teacher-provided evidence. The conceptual output is normalized requirements plus source material/findings, not a claim that every file was read completely.

**Evidence and limit:** E1 illustrates setup and an attach affordance. It does not prove any upload format, OCR, matrix conflict resolution, or successful conversion. The initial assertion that downstream work ignores file formats is an abstraction goal after sufficient extraction; unread visuals, grouping, and equations cannot simply be discarded.

**Connection to the next question:** Once requirements are represented, what must each question test, and which approved knowledge can support it?

### 3. Exam Planning and Knowledge Retrieval

**Original reasoning to retain:** Group1 slide 11; verbatim retrieval section (lines 679–689), Composer context (from line 711), and mutation/augmentation account (lines 855–881). Exam authoring combines relevant knowledge with relatively stable structures rather than copying a whole paper.

**Responsibility and handoff:** Turn the interpreted request into a plan of constrained question/group slots, select relevant knowledge and exemplar structure, and pass the assigned requirements with their evidence to Composer. Account for missing scope or evidence. Keep exact quoted/source material distinct from derived instructions or generated material.

**Evidence and limit:** NEW slide 12 is a useful conceptual artifact flow. None of E1–E5 shows the packet. The separate inventory excerpt provides a concrete synthetic example, with the status and omissions described in section 4. The original topic-first and structured-retrieval measurements remain supplied benchmark evidence with their own denominators, not proof from an output screenshot.

**Substance to keep for later analysis within this branch:** The rejected “30 examples to make 10 questions” approach; correlated topic/context/reasoning dimensions; compatible preassignment; and LLM augmentation of scarce examples through forward/inverse questions and changed viewpoints. Preserve the user's laboratory/geometry illustration as an intended example, not captured app output. Semantic mutation differs from question/option shuffling. No measured diversity gain is established here.

**Connection to the next question:** How can the planned, grounded assignments be drafted and checked without relying on the writer to validate itself?

### 4. Generation and Verification Pipeline

**Original reasoning to retain:** Group1 slides 6–9 and 13–17; verbatim role/context discussion and eight-step workflow (lines 691–729); the one-shot → separated solve → parallel sections → failed old loop → targeted loop development account.

**Responsibility and handoff:** Receive the plan and selected context; draft questions and needed visuals; enforce structural constraints; independently solve; compare and review; perform bounded targeted repair; package the current draft with key, explanations, source links, and unresolved signals for teacher review. The student-facing view and the Composer's key must remain conceptually separate for blind checking.

**Evidence and limit:** NEW slides 10–11 illustrate scheduling/routing, while E2–E3 illustrate outputs and an unverified item. They do not establish that the pipeline ran. Preserve model/effort choices and comparisons as later decision analysis. The supplied percentages about overload or agreement in informal context notes are not calibrated probabilities. Agreement cannot guarantee academic correctness.

**Grouping reconciliation:** Group1 names Composer, Retriever, Solver, Critics, Validator, and an open Educator decision; later original input emphasizes Composer, Illustrator, Blind Solver, and Reviewer. Preserve the underlying jobs, including code validation and visual work. Do not silently treat historical role names/counts as one verified current architecture.

**Connection to the next question:** How does a teacher understand the remaining uncertainty, revise the paper, approve the relevant revision, and obtain usable outputs?

### 5. Product Wrapper — workspace, AI chatbot, and supporting teacher workflows

**Original reasoning to retain:** Group1 slides 18–21; verbatim Review/Export (lines 731–765), Workspace/Chat (lines 767–799), and the later chatbot decisions (from line 882). Teachers need to review, edit, reuse, and finish work, and should not have to infer the app's internal operation from a vague goal.

**Responsibility and handoff:** Maintain the current exam/revision context across setup and review; present uncertainty and task-oriented controls; route supported teacher goals; support the intended editing, approval, and output workflow. Review/export stays visible here even though the latest five headings no longer name it as a separate top-level branch. This wrapper interacts with all four other responsibilities; it is not simply a last chronological step.

**Evidence and limit:** E1 and E3–E5 illustrate setup, review actions, and draft/PDF surfaces. No capture proves revision restoration, pending-action cancellation, approval invalidation, chat routing, or multi-format export. Preserve those original responsibilities and proposals without relabeling them as verified behavior.

**Substance to keep for later analysis:** The initial chatbot-as-user approach and its difficulty; finite Instruction Library plus existing handlers; semantic intent before instruction; scenario-dataset-informed interpretation rather than isolated phrase patches. The dataset is not LLM training. Preserve the five distinct intentions in section 7.3, and retain revision history, reuse/comparison, provenance, and the explicitly non-core student-mode idea at their original proposal status.

**Connection onward:** Analyze each branch's decisions and alternatives under the user's continuing guidance, with evidence appropriate to the claim.

### Cross-branch artifact map

| Producer / authority | Handoff | Consumer |
|---|---|---|
| Exam Modeling | Shared representations, formats, constraints, and required fields | All four operational responsibilities |
| Teacher through Product Wrapper | Prompt; optional matrix and references; explicit choices | Input Processing |
| Input Processing | Interpreted requirements, preserved source content/structure, unresolved findings | Planning and Knowledge Retrieval |
| Application inputs | Approved corpus, preprocessed profiles/passages, templates, metadata, supported rules | Planning/Retrieval and the relevant checks; exact implementation remains unverified here |
| Planning and Knowledge Retrieval | Constrained slot/group plan and relevant evidence/instruction packets | Generation and Verification |
| Generation and Verification | Current draft, proposed key/explanations, checks and unresolved review signals | Product Wrapper and teacher review |
| Teacher through Product Wrapper | Targeted edit/recheck/approval decisions tied to the relevant current work | The affected function; approval is distinct from automatic generation |

The new grouping refines the old one: separate Modeling from Intake; combine Planning with Retrieval; keep Generation/Verification; absorb the former Review/Export branch into the wrapper while retaining its responsibilities. It does not delete any of those responsibilities.

## 9. Preservation ledger and unresolved evidence

| Original substance | Disposition for the later revision |
|---|---|
| Correct exam package, usable format, answers/explanations, and teacher authority | Preserve as the problem and acceptance criteria, not as guarantees demonstrated by fixtures. |
| Application inputs missing from initial tables | Restore their explicit place using the user's correction; NEW slide 2 does not remove this requirement. |
| Stable structures and configurable blueprint; `E = Φ(T, K; θ)` | Preserve the relationship and define symbols in plain language. Do not let a formula replace the concrete input/output explanation. |
| User's original three-pattern opening | Preserve ownership of its wording and relationship. The original material contains several local pattern sets; this audit does not choose a replacement trio from the NEW deck. |
| Complete question/group/key/visual data model | Preserve across representations. An illustrative three-row matrix is not an adequate substitute for that substance. |
| Multi-step intake, mutation, and LLM augmentation | Preserve in the relevant handoffs for later expansion; they are not absent just because the NEW deck omits their reasoning. No source-history analysis or new feature section has been added here. |
| Committee analogy, role contracts, selective context, checking, repair, and orchestration | Preserve the decision chain and open historical distinctions. Existing code-like names in Group1 are claims in that source, not implementation verified by this audit. |
| Diversity alternatives in Group1 slide 14 | Preserve the problem and alternative considered. Do not promote “100% non-repeating,” “zero token waste,” or the proposed similarity thresholds to measured findings. Preserve the user's richer semantic-mutation account instead of reducing it to parameter shuffling or LLM rephrasing. |
| Format/quality/cost/latency and retrieval targets | Preserve as targets with their historical status. Group1's target tables, proposed repair limits, and older benchmark table must not be merged into the newer Haiku v2 results as though they share one measured setup. |
| Proposed output formats | Preserve the discrepancy: initial file table lists PDF/DOCX/TEX/MD student views and a JSON key; other original prose proposes a broader list, with TXT/CSV also appearing later. Distinguish canonical data from rendered views. The images show a PDF preview, not verified support for every proposed route. |
| THPT subject list, V-ACT, and scope exclusions | Preserve as project-scope reasoning. One mathematics fixture does not verify broad subject or V-ACT behavior; do not turn the exclusions into universal statements about subjects. |
| UI, guidance, review/reuse, and continuous design–measure–revise reasoning | Preserve with explicit pattern-to-decision explanations. Screenshots can illustrate choices, while user-pattern frequency and usability benefits still require separate evidence. |

Ready for consolidation: the five native images, exact synthetic Composer excerpt, and provenance manifest; precise teacher-feedback links; course-grounded distinctions between functional, data, structural, and temporal views; and five responsibility/artifact handoffs derived from the original input. Still missing as direct runtime evidence in this bounded set: a recorded Composer context packet, actual heterogeneous-input conversion, mutation/augmentation output, live progress, executed chat decisions, and revision/approval/export transitions. Their absence does not authorize removing the user's substance or filling it with another project's implementation. No slides were created or revised, no benchmark was rerun, and nothing was uploaded.

## 10. Final cross-check against Audit 01

[Audit 01](audit-01-original-feedback.md)'s F01–F11 register was checked against the five extracted PNGs and the exact synthetic packet.

- **F01–F02, statement and paired example:** E1 supplies a concrete Mathematics brief; E2–E5 supply corresponding fixture views. This closes the shortage of an illustrative example, not the absence of a recorded submission-to-output run. The original organic-Chemistry request still has no supplied corresponding output.
- **F03, input/output types:** The synthetic packet supplies a concrete contract illustration; E2/E3 show question/key/review surfaces. They do not demonstrate faithful file conversion, a complete canonical schema, or every export route. Audit 01 correctly notes that application knowledge already exists on original slide 2; retain and clarify it rather than claiming it was absent there.
- **F04–F05, pattern-to-solution and decomposition:** The five-way mapping in section 8 preserves the original responsibilities. Its justification is the explained derivation and contracts, not screenshot counts. Neither the assets nor the NEW deck settles which three opening patterns the user intends.
- **F06–F07, algorithms and focused context:** The supplied inventory's scoped Composer excerpt is usable explanatory evidence. Label it synthetic and incomplete, with separate system instructions and omitted excerpt fields. There is still no captured Composer request or actual retrieved passage/profile-to-output trace.
- **F08, UI illustration:** E1 shows task-oriented setup; E3 shows uncertainty and review controls; E4 shows draft/revision status. These demonstrate visible design choices, not demographic assumptions, reduced teacher effort, accessibility compliance, or working handlers.
- **F09–F10, pillar relationships:** No extracted image shows animation, live progress, or chat execution. Audit 01 identifies the photograph/stored-slide label mismatch; do not report a literal Decomposition-label fix as completed. Explain the relationship itself.
- **F11, closing examples:** The cubic question and proposed B answer in E2/E3 can ground an algorithm explanation. The separate synthetic derivative example has answer A and must stay separate. Neither is a measured proof of algorithm effectiveness.

Still unshown: completed independent verification, full-paper/key completeness, heterogeneous-input fidelity, mutation/augmentation outputs, and executed revision/approval/export transitions. These are marked evidence limits, not permission to discard the user's ideas. No slides or other audit files were changed for this cross-check.
