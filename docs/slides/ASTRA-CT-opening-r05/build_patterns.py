"""Build the simplified native-template ASTRA opening fragments.

Latest authority: WRITING-CONTRACT.md, final live override, 1 December 2026.
Rebuild with /private/tmp/astra-ct-pptx-venv/bin/python this_file.py.
"""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile
from pptx import Presentation
from pptx.util import Inches, Pt
from template_helpers import (
    BODY_FONT, TITLE_FONT, INK, MUTED, WHITE, RULE, add_arrow, add_notes,
    add_shape, add_text, check_bounds, get_layout, new_presentation,
    pillar_style, rgb, save,
)
HERE = Path(__file__).resolve().parent
OUT = HERE / 'patterns-fragment.pptx'
COMPANION = HERE / 'patterns-abstraction-en.md'
RECORDS = []
SOURCE = ('Original observations: VERBATIM-USER-INPUTS.md lines 654, 657, 660; '
          'RECONCILED-READING.md section 3; Group1 slides 3–5. '
          'Latest authority: WRITING-CONTRACT.md final live override, 1 December 2026. '
          'All examples are constructed illustrations, not benchmark observations. '
          'Frequency words express qualitative recurrence, not measured rates.')


def words(slide, value, x, y, w, h, size=22, highlight=(), color=INK, bold=False):
    shape = add_text(slide, value, x, y, w, h, size=size, color=color, bold=bold)
    for paragraph in shape.text_frame.paragraphs:
        original = paragraph.text
        paragraph.clear()
        paragraph.space_after = Pt(2)
        terms = sorted(highlight, key=len, reverse=True)
        pattern = '('+'|'.join(re.escape(t) for t in terms)+')' if terms else None
        parts = re.split(pattern, original, flags=re.IGNORECASE) if pattern else [original]
        for piece in parts:
            if not piece:
                continue
            run = paragraph.add_run(); run.text = piece
            emphasis = any(piece.lower() == t.lower() for t in terms)
            run.font.name = BODY_FONT; run.font.size = Pt(size)
            run.font.bold = bold or emphasis
            run.font.color.rgb = rgb(color if not emphasis else pillar_style('pattern')['dark'])
    return shape


def clean_slide(prs, code, title, pillar, notes, connection='', transition=''):
    # Actual template layout/theme, with redundant inherited footer/tag artwork hidden.
    s = prs.slides.add_slide(get_layout(prs, pillar_style(pillar)['layout']))
    s._element.set('showMasterSp', '0')
    title_shape = s.shapes.title
    if title_shape is None:
        title_shape = add_text(s, title, .75, .48, 11.83, .88, 32,
                               True, INK, font=TITLE_FONT)
    title_shape.text = title
    title_shape.left, title_shape.top = Inches(.75), Inches(.48)
    title_shape.width, title_shape.height = Inches(11.83), Inches(.88)
    for para in title_shape.text_frame.paragraphs:
        for run in para.runs:
            run.font.name = TITLE_FONT; run.font.size = Pt(32)
            run.font.bold = True; run.font.color.rgb = rgb(INK)
    s.name = code
    add_notes(s, SOURCE+'\n\n'+notes+'\n\nCONNECTION: '+connection+
              '\nTRANSITION: '+transition)
    return s


def verify(prs, output, expected):
    save(prs, output)
    reread = Presentation(str(output))
    assert len(reread.slides) == expected
    assert not check_bounds(reread)
    with ZipFile(output) as z:
        assert z.testzip() is None
    for slide in reread.slides:
        assert slide.notes_slide.notes_text_frame.text.strip()
        for shape in slide.shapes:
            if shape.has_text_frame:
                for paragraph in shape.text_frame.paragraphs:
                    for run in paragraph.runs:
                        assert run.font.size is not None and run.font.size.pt >= 22, (slide.name, run.text)
    return reread


def build():
    prs = new_presentation()
    prs.core_properties.title = 'ASTRA — Patterns, abstraction and responsibilities — simplified'
    prs.core_properties.author = 'ASTRA presentation team'
    prs.core_properties.subject = 'Five-slide opening fragment; observation-only pattern page'

    s = clean_slide(prs, 'P1', 'Recurring patterns in exam authoring', 'pattern',
        'OBSERVATIONS ONLY. No synthesis, design implication, proposed solution or '
        'architecture inference belongs on this visible slide. The original three '
        'observations are retained. Teacher examples do not define the full user population.',
        connection='After defining the inputs and outputs, observe what recurs.',
        transition='The next abstraction slide interprets these observations.')
    statements = [
        ('Exam authors often reuse section layouts, question counts and durations in standard exams.',
         ('often', 'section layouts', 'question counts', 'durations')),
        ('Users frequently upload and revise reference materials and matrices in different file formats.',
         ('frequently', 'revise', 'different file formats')),
        ('Questions commonly use multiple-choice, true/false, short-answer and shared-passage group formats.',
         ('commonly', 'multiple-choice', 'true/false', 'short-answer', 'shared-passage')),
    ]
    for i, (sentence, emphasis) in enumerate(statements):
        words(s, sentence, .90, 1.80+i*1.50, 11.50, 1.13, 28, emphasis)

    s = clean_slide(prs, 'P2', 'From recurrence to retained abstractions', 'abstraction',
        'This is the first inference page. Synthesis is deliberately moved here from P1. '
        'The three observations motivate a blueprint, structured source content and '
        'linked question records. These are conceptual representations, not verified '
        'runtime contracts. Purpose-dependent omission does not delete original content.',
        connection='The observations now support an explicit interpretation.',
        transition='A small Chemistry example makes each retained abstraction concrete.')
    words(s, 'Exam authoring synthesizes knowledge\nwithin relatively stable templates.',
          .90, 1.47, 11.50, 1.08, 30, ('synthesizes knowledge', 'relatively stable templates'))
    abstractions = [
        ('From repeated exam structures, retain a blueprint:\nsection order, counts, duration and marks.',
         ('retain a blueprint',)),
        ('From varied files, retain structured source content:\nmeaning, addresses, figures, provenance and gaps.',
         ('retain structured source content',)),
        ('From recurring item shapes, retain linked question records:\nformat, group, key and review state.',
         ('retain linked question records',)),
    ]
    for i, (sentence, emphasis) in enumerate(abstractions):
        words(s, sentence, .90, 3.00+i*1.10, 11.50, .90, 22, emphasis)

    s = clean_slide(prs, 'P3', 'A Chemistry example makes abstraction concrete', 'abstraction',
        'CONSTRUCTED ILLUSTRATION, not an official exam distribution or a measured '
        'conversion. The 2-MCQ/1-short-answer counts belong only to this example. '
        'MCQ means multiple-choice question. Original wording remains available for '
        'solving; original files remain available for provenance/rendering. Subject '
        'meaning and subject-specific checks remain necessary. Groups remain '
        'dependencies: a uniform record is not proof that questions are independent. '
        'The full conceptual schema remains in formal-io-en.md; visual/source/version/'
        'review/scoring links must be preserved even when not all are listed here.',
        connection='Apply each observation to information that can actually be retained.',
        transition='These representations define the handoffs in the coarse workflow.')
    examples = [
        ('From two papers with 2 multiple-choice items and 1 short answer,\nretain that blueprint; set aside the old item wording.',
         ('retain that blueprint', 'set aside')),
        ('From the same Chemistry reference in PDF and DOCX,\nretain CH₃COOH, table links and source; set aside the file type.',
         ('retain CH₃COOH, table links and source', 'set aside')),
        ('From different multiple-choice questions about compounds,\nretain item, group and key links; set aside display layout.',
         ('retain item, group and key links', 'set aside')),
    ]
    for i, (sentence, emphasis) in enumerate(examples):
        words(s, sentence, .90, 1.85+i*1.55, 11.50, 1.12, 22, emphasis)

    s = clean_slide(prs, 'P4', 'Connect the input to a reviewable result', 'algorithm',
        'COARSE ALGORITHM ONLY: Input → Process Input → Create Exam → Return. '
        'Create Exam remains one closed box. User and app inputs both contribute. '
        'Processing retains scoped requirements, relevant source evidence and gaps. '
        'A blocked input may return findings rather than an exam. No Planner, Composer, '
        'Solver, repair loop or internal scheduling appears here. A linked returned '
        'draft is separate from the user approval decision.',
        connection='Use the retained representations to connect the transformation.',
        transition='Place the responsibilities on this workflow, not in a new serial list.')
    xs = [.75, 3.92, 7.09, 10.26]
    names = ['Input', 'Process Input', 'Create Exam', 'Return']
    labels = ['User + app', 'Scope + sources', 'Draft + checks', 'Package + findings']
    for i, (x, title, label) in enumerate(zip(xs, names, labels)):
        words(s, title, x, 2.45, 2.40, .65, 26, bold=True)
        words(s, label, x, 3.40, 2.40, 1.00, 22)
        if i < 3:
            add_arrow(s, x+2.48, 2.82, xs[i+1]-.12, 2.82,
                      pillar_style('algorithm')['mid'], 2)
    words(s, 'A returned draft still needs the user’s review.',
          .90, 5.65, 11.50, .65, 26, ('user’s review',))

    s = clean_slide(prs, 'P5', 'Place responsibilities on the workflow', 'decomposition',
        'FIVE FUNCTIONAL RESPONSIBILITIES: Exam Modeling; Input Processing; '
        'Exam Planning and Knowledge Retrieval; Generation and Verification; Product '
        'Wrapper. The model is shared by all steps. The wrapper spans the whole interaction '
        'and supports guidance, workspace/state, review, editing/version history, checking, '
        'approval and export. This is not five serial calls. The two Create Exam '
        'responsibilities are named outside the closed node; their internal handoff '
        'is deferred until after Input Processing. The shared model also preserves '
        'visual, scoring, version, evidence and approval/review relationships.',
        connection='Each function exists to preserve meaning or perform a distinct job.',
        transition='Next zoom: Input Processing; open Create Exam only afterward.')
    blue = pillar_style('decomposition')
    add_shape(s, .70, 1.48, 11.93, 5.20, WHITE, blue['mid'])
    words(s, 'Wrapper: keep state; guide, review, edit, approve and export.',
          .92, 1.70, 11.46, .70, 22, ('Wrapper',))
    nodes = [(1.02, 1.55, 'Input', 'User + app'),
             (3.18, 2.65, 'Process Input', 'Interpret inputs'),
             (6.45, 2.80, 'Create Exam', 'Keep closed here'),
             (9.87, 2.30, 'Return', 'Linked result')]
    for i, (x, w, title, label) in enumerate(nodes):
        words(s, title, x, 2.68, w, .55, 24, bold=True)
        words(s, label, x, 3.37, w, .64, 22)
        if i < 3:
            add_arrow(s, x+w+.06, 2.98, nodes[i+1][0]-.10, 2.98, blue['mid'], 1.8)
    words(s, 'Planning + retrieval: choose targets and relevant evidence.',
          1.02, 4.35, 11.12, .65, 22, ('choose targets', 'relevant evidence'))
    words(s, 'Generation + verification: create items; check answers and rules.',
          1.02, 5.10, 11.12, .65, 22, ('check answers and rules',))
    words(s, 'Shared Exam Model: preserve question, key, group and source links.',
          1.02, 5.94, 11.12, .65, 22, ('Shared Exam Model',))

    reread = verify(prs, OUT, 5)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    lines = ['# ASTRA patterns/abstraction — simplified fragment', '',
        'Updated 1 December 2026 after the R06 crowding review. This supersedes the '
        'previous author fragment and its visual-review receipt.', '',
        'The final override in `WRITING-CONTRACT.md` governs. P1 has exactly three '
        'observation sentences; no synthesis, solution, implication or proposed action. '
        'P2 holds the synthesis and causal retained abstractions. All visible text is '
        'at least 22 pt. Frequency and key terms use native bold/color runs. '
        'Inherited template footer, small tags, meter and transition captions are hidden. '
        'The actual template layouts/theme are retained. Sources, explanations and '
        'transitions remain in notes.', '',
        '## Original observations', '',
        '1. Teachers reuse standard structures, matrices, or prompts; layouts, question counts, and duration repeat for THPT/V-ACT exams.',
        '2. Reference materials and matrices are uploaded in diverse file formats (PDF, DOCX, CSV, TXT, images) and edited frequently.',
        '3. Questions use standard formats (MCQ, T/F, short-answer) and multi-question groupings (cloze, passage-based).', '',
        'Source: original verbatim input lines 654, 657 and 660. Frequencies are qualitative, '
        'not measured rates. The newer classroom deck does not replace the original trio.', '']
    for i, s in enumerate(reread.slides, 1):
        lines += [f'## P{i}', '', '\n\n'.join(sh.text for sh in s.shapes if sh.has_text_frame),
                  '', '**Notes**', '', s.notes_slide.notes_text_frame.text, '']
    lines += ['## Immediate save receipt', '', f'- Slides: {len(reread.slides)}.',
        '- Actual template; native editable text and arrows.',
        '- Every visible text run is at least 22 pt.',
        '- ZIP integrity, reopened slide count, notes and shape bounds pass.',
        '- Saved immediately before rendering or independent review; root may integrate now.',
        f'- SHA-256: `{digest}`.', '',
        '## Integration', '',
        'Place after Formal/IO and before Input Processing. P1 is observation only. '
        'P2 is the first permitted inference/synthesis. P4/P5 keep Create Exam closed. '
        'A shared record does not establish question independence; shared groups and '
        'source/visual/key/review/version/scoring links remain necessary.', '']
    COMPANION.write_text('\n'.join(lines))
    print(json.dumps({'saved':str(OUT), 'slides':5, 'shapes':[len(s.shapes) for s in reread.slides],
                      'min_visible_pt':22, 'sha256':digest}, indent=2), flush=True)


def build_observations():
    prs = new_presentation()
    prs.core_properties.title = 'ASTRA — Local recurring observations only'
    prs.core_properties.author = 'ASTRA presentation team'
    prs.core_properties.subject = 'Three pure pattern pages; no proposed solution or implication'
    out = HERE / 'observation-only-fragment.pptx'

    s = clean_slide(prs, 'O1', 'Exam files repeat jobs and reading conditions', 'pattern',
        'PURE OBSERVATION. The three file examples are constructed illustrations of '
        'document jobs and reading conditions described in the source, not a measured '
        'conversion test. The matrix constrains topics/levels; the sample exhibits form; '
        'the reference supplies knowledge. PDF is a container that can hold readable text, '
        'images or both. Q08 remains explicitly unclear. No routing, OCR decision or '
        'ASTRA solution is proposed on this page. Source: input-development briefs, '
        'WRITING-CONTRACT.md item 7 and final live override.')
    words(s, 'Exam files often have different jobs and reading conditions,\neven when they share the same format.',
          .90, 1.65, 11.50, 1.12, 28,
          ('often', 'different jobs', 'reading conditions', 'same format'))
    examples = [
        ('Matrix · PDF\nQ08: topic unclear\nScanned table', ('Matrix', 'topic unclear', 'Scanned table')),
        ('Sample · PDF\nSection / item shapes\nReadable text + images', ('Sample', 'Readable text + images')),
        ('Reference · PDF\nFormula + figure\nReadable + scanned pages', ('Reference', 'Readable + scanned pages')),
    ]
    for x, (value, emphasis) in zip([.90, 5.03, 9.16], examples):
        words(s, value, x, 3.70, 3.30, 2.10, 22, emphasis)

    s = clean_slide(prs, 'O2', 'Exam committees repeat distinct tasks', 'pattern',
        'PURE OBSERVATION / DESIGN ANALOGY, not a measured staffing census. '
        'Original user input line 694 observes distinct drafting, illustration, independent '
        'solving and auditing functions in real-world exam authoring. These are committee '
        'functions, not necessarily four people or fixed organizational job titles. '
        'Concrete examples here illustrate the functions only. No Composer, Illustrator, '
        'Blind Solver, Reviewer or ASTRA architecture is assigned on this page.')
    words(s, 'Formal exam committees often separate drafting, illustration,\nindependent solving and review.',
          .90, 1.65, 11.50, 1.12, 28,
          ('often', 'drafting', 'illustration', 'independent solving', 'review'))
    committee = [
        (.90, 3.35, 'Drafting: a question stem and proposed key', ('Drafting',)),
        (7.00, 3.35, 'Illustration: a geometry diagram', ('Illustration',)),
        (.90, 5.00, 'Independent solving: a worked answer without the proposed key', ('Independent solving', 'without')),
        (7.00, 5.00, 'Review: an investigated defect or disagreement', ('Review',)),
    ]
    for x, y, value, emphasis in committee:
        words(s, value, x, y, 5.35, 1.15, 22, emphasis)

    s = clean_slide(prs, 'O3', 'Similar words recur in different commands', 'pattern',
        'PURE LANGUAGE OBSERVATION. The five English examples faithfully translate '
        'the original user commands in VERBATIM-USER-INPUTS.md lines 953–962: show, '
        'check again, explain how to change, change, do not change the answer to question 5. '
        'They are author-supplied examples, not a captured user-study transcript. '
        'No action mapping, semantic schema, consent policy or ASTRA solution appears '
        'on the visible slide. The frequency is qualitative, not a measured error rate.')
    words(s, 'Users often express different goals with similar command wording.',
          .90, 1.60, 11.50, 1.10, 28,
          ('often', 'different goals', 'similar command wording'))
    commands = [
        ('“Show the answer to question 5.”', ('Show',)),
        ('“Check the answer to question 5 again.”', ('Check', 'again')),
        ('“Explain how to change the answer to question 5.”', ('Explain how',)),
        ('“Change the answer to question 5.”', ('Change',)),
        ('“Do not change the answer to question 5.”', ('Do not change',)),
    ]
    for i, (value, emphasis) in enumerate(commands):
        words(s, value, 1.05, 2.88+i*.68, 11.20, .55, 24, emphasis)

    reread = verify(prs, out, 3)
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    lines = ['','## Local observation-only fragment', '',
        '`observation-only-fragment.pptx` contains three pure recurrence pages. '
        'Each has one main subject + frequency + verb + object statement and concrete '
        'examples. No ASTRA solution, routing decision, inference arrow or architecture '
        'mapping is shown. All visible text is at least 22 pt. Source qualifications '
        'remain in notes. These pages belong immediately before their corresponding '
        'local abstraction/design slides, not as another opening trio.', '']
    for i, s in enumerate(reread.slides, 1):
        lines += [f'### O{i}', '', '\n\n'.join(sh.text for sh in s.shapes if sh.has_text_frame),
                  '', '**Notes**', '', s.notes_slide.notes_text_frame.text, '']
    lines += [f'- Local fragment SHA-256: `{digest}`.',
              '- Three slides saved; reopen, ZIP, notes, 22-pt minimum and bounds checks pass.',
              '- Saved for immediate integration; independent review does not block this handoff.', '']
    COMPANION.write_text(COMPANION.read_text()+'\n'.join(lines))
    print(json.dumps({'saved':str(out), 'slides':3,
                      'shapes':[len(s.shapes) for s in reread.slides],
                      'min_visible_pt':22, 'sha256':digest}, indent=2), flush=True)


if __name__ == '__main__':
    import sys
    if '--observations-only' not in sys.argv:
        build()
    build_observations()
