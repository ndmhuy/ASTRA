# Cold read: ASTRA CT draft

## What I understand after one read

ASTRA is presented as an AI-assisted exam-authoring workflow for teachers. A teacher gives an exam goal, a format and possibly source material. The intended result is a structured exam package: a student-facing paper, separate teacher-facing answers or solutions, and a record of questions or issues that still need review. The teacher remains responsible for approving the version that is exported.

The intended users of the product are teachers preparing exams. The immediate readers of this presentation are the Trial and Success team preparing a final CSC10014 talk; the talk explains how the group applied the four Computational Thinking ideas. This file is a storyline and speaker-note draft, not a finished slide deck.

The main design choices, as I read them, are:

- Break the work into intake and planning, question generation, and checking, with different responsibilities at each stage.
- Represent an exam as addressed slots and cells so constraints and detected errors can point to a particular question or sub-question.
- Retrieve source material relevant to the current slot or section, and stop when required evidence is missing.
- Separate Composer, Illustrator, Solver and Reviewer roles. In particular, the Solver is meant to solve from the student-facing question without receiving the Composer’s answer key.
- Run independent sections in parallel where dependencies allow, then repair flagged questions through a bounded, targeted path.
- Put a conversational interface in front of supported actions, while code checks capabilities, current workspace/revision, confirmation and execution results.
- Bind approval and export to the exact exam revision, keeping student-facing content separate from teacher-only answers.

The draft uses CT as an interpretation of these choices: decomposition maps to stages and roles; pattern recognition to question families; abstraction to slots, evidence context and revisions; and algorithm design to the workflow, repair branches and stopping conditions.

The evidence is mixed in kind and maturity. Some claims are traced to source at named Git snapshots; some come from simulated tests or a reported benchmark; some describe a separately documented planning-MAS contract or an integration branch rather than the main UI path; and the mutation and LLM-augmentation slides are explicitly proposals. Reported results include a narrow three-seed calculus benchmark, retrieval scores, partial end-to-end runs, simulated Solver-boundary tests and offline conversational scenarios. The draft repeatedly warns that these do not establish general subject accuracy, teacher usability, successful end-to-end export, or that all described components are connected in one shipped workflow.

My overall impression is that ASTRA is a carefully bounded set of exam-generation and review components, alongside a conversational interface and a planning/intake design. The draft is candid about uncertainty, but I often have to assemble which component, branch, snapshot and evidence type a claim belongs to. I would not leave with the impression that every described step is already connected in the main application.

## Places where I had to infer a missing connection

I list a gap when the draft gives the endpoints or a design claim but leaves the relationship, status, or evidence needed to connect them unstated. “Missing” below means missing from this narrative, not necessarily absent from the system.

### Slide 01 — From request to a reviewable package

The slide names inputs and outputs, but I have to infer what makes an output “reviewable”: what counts as a point to revisit, how disagreement is represented, and how those signals relate to the teacher’s approval. The student/teacher separation is also only proposed as a picture here; the narrative does not yet identify which artifacts go into each side of the package or what the export boundary enforces.

### Slide 02 — CT labels and system decisions

The four CT questions are clear, but I have to accept the author’s mapping from system features to CT pillars. The draft says this is the author’s analytical mapping, yet it does not state a simple criterion for deciding, for example, whether slots are “abstraction” rather than just a data model, or question families are an observed pattern rather than a proposed evaluation lens. A short mapping from each pillar to one concrete system artifact and one observed outcome would close that gap.

### Slide 03 — Three dependent subproblems

“Use shared checked data” sounds like one connected pipeline, but the caveat says the actual MAS-to-UI connection differs by branch. I have to infer whether the three parts are a conceptual decomposition, a source-traced workflow, or a single path teachers can run. The narrative would benefit from naming the specific path that connects them and showing where the feedback arrow is implemented versus conceptual.

### Slide 04 — Intake steps and the main UI

This is the largest early jump: the slide explains a multi-step planning-MAS intake flow, then says the checked main UI does not call `prepare_plan`. I have to infer what a teacher’s current UI actually does with uploaded material, whether it invokes another reader, and how any read evidence reaches generation. A branch/status label on the slide and one sentence naming the present UI path would keep the contract from sounding like a shipped end-to-end feature.

### Slide 05 — Clarification conversation and planning-MAS

The slide separates conversational clarification from slide 04’s automated intake, but does not show how they meet. I have to infer whether a clarified format becomes a MAS request, a workspace setting, or a generation prompt, and what is preserved when a fixed-frame format conflicts with a teacher’s duration request. The example says not to silently change the frame but does not say what the system then asks or offers.

### Slide 06 — Slots, cells and readiness

The 22-slot/34-cell arithmetic is understandable, but the mapping is explicitly in an integration branch. I have to infer whether these cells are the same objects used by the main generation flow, and how the teacher’s uploaded matrix relates to the internal `matrix` field and retrieval query in practice. “Ready” with 66 non-blocking warnings is carefully qualified, but the narrative does not tell me which warnings affect which cells or what a teacher sees next.

### Slide 07 — Retrieval score and Composer context

The slide connects slot constraints to retrieval and Composer context, then cites a 0.9032 curriculum-alignment score over 40 cases. I have to infer the score’s denominator, what counts as a correct match, and whether the 40 cases represent the same path as the main Math workflow described above. The text correctly says this is not answer accuracy, but a brief definition of the retrieval metric and its baseline would make the evidence interpretable. “Required evidence” also needs an example of the rule that makes a source required and causes generation to stop.

### Slide 08 — Defining diversity

The distinction between wording, parameter changes and reasoning changes is useful, but I have to infer how a question gets assigned to a “family” and who would judge that assignment. The slide says the family is defined by its main inference, while also saying no family-level diversity measure exists yet. A concrete rubric or one worked classification would connect the definition to a repeatable measurement.

### Slide 09 — Rule-based mutation proposal

The quadratic example shows one valid parameter transformation, but I have to infer how this example generalizes into a mutation system and how its output fits the addressed slots from slide 06. The slide says the method creates quantity but not necessarily new reasoning families; it does not explain how the proposed checks distinguish a valid new variant from a merely changed number. The proposal label helps, though the bridge from proposal to a future implementation/evaluation remains unstated.

### Slide 10 — LLM augmentation proposal

The example makes clear that a proposed question must fit the slot, but I have to infer who supplies the permitted source, how source-use rights are checked, and what “solve independently” means as a validation procedure. The comparison plan lists metrics but not how a valid family, near-duplicate or content error will be labeled. Since this is an untested design, the slide should make especially clear that neither augmentation nor the joint acceptance gate is an observed ASTRA capability.

### Slide 11 — Model experiments and actual model choice

The examples name model labels from different probes and experiments. I have to infer whether they were compared under the same prompts, dataset, contract and scoring procedure, and how those results led to any model choice in the running product. The caveats say the names are proxy labels and no overall ranking is justified; a small “experiment only / no production choice established” cue would connect the evidence to that limitation.

### Slide 12 — Blind Solver and residual leakage

The data boundary is concrete: the Solver does not receive the answer field. I have to infer how the team knows that the question wording or figure itself does not reveal the key, and how the Reviewer’s source access affects independence. The draft notes both risks, but it does not say what the 21 simulated tests cover beyond a marked-value leakage check or what the tests cannot detect.

### Slide 13 — Parallel work and observed speed

The dependency diagram explains when parallel work is possible. The slide then connects that design to reduced waiting time, but I have to infer how much time is actually saved and how the benchmark’s concurrency of three relates to the main workflow’s default of one (configurable up to three). A concise distinction between the concurrency design, benchmark configuration and measured end-to-end latency would prevent the diagram from being read as a measured product speedup.

### Slide 14 — Repair path and final disposition

The per-question branch is clear for Composer-attributed versus Solver-only errors. I have to infer what happens when a Reviewer issue is ambiguous or not actionable, and how a failed repair’s flag and evidence reach the teacher’s approval screen. The limitation says there is no second Reviewer pass; the narrative should connect that fact to the disposition of a repaired candidate and the user-visible unresolved status.

### Slide 15 — What the before/after numbers establish

The table reports aggregate results for three seeds, while mentioning that two seed-101 runs completed after checkpoint continuation. I have to infer the per-seed spread, whether the before/after scores use the same cases and scoring rule, and whether the increase can be attributed to targeted repair rather than another difference in the run. The draft limits the claim to a narrow benchmark, but should also identify what “correct” means in this table and whether the scoring is independent of the system under test. The timing increase after repair is shown but not interpreted beyond the caption.

### Slide 16 — Conversational assistant and exam-generation path

The intent-to-tool architecture is explained, but I have to infer which exact tool starts the generation path from slide 03 and how conversational clarification from slide 05 becomes the current structured workspace. The text says not all adapters have been run with a real model, and that uploaded file contents are not automatically attached to the interpreter. Those facts leave a gap between “talk to ASTRA about an uploaded exam request” and the actual supported sequence; a concrete supported example with observed tool result would help.

### Slide 17 — Conversation state and live evidence

The example explains why workspace and revision binding matter. I have to infer which of the reported four remote workflows in eight retained upstream calls tested the late-result/new-workspace case, what “success” meant for each, and whether the timeout is included in the success denominator. The slide says no real generation, approval or export occurred, so it should avoid letting the lifecycle example imply those actions were live-tested.

### Slide 18 — Approval, preview and export

The revision/hash rule is clear, but “approved” could mean a technical record tied to a revision or a teacher’s substantive confirmation that the content is acceptable. The slide partly addresses this distinction, yet I have to infer the user journey: when does the teacher see the preview, what does opening a PDF from chat count as, and which exports require that preview? It also says API approval does not require a preview, while a UI-open state is not proof of careful review; spelling out the two separate checks would clarify the assurance level.

### Slide 19 — Evidence table and denominators

The table is a helpful summary, but several rows require reconstruction. “3/12 to TEX” is not broken down by RAG condition, so I cannot tell what the with/without-RAG comparison actually compares. “21 simulated tests across three files” and “197 records/scenarios” do not say how many unique cases or what a pass constitutes. The slide says all PDFs failed compilation, but does not connect the three TEX outputs to that failure or explain whether those runs are the same 12 reported model calls. The evidence types are properly distinguished; adding denominators by condition and one-line pass criteria would make this table self-contained.

### Slide 20 — From retrospective mapping to conclusion

The closing line says ASTRA helps turn vague requests into verifiable steps. I have to infer how much of that benefit has been demonstrated in a teacher-facing end-to-end path, given the stated gap between the planning-MAS contract and main UI, the untested diversity proposals, and the incomplete full-flow benchmark. The final CT mapping is persuasive as an analysis of design decisions, but not yet evidence that CT improved teacher outcomes. A closing sentence scoped to the evidenced workflow and a clear “next evidence needed” would better match the limitations.

## Connections between sections that need a visible bridge

- **Slides 04–06:** Automated intake contract, conversational clarification and the slot/cell model are presented in sequence, but their data handoff is not shown. A single diagram should label the separate components, the main UI path at the cited snapshot, and the branch-only adapter.
- **Slides 07–10:** Retrieval, diversity, mutation and LLM augmentation move from existing retrieval evidence to proposed generation techniques. The transition should explicitly say that the last two are future experiments and are not part of the measured generation path.
- **Slides 11–15:** Model probes, role separation, parallel execution, repair logic and repair benchmark are related, but the deck should identify which exact runtime and model configuration produced the benchmark numbers.
- **Slides 16–19:** The conversational architecture, state safeguards, approval/export and mixed evaluation evidence read like one user journey. The draft needs one visual status map to distinguish source-traced behavior, simulated checks, remote chat checks and actions not exercised live.
- **Slides 19–20:** The evaluation limits should directly constrain the final product claim. As written, the caution is present, but the audience has to reconcile it with the broad closing line themselves.
