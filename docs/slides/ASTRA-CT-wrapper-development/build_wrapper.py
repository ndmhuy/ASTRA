"""Build five editable ASTRA wrapper slides using the supplied r05 template.

Run: /private/tmp/astra-ct-pptx-venv/bin/python -B build_wrapper.py
Writes only the two deliverables beside this script. No Drive or product writes.
"""
from __future__ import annotations

import hashlib
import json
import posixpath
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
SLIDES = ROOT.parent
sys.path.insert(0, str(SLIDES / "ASTRA-CT-opening-r05"))

from pptx import Presentation
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.util import Inches, Pt
from template_helpers import (
    INK, MUTED, NEUTRAL, RULE, WHITE,
    add_arrow, add_notes, add_shape, add_slide, add_text,
    check_bounds, new_presentation, pillar_style, save,
)

OUTPUT = ROOT / "wrapper-fragment.pptx"
STORY = ROOT / "wrapper-story.md"
FIXTURE = SLIDES / "ASTRA-CT-revision-inputs/evidence-assets/new-slide05-image-5-1.png"
FIXTURE_SHA = "0edede185c4edd63e29f6192d727e2c590a5762578cb18c5704485773e53e864"
SOURCE_ROOT = "/Users/huynguyen/Documents/ASTRA/tmp/astra-workflow-delivery-2026-11-30-reviewed/docs/slides"


def text(s, value, x, y, w, h, size=16, bold=False, color=INK, **kwargs):
    return add_text(s, value, x, y, w, h, size=size, bold=bold, color=color, **kwargs)


def card(s, heading, body, x, y, w, h, pillar="neutral", size=16):
    p = pillar_style(pillar)
    shape = add_shape(s, x, y, w, h, p["tint"], RULE,
                      name="Editable card: " + heading)
    compact = h <= 1.3
    text(s, heading, x+.16, y+.10, w-.32, .34 if compact else .42,
         17 if compact else 18, True, p["dark"])
    text(s, body, x+.16, y+(.49 if compact else .64), w-.32,
         h-(.55 if compact else .72), size, color=p["dark"])
    return shape


def pill(s, value, x, y, w, h=.48, pillar="neutral", size=15, filled=False):
    p = pillar_style(pillar)
    add_shape(s, x, y, w, h, p["mid"] if filled else p["tint"], None,
              radius=True, name="Editable step: " + value.replace("\n", " "))
    return text(s, value, x+.10, y+.035, w-.20, h-.07, size, True,
                WHITE if filled else p["dark"], align="center", valign="middle")


def line(s, x1, y1, x2, y2, color=MUTED, arrow=False):
    if arrow:
        return add_arrow(s, x1, y1, x2, y2, color=color)
    sh = add_arrow(s, x1, y1, x2, y2, color=color)
    ln = sh._element.spPr.get_or_add_ln()
    for el in list(ln):
        if el.tag.endswith("}tailEnd"):
            ln.remove(el)
    return sh


def small_note(s, value, x=.6, y=5.64, w=12.13, h=.28):
    return text(s, value, x, y, w, h, 11.5, color=MUTED)


def w1(prs):
    notes = """W1 — RETURN TO THE WORKFLOW.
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
"""
    s = add_slide(prs,
        "Return the exam with the evidence needed to review it",
        "After generation and checking, the workflow returns linked artifacts for an author’s decision.",
        pillar="decomposition", level="L2", slide_number="W1",
        takeaway="Return links questions, keys and findings; a generated package is not an approval.",
        transition="Next: what becomes stale when the author changes one question?", notes=notes)
    steps = [("INPUT", "User + application data"),
             ("PROCESS INPUT", "Resolve a usable brief"),
             ("CREATE EXAM", "Plan, generate and check"),
             ("RETURN", "Review the current draft")]
    xs = [.6, 3.72, 6.84, 9.96]
    for i, ((head, body), x) in enumerate(zip(steps, xs)):
        p = "decomposition" if i == 3 else "neutral"
        card(s, head, body, x, 2.05, 2.77, 1.05, p, 15)
        if i < 3:
            line(s, x+2.79, 2.58, xs[i+1]-.08, 2.58, arrow=True)
    text(s, "WHAT RETURN MUST KEEP LINKED", .6, 3.46, 8.7, .3, 15, True, "1E3A8A")
    for x, title, body in [
        (.6, "STUDENT PAPER", "Question IDs\nStems, figures\nResponse spaces"),
        (3.62, "PRIVATE KEY", "Same question IDs\nAnswers\nWorked explanations"),
        (6.64, "REVIEW FINDINGS", "Agreement / mismatch\nSource warnings\nChecks tied to content")]:
        card(s, title, body, x, 3.96, 2.77, 1.72, "decomposition", 16)
    add_shape(s, 9.96, 3.46, 2.77, 2.22, "ECE6FA", None, radius=True)
    text(s, "AUTHOR’S\nDECISION", 10.16, 3.63, 2.37, .72, 21, True, "4C1D95")
    text(s, "Keep and approve\nor\nedit the current version", 10.16, 4.56, 2.37, .88, 17,
         color="4C1D95")


def w2(prs):
    notes = f"""W2 — QUESTION-BOUND INVALIDATION, THEN VERSION-BOUND EXPORT.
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
Source image SHA-256: {FIXTURE_SHA}; manifest in revision-inputs/evidence-assets.
Original Vietnamese screenshot pixels are retained; caption/analysis are English.
"""
    s = add_slide(prs,
        "Changing a question retires its old verification",
        "A teacher-approval example: the same question ID can refer to different content versions.",
        pillar="algorithm", level="L3", slide_number="W2",
        takeaway="Recheck changed content; approve and export the exact revision now being reviewed.",
        transition="Next: every screen and the assistant must share that same revision and status.", notes=notes)
    small_note(s, "Illustrative version change • Section I / Q5", .6, 1.99, 5.08)
    card(s, "r7 · Q5 · content H1", "Saved Solver check: matched\nQuestion + exam approval: current",
         .6, 2.33, 4.95, 1.13, "abstraction", 15)
    line(s, 3.07, 3.48, 3.07, 3.82, arrow=True)
    pill(s, "Edit Q5", 3.45, 3.48, 1.63, .34, "algorithm", 14)
    card(s, "r8 · Q5 · content H2", "Q5 check removed → needs recheck\nQ5 approval + exam approval cleared",
         .6, 3.86, 4.95, 1.15, "algorithm", 15)
    text(s, "Recommended review path", .6, 5.15, 4.95, .25, 12, True, MUTED)
    for i, value in enumerate(["Recheck", "Review", "Approve r8"]):
        x = .6+i*1.71
        pill(s, value, x, 5.48, 1.52, .38, "algorithm", 14)
        if i < 2:
            line(s, x+1.54, 5.67, x+1.67, 5.67, arrow=True)
    add_shape(s, 5.98, 2.02, 6.75, 3.27, WHITE, RULE)
    pic = s.shapes.add_picture(str(FIXTURE), Inches(6.04), Inches(2.08), width=Inches(6.63))
    pic.name = "Actual ASTRA Q1 review UI — prepared demo fixture, not a live model run"
    small_note(s,
        "Prepared ASTRA UI fixture • Q1: proposed B, independent result missing\nOriginal pixels • no model calls • not the Q5 edit illustrated at left",
        5.99, 5.37, 6.74, .47)


def w3(prs):
    notes = """W3 — WORKSPACE AS SHARED STATE, NOT A FIFTH SERIAL CALL.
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
"""
    s = add_slide(prs,
        "One workspace keeps every view on the same exam",
        "The shared Exam Model carries identity and status while the wrapper spans the whole workflow.",
        pillar="abstraction", level="L3", slide_number="W3",
        takeaway="Workspace and assistant support every stage; they are not extra generation steps.",
        transition="Next: chat can reuse those handlers, but it must first identify the intended action.", notes=notes)
    add_shape(s, .6, 2.02, 12.13, 3.81, "F8FAFC", RULE, radius=True,
              name="Shared workspace boundary")
    text(s, "WORKSPACE A  /  ACTIVE REVISION r8", .84, 2.17, 10.7, .3, 15, True, "78350F")
    # Connectors are placed behind the editable view/hub cards.
    for x1,y1,x2,y2 in [(3.61,3.12,4.51,3.45),(3.61,4.72,4.51,4.26),
                         (8.81,3.45,9.72,3.12),(8.81,4.26,9.72,4.72)]:
        line(s,x1,y1,x2,y2,"B45309",True)
    card(s, "EDITOR / SETUP", "Read or edit the same brief", .9, 2.75, 2.72, 1.00,
         "neutral", 15)
    card(s, "REVIEW / PREVIEW", "Inspect current content", .9, 4.22, 2.72, 1.00,
         "neutral", 15)
    card(s, "SHARED EXAM MODEL", "Exam + question identities\nQuestion / key / figure links\nRevision + checks + approval\nTask + pending action state",
         4.53, 2.75, 4.27, 2.47, "abstraction", 16)
    card(s, "CHAT / ASSISTANT", "Uses supported handlers", 9.71, 2.75, 2.72, 1.00,
         "neutral", 15)
    card(s, "EXPORT", "Checks approval + revision", 9.71, 4.22, 2.72, 1.00,
         "neutral", 15)
    text(s, "Change to Workspace B? Re-check context; a late A result must not silently edit B.",
         .9, 5.47, 11.53, .28, 14, True, "78350F")


def w4(prs):
    notes = """W4 — THE USER'S FINITE-LIBRARY AND SEMANTIC-INTENT DECISIONS.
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
"""
    s = add_slide(prs,
        "Nearly identical words require different actions",
        "When users change the verb or add “don’t”, they can change the requested action.",
        pillar="pattern", level="L4", slide_number="W4",
        takeaway="Constrain the action space; resolve meaning before selecting a supported instruction.",
        transition="Next: study confusing scenarios before adding another phrase-specific patch.", notes=notes)
    text(s, "USER COMMAND", .6, 2.04, 4.35, .28, 14, True, "064E3B")
    text(s, "SEMANTIC INTENT", 5.16, 2.04, 2.21, .28, 14, True, "064E3B")
    pairs = [
        ("Show the answer to Q5", "READ existing key"),
        ("Recheck the answer to Q5", "VERIFY Q5"),
        ("Explain how to edit Q5’s answer", "GUIDE the user"),
        ("Edit Q5’s answer to B", "WRITE value B"),
        ("Don’t edit Q5’s answer", "PRESERVE state"),
    ]
    for i, (command, intent) in enumerate(pairs):
        y = 2.47+i*.56
        pill(s, '“'+command+'”', .6, y, 4.35, .44, "neutral", 15)
        line(s, 4.99, y+.22, 5.11, y+.22, arrow=True)
        pill(s, intent, 5.16, y, 2.21, .44, "pattern", 14)
        line(s, 7.39, y+.22, 7.73, y+.22, "0B7A5E")
    line(s, 7.73, 2.69, 7.73, 4.93, "0B7A5E")
    line(s, 7.73, 3.81, 8.03, 3.81, "0B7A5E", True)
    card(s, "FINITE INSTRUCTION LIBRARY", "Choose a supported action\n\nCheck state + revision\nApply confirmation policy\nReuse existing UI handlers\nObserve a result or failure",
         8.08, 2.47, 4.65, 2.68, "pattern", 16)
    text(s, "Keep goal, question ID, value / prohibition and current revision; abstract away wording variations.",
         .6, 5.39, 12.13, .34, 14, True, "064E3B")
    small_note(s, "Illustrative expectations • Section I / Q5 in the active exam • not five observed tool runs",
               .6, 5.76, 12.13, .20)


def w5(prs):
    notes = """W5 — SCENARIO-INFORMED DEVELOPMENT AND ACTUAL EVIDENCE.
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
"""
    s = add_slide(prs,
        "Study scenarios before patching individual phrases",
        "Similar words, changed targets and stale state turn one-off failures into a structured test space.",
        pillar="algorithm", level="L4", slide_number="W5",
        takeaway="Scenario coverage guides development; live language understanding needs its own test.",
        transition="Next: place these decisions on the whole problem tree and close the CT improvement loop.", notes=notes)
    text(s, "REACTIVE ALTERNATIVE", .6, 2.04, 3.2, .28, 14, True, MUTED)
    text(s, "Try a phrase  →  fail  →  add a special case  →  repeat", 3.50, 2.04,
         9.23, .3, 16, color=MUTED)
    text(s, "CHOSEN DEVELOPMENT ORDER", .6, 2.58, 12.13, .28, 14, True, "4C1D95")
    steps = ["Map user tasks", "Construct\ncontrast cases", "Find recurring\nintent patterns",
             "Improve the\nrepresentation", "Replay; test\nheld-out cases"]
    for i, value in enumerate(steps):
        x = .6+i*2.48
        pill(s, value, x, 3.02, 2.21, .69, "algorithm", 16, i == 3)
        if i < 4:
            line(s, x+2.24, 3.36, x+2.43, 3.36, arrow=True)
    text(s, "Up-front labeling is a cost. Development examples must not become the only evaluation set.",
         .6, 3.90, 12.13, .33, 14, color=MUTED)
    card(s, "OFFLINE • CONTRACT / ROUTING", "197 entries • expected intent frames supplied\n0 model calls; not live language accuracy",
         .6, 4.46, 5.91, 1.23, "abstraction", 16)
    card(s, "BOUNDED LIVE PHASE • ACTUAL STATUS", "8 calls: 7 valid frames, 1 timeout\n4 successful workflows; 0 exam writes",
         6.82, 4.46, 5.91, 1.23, "algorithm", 16)
    small_note(s, "Reported records, not rerun here • no live generation → approval → export demonstrated",
               .6, 5.76, 12.13, .20)


STORY_HEADER = """# ASTRA wrapper — five-slide reviewable core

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

"""


def make_story(prs, qa):
    parts = [STORY_HEADER]
    for i, slide in enumerate(prs.slides, 1):
        texts = [shape.text for shape in slide.shapes if shape.has_text_frame and shape.text.strip()]
        title = next((shape.text for shape in slide.shapes
                      if shape.has_text_frame and shape.name == "ASTRA title"), None)
        if title is None:
            placeholder = slide.shapes.title
            if placeholder is None or not placeholder.text.strip():
                raise ValueError(f"Missing slide title on W{i}")
            title = placeholder.text
        desc = next((shape.text for shape in slide.shapes if shape.name == "ASTRA connecting description"), "")
        take = next((shape.text for shape in slide.shapes if shape.name == "ASTRA takeaway"), "")
        trans = next((shape.text for shape in slide.shapes if shape.name == "ASTRA transition"), "")
        parts.append(f"## W{i} — {title}\n\n**Connection:** {desc}\n\n**Takeaway:** {take}\n\n**Transition:** {trans}\n\n")
        parts.append("**Visible content, editable objects:**\n\n")
        for value in texts:
            if value not in {title, desc, take, trans, "L2", "L3", "L4", f"W{i}"}:
                parts.append("- " + value.replace("\n", " / ") + "\n")
        parts.append("\n**Speaker notes / provenance / limits:**\n\n" +
                     slide.notes_slide.notes_text_frame.text.strip() + "\n\n")
    parts.append("## Build and review status\n\n")
    parts.append("```json\n" + json.dumps(qa, indent=2) + "\n```\n\n")
    parts.append("Structural checks are author QA, not independent review. Rendered visual review and the integrated cold read remain separate checks. Root owns integration and publication; this lane does not write Drive.\n")
    return "".join(parts)


def main():
    if hashlib.sha256(FIXTURE.read_bytes()).hexdigest() != FIXTURE_SHA:
        raise RuntimeError("Fixture source changed; recheck provenance before building.")
    prs = new_presentation()
    prs.core_properties.title = "ASTRA CT — wrapper development core"
    prs.core_properties.subject = "Review, revisions, shared workspace and semantic conversational agent"
    prs.core_properties.author = "ASTRA — Trial and Success"
    for build in [w1, w2, w3, w4, w5]:
        build(prs)
    assert len(prs.slides) == 5
    assert not check_bounds(prs)
    ROOT.mkdir(parents=True, exist_ok=True)
    tmp = ROOT / ".wrapper-fragment.building.pptx"
    save(prs, tmp)
    with zipfile.ZipFile(tmp) as z:
        assert z.testzip() is None
        package_names = set(z.namelist())
        for rel_name in package_names:
            if not rel_name.endswith(".rels"):
                continue
            base = "" if rel_name == "_rels/.rels" else posixpath.dirname(posixpath.dirname(rel_name))
            for rel in ElementTree.fromstring(z.read(rel_name)):
                if rel.get("TargetMode") == "External":
                    continue
                target = rel.attrib["Target"]
                resolved = (target.lstrip("/") if target.startswith("/") else
                            posixpath.normpath(posixpath.join(base, target)))
                assert resolved in package_names, (rel_name, target, resolved)
        media_hashes = [hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith("ppt/media/")]
        assert FIXTURE_SHA in media_hashes, "Original fixture bytes not retained."
    reopened = Presentation(tmp)
    assert len(reopened.slides) == 5
    for i, s in enumerate(reopened.slides, 1):
        assert s.has_notes_slide and len(s.notes_slide.notes_text_frame.text) > 500
        assert any(sh.name == "ASTRA takeaway" for sh in s.shapes)
        assert any(sh.name == "ASTRA transition" for sh in s.shapes)
    qa = {
        "slides": 5,
        "slide_size_inches": [round(reopened.slide_width/914400, 3), round(reopened.slide_height/914400, 3)],
        "native_shape_count": sum(len(s.shapes) for s in reopened.slides),
        "notes_slides": 5,
        "zip_integrity": "pass",
        "internal_relationship_targets": "pass",
        "shape_bounds": "pass",
        "fixture_original_bytes": "sha256 verified",
        "fixture_scope": "prepared demo; no model calls; not a live generation run",
        "rendered_visual_review": "not completed: isolated-profile LibreOffice author attempt on 2026-12-01 exited -6 and produced no PDF",
        "render_note_scope": "historical author attempt; build_wrapper.py does not run a renderer",
        "independent_review": "pending with integration owner",
        "drive_writes": 0,
    }
    tmp.replace(OUTPUT)
    STORY.write_text(make_story(reopened, qa), encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT), "story": str(STORY), **qa}, indent=2))


if __name__ == "__main__":
    main()
