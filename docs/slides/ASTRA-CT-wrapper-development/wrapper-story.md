# ASTRA wrapper — five-slide reviewable core

English author fragment, 1 December 2026. Generic users/exam authors; a teacher is
the concrete approving reviewer in W2. Uses the actual supplied template through
`../ASTRA-CT-opening-r05/template_helpers.py`.

**Place after Generation / Verification / Repair / Benchmark.** W1 returns to the
coarse workflow; W2 explains review/edit/version/export; W3 shows shared workspace
state across the workflow; W4–W5 preserve the user's three chatbot decisions.
Exam Model and Wrapper are shared representations/interaction responsibilities,
not extra serial model calls.

## Preserved source decisions and status

| Source decision | Location | Status kept |
|---|---|---|
| Return student paper, private key and review findings together | W1 | Explanatory decomposition; source-traced artifacts, not a new run |
| Edits invalidate question-bound Solver/approval and exam approval | W2 | Source-traced at ASTRA `1ace642`; native r7/r8 example is illustrative |
| Export must match approval, revision and content; PDF needs compiled preview | W2 | Source-traced guards; not a certificate of academic correctness |
| Workspace keeps exam/task/context state shared | W3 | Conceptual abstraction grounded in store/lifecycle source, not cross-browser acceptance |
| Finite Instruction Library and reuse of supported handlers | W4 | User's decision 1; source-traced architecture; no measured advantage asserted |
| Semantic meaning before instruction selection | W4 | User's decision 2; five contrast commands are examples, not live successes |
| Study scenarios before further patching | W5 | User's decision 3; no LLM retraining claim; separate development/evaluation |
| 197 offline entries and 8-call bounded live phase | W5 | Reported evidence with denominators; no live language-accuracy/academic completion claim |

## Visual and evidence rules

- All text, cards, connectors and diagrams are native editable PowerPoint objects.
- W2 includes original image bytes from the supplied evidence deck. Its caption
  says prepared demo fixture, Q1, no model calls. It is not the Q5 edit example.
- Screenshot pixels retain the actual Vietnamese UI; all newly authored copy,
  analysis, transitions and speaker notes are English.
- No new benchmark, application run, approval, generation, deployment or Drive write.
- Recommended recheck/review is not presented as an unconditional backend gate:
  per-question approval can carry an explicit reason despite unmatched evidence;
  whole-exam approval checks revision/hash/source rather than universal re-solving.

## W1 — Return the exam with the evidence needed to review it

**Connection:** After generation and checking, the workflow returns linked artifacts for an author’s decision.

**Takeaway:** Return links questions, keys and findings; a generated package is not an approval.

**Transition:** Next: what becomes stale when the author changes one question?

**Visible content, editable objects:**

- INPUT
- User + application data
- PROCESS INPUT
- Resolve a usable brief
- CREATE EXAM
- Plan, generate and check
- RETURN
- Review the current draft
- WHAT RETURN MUST KEEP LINKED
- STUDENT PAPER
- Question IDs / Stems, figures / Response spaces
- PRIVATE KEY
- Same question IDs / Answers / Worked explanations
- REVIEW FINDINGS
- Agreement / mismatch / Source warnings / Checks tied to content
- AUTHOR’S / DECISION
- Keep and approve / or / edit the current version

**Speaker notes / provenance / limits:**

W1 — RETURN TO THE WORKFLOW.
Audience: users/exam authors; a teacher can be the approving reviewer.
This continues the preceding generation/verification section, returning to the
four-stage coarse algorithm, not introducing a fifth serial generation call.
Pattern/rationale: when authors review a generated package, they may retain a
version or change a specific question; content, keys and review evidence must stay
linked. This is design reasoning, not a measured teacher-frequency study.
Keep student-facing content separate from private answers/solutions. A review
finding is evidence to inspect, not automatic teacher approval or proof of truth.
Sources: VERBATIM-USER-INPUTS.md:732-765 (original review/export reasoning),
RECONCILED-READING.md sections 3/6, LATEST-FLOW-AND-VISUALS.md; ASTRA 1ace642
ui/jobs.py and ui/student_export.py as traced in astra-workflow-inventory.md.
This diagram is an editable explanatory model, not a captured run.

## W2 — Changing a question retires its old verification

**Connection:** A teacher-approval example: the same question ID can refer to different content versions.

**Takeaway:** Recheck changed content; approve and export the exact revision now being reviewed.

**Transition:** Next: every screen and the assistant must share that same revision and status.

**Visible content, editable objects:**

- Illustrative version change • Section I / Q5
- r7 · Q5 · content H1
- Saved Solver check: matched / Question + exam approval: current
- Edit Q5
- r8 · Q5 · content H2
- Q5 check removed → needs recheck / Q5 approval + exam approval cleared
- Recommended review path
- Recheck
- Review
- Approve r8
- Prepared ASTRA UI fixture • Q1: proposed B, independent result missing / Original pixels • no model calls • not the Q5 edit illustrated at left

**Speaker notes / provenance / limits:**

W2 — QUESTION-BOUND INVALIDATION, THEN VERSION-BOUND EXPORT.
Native left diagram: illustrative Section I/Q5, r7/H1 -> r8/H2; not a recorded edit.
Source-traced behavior at ASTRA 1ace642, src/exam_baseline/ui/jobs.py:1928-2001:
edit preserves stable question ID, increments job revision, clears exam approval,
removes that question approval and removes its saved Solver result. Question hash
also includes related passage/drawing: _question_content_hash, :229-258.
Approval/export: :2004-2016 and :2315-2408 bind current revision/contentHash/source;
PDF additionally requires a ready matching compiled preview. Student output
excludes keys; teacher-key output is separate. Preview-open UI state is not proof
of careful human inspection and the approval API does not require preview-open.
IMPORTANT LIMIT: recommended recheck -> review -> approve is an authoring path,
not an unconditional claim that the backend forces every question to re-solve.
approve_question (:2018-2058) allows a documented reason when answerCheck is not
matched; whole-exam approve checks revision/hash/source, not universal academic
verification. No new policy or mandatory human gate is invented on this slide.
Right image: original bytes from the NEW evidence deck, slide 5, prepared local
demo fixture without model calls, Q1 proposed B and independent result missing.
The fixture is not the Q5 version-change example and proves no live recheck/edit.
Source image SHA-256: 0edede185c4edd63e29f6192d727e2c590a5762578cb18c5704485773e53e864; manifest in revision-inputs/evidence-assets.
Original Vietnamese screenshot pixels are retained; caption/analysis are English.

## W3 — One workspace keeps every view on the same exam

**Connection:** The shared Exam Model carries identity and status while the wrapper spans the whole workflow.

**Takeaway:** Workspace and assistant support every stage; they are not extra generation steps.

**Transition:** Next: chat can reuse those handlers, but it must first identify the intended action.

**Visible content, editable objects:**

- WORKSPACE A  /  ACTIVE REVISION r8
- EDITOR / SETUP
- Read or edit the same brief
- REVIEW / PREVIEW
- Inspect current content
- SHARED EXAM MODEL
- Exam + question identities / Question / key / figure links / Revision + checks + approval / Task + pending action state
- CHAT / ASSISTANT
- Uses supported handlers
- EXPORT
- Checks approval + revision
- Change to Workspace B? Re-check context; a late A result must not silently edit B.

**Speaker notes / provenance / limits:**

W3 — WORKSPACE AS SHARED STATE, NOT A FIFTH SERIAL CALL.
Conceptual editable diagram grounded in the workspace/store and lifecycle source.
Do not imply a new distributed database or measured cross-browser consistency.
The shared Exam Model retains addressed question/key/figure/source links; revision,
approval/verification and active task/pending action determine what is valid now.
Setup/editor/review/chat/export read that state and change it through supported
handlers. The wrapper spans Input, Process Input, Create Exam and Return.
Source: original VERBATIM-USER-INPUTS.md:768-801 and latest user clarification about
generic users; ASTRA 1ace642 App.tsx, state/examSessions.ts and agent lifecycle/
execution contracts, as traced in astra-workflow-inventory.md:18,172,180-190,320-322.
Workspace ownership/revision checks and stale-result guards are source-traced;
this diagram is not an executed late-result or installed-app acceptance test.
Design trade-off: shared state avoids divergent form/chat copies, but every action
and delayed result must preserve identity/version and refresh when it is stale.

## W4 — Nearly identical words require different actions

**Connection:** When users change the verb or add “don’t”, they can change the requested action.

**Takeaway:** Constrain the action space; resolve meaning before selecting a supported instruction.

**Transition:** Next: study confusing scenarios before adding another phrase-specific patch.

**Visible content, editable objects:**

- USER COMMAND
- SEMANTIC INTENT
- “Show the answer to Q5”
- READ existing key
- “Recheck the answer to Q5”
- VERIFY Q5
- “Explain how to edit Q5’s answer”
- GUIDE the user
- “Edit Q5’s answer to B”
- WRITE value B
- “Don’t edit Q5’s answer”
- PRESERVE state
- FINITE INSTRUCTION LIBRARY
- Choose a supported action /  / Check state + revision / Apply confirmation policy / Reuse existing UI handlers / Observe a result or failure
- Keep goal, question ID, value / prohibition and current revision; abstract away wording variations.
- Illustrative expectations • Section I / Q5 in the active exam • not five observed tool runs

**Speaker notes / provenance / limits:**

W4 — THE USER'S FINITE-LIBRARY AND SEMANTIC-INTENT DECISIONS.
Preserved from original VERBATIM-USER-INPUTS.md:887-974, decisions 1 and 2.
Initial alternative: give an LLM more UI/backend context and let it discover how
to execute; chosen architecture: finite Instruction Library + existing handlers.
Then separate natural language -> semantic meaning -> supported instruction.
Example labels READ/VERIFY/GUIDE/WRITE/PRESERVE are explanatory intent categories,
not invented canonical ASTRA enum values. The five near-identical commands are
English adaptations of the original user's Q5 examples. They are illustrative
scenario expectations, not five observed successful real-model tool executions.
Semantic frame retains goal, addressed target, value/prohibition and current state;
ambiguity or unsupported capability must ask/stop rather than invent an action.
Source-traced main architecture at ASTRA 1ace642: local routing for supported cases,
semantic interpretation for deferred messages, grounding/validation, finite
registered goals/adapters and guarded frontend handlers. Sources: inventory
agent/context tables; docs/agent-main-v2/SEMANTIC_WORKFLOWS.md and LIVE_CHAT_RESULTS.
Trade-offs: maintain the library with application capability changes; schema,
resolver and validation add work and possibly latency/tokens. A finite action
space does not guarantee the correct selection. No comparative latency/accuracy
gain is claimed from this design alone; no language-model retraining is claimed.

## W5 — Study scenarios before patching individual phrases

**Connection:** Similar words, changed targets and stale state turn one-off failures into a structured test space.

**Takeaway:** Scenario coverage guides development; live language understanding needs its own test.

**Transition:** Next: place these decisions on the whole problem tree and close the CT improvement loop.

**Visible content, editable objects:**

- REACTIVE ALTERNATIVE
- Try a phrase  →  fail  →  add a special case  →  repeat
- CHOSEN DEVELOPMENT ORDER
- Map user tasks
- Construct / contrast cases
- Find recurring / intent patterns
- Improve the / representation
- Replay; test / held-out cases
- Up-front labeling is a cost. Development examples must not become the only evaluation set.
- OFFLINE • CONTRACT / ROUTING
- 197 entries • expected intent frames supplied / 0 model calls; not live language accuracy
- BOUNDED LIVE PHASE • ACTUAL STATUS
- 8 calls: 7 valid frames, 1 timeout / 4 successful workflows; 0 exam writes
- Reported records, not rerun here • no live generation → approval → export demonstrated

**Speaker notes / provenance / limits:**

W5 — SCENARIO-INFORMED DEVELOPMENT AND ACTUAL EVIDENCE.
Original decision 3, VERBATIM-USER-INPUTS.md:976-1019: study user needs, construct
contrasting scenarios, find patterns, then improve interpretation. This is a
development-method decision, not LLM retraining. Alternative is reactive patching
of each encountered phrase; trade-off is up-front coverage/labeling and overfitting
if the same examples guide development and score the final system.
Offline: 197 entries =153 semantic records +21 workflow scenarios (28 turns)
+23 adversarial fixtures; 101 development/96 evaluation entries. Oracle/expected
frames supplied; upstreamAttempts=0, modelMetrics=null. Labels are synthetic and
need review; initial coverage is below the approximately 700-record target.
Live automated phase 27 November: 8 upstream attempts =4 successful remote workflows
+1 later-corrected product failure +2 harness exclusions +1 timeout; 7 canonical
valid frames. Two local successes had no upstream inference. Later session usage
was 12; eight is this phase only. Zero exam generation/approval/export writes.
These are transport/contract/workflow observations, not live language accuracy or
academic end-to-end success. Evidence sources: ASTRA 37e5004 eval/agent-semantic/
offline-results.json and corpora; ad19498 LIVE_CHAT_RESULTS.md and live-20261127.json;
crosscheck-d.md and review-evidence.md E9; ASTRA-CT-agent-evidence.md section 3.
Next tests (proposed, not run here): held-out authentic expressions, negation,
changed target/revision, expired confirmation, late result and a real request-to-
review/approval/export path, retaining failed attempts and observed action receipts.
This slide does not claim any task completion or language success percentage.

## Build and review status

```json
{
  "slides": 5,
  "slide_size_inches": [
    13.333,
    7.5
  ],
  "native_shape_count": 206,
  "notes_slides": 5,
  "zip_integrity": "pass",
  "internal_relationship_targets": "pass",
  "shape_bounds": "pass",
  "fixture_original_bytes": "sha256 verified",
  "fixture_scope": "prepared demo; no model calls; not a live generation run",
  "rendered_visual_review": "not completed: isolated-profile LibreOffice author attempt on 2026-12-01 exited -6 and produced no PDF",
  "render_note_scope": "historical author attempt; build_wrapper.py does not run a renderer",
  "independent_review": "pending with integration owner",
  "drive_writes": 0
}
```

Structural checks are author QA, not independent review. Rendered visual review and the integrated cold read remain separate checks. Root owns integration and publication; this lane does not write Drive.
