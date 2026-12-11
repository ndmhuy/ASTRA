# Cold review of R03, slides 1–14

Perspective: a nontechnical teacher seeing this proposal for the first time.

Read only: docs/slides/ASTRA-CT-working/R03-visible-first14.md. I did not open the PDF, briefs, history, notes or other reviews. This is a review of the visible wording and reasoning, not of the rendered layout or the underlying implementation. Slides 6–14 are the main review scope.

## Verdict

The intended argument is recoverable, but slides 6–14 still have blockers as a self-contained explanation. I understand why reading, planning, drafting and checking are different jobs. I can also see why a matrix, a sample and a reference should be treated differently. The weak connections are why the shared exam record and teacher-support layer are needed, how the observed reading failures change the actual route, and what an unread requirement means for the candidate plan.

The section sometimes presents a design choice more strongly than its visible evidence supports. It also leaves the most consequential teacher question unanswered: if the matrix is unread at one question, what may the proposed plan claim to satisfy?

A list of readers, records, checks and support features does not answer those questions. Each addition needs a visible reason and a consequence for the teacher.

## The line of thought I can retell, in order

1. **Slides 1–3: define the teacher’s task.** I want an exam that fits my subject, scope, format and difficulty. I may supply a matrix or reference files. The result should include the student paper, a key with explanations, and findings I can review. Success means the content is correct, the requirements are met, and I can use the result without rebuilding it.

2. **Slides 4–5: notice what can be reused.** Comparable exams can keep their section order and question types while changing their questions and targets. Therefore, the system can keep a configurable blueprint instead of inventing the structure every time. I understand the formula as a shorthand for combining my inputs, the application’s knowledge and those rules. It does not yet explain how the work is done.

3. **Slide 6: turn that description into an ordered workflow.** First receive my request and files, then make them usable, then create the exam, then return the package. The application supplies knowledge and rules as well, so I do not have to provide every fact myself.

4. **Slide 7: open the large boxes.** Reading my files recovers requirements and source material. Planning assigns coverage and chooses supporting material. Drafting produces actual questions and explanations; checking asks whether they are correct and meet the plan. These jobs deserve separate attention because success at one does not prove success at the next. I can infer that a shared exam record keeps their work connected and that the surrounding product helps me save, review and revise it, but the slide does not yet explain those two additions through an example.

5. **Slide 8: focus on the first difficult handoff.** The planner needs more than extracted words. It needs to know which words are requirements, which are examples or knowledge, where they came from, and what could not be read.

6. **Slides 9–10: find two different patterns in the inputs.** The files have different purposes, and they also differ in how easily their content can be recovered. A readable matrix and a scanned matrix have the same purpose but need different reading methods. A sample and a reference can both be PDFs yet have different authority. Therefore, file purpose and reading method must be decided separately.

7. **Slide 11: learn why more processing is not automatically better understanding.** Ten replies can include partial reads. An index covering 199 pages can still leave the requested scope unresolved. Keeping a total is also different from keeping each question’s requirement. These observations justify preserving detail, reporting gaps and identifying the requested scope. They do not, by themselves, demonstrate that the proposed route beats a carefully instructed single-model approach.

8. **Slides 12–13: propose a route and show its intended output.** Recover usable text and tables directly where possible; use bounded help for scans or visual material; preserve the role, source and reading gaps. Give planning that information with uncertainty still visible. In the Chemistry illustration, the unread Q08 cell must remain an unread source value even if the planner suggests a difficulty.

9. **Slide 14: test the proposal fairly.** Compare the approaches on the same files and task. First check whether they preserve requirements, meaning and visible gaps. Only then compare time and cost. This is a sensible evaluation plan, but the visible section supplies no comparative results.

That is a coherent argument once I fill in the connections. The fixes below would put those connections on the slides.

## Blockers and exact fixes

### B1 — Slide 7 does not fully explain why the workflow becomes five responsibilities

**Where I lose the connection:** “Reading files does not decide what to test” distinguishes reading from planning, but is too broad when my matrix already specifies what to test. The shared record and Wrapper then appear as additional features. “Shared contract” does not tell me what problem it prevents, and the Wrapper overlaps with the teacher interaction and review boxes.

**Exact fixes:**

Replace the opening explanation with:

> Reading a matrix recovers the teacher’s requirements. Planning assigns those requirements to questions and selects supporting material. Drafting creates the questions and solutions; checking tests the result against the plan and evidence.

Give the shared exam record a visible reason:

> Shared exam record: keep each question linked to its requirements, sources, answer, solution and review status, including after a revision.

Explain the surrounding support through a teacher action:

> Teacher support surrounds the workflow: save progress, show findings, record decisions and return a revision to the work it affects.

Keep the useful warning that these are responsibilities rather than five sequential steps. Replace “shared contract” and “affected core” with the explanations above. This establishes why the boxes split and why their results must stay connected.

### B2 — Slides 9 and 11 make the rejection sound more established than the visible evidence allows

**Where I lose confidence:** Different document roles and uneven reading difficulty are good reasons to investigate routing. They do not establish that one model cannot respect roles, or that routing will be cheaper or more faithful. Slide 14 correctly proposes the comparison that would answer that question.

Slide 11 also labels all four rows as failures that changed the design. “40 addressed units retained” is a successful retention result, not an explained failure. “Intake gaps could be flags while planning continued” does not tell me what was actually wrong, if anything. References to development notes cannot carry the explanation in a cold read.

**Exact fixes:**

Change slide 9’s title to:

> Why We Propose Routing Inputs Before Planning

Replace its decision line with:

> Design choice: identify each input’s purpose and reading needs before planning. We will compare this route with sending the same inputs directly to one model.

On slide 11, change the subtitle to:

> These observations motivate safeguards. They do not yet show that the routed approach outperforms the shortcut.

Make the rows say what the visible evidence actually supports:

| Visible observation | What it shows | Design response to test |
| --- | --- | --- |
| Matrix replay retained 40 individually identified requirements | The check must examine individual requirements, not only the total count. | Preserve each question’s requirements and any conflicts. |
| Ten image replies included four partial reads; the scope step timed out | Receiving a reply does not prove that the input was completely read or its scope understood. | Track coverage and unresolved findings; bound recovery attempts. |
| All 199 pages were indexed, but the requested scope remained unresolved | A page index alone does not identify the content the teacher requested. | Identify the requested content before treating it as evidence for the plan. |
| A candidate plan could be produced while input gaps remained flagged | A proposed plan can exist while its source evidence is incomplete. | Report plan completeness and source-reading gaps separately. |

The last row should not be described as a demonstrated defect unless the slide states the wrong behavior observed. Do not invent a before-and-after result to strengthen the story.

### B3 — Slide 12 does not show how unresolved scope or an incomplete read affects the route

**Where the inference breaks:** The 199-page example leads to “select the required source scope,” but the route only shows inventory, reading and extraction. A size limit does not tell the reader which chapter or passage the teacher asked for.

“No / partial” leads into visual reading, but the diagram does not say what happens if that reading is still partial. The output lists findings without making the consequence visible.

**Exact fixes:**

Expand the first box’s wording to:

> Identify purpose and requested content  
> Record file identity, reading limits and any unresolved scope

Add immediately below the route:

> Read the selected content within the stated limits. If the requested content cannot be identified, keep that uncertainty visible; do not silently substitute other material.

Add at the output:

> Anything still unread stays marked as unknown. Record what was read, what was not read and where each result came from.

Make the pattern-to-action explanation explicit in one sentence:

> Different purposes require different treatment; different reading conditions require different readers; incomplete reads require visible gaps.

This closes the reasoning without introducing another subsystem or claiming that a limit solves a scope problem.

### B4 — Slide 13 risks turning an overall difficulty request into an answer for an unread matrix cell

**Where I am misled:** A “medium-difficulty exam” does not determine the difficulty of Q08. It may require a mixture of question difficulties. The current example carefully calls “medium” provisional, but “Medium from the overall request” can still suggest that the unread matrix requirement has been legitimately filled.

The slide also does not state what the unresolved cell means for the claim that the plan follows the matrix. Separate fields and attached findings are useful only if they prevent that misleading claim.

**Exact fixes:**

Replace the provisional-value panel with:

> POSSIBLE PLAN SUGGESTION  
> Medium is only an illustrative suggestion. The overall request does not determine Q08’s level, and the matrix value remains unread.

Replace the sentence below the panels with:

> Keep the matrix value marked unknown. A suggested plan value does not resolve that gap or establish compliance with the matrix.

Add the consequence:

> Report “Q08 matrix compliance unresolved” even if every candidate-plan field has a value.

State, in ordinary language, the proposal’s rule for whether such a gap permits further drafting or requires resolution. The visible slides do not supply that rule, so I cannot infer it. At minimum, distinguish these two claims on slides 12–14:

> A proposed plan has been filled in.  
> The supplied requirements have been recovered and satisfied.

Those claims need different evidence. This fix concerns what the presentation promises; it does not require inventing a new teacher-approval workflow.

### B5 — Slide 13 does not yet demonstrate the route it is supposed to explain

**Where the connection is missing:** The table mainly restates the three document roles. It does not show how their reading conditions produce different actions and how those actions change what the planner receives. Also, “the Chemistry example” has not appeared earlier; the earlier request was Mathematics.

**Exact fixes:**

Start with:

> Consider a new, illustrative Chemistry request.

Keep the conspicuous statement that this is not a captured app response. Replace “12 example items” with “12 question rows in the illustrative matrix,” so “example” is not confused with the sample paper’s role.

Use the existing three inputs to show a short cause-and-effect chain:

| Input condition | Reading action | What planning receives |
| --- | --- | --- |
| Scanned matrix; Q08 difficulty remains illegible | Read the grid and preserve the question-to-cell relationships; leave the illegible value unknown. | Twelve question rows, recovered requirements and a specific Q08 finding. |
| Sample PDF has recoverable wording and a shared-question layout | Recover the wording and preserve which questions share the material. | Examples of form and style, without adding binding counts or topics. |
| Relevant reference passages are recoverable | Recover the selected passages and retain their page references. | Supporting subject material that can be traced back to its source. |

End with:

> The reading method changes with the content, but the handoff always preserves purpose, origin and gaps.

This would demonstrate the strategy instead of rewarding a list of supported file types.

## Smaller wording and connection fixes

- **Slide 5 into slides 10 and 13:** “Abstract away cosmetic layout details” is compatible with preserving meaningful layout, but the distinction needs one phrase. Use “Decorative layout details; retain layout that connects questions, tables, diagrams or shared passages.”

- **Slide 8:** Replace the sentence about an “adopted input/planning black box” with “This shows the information planning needs, not a claim that the application makes a separate call for every box.” Put it in a small note if needed. The main explanation should be about the information and its limits.

- **Slides 9–12:** Introduce “one AI model” before using “LLM.” Replace “bounded” with “within stated limits on pages, attempts and cost” on first use. Otherwise I cannot tell what is being bounded.

- **Slide 10:** Add “Use the teacher’s stated purpose; a file may contain more than one kind of material.” A file extension does not establish its purpose, and neither does assigning one label to an entire mixed document.

- **Slide 11:** Replace “addressed units” with “requirements tied to individual questions,” and “scope resolver timed out” with “the step identifying the requested content timed out.” “Adopted intact” and commit details do not help me understand the argument; move them to notes.

- **Slide 12:** Rename “Evidence packet” as “Information for planning,” followed by its contents. Page references help me trace and check a claim; they do not certify that the reference is correct.

- **Slide 14:** Replace “held-out files” with “files not used to design the route.” Replace “candidate and status fidelity” with “honest plan and reading status,” and “outer missing-field checks” with “checks for required plan fields.”

- **Slide 14:** Add one concrete scoring example: “For Q08, correctly reporting ‘unread’ preserves the gap; reporting a guessed level as recovered fails, even if it is cheaper.” State explicitly that this slide is the evaluation plan and that comparative results are not presented here.

## What should survive revision

The reusable-blueprint argument in slides 4–5 provides a useful starting point. The separation of document purpose from reading condition in slide 10 is the strongest design inference in the bounded section. The distinction between unread source values and plan suggestions is necessary, and fidelity before efficiency is the right evaluation order.

Those points become persuasive when they form one chain: the teacher’s requirements must survive reading; different purposes and reading conditions create different risks; the route addresses those risks; uncertainty survives the handoff; the comparison checks whether that actually happens.

My teacher-level test for the revised section is whether I can say:

> The system separates reading, planning, drafting and checking because each answers a different question. It keeps their work connected so a change to a question can be traced through its answer and review. For inputs, it first asks what the material is for and how it can be read. It preserves usable structure, seeks limited help where necessary and reports what remains unknown. A suggested plan does not turn an unread requirement into a known one. We must test whether this approach preserves information before claiming that it saves time or money.
