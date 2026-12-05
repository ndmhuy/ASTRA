# ASTRA — Opening Exam Creation and deriving the pipeline

**First review batch: P1–P4. Full chapter draft: P1–P10.** Local P labels are content identifiers, not final deck slide numbers. Root alone edits and publishes the working PPTX. Titles and connecting descriptions are deliberately short; the causal reasoning and evidence boundaries stay in notes.

Read this chapter after Input Processing. Its handoff is a candidate with source content and findings, not certification that every file was fully read. Keep **Create Exam closed in earlier overview slides**; P1 is the first opening of that box. Preserve the shared ExamModel and spanning workspace/assistant.

Cross-checked against the completed [source-context ledger](pipeline-context-evidence.md), [role-context matrix](agent-context-matrix.md), [claim audit](pipeline-claim-audit.md) and [benchmark table](verified-benchmark-table.md). The mechanism detail below is pinned THPT Math unless a different layer or adapter is explicitly named.

## P1 — Opening Create Exam: plan, then produce

**Connecting description — on slide**

Input Processing has supplied a candidate with findings. We now open Create Exam into planning/retrieval and generation/verification.

**Diagram — editable Mermaid**

```mermaid
flowchart LR
    subgraph W["Teacher workspace and assistant — interaction throughout"]
        direction LR
        T["Teacher input"] --> I["Process input"]
        subgraph C["Create Exam — opened here"]
            direction LR
            P["Planner /<br/>Knowledge Retrieval"]
            G["Generation and<br/>Verification Pipeline"]
            P -->|"Question plan +<br/>selected source context"| G
        end
        I -->|"Candidate requirements,<br/>content and findings"| P
        G --> R["Return package<br/>Review, revise, approve, export"]
    end
    M["Shared ExamModel<br/>Requirements, question identities, sources, keys and review state"]
    M -.-> I
    M -.-> P
    M -.-> G
    M -.-> R
    K["Application knowledge<br/>and exam rules"] -.-> P
```

**Native layout note**

Retain the preceding four-position workflow. Expand only Create Exam into two neighbouring boxes. Highlight its boundary; keep the Wrapper frame and shared model bar. This is the locator for the chapter. On later pipeline slides, reduce this same map to a narrow top strip and highlight Generation and Verification.

**Takeaway — on slide**

Planning decides what to create and which sources support it; the pipeline must produce and check the actual questions.

**Transition — spoken**

“Could one model simply generate the entire paper and answer key in one call?”

**Presenter notes**

The input processor has recovered requirements, examples and knowledge while retaining role, provenance, reading coverage and unresolved findings. Planning combines that packet with the teacher's settled scope and relevant application knowledge. Some adopted input gaps are nonblocking; this diagram introduces no blanket full-reading gate.

The split exists because recovering input is different from assigning coverage and grounding to planned questions, and a question plan is different from a completed, checked exam. “Planner / Knowledge Retrieval” names a functional responsibility here; it does not assert an additional agent class. The next slides open only Generation and Verification. Teacher approval remains a later decision, not a consequence of model agreement.

Sources: current [brief](BRIEF.md); [input clarification](../ASTRA-CT-input-development/USER-CLARIFICATIONS.md); [role-context matrix](agent-context-matrix.md).

## P2 — Testing one-call whole-paper generation

**Connecting description — on slide**

With a plan and sources available, one model call is the simplest implementation. But a finished paper is not evidence of correct questions.

**Diagram — editable Mermaid**

```mermaid
flowchart LR
    P["Exam plan + sources"] --> L["One model call<br/>Write the whole paper<br/>and its proposed key"]
    L --> E["Paper + key + explanations"]
    E --> Q["What independently checks<br/>the printed questions and answers?"]
```

**Visible comparison — on slide**

- Many constraints and source details compete in one context.
- The author also supplies the proposed answers.
- A valid format does not establish mathematical correctness.

**Evidence caption — on slide**

Historical ASTRA baseline: **50/66 reported correct**, across three 22-question calculus papers. Not selected as the final design.

**Takeaway — on slide**

One-call generation is a baseline; the result still needs checks beyond the author's own proposed key.

**Transition — spoken**

“Would repeatedly telling the same model to improve its draft solve that problem?”

**Presenter notes**

The context and accuracy concerns are design risks, not a measured diagnosis of why each baseline item failed. A whole-paper call must coordinate the exam structure, requested topics and levels, question wording, any visual requirements, keys and explanations at once. That is why context organization and checks become distinct problems; do not replace this explanation with an unsupported claim that a particular small model is sufficient for one item.

The located ASTRA report gives 50/66 correct for the historical one-shot configuration and reports that all three historical baseline papers passed Format + PDF. This is a narrow example of why successful export is different from content correctness. It is not the stricter v2 one-shot condition, which used a changed contract. Do not combine their success counts.

Scope: three seeds, 22 top-level antiderivative/integral questions each; true/false statements are not extra top-level questions in this denominator. The report is located, but this chapter does not claim a fresh run or independent regrading. Source: [verified benchmark table](verified-benchmark-table.md), historical baseline row; report blob `f153b81fae32b5daa46c66fe00ab0fcd17b49271`, sections 3–5. No 1,000-question, batch-of-30 or 10% error claim is established here.

## P3 — Why generic reprompting is not our repair loop

**Connecting description — on slide**

The baseline leaves errors to find. Generic criticism can request another draft, but gives no explicit defect or evidence to verify.

**Diagram — editable Mermaid**

```mermaid
flowchart LR
    D["Current draft"] --> F["Generic feedback<br/>Make it better<br/>Make no mistakes"]
    F --> V["Revise the draft"]
    V --> D
    F -.-> Q["Which question?<br/>Which defect?<br/>What would count as fixed?"]
```

**Decision — on slide**

We reject generic reprompting as the final repair design. A useful repair needs a located issue, supporting evidence and a check after the change.

**Takeaway — on slide**

Repeating a request is not the same as diagnosing a defect.

**Transition — spoken**

“How does formal exam production separate writing, solving and review so that errors can be investigated?”

**Presenter notes**

This is a considered illustrative alternative, not a located ASTRA experiment using randomly selected criticism. A vague prompt might improve a draft, but by itself it supplies neither a specific target nor evidence that a particular error has been repaired. Do not attach the historical extra-Blind-Solver loop's numbers to this diagram: that discarded implementation reran a Solver and combined warnings, a different mechanism.

This rejection is narrow. Structured self-feedback can be useful: Self-Refine studies a generate–feedback–refine method using the same underlying model. Its results on its tasks do not measure the generic loop above or establish an ASTRA benefit. We are deriving the need for explicit responsibilities, information boundaries and issue-specific checks, not a ban on using the same model family.

Sources: [public claim check](PUBLIC-CLAIM-CHECK.md); P01 in [primary sources](public-primary-sources.json), Madaan et al., *Self-Refine* (2023), abstract/method; [claim audit](pipeline-claim-audit.md), generic prompting and v1 distinction.

## P4 — From exam-committee tasks to agent roles

**Connecting description — on slide**

Formal exam production separates writing, candidate-perspective solving, revision and approval. We use that division to derive ASTRA's roles.

**Pattern statement — on slide**

In documented formal exam production, specialists repeatedly review a paper through different tasks before approval.

**Diagram — exact native-shape brief**

Use a two-row mapping with four aligned columns; vertical arrows mean **responsibility mapping**, not runtime order:

| Documented human task | ASTRA responsibility |
| --- | --- |
| Write questions and mark scheme | **Composer** — construct questions and proposed keys |
| Work through the paper as a candidate | **Blind Solver** — solve without the author's key |
| Revise and check the paper | **Reviewer** — inspect evidence and locate defects |
| Approve the final paper | **Teacher** — decide what to accept |

Below Composer, add a connected **Illustrator** box labelled “Realize requested visuals.” Its connector is labelled “Visual specification”; this is ASTRA's computational task split, not a claim about every examination board's staffing. Along the bottom, put a separate narrow **Deterministic checks** bar labelled “Schema, counts, identity and visual coverage.” Do not draw code checks or the teacher as extra LLM agents. Do not add a chronological arrow through the role columns yet.

**Takeaway — on slide**

Separate the jobs first. Then give each role only the information needed to do its job.

**Transition — spoken**

“What should each role know—and what must a blind solver deliberately not know?”

**Presenter notes**

The precedent is bounded. Cambridge International describes question and mark-scheme creation, revision, proofreading, an expert sitting the paper and final approval. OCR's Scrutineer guide explicitly calls for a candidate-perspective attempt before consulting the mark scheme. These are documented formal production workflows, not a universal account of ordinary classroom tests.

We preserve the functional distinction rather than claiming a one-to-one simulation of people. Composer constructs; Illustrator realizes a mathematical visual specification when needed; Blind Solver derives an answer from student-facing content; Reviewer examines evidence and attributes a suspected defect. Deterministic checks enforce inspectable structural conditions, while the teacher retains approval. Separation does not guarantee independent mistakes or correctness; the context and evaluation design still matter.

Sources: P05, Cambridge International, *How we create an exam paper*, pp. 1–2; P06, OCR, *Assessment Material Production Guide — Scrutineer* (2015), pp. 3–4, indexed in [primary sources](public-primary-sources.json). ASTRA role support: [agent context matrix](agent-context-matrix.md), core `dda66661fcc8cde37c85e7d55d8857ecb8cc9764` and runtime `3cd28cd9bfcc3d5ab4294601ddc1ad041038c7b4` as distinct source layers.

## P5 — Giving each author the context its job needs

**Connecting description — on slide**

The roles need different inputs. Composer needs the plan and sources; Illustrator needs the visual specification and local question.

**Diagram — editable Mermaid**

```mermaid
flowchart LR
    P["Section plan + requirements<br/>Selected knowledge / examples"] --> C["Composer<br/>Construct the item"]
    C --> Q["Question + proposed key<br/>and private solution"]
    C --> V["Visual request<br/>Question ID + stem + description"]
    V --> I["Illustrator<br/>Realize the requested visual"]
    I --> D["Drawing source linked<br/>to that question"]
```

**Visible explanation — on slide**

The plan binds the task; source context supports its content. The visual request supplies labels, quantities and geometry without sending the proposed answer.

**Takeaway — on slide**

Context is chosen from the role's task, rather than copied wholesale to every worker.

**Transition — spoken**

“The author can know its intended answer. Should the solver receive that same authoring context?”

**Presenter notes — context, cause, exclusion and output**

**Composer.** Its expected task is to construct the accepted section's questions and private proposed answers/solutions. The inspected THPT runtime supplies `part`, ordered `slots`, `requirements`, conditional `reference_exam`, filtered `reference_material` and `feedback`; the runner adds an output schema. Slots bind topic/objective/level and question identity; requirements constrain the item; selected references support subject content and style. A private key/solution can help the writer construct an item backwards, so the design does not pretend that Composer is answer-blind. Other sections' authoring slots are outside this packet; serial admission may additionally pass previous stems. A full reference exam is blanked when curriculum-linked slots are used. The output is a typed section with questions, proposed answers/solutions and any illustration requests.

**Illustrator.** The THPT call supplies only requested question IDs, stems and mathematical descriptions. These identify the target item and the visual givens to realize. It does not pass Composer's private key/solution through this request packet. Its instruction requests native TikZ drawing source or a structured variation-table representation rendered by the server. Typed output and structural checks are distinct from judging whether a rendered picture is visually correct. The separate core layer additionally checks exact visual coverage and identity/spec binding; do not attribute every core guarantee to the THPT call.

Source pins: runtime `3cd28cd`, `src/exam_baseline/thpt/agents.py`, Composer `data`/contract and Illustrator; `thpt/orchestrator.py:187–201` for the visual-request projection. Core `dda66661`, `pipeline/views.py:11–43` supplies the separately identified coverage/identity checks. See [context matrix](agent-context-matrix.md).

## P6 — Solving the printed task, not hidden intentions

**Connecting description — on slide**

Private authoring context can contain an intended condition missing from the paper. A blind solve tests what a student can actually infer.

**Diagram — exact native-shape brief**

Use two clearly separated panels, joined only by the printed item:

| Author's private construction | Student-visible item sent for blind solving |
| --- | --- |
| Intended condition: **x > 0** | “Which value satisfies **x² = 9**?” |
| Proposed key: **A: 3** | **A: 3 · B: −3 · C: 0 · D: 1** |
| Keep this intention and key outside the Solver packet. | Both A and B satisfy the printed equation. |

Below the right panel, draw **Blind Solver → Ambiguous: two valid options**. A small caption says **Constructed teaching example, not an observed ASTRA failure**. A thin context ribbon feeding the Solver reads **Student-facing task projection + required drawings + fresh solving instructions**. A crossed connector from private key/intention makes the withheld information explicit.

**Takeaway — on slide**

Blinding tests the visible task. It does not guarantee that the Solver is right or that model errors are independent.

**Transition — spoken**

“If the answers differ, how do we decide whether the question, the key or the solve needs repair?”

**Presenter notes — context, cause, exclusion and output**

The Solver's job is to derive an answer from the question a student can use, or explicitly report ambiguity or unsolvability. THPT's `student_view` projects question ID, stem, choices and statement texts; its call also carries drawings. Composer keys/private solutions, requested authoring slots and private intention are not in that question projection. Fresh role instructions require independent reasoning and checks of domains, units, rounding, uniqueness and diagrams; those instructions are not additional mathematical givens. The result contains an answer, reasoning and per-item `solved`, `ambiguous` or `unsolvable` status, with schema and coverage checks.

Any condition needed for a unique answer must appear in student-visible content, including applicable printed shared instructions. Here Reviewer must first check whether `x > 0` appears anywhere the student receives. If absent, add the condition or revise the item/options, then solve again. The Solver can also err; a mismatch alone does not establish a writer defect.

Implementation boundary: the THPT projection is not the final rendered PDF and does not itself carry every printed shared instruction. The separate core version uses text and LaTeX/drawing source with an explicit source-inspection scope. Do not say either route has visually inspected final rendered pages merely because it received drawing code.

The context×model question is separate. No located factorial experiment establishes that context matters more than base-model identity, and neither a fresh call nor a different model guarantees independent errors. Sources: runtime `3cd28cd`, `thpt/rendering.py:102–106`, `thpt/orchestrator.py:426–446`, `thpt/agents.py:365–406`; [claim audit](pipeline-claim-audit.md), C04–C07. Public P01/P03/P04 in [primary sources](public-primary-sources.json) do not establish a universal different-family rule.

## P7 — Diagnosing disagreement before targeted repair

**Connecting description — on slide**

A mismatch can come from the question or the solve. Review must inspect both before choosing what, if anything, to repair.

**Diagram — editable Mermaid**

```mermaid
flowchart LR
    E["Paper + visual source<br/>Requirements + proposed key/solution<br/>Independent Solver result"] --> R["Reviewer<br/>Locate the issue and assess its cause"]
    R --> C["Writer-side issue<br/>Repair the targeted item;<br/>redraw if needed; solve again"]
    R --> S["Solve-side issue<br/>Recompute from student givens;<br/>do not reveal Writer / Reviewer answers"]
    C --> K["Check updated artifacts<br/>Retain unresolved findings"]
    S --> K
    K --> T["Teacher review<br/>Decide what to accept"]
```

**Evidence callout — on slide**

Historical extra-Solver + warning union: **58 → 52/66 correct**, false alarms **9 → 19**. Later targeted repair reported gains, under changed v2 contracts.

**Takeaway — on slide**

More warnings are not automatically better. A repair must address the evidence and preserve what was already valid.

**Transition — spoken**

“Now that the roles and information boundaries are clear, in what order must their work happen?”

**Presenter notes — context, cause, exclusion and output**

The THPT Reviewer receives the request/matrix with `rag_evidence` excluded, full questions including Composer's private keys/solutions, drawings, independent Solver results and rendered student LaTeX. When RAG is present, its additional scope packet contains source IDs, curriculum IDs and warnings, not the raw evidence text. The request/matrix may contain other reference fields; do not claim this packet excludes all source material. The full questions and independent reasoning support comparing and recalculating competing answers; constraints support coverage and difficulty review; student source supports content/format inspection. This differs from the core `reviewer_view`, which does not contain Composer's private keys.

The Reviewer's instruction requires actionable question IDs and attribution: Composer for defective question/key/solution, Solver for defective reasoning or conclusions, unknown when evidence cannot decide. It explicitly says not to blame Composer just because answers differ and not to send Writer keys or Reviewer-proposed answers to the blind Solver. Unknown attribution remains uncertain; do not present it as a confirmed writer defect.

The implemented repair routing is narrower than a generic “send every issue to any agent” story. At this pinned THPT version, an explicit Composer target selects writer repair; other targeted discrepancies take a Solver recomputation path. Writer repair can redraw changed visual requests and then blind-solve the changed item. Solver repair can see its own earlier output but not Writer keys or Reviewer answer prose. Failed candidate updates retain the original question with its corresponding solve. Unresolved checks remain findings for the teacher. Reviewer runs once; the repaired artifact is not automatically reviewed by Reviewer a second time, and still requires human inspection.

Evidence at this decision: the historical Haiku 5.5 sequential extra-Solver/union loop reports 58→52/66 correct and false positives 9→19. This is the measured old loop, not P3's illustrative generic-prompt alternative. The later v2 targeted pass reports sequential 55→65/66 and parallel 63→65/66 with zero observed regressions in the reported six paper runs; the final configurations each retain one wrong, unflagged item. Several contracts and checks changed together, so the v1→v2 comparison does not isolate attribution alone.

Sources: runtime `3cd28cd`, `thpt/orchestrator.py`, `review_data` and one-review/repair/output flow; `thpt/agents.py`, `ReviewerAgent`; `thpt/repairs.py`, `repair_flagged`. Report source/register and scope: [claim audit](pipeline-claim-audit.md), C09/C10, and [benchmark table](verified-benchmark-table.md), sections 2–3.

## P8 — Ordering the work before changing the schedule

**Connecting description — on slide**

The context boundaries imply dependencies. First define a sequential reference algorithm; then ask which independent work can overlap.

**Diagram — editable Mermaid**

```mermaid
flowchart LR
    P["Plan + selected sources"] --> U["Next intact section /<br/>shared-stimulus group"]
    U --> C["Compose and<br/>validate structure"]
    C --> V["Prepare required visuals<br/>and validate the handoff"]
    V --> S["Blind solve<br/>and validate coverage"]
    S --> A{"All units processed?"}
    A -->|"No: next unit"| U
    A -->|"Yes"| M["Merge and cross-check"]
    M --> R["Review once"]
    R --> F["If flagged: bounded repair<br/>and affected checks"]
    F --> T["Return for teacher review"]
```

**Caption — on slide**

Conceptual sequential reference; not a measured execution trace. Skip visual work only when no required visual exists.

**Takeaway — on slide**

Draft before drawing, required content before solving, and all units before whole-paper review.

**Transition — spoken**

“Must section B wait while section A is being illustrated or solved?”

**Presenter notes**

This makes the dependencies understandable before changing scheduling. Keep a shared passage and all its dependent questions together. A drawing needed to solve a question belongs before that solve; student-facing content must be usable before verification begins. Deterministic contract, count/order, identity, coverage and cross-question checks sit at the relevant boundaries; code checks do not establish semantic correctness. After whole-paper review, the bounded pass updates only the targeted work and its affected checks; a matched result is not teacher approval.

“Processed” means the required stages returned their artifacts and findings; an ambiguous solve is not silently converted into approval. Skip targeted repair when there are no actionable flags. Source invariants describe what the implementation checks, not proof that all semantic or rendered-visual defects are detected.

Crucially, this fully serial loop is a teaching reference, not the literal ASTRA configuration labelled “Sequence.” The pinned THPT runtime creates per-section preparation tasks; Composer concurrency one limits the Composer slot, but the completed section can proceed to illustration and solving while another section enters Composer. Whole-paper Reviewer follows the gather/merge barrier. Sequential mode also appends earlier stems for later Composer calls. The later measured comparison therefore varies more than a clean serial-vs-overlap switch.

Sources: runtime `3cd28cd`, `thpt/orchestrator.py:375–498`, plus repair/output flow; [benchmark audit](pipeline-claim-audit.md), “What Sequence actually schedules.” Precise diagram placement: [scheduling brief](scheduling-diagram-brief.md).

## P9 — Overlapping units while preserving dependencies

**Connecting description — on slide**

Different CPU instructions can occupy different stages at once. Likewise, independent exam units can overlap without reordering a unit's own work.

**Diagram — exact native-shape brief**

Use the two schedule panels in [scheduling-diagram-brief.md](scheduling-diagram-brief.md): a conceptual fully serial reference above a dependency-preserving overlap below. Three colours identify intact units A/B/C; letters D/V/S identify Draft, required Visuals/validation and blind Solve. Arrows within each row preserve D→V→S. A common footer places merge, whole-paper Review, bounded repair/checks and teacher review after the required units finish.

**Caption — on slide**

Illustrative equal-duration slots, not seconds or measured ASTRA traces. Available concurrency and stage duration limit the gain.

**Takeaway — on slide**

Overlap independent sections or groups; preserve dependencies within every item and shared-stimulus group.

**Transition — spoken**

“Does ASTRA's recorded configuration comparison show a useful reduction in whole-paper time?”

**Presenter notes**

The CPU analogy contributes one idea: start a different independent work unit when the next stage or resource is available. We do not claim ASTRA is a literal CPU, that every CPU has three stages, or that dependent work on the same question can run together. A unit without a required visual may skip V; the illustrated equal-length example assumes all three units require that stage so its dependencies are visible.

The illustrative nine-slot versus five-slot schedule explains overlap. Those counts are not a promised ASTRA speedup: real stage durations vary, concurrency is bounded, provider limits and cross-item checks matter, and whole-paper review/repair/rendering add tail work. The pinned “Sequence” configuration already permits some of this overlap, so do not label the top and bottom panels with the benchmark configuration names or attach their timing numbers to these cells.

Throughput means completed work units per time under a continuing workload; latency means time until one paper is ready. The ASTRA report supports a whole-paper elapsed-time comparison, not measured sustained throughput. P07 in [primary sources](public-primary-sources.json) supplies the CPU precedent; [claim audit](pipeline-claim-audit.md), C12/C13, supplies the ASTRA distinction.

## P10 — Evaluating elapsed time alongside correctness

**Connecting description — on slide**

The schedule explains possible overlap. ASTRA's reported benchmark tests the final configurations; it does not isolate scheduling alone.

**Diagram — native editable chart brief**

Use two horizontal bars with a shared seconds axis starting at zero, directly labelled:

| Reported v2 configuration | Mean whole-paper seconds through PDF | Reported correct |
| --- | ---: | ---: |
| Sequential + targeted repair | 223.8 | 65/66 |
| Parallel + targeted repair | 186.2 | 65/66 |

Callout: **37.6 seconds / 16.8% lower mean elapsed time**. Put the correctness figures beside their respective bars, not on the time axis. Do not invent error bars: the report's ± notation is not defined as an uncertainty interval. The chart and captions are separate from the conceptual schedule.

**Evidence caption — on slide**

Reported three-paper calculus benchmark per configuration; PDF included. Both final configurations retained one wrong, unflagged question.

**Takeaway — on slide**

This configuration trade-off reduced reported whole-paper time while retaining 65/66; it is not a correctness guarantee.

**Transition — spoken**

“With construction, checking and scheduling explained, how should teachers inspect the remaining findings and approve the package?”

**Presenter notes**

Report scope: three seeds per configuration, 22 top-level questions each, controlled antiderivative/integral content, no real retrieval or visual track. Mean wall-clock time includes PDF compilation. Both seed-101 v2 runs resumed checkpoints, while seeds 202/303 ran fresh; completed 3/3 is not evidence of 100% first-attempt reliability. The correctness labels and timings are source-reported and were not independently reproduced in this audit; full raw receipts were referenced outside the available local Git evidence.

Subtracting table means gives 223.8−186.2=37.6 seconds; dividing by 223.8 gives 16.8%. The report's named v2 runtime is `3cd28cd`; its actual scheduling already overlaps some section work even with Composer concurrency one, and only sequential mode carries prior stems. Attribute the result to the compared configurations, not a perfectly controlled scheduling-only experiment or context-only ablation. It establishes neither papers/hour nor a teacher-time saving.

The historical one-shot baseline's 50/66 at 93.3 seconds is a different configuration/contract. The final parallel row reaches 65/66 at 186.2 seconds—roughly twice that baseline elapsed time—after combined architecture, contract, checking and repair changes. This is a quality/time trade-off, not evidence that the full pipeline is faster than one-shot generation. No complete cash-cost comparison follows from partial token lower bounds.

Source: [verified benchmark table](verified-benchmark-table.md), sections 1, 3 and 4; pinned report commit `e1d7af28`, blob `f153b81fae32b5daa46c66fe00ab0fcd17b49271`, lines 49–70, 89–107. Retain the chart's units, denominator, residual error and configuration caveat when editing the working deck.

## Preserved questions without established results

These are internal notes for later owner decisions, not extra benchmark slides:

- **Context × model 2×2:** no matching four-cell experiment was located. If retained as a future evaluation question, define answer access explicitly: authoring-context/key exposure versus student-only content, crossed with same versus different base model. A fresh role call is not automatically a new model. Leave all result cells unpopulated; do not claim context dominates model identity.
- **>1,000 questions, batches of 30, approximately 10% errors:** no matching denominator, run ledger or error rubric was located. Preserve as an unverified user observation if needed, not a measured probability.
- **Small Composer sufficient for single items:** no matched single-item sufficiency study was located. Scoped authoring is a design rationale; it is not proof that a model size is always adequate.
- **Agreement ≈98% correct:** no conditional-accuracy table was located. The report's final 98.5% across 66 items is a different quantity and includes an unflagged error.
- **One versus two Solvers:** a supplied-deck text-only fixture pilot is separately qualified in the audit; its primary run ledger was not found. It is neither the old extra-Solver warning-union loop nor the proposed context/model factorial experiment.

Evidence basis: [claim audit](pipeline-claim-audit.md), C03–C08 and C11. The full chapter preserves the original Group1 progression from a simple loop to roles, contracts and scheduling; it replaces unsupported historical settings/results with the located report's bounded statements. All PPTX/Drive integration remains with root.
