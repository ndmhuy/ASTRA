# ASTRA r05 — updated evidence and metadata delta

Date: 1 December 2026. Actual file read: `/Users/huynguyen/Downloads/ASTRA_Final_Classroom_EN (1).pptx`. SHA-256: `ac5b5c132b2058c7cfe216dd60f00b8bba85fb5bebf6669c80f443041168e66e` (512,225 bytes).

This is updated evidence/metadata, not the narrative baseline. Original Group1 and the current collaborator snapshot remain content authorities under the user's corrections. New formal/types slides are directly related to the originally requested specification, not unrelated feature additions.

## 1. Presentation order, not package filename order

The file contains **26 presentation slides**. Logical slides 3–5 are the new formal/data-specification slides stored as package parts `slide24.xml`, `slide25.xml`, and `slide26.xml`. They were inserted after the opening, not placed at the end of the spoken narrative. The four demo slides are now logical 6–9. Do not cite package-part numbers as presentation slide numbers.

| Logical slides | Updated content |
|---|---|
| 1–2 | Title; problem and exam package |
| 3 | Formal problem definition |
| 4 | File formats and target exam scope |
| 5 | Question and answer-key schemas |
| 6–9 | Brief, draft, item review and PDF-preview demonstrations |
| 10–12 | Pattern, abstraction and four-stage views; evidence only, not the user's replacement opening |
| 13–17 | MAS schedule, targeted repair, retrieval, workspace routing and iterations |
| 18–21 | MAS/retrieval/chat results and boundaries |
| 22 | Conclusion and team roster |
| 23–26 | Backup generation, solver, retrieval and chat evidence |

The old notes-page number fields on carried-over slides retain old values in the stored XML. Identify notes by the owning slide relationship, not the displayed/cached notes number. Package `docProps/app.xml` reports 26 slides but only 23 notes; all 26 slides actually have notes relationships. The 23 carried-over notes bodies are text-identical to the prior classroom file. The summary is stale and must not be used to infer missing notes.

## 2. Accurate metadata delta

| Field | Supplied updated value / comparison | Integration treatment |
|---|---|---|
| Cover course | **CS252 / COMPUTATIONAL THINKING**; prior 23-slide classroom cover said CSC10014 | Use the newly supplied cover as the latest metadata input. Do not copy the old template's company/course string over it. |
| Product | **ASTRA** | Unchanged. |
| Team | **GROUP 1 · TRIAL AND SUCCESS** | Unchanged. |
| Cover premise | “From teacher brief to reviewable exam” | Source wording, not permission to restrict all future users to teachers. Latest brief leaves the target population undefined. Use users/exam authors generally; teacher can remain the example/reviewer role. |
| Core document title | **ASTRA · Computational Thinking Final** | Package title; does not promote this evidence file to narrative authority. |
| Core subject | **An exam authoring workflow with independent verification** | Descriptive metadata; not evidence that a particular demo was independently verified. |
| Creator / lastModifiedBy | **Group 1 · Trial and Success** | Supplied package attribution, separate from any authenticated editing-session identity. |
| Core created/modified | Both `2026-11-30T22:17:30Z` | Stored metadata timestamps, not verified capture or experiment times. |
| Package company | **PptxGenJS** | Tool/package metadata, not a school, course or project affiliation. |
| Actual visual style | Aptos/Aptos Display; green/cream palette | Do not import over the newly supplied Cambria/Calibri CT template. |

Logical slide 22 retains the seven-person roster and IDs:

| Supplied name | Student ID |
|---|---|
| Nguyễn Đình Minh Huy | 25125083 |
| Nguyễn Đăng Khang | 25125017 |
| Nguyễn Phú Trọng | 25125067 |
| Châu Tấn Phát | 25125061 |
| Lê Trần Hoàng Long | 25125087 |
| Trần Ngọc Tuấn Anh | 25125004 |
| Lê Quỳnh Anh | 25125071 |

## 3. New logical slide 3 versus the original specification

The slide formalizes `I = (P, M?, R?)` and `E = (Q, K)`. It defines prompt, optional matrix/references, question records, linked keys, and constraints `|Q| = |K| = N`. Notes explain that a resolved matrix can be derived from the prompt plus an optional uploaded matrix. This usefully fills the originally blank formal subsection.

Keep these distinctions during integration:

- **Missing application branch:** the visible input tuple still contains only prompt/matrix/references. Its notes fold curated or uploaded corpus into R. The latest user expressly requires separate USER inputs and APP inputs: approved corpus, preprocessed passages/profiles, templates and rules. Formal/IO ownership should preserve the supplied tuple's substance while making that separation explicit.
- **N is question count:** the original model permits groups and four true/false substatements. Do not turn 22 question records into 34 question records merely because an addressed planning representation has 34 cells.
- **Generated versus approved:** the slide retains checking, unresolved flags, and approval before export. Keep automatic verification separate from the approver's decision and the relevant revision.
- **Conceptual versus implemented:** this slide's source notes say it formalizes the supplied schema. It is not an implementation inspection, live generation record, or universal proof of exact route behavior.

## 4. New logical slides 4–5 retain original types and scope

The added material matches the user's original detailed table, not a new unrelated data model:

| Original specification element | Present in updated slides | Remaining distinction |
|---|---|---|
| Teacher prompt | `string` | Keep general user/exam-author wording outside the quoted example. |
| Matrix and reference file carriers | PDF, DOCX, MD, TXT, CSV, JSON | Original broader intake also mentions images/OCR. A list of proposed carriers does not prove faithful extraction of every format. |
| Student paper carriers | PDF, DOCX, TEX, MD | Preserve the discrepancy with broader package-level export prose; do not announce every route as tested. |
| Teacher key carrier | JSON | Canonical data is distinct from human-readable key views. |
| Question format/group | `enum`; `pair<enum, array<question>>` | Preserve groups/shared content rather than flattening them. |
| Metadata | Question ID `int`; Section `int`; Topic `string` | Keep question/key links and relevant addresses. |
| Difficulty/scoring | `enum` / `float` | Per-request values, not fixed defaults for all users. |
| Visual | `object<TikZ:string, asset:string, caption:string> \| null` | Preserve non-text semantics and visual identity. |
| Options | MCQ/T-F `map<enum(a,b,c,d), string>`; short-answer `null` | A uniform record does not erase response-format differences. |
| Correct answer | MCQ `enum(a,b,c,d)`; T/F `map<enum(a,b,c,d),boolean>`; short-answer `float \| integer \| string` | Do not replace conceptual answer types with one numeric-only runtime contract. |
| Explanation and sources | `string`; `array<string>` | Keep source identity/provenance where the later representation needs it. |
| Blind Solver agreement | `boolean` | Verification signal, not correctness ground truth. |
| Teacher approval | Separate `boolean` | Preserve distinction from agreement; latest opening also requires version/approval state to remain explicit. |

Target THPT subjects remain Math, Physics, Chemistry, Biology, History, Geography and English. V-ACT remains 120 questions across Vietnamese, English, Math, logic, data analysis and scientific reasoning. Standardized structures motivate the scope. Literature and the other listed exclusions remain project-scope choices, not universal facts or quality measurements. The notes explicitly say Mathematics benchmarks do not establish quality across the broader subject list or V-ACT.

## 5. Screenshot delta and demo provenance

All five embedded screenshots have exactly the same bytes and SHA-256 hashes as the prior classroom deck and the existing native asset inventory:

| Updated logical slide | Package image | SHA-256 |
|---|---|---|
| 6 | `image-3-1.png` | `90a31f08481ab4927658a283fb5ae38c4c2f60e7797073b14f07e84c7b60709d` |
| 7 | `image-4-1.png` | `195b7e6844bd18316535f539ed8f04413f187b3754577474d4def2beeabad325` |
| 8 | `image-5-1.png` | `0edede185c4edd63e29f6192d727e2c590a5762578cb18c5704485773e53e864` |
| 9 | `image-6-1.png` | `7e0bb9ae990bf59cc28425d1c2222e5d3cc0e3a4bacc0592b0a97fe1abbaf6d7` |
| 9 | `image-6-2.png` | `76b3e12756f82ba63ad6d16df929efbfb3c30697e19de16863b36a548f5e1ab0` |

No duplicate extraction or altered screenshot is needed. Reuse the existing native assets, while citing their updated logical slide positions correctly.

Updated slide 6's notes still disclose a real-interface brief capture followed by a **prepared demo fixture**, with **no model call used to create the captures**. The output screenshots remain illustrative. Slide 8 visibly has no independent result, and slide 9 remains unapproved. The metadata update does not convert those views into successful generation, checking, approval, export, or benchmark evidence. The synthetic Composer packet remains a separate contract illustration with a different question.

## 6. Benchmark backing and editorial actions for root

Latest supplied backing: `../ASTRA-CT-pipeline-development/benchmark-supplied-docx.txt`. Its opening Measurement Scope distinguishes Suite B end-to-end three-seed results from Suite A post-Composer measurements on frozen drafts. This template/metadata task did not rerun or relabel any benchmark. Keep those distinctions and the relevant denominators in captions/notes when root integrates the mandatory benchmark support.

1. Apply CS252 and the unchanged supplied roster intentionally; do not copy stale template-company metadata as course identity.
2. Give Formal/IO authors the substantive new logical slides 3–5 and their notes; reconcile their missing APP branch and conceptual/runtime boundaries with the original request.
3. Keep the user's three original patterns and coarse workflow/progressive decomposition; the evidence deck's selected trio and four-stage view remain supporting material.
4. Replace reviewed opening fragments only after title/semantic rebasing against the latest 33-slide collaborator snapshot. Preserve notes, evidence caveats, editable shapes and all collaborator content outside the bounded replacement.
5. Do not publish either owned style pilot directly. Rendering and independent/cold review remain integration gates owned by root.
