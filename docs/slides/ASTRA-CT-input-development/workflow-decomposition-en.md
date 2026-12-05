# ASTRA — From abstraction to workflow decomposition

Three English slide drafts. Place immediately after the existing pattern-to-abstraction argument and before the detailed Input Processing section. W1–W3 are local content labels, not final deck slide numbers. Diagrams describe the proposed functional design; they make no runtime or measurement claim.

**Ready for incremental integration.** Use W3 as the shared opener for Input Processing, then continue with the one-model-shortcut comparison in `input-processing-en.md` (its Slide 2). Its Slide 1 restates the same boundary and should be folded into W3's notes rather than shown as a second opening slide. The root coordinator owns PPTX and Drive updates.

## W1 — From abstraction to a four-stage workflow

**Connecting description — on slide**

The abstract model defines the required package. Now we turn it into four stages, from teacher input to a package ready for review.

**Diagram — editable Mermaid**

```mermaid
flowchart LR
    T["Teacher input<br/>Request and optional files"]
    P["Process input<br/>Establish usable requirements<br/>and source content"]
    C["Create exam<br/>Plan, draft and check"]
    R["Return package<br/>Paper, key, explanations<br/>and review findings"]
    K["Application inputs<br/>K: relevant knowledge<br/>θ: blueprint rules and constraints"]
    T --> P
    P -->|"Requirements, sources and findings"| C
    C -->|"Reviewable exam package"| R
    K -. "Rules and metadata" .-> P
    K -. "Knowledge and rules" .-> C
```

**Takeaway — on slide**

This gives us the overall order of work; each box still hides a different problem to solve.

**Transition — spoken**

“What must happen inside these boxes, and what must remain consistent between them?”

**Presenter notes**

The preceding abstraction expresses an exam package as `E = Φ(T, K; θ)`: teacher inputs, application knowledge and configurable exam rules determine what we must produce. We now turn that mapping into a coarse algorithm, ending with a package the teacher can review.

Teacher input means the teacher's request and any supplied matrix, sample paper or knowledge reference. Application knowledge and rules remain visible because the task never depended on the teacher's files alone. “Return” means making the package available for review; generation does not imply teacher approval. On the next slide, retain these same four workflow positions and expand their responsibilities in place.

## W2 — From workflow to five functional cores

**Connecting description — on slide**

The same workflow splits into input, planning and generation/checking, with one shared ExamModel and a Wrapper supporting teachers throughout.

**Diagram — editable Mermaid**

```mermaid
flowchart LR
    subgraph W["5. Product Wrapper — workspace, AI chatbot, progress and saved work"]
        direction LR
        T["Teacher input<br/>Workspace / chat"]
        P["Process input<br/>2. Input Processing"]
        subgraph C["Create exam"]
            direction LR
            L["3. Exam Planning and<br/>Knowledge Retrieval"]
            G["4. Generation and<br/>Verification Pipeline"]
        end
        R["Return package<br/>Teacher review, revision,<br/>approval and export"]
        T -->|"Request and files"| P
        P -->|"Requirements, source content<br/>and unresolved findings"| L
        L -->|"Question plan and<br/>relevant source excerpts"| G
        G -->|"Paper, key, explanations<br/>and review findings"| R
        R -->|"Requested revision;<br/>recheck affected work"| G
    end
    M["1. Exam Modeling — shared ExamModel<br/>Requirements and plan; question/group identities; source links;<br/>questions linked to keys and explanations; review/version/approval state"]
    K["Application knowledge,<br/>curriculum metadata and blueprint rules"]
    M -. "Shared representation" .-> P
    M -.-> L
    M -.-> G
    M -.-> R
    K -. "Rules and metadata" .-> P
    K -. "Knowledge and rules" .-> L
```

**Diagram reading — small on-slide caption**

Solid arrows carry work and revision requests. Dashed arrows show shared definitions or supporting inputs. Numbers identify responsibilities, not execution steps.

**Takeaway — on slide**

The workflow orders the work. The five cores divide its responsibilities: ExamModel is shared, and the Wrapper supports the teacher throughout.

**Transition — spoken**

“We will now zoom into Process input: what must planning receive before it can make a meaningful exam plan?”

**Presenter notes — why each split is necessary**

Expanding the same workflow reveals separate work: understand the inputs, decide the exam plan and its sources, then generate and verify questions. All of this needs a shared exam representation and continuous support for the teacher.

| Functional core | Hidden work that requires this responsibility | Necessary handoff or dependency |
| --- | --- | --- |
| **1. Exam Modeling** | A matrix cell, a planned question, its grouped passage, answer and review finding must still refer to the same question after generation or editing. Define their common fields and relationships. | Every core uses **ExamModel**, the shared structured representation of one exam. Revision must preserve those links and mark affected answers or checks as needing refresh. This is a common contract, not an extra chronological stage. |
| **2. Input Processing** | Raw words and files do not directly establish which statements are requirements, examples or knowledge, or which material was actually read. | Give planning structured requirements, source content with its role, identity, locators and read coverage, and unresolved findings. A missing or ambiguous fact must remain visible. |
| **3. Exam Planning and Knowledge Retrieval** | Understanding the files does not yet decide coverage, question assignments or which source excerpt belongs to which planned question. | Combine the processed input with relevant application knowledge and rules; hand generation a question plan and the relevant source context. |
| **4. Generation and Verification Pipeline** | A plan contains no finished questions, and a plausible draft alone does not establish a correct answer or compliance with that plan. | Produce questions, visuals where required, linked keys and explanations, and check findings. After a requested revision, update the affected work and checks before presenting the changed package. |
| **5. Product Wrapper** | Teachers must express requests, follow progress, inspect findings and decide what to change or approve; those interactions occur before, during and after generation. | Workspace and chat connect teacher actions to the appropriate core and retain the current work. Returning the package includes review, editing, version comparison, approval and export; these teacher workflows belong inside this spanning responsibility. |

**Native-shape translation note**

Keep W1's four column headers: **Teacher input → Process input → Create exam → Return package**. Replace only the interior of Create exam with the two connected cores 3 and 4. Enclose the entire row in a wide, lightly outlined Wrapper frame labelled 5. Place core 1 as a shared bar underneath, with dashed connectors to processing, planning, generation and return. Place application inputs beside that bar. Keep the revision arrow below the main forward arrows. Give the five core names equal visual emphasis; “Return package” is a workflow heading inside the Wrapper. Do not render cores 1–5 as a numbered horizontal chain.

## W3 — Input Processing: files to usable evidence

**Connecting description — on slide**

We now zoom into Process input: recover the teacher's requirements and each file's contribution, while keeping unread or conflicting parts visible.

**Locator — exact native-shape brief**

Reuse W2's map in the top fifth of the slide. Keep its four workflow headers, Wrapper frame and shared ExamModel bar. Keep cores 3 and 4 inside Create exam. Highlight **Process input / 2. Input Processing** with the section's accent colour and the label **YOU ARE HERE**; mute the other boxes. Draw a short dotted connector from that highlighted box to the enlarged Input Processing box below. Retain the compact labels **1. Shared ExamModel** and **5. Product Wrapper** so the zoom preserves both dependencies.

**Enlarged branch — editable Mermaid**

```mermaid
flowchart LR
    I["Teacher request<br/>Optional matrix, sample paper<br/>and knowledge references"]
    P["2. Input Processing<br/>Understand the request<br/>and what each source contributes"]
    H["Required handoff<br/>Structured exam requirements<br/>Source content with role, identity and locators<br/>Read coverage and unresolved findings"]
    N["3. Exam Planning and<br/>Knowledge Retrieval"]
    I --> P
    P --> H
    H --> N
```

**Takeaway — on slide**

Planning needs usable requirements and traceable content, together with an honest account of what remains uncertain.

**Transition — spoken**

“The obvious shortcut is to give the entire request and every raw file to one large language model. Why is that insufficient for this handoff?”

**Presenter notes**

We are now inside Process input in the same workflow. In ordinary terms, the task is to understand what the teacher wants and what the supplied files contribute, while keeping missing, conflicting or unread information visible.

This is a conceptual input/output contract, not a captured ASTRA response. Leave the internal reading algorithm unopened here: the next section develops the all-files-to-one-model alternative, its drawbacks, the observed differences in input roles and processing complexity, and the resulting routed approach. The Wrapper receives the teacher's request and presents relevant findings; Input Processing interprets the material; ExamModel supplies the common fields; planning consumes that result. No new mandatory teacher checkpoint is introduced by this diagram.

The adopted subsystem can retain input gaps as nonblocking findings and continue planning from the teacher's settled scope. The handoff therefore supplies available content and its actual read coverage; it does not certify a complete read. The outer readiness check concerns the candidate cells' topic/requirement content, not proof that every uploaded source was fully read. Describe the result as a candidate plan with findings, rather than a certified complete reading.

## Concise-copy and integration check — not additional slides

The W1–W3 headings above are the on-slide titles, excluding their local W labels. Each title is at most 50 characters; each connecting description is at most 160 characters. Full causal descriptions are retained at the start of the corresponding presenter notes.

Cross-checked against the seven-slide `input-processing-en.md` draft:

- **Same causes:** mixed document jobs and uneven readability require interpretation of roles, faithful recovery and visible limitations. W3 defines this subproblem; the input section then develops the rejected shortcut and the routed alternative.
- **Same handoff:** structured requirements, separately sourced examples and knowledge, role/identity/locators, reading coverage and unresolved findings go to planning. Planning then assigns coverage and source context to questions; input processing has not already completed that exam plan.
- **One opener:** show W3 once, fold the input draft's Slide 1 restatement into its notes, then continue with that draft's Slide 2. The later role/complexity observation stays local to Input Processing.
- **Findings remain attached without a blanket reading gate:** adopted input gaps may be nonblocking flags, and planning can continue from the teacher's settled scope. The outer readiness check concerns candidate cells' topic/requirement content; it does not certify full-file reading. Carry actual coverage and unresolved findings forward. Requiring every input to be completely read before planning would be a new proposal, not a description of adopted behavior.

## Source and continuity notes — not additional slides

- [Latest user guidance](LATEST-USER-GUIDANCE.md) supplies the coarse algorithm, in-place decomposition, teacher audience and locator requirement.
- [Current brief](BRIEF.md) fixes the five functional cores, their shared/spanning roles and the boundary with the Input Processing section.
- [User clarifications](USER-CLARIFICATIONS.md) establish that the input processor and planner were copied intact into ASTRA. Their earlier module-design history is relevant to the following section; source-bound development evidence remains distinct from an ASTRA integration or live run. They also authorize incremental publication by the root coordinator.
- [Prior reconciliation](../ASTRA-CT-revision-inputs/RECONCILED-READING.md), section 3, preserves the earlier pattern-to-abstraction argument and the latest five-core outline.
- Original `/Users/huynguyen/Downloads/Group1.pptx`, slides **1–5, 18 and 22**, and their embedded notes were read. Their [text](../ASTRA-CT-revision-inputs/Group1-extracted.md) and [notes](../ASTRA-CT-revision-inputs/Group1-notes-extracted.md) are local reading aids. W1 continues slide 4's abstract mapping; W2 refines slide 5's input/generation/checking split and slide 18's Wrapper while retaining slide 22's growth through dependencies. The latest five-core outline supersedes the original grouping.
- These slides derive responsibilities from required work and handoffs. They neither choose a new global pattern trio nor prescribe a model, agent topology or measured performance result.
