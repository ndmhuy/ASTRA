# Latest author correction — 1 December 2026

User is near deadline and explicitly requests more divided reasoning, worker-written slides, independent rebuttal and cold review. English only. ASTRA only. Original Group1.pptx is the narrative baseline. Current collaboration file is docs/slides/ASTRA-CT-working/R03-pending.pptx (32 slides). R04 patch exists but failed safely before saving; root resolves it. Do not overwrite shared Drive; root publishes bounded reviewed pieces promptly.

New inputs to read directly:
- /Users/huynguyen/Downloads/astra-ct-template.pptx — adapt this template.
- /Users/huynguyen/Downloads/ASTRA_Final_Classroom_EN (1).pptx — updated evidence/metadata, not narrative baseline.

Read ../ASTRA-CT-revision-inputs/VERBATIM-USER-INPUTS.md, RECONCILED-READING.md and audit reports; preserve original substantive material. Latest opening order is mandatory:
A. Problem Definition: friendly Human Language Statement + Request -> Receive example; Formal Specification with Given/Produce/subject to; decompose inputs into USER and APP (corpus + preprocessed data + templates/rules); concrete formats and data types; explicit I/O abstraction.
B. Computational Thinking: three recurring pattern STATEMENTS in ordinary S + frequency + V + O sentences; explain the relationship and emphasize the synthesis conclusion. Then show each pattern -> information retained/set aside -> abstraction. Coarse algorithm Input -> Process Input -> Create Exam -> Return. Functional decomposition on this workflow. Keep Create Exam CLOSED until the later zoom, which splits Planner/Retrieval vs Generation/Verification.

Do not silently restrict all app users to teachers: user explicitly said target population had not yet been defined. Use users/exam authors; distinguish reviewer/approver roles where needed. Original source examples may involve a teacher.

Every slide requires a precise title, an explicit connecting description, a legible core message/takeaway, and a transition. Diagrams/tables should carry explained reasoning. Avoid implicit pattern labels and tiny conclusions. Do not flatten all files to natural-language strings; preserve addresses, groups, visuals, scores, sources, question/key links and approval/version state. Preserve the full supplied conceptual type schema, distinguishing conceptual specification from verified implemented contracts. Mark genuine inconsistencies/open choices instead of silently inventing implementation.

Three author owners:
1. Formal/IO: formal-io-en.md + formal-io-fragment.pptx + build_formal_io.py. Full original type/format coverage, manageable visible slides plus detailed type slide(s)/notes. Use template convention; coordinate with template owner via files.
2. Patterns/abstraction: patterns-abstraction-en.md + patterns-fragment.pptx + build_patterns.py. Preserve original three patterns and central knowledge-synthesis idea; explain causal links, concrete retained/ignored example, prominent conclusion; keep coarse workflow/progressive decomposition consistent.
3. Template/metadata: template-audit.md + metadata-delta.md + template_helpers.py and apply_template.py. Analyze template masters/layouts/fonts/palette/geometry and actual updated metadata. Produce reusable helper and a visually faithful adapted working deck in OWN output; no shared Drive writes, no main pending scripts edits. Preserve all content/notes/editable native shapes. Never equate demo fixture with live evidence. Notify root as soon as helper/design findings are reviewable.

Root owns integration, concurrent-change guards, rendering, sharing and links. Authors write only owned files in this directory. Cross-check a neighboring author's draft when available; record substantive objections and fixes. Keep provenance in notes and scope captions. No product code/Git writes, no model benchmark runs or deployment. Use pinned ASTRA evidence already read rather than broad re-research.
