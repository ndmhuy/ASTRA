"""Build the ASTRA r05 Formal/IO author fragment.

Run with /private/tmp/astra-ct-pptx-venv/bin/python from this directory.
The output is an editable fragment based on the supplied ASTRA CT template.
"""
from __future__ import annotations

from pathlib import Path

from template_helpers import (
    add_arrow,
    add_panel,
    add_shape,
    add_slide,
    add_table,
    add_text,
    new_presentation,
    save,
)


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "formal-io-fragment.pptx"


def slide_f1(prs):
    slide = add_slide(
        prs,
        "Given a user request, produce a reviewable exam package",
        "Formal problem definition • user and application inputs stay distinct",
        pillar="problem",
        level="L1",
        slide_number=1,
        takeaway="ASTRA transforms two input origins into one linked, reviewable package.",
        transition="Next: specify the concrete files, content types and relationships that this contract must preserve.",
        notes=(
            "FORMAL/IO F1. Specification, not a measured result. Derived from the user brief, "
            "SOURCE-OF-TRUTH, VERBATIM-USER-INPUTS and Group1 slide 2. Users/exam authors are "
            "the general audience; a teacher is one possible user. Application inputs are approved "
            "corpus, preprocessed passages/profiles, curriculum metadata, templates/blueprints and "
            "supported validation rules. Teacher approval remains separate from generated review findings."
        ),
    )
    add_text(
        slide,
        "Given T, K and the resolved constraints θ, produce E subject to scope, structure, scoring, provenance and review requirements.",
        .72,
        1.92,
        11.9,
        .34,
        size=16,
        bold=True,
        color="881337",
    )
    add_panel(
        slide,
        "USER / EXAM AUTHOR INPUTS",
        "T = prompt\noptional exam matrix\noptional reference materials\noptional custom rules\n\nMay be explicit, incomplete or conflicting.",
        .6,
        2.45,
        3.25,
        1.45,
        pillar="problem",
        body_size=13.5,
    )
    add_panel(
        slide,
        "APPLICATION INPUTS",
        "K = approved corpus\npreprocessed passages and question/topic profiles\ncurriculum metadata\ntemplates / blueprints / validation rules",
        .6,
        4.02,
        3.25,
        1.55,
        pillar="problem",
        body_size=13.5,
    )
    add_panel(
        slide,
        "ASTRA TRANSFORMATION",
        "Resolve θ for this request\nmap scope to constrained slots\ncompose, check and retain findings\n\nE = Φ(T, K; θ)",
        4.35,
        2.72,
        4.28,
        2.62,
        pillar="problem",
        body_size=14,
    )
    add_panel(
        slide,
        "PRODUCE E",
        "Student paper\nlinked AnswerKey + explanations\nsource excerpts and review findings\n\nThe user/reviewer decides approval after checking.",
        9.13,
        2.45,
        3.60,
        3.15,
        pillar="problem",
        body_size=13.5,
    )
    add_arrow(slide, 3.91, 3.06, 4.28, 3.57, color="BE123C", width=2)
    add_arrow(slide, 3.91, 4.72, 4.28, 4.48, color="BE123C", width=2)
    add_arrow(slide, 8.68, 4.02, 9.05, 4.02, color="BE123C", width=2)
    add_text(
        slide,
        "Acceptance conditions: requested scope and blueprint are preserved; question/key identities link; structural and scoring checks run; sources and unresolved findings remain visible; generation, export and approval remain separate.",
        .72,
        5.72,
        11.85,
        .28,
        size=12.5,
        color="475569",
    )


def slide_f2(prs):
    slide = add_slide(
        prs,
        "Concrete files become linked exam objects",
        "Formal I/O begins with actual containers, then preserves their semantic structure",
        pillar="neutral",
        level="L1",
        slide_number=2,
        takeaway="Formats may change; addresses, groups, visuals, sources and review state cannot disappear.",
        transition="Next: make the question and answer-key types explicit.",
        notes=(
            "FORMAL/IO F2. Conceptual specification, not a conversion result. The file lists and "
            "data distinctions come from the complete user input. Images/OCR are mentioned in the "
            "original narrative; OCR text does not certify figures or complete reading. The earlier "
            "typed output list and the broader prose export list are deliberately both shown."
        ),
    )
    headers = ["Boundary", "Concrete forms supplied", "Preserve in the logical object"]
    rows = [
        [
            "User input",
            "Prompt: string\nMatrix?: PDF, DOCX, MD, TXT, CSV, JSON\nReferences?: curated/uploaded curriculum, sample exams, supplements; images/OCR also mentioned",
            "Original request; addresses; counts, duration, scoring, topic, difficulty; source identity/locators; extracted text, figures and unread or ambiguous portions",
        ],
        [
            "Application input",
            "Approved curriculum/exam corpus\nPreprocessed passages and question/topic profiles\nCurriculum metadata; templates/blueprints; validation rules",
            "Approved status, source identity, curriculum scope, reusable item attributes and applicable constraints; origin stays distinct from uploaded files",
        ],
        [
            "Output views",
            "Student: PDF, DOCX, TEX/LaTeX, MD\nKey: JSON in the typed table\nBroader proposed views: PDF, DOCX, LaTeX, MD, TXT, CSV, JSON",
            "Canonical exam/key objects plus renderable views; differing proposed lists remain open and are not claimed as verified support",
        ],
    ]
    add_table(slide, headers, rows, .6, 2.02, 12.13, 3.62, pillar="neutral", widths=[1.55, 4.65, 5.93], size=12.5, header_size=12.5)
    add_text(
        slide,
        "A file extension describes a container. A matrix cell, question group or visual relationship is content, not formatting noise.",
        .72,
        5.72,
        11.8,
        .28,
        size=13.5,
        bold=True,
        color="1E293B",
    )


def slide_f3(prs):
    slide = add_slide(
        prs,
        "Question and answer-key records keep the links intact",
        "One question identity connects the student view, teacher key, evidence and review state",
        pillar="neutral",
        level="L1",
        slide_number=3,
        takeaway="The I/O contract is an object graph, not a loose collection of text strings.",
        transition="Next: hide file mechanics while keeping the structure needed for generation and checking.",
        notes=(
            "FORMAL/IO F3. Full conceptual schema from the user-provided data specification. "
            "Field names and types are not asserted as a verified runtime API. Blind-solver agreement "
            "is review evidence, not teacher approval or a correctness certificate. Full schema: "
            "Question format/group enum; group pair<enum,array<question>>; ID int; Section int; "
            "Topic string; Difficulty enum; Scoring float; visual object<TikZ:string,asset:string,caption:string> | null; "
            "MCQ/true-false options map<enum(a,b,c,d),string>; short-answer options null. AnswerKey: "
            "question ID int; MCQ enum(a,b,c,d); true-false map<enum(a,b,c,d),boolean>; short-answer "
            "float|integer|string; explanation string; blind-solver agreement boolean; source excerpts array<string>; "
            "teacher approval boolean."
        ),
    )
    add_panel(
        slide,
        "QUESTION RECORD",
        "format/group: enum\ngroup: pair<enum, array<Question>>\nid: int; section: int; topic: string\ndifficulty: enum; scoring: float\nvisual: {TikZ: string, asset: string, caption: string} | null\noptions: map<enum(a,b,c,d), string> | null\n\nMCQ/T/F use the supplied option labels; short-answer options are null.",
        .6,
        2.02,
        5.78,
        3.78,
        pillar="neutral",
        body_size=14,
    )
    add_panel(
        slide,
        "ANSWER-KEY RECORD",
        "question_id: int\ncorrect: enum(a,b,c,d) | map<enum(a,b,c,d), boolean> | float | integer | string\nexplanation: string\nblind_solver_agreement: boolean\nsource_excerpts: array<string>\nteacher_approval: boolean\n\nA question edit requires reconsidering its linked AnswerKey and review state.",
        6.95,
        2.02,
        5.78,
        3.78,
        pillar="neutral",
        body_size=14,
    )
    add_arrow(slide, 6.48, 3.70, 6.86, 3.70, color="475569", width=2)
    add_text(slide, "same identity", 5.85, 3.22, .85, .28, size=11, bold=True, color="475569", align="center")


def slide_f4(prs):
    slide = add_slide(
        prs,
        "Abstraction keeps structure while hiding file mechanics",
        "Concrete input/output becomes a reusable logical model without flattening meaning",
        pillar="abstraction",
        level="L2",
        slide_number=4,
        takeaway="Good abstraction hides storage details while keeping every relationship needed to create, verify and approve.",
        transition="Now ask what recurs across exam authorship and which rules can be reused.",
        notes=(
            "FORMAL/IO F4. The mapping E = Φ(T, K; θ) follows Group1 slide 4 and is explained "
            "in plain language. The retained/set-aside boundary follows the user requirement and the "
            "course abstraction material. The three I/O boundaries are an explanatory decomposition, "
            "not a measured pipeline result. Proposed evaluation dimensions are not results."
        ),
    )
    add_text(
        slide,
        "E = Φ(T, K; θ)  •  Φ combines user intent/material T, application knowledge K and this request's rules θ into package E.",
        .72,
        1.92,
        11.9,
        .34,
        size=15.5,
        bold=True,
        color="78350F",
    )
    boxes = [
        ("CONCRETE", "prompt / PDF / DOCX / image\nmatrix cells and groups\nfigures / captions / sources", .6, 2.45, 3.35),
        ("LOGICAL", "Request + SourceContent + Blueprint\naddressed slots + Question records\nVisual + Evidence + ReviewState", 4.45, 2.45, 3.35),
        ("PACKAGE", "StudentPaper\nAnswerKey\nFindings + approval decision", 8.30, 2.45, 4.43),
    ]
    for title, body, x, y, w in boxes:
        add_panel(slide, title, body, x, y, w, 1.08, pillar="abstraction", body_size=13.5)
    add_arrow(slide, 4.08, 2.99, 4.38, 2.99, color="B45309", width=2)
    add_arrow(slide, 7.93, 2.99, 8.23, 2.99, color="B45309", width=2)
    add_panel(
        slide,
        "KEEP IN THE ABSTRACTION",
        "User intent and explicit values; matrix addresses/groups; question format, topic, difficulty and score; visual identity; source locators; question–key identity; review findings, version relationship and approval state.",
        .6,
        3.85,
        5.82,
        1.72,
        pillar="abstraction",
        body_size=13.5,
    )
    add_panel(
        slide,
        "SET ASIDE FOR THIS PURPOSE",
        "File extension, page layout, school/year cosmetics and transport details when comparing the logical model. Keep them available for rendering, provenance and other checks; set aside does not mean delete.",
        6.85,
        3.85,
        5.88,
        1.72,
        pillar="abstraction",
        body_size=13.5,
    )
    add_text(
        slide,
        "I/O boundaries: intake → structured content; planning/retrieval → constrained slots; generation/checking → linked questions, keys and findings. The wrapper carries review/edit/approval decisions across them.",
        .72,
        5.72,
        11.85,
        .28,
        size=12.5,
        color="475569",
    )


def build():
    prs = new_presentation()
    slide_f1(prs)
    slide_f2(prs)
    slide_f3(prs)
    slide_f4(prs)
    save(prs, OUTPUT)
    print(f"wrote {OUTPUT} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
