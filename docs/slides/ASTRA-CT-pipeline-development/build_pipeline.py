#!/usr/bin/env python3
"""Build the editable ASTRA pipeline chapter from the supplied r05 template.

Run: /private/tmp/astra-ct-pptx-venv/bin/python build_pipeline.py
Only this chapter's local PPTX is written. No provider, product, or Drive calls.
"""
from __future__ import annotations
import argparse
import importlib.util
import json
from pathlib import Path
import re
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE, MSO_CONNECTOR
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
HELPERS = HERE.parent / 'ASTRA-CT-opening-r05' / 'template_helpers.py'
spec = importlib.util.spec_from_file_location('astra_ct_template', HELPERS)
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
STORY = (HERE / 'pipeline-story-en.md').read_text(encoding='utf-8')
CORE = 'dda66661fcc8cde37c85e7d55d8857ecb8cc9764'
RUNTIME = '3cd28cd9bfcc3d5ab4294601ddc1ad041038c7b4'
REPORT = 'e1d7af28c484116124a9e56282f30056df086212'
BLUE, GREEN, ORANGE = '2563EB', '0F766E', 'C2410C'


def notes(pid, extra=''):
    match = re.search(r'^## '+re.escape(pid)+r' — .*?(?=^## P\d+ — |\Z)', STORY, re.M | re.S)
    section = match.group(0) if match else ''
    body = re.split(r'\*\*Presenter notes[^\n]*\n+', section, maxsplit=1)
    content = body[1].strip() if len(body) > 1 else section
    return (extra + '\n\n' + content + '\n\nSource audit: pipeline-context-evidence.md; '
            'agent-context-matrix.md. Core pin '+CORE+'; runtime pin '+RUNTIME+'. '
            'This chapter contains no new benchmark run.').strip()


def txt(s, text, x, y, w, ht, size=16, bold=False, color=h.INK, align='left', **kw):
    shape = h.add_text(s, text, x, y, w, ht, size, bold, color, align=align, **kw)
    # Exact line spacing makes short diagram labels predictable across renderers.
    for p in shape.text_frame.paragraphs:
        p.space_after = Pt(1)
    return shape


def box(s, text, x, y, w, ht, fill=h.NEUTRAL, color=h.INK, size=17, bold=True, line=None):
    h.add_shape(s, x, y, w, ht, fill, line)
    py = .015 if ht <= .5 else .06
    return txt(s, text, x+.12, y+py, w-.24, ht-2*py, size, bold, color,
               align='center', valign='middle')


def arrow(s, x1, y1, x2, y2, color=h.MUTED, width=1.4):
    return h.add_arrow(s, x1, y1, x2, y2, color, width)


def segment(s, x1, y1, x2, y2, color=h.INK, width=1.5):
    shape=s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    shape.line.color.rgb=h.rgb(color)
    shape.line.width=Pt(width)
    return shape


def slide(prs,title,desc,takeaway,transition,pid,pillar='algorithm',extra=''):
    s=h.add_slide(prs,title,desc,pillar=pillar,level='L4',slide_number=f'P{len(prs.slides)+1}',notes=notes(pid,extra))
    for sh in s.shapes:
        if sh.name=='ASTRA connecting description':
            sh.height=Inches(.53)
            for para in sh.text_frame.paragraphs:
                for run in para.runs:run.font.size=Pt(18)
    pal=h.PALETTE[pillar]
    h.add_shape(s,.60,6.04,12.13,.55,pal['tint'],None)
    txt(s,takeaway,.78,6.13,11.77,.39,20,True,pal['dark'])
    txt(s,transition,.60,6.66,12.13,.30,16,color=h.MUTED)
    return s


def role(prs,title,desc,items,boundary,output,takeaway,transition,pid,extra=''):
    s=slide(prs,title,desc,takeaway,transition,pid,'decomposition',extra)
    for i,(context,why) in enumerate(items):
        y=2.20+i*.98
        txt(s,context,.60,y,5.10,.86,26,True,h.PALETTE['decomposition']['dark'])
        txt(s,'→',5.76,y+.10,.45,.50,26,color=h.MUTED,align='center')
        txt(s,why,6.45,y,6.28,.86,24)
    txt(s,boundary,.60,5.23,12.13,.38,20,True,'881337' if 'WITHHELD' in boundary else h.PALETTE['decomposition']['dark'])
    txt(s,output,.60,5.67,12.13,.36,19,color=h.MUTED)
    return s


def build(output):
    prs=h.new_presentation()
    # One chapter zoom. No repeated mini-map appears on the other ten slides.
    s=slide(prs,'Opening Create Exam: plan, then produce',
        'Input Processing has supplied a candidate. Now open the next responsibility.',
        'Planning decides what to create; the pipeline produces and checks it.',
        'First: how should planning choose coverage and relevant evidence?',
        'P1','decomposition','Chapter zoom only. Shared ExamModel and workspace span the process; they are not serial calls.')
    txt(s,'Workspace + assistant support the whole process',.60,2.13,12.13,.39,20,color=h.MUTED)
    box(s,'Candidate\ninput',.60,3.38,2.60,1.14,size=24)
    arrow(s,3.25,3.95,3.66,3.95)
    h.add_shape(s,3.75,2.72,6.10,2.62,h.PALETTE['decomposition']['tint'],None)
    txt(s,'CREATE EXAM',3.97,2.89,5.66,.43,24,True,h.PALETTE['decomposition']['dark'])
    box(s,'Plan +\nretrieve',3.97,3.59,2.36,1.12,h.WHITE,h.PALETTE['decomposition']['dark'],24)
    arrow(s,6.40,4.15,6.94,4.15,h.PALETTE['decomposition']['mid'])
    box(s,'Generate +\nverify',7.02,3.59,2.60,1.12,h.PALETTE['algorithm']['mid'],h.WHITE,24)
    txt(s,'Question plan + selected evidence',3.97,4.91,5.66,.36,20,color=h.MUTED,align='center')
    arrow(s,9.92,3.95,10.29,3.95)
    box(s,'Package for\nreview',10.36,3.38,2.37,1.14,size=24)
    txt(s,'Shared ExamModel connects the stages.',.60,5.59,12.13,.39,20,color=h.MUTED)

    s=slide(prs,'Why not generate the whole paper at once?',
        'A single call is the obvious baseline. Export success does not establish correct content.',
        'One-call generation was tested, then rejected as the final design.',
        'Would repeated requests to improve the draft solve this?', 'P2',
        extra='Visible limitations are design risks, not a measured attribution of each baseline error. Report '+REPORT+'; historical baseline 50/66, three 22-item calculus papers; labels were not regraded here.')
    box(s,'Plan +\nsources',.60,2.28,2.36,1.07,size=24)
    arrow(s,3.03,2.82,3.57,2.82)
    box(s,'One model call',3.65,2.28,4.06,1.07,h.PALETTE['algorithm']['tint'],h.PALETTE['algorithm']['dark'],30)
    arrow(s,7.79,2.82,8.32,2.82)
    box(s,'Paper +\nproposed key',8.40,2.28,4.33,1.07,size=24)
    txt(s,'One context juggles many constraints.',.60,3.84,12.13,.55,28,True)
    txt(s,'The author’s key is not an independent check.',.60,4.55,12.13,.55,28,True)
    txt(s,'50/66 reported correct · three 22-item calculus papers',.60,5.40,12.13,.45,24,True,h.PALETTE['algorithm']['dark'])

    s=slide(prs,'Why generic reprompting is not enough',
        'Consider another obvious loop: request a new draft with generic criticism.',
        'Repair needs a located issue, evidence and a check after the change.',
        'How does formal exam production divide these responsibilities?', 'P3',
        extra='Illustrative design alternative, not a located ASTRA generic/random-feedback experiment. Self-Refine structured feedback is distinct, as is the historical extra-Solver warning-union loop.')
    txt(s,'Draft',.60,2.75,2.80,.65,32,True,align='center')
    arrow(s,3.49,3.08,4.11,3.08)
    txt(s,'“Make it better.”',4.20,2.75,4.66,.65,32,True,h.PALETTE['algorithm']['dark'],align='center')
    arrow(s,8.95,3.08,9.49,3.08)
    txt(s,'Revise',9.58,2.75,3.15,.65,32,True,align='center')
    arrow(s,11.15,3.70,11.15,4.36)
    arrow(s,11.15,4.36,2.00,4.36)
    arrow(s,2.00,4.36,2.00,3.70)
    txt(s,'Which question?  Which defect?  What counts as fixed?',.60,5.16,12.13,.56,27,True,h.PALETTE['algorithm']['dark'],align='center')

    # This is decomposition. Root places a separate observation-only pattern before it.
    s=slide(prs,'Turn committee tasks into software roles',
        'Use the observed tasks to divide responsibilities. Down arrows map tasks to roles.',
        'Separate the jobs, then choose the information each job needs.',
        'What must Composer know to construct an item?', 'P4','decomposition',
        'Retagged DECOMPOSITION under the final writing contract. This slide is an inference/design mapping, not a pure observation. Root supplies a separate observation-only Pattern Recognition page. Formal precedent: Cambridge production transcript; OCR Scrutineer pp.3–4.')
    tasks=['Write questions +\nmark scheme','Attempt as\na candidate','Revise and\ncheck','Approve the\nfinal paper']
    roles=['Composer','Blind Solver','Reviewer','Human approver']
    for i in range(4):
        x=.60+i*3.11
        box(s,tasks[i],x,2.30,2.80,.94,size=22,bold=False)
        arrow(s,x+1.4,3.32,x+1.4,3.68,h.PALETTE['decomposition']['mid'])
        box(s,roles[i],x,3.77,2.80,.68,h.PALETTE['decomposition']['tint'],h.PALETTE['decomposition']['dark'],24)
    txt(s,'Composer → visual request → Illustrator',.60,4.91,12.13,.56,28,True,h.PALETTE['decomposition']['dark'],align='center')
    txt(s,'Code checks structure. People decide approval.',.60,5.62,12.13,.37,20,color=h.MUTED,align='center')

    role(prs,'Composer: construct the requested item',
        'The author needs a task, supporting knowledge and a clear output contract.',
        [('Plan + requirements','Fix topic, objective and demand.'),
         ('Selected sources','Support content and calibrate style.'),
         ('Output contract','Separate student text from private keys.')],
        'Composer MAY know the intended answer.',
        'Output: item + proposed key/solution + visual request.',
        'Private construction knowledge must not replace a printed condition.',
        'What does Illustrator need from that item?', 'P5',
        'Exact fields, scoping and source citations remain in agent-context-matrix.md and the original P5 speaker notes. Other-section slots are scoped out; references are not assumed answer-free.')

    s=slide(prs,'Illustrator: draw the supplied facts',
        'The drawing task needs explicit facts, not the author’s private answer.',
        'Supply the visual facts; then check the drawing against the item.',
        'Should the independent Solver receive the author’s key?', 'P5','decomposition',
        'Three essential inputs: question_id binds item; stem aligns local labels; description supplies mathematical facts. Private keys/solutions/references are withheld. Output is TikZ or structured variation-table data; code validates binding and syntax. Constructed triangle illustrates the handoff, not an actual model output. Exact fields/source remain in P5 notes and matrix.')
    items=[('Question ID','Bind the visual to its item.'),('Local stem','Align labels with the task.'),('Coordinates / data','Supply geometry and units.')]
    for i,(field,why) in enumerate(items):
        y=2.20+i*1.03
        txt(s,field,.60,y,7.28,.49,27,True,h.PALETTE['decomposition']['dark'])
        txt(s,why,.60,y+.48,7.28,.45,23)
    txt(s,'Constructed visual',8.40,2.20,4.33,.40,20,color=h.MUTED,align='center')
    a,b,c=(9.02,4.68),(11.72,4.68),(9.02,2.88)
    for p,q in [(a,b),(b,c),(c,a)]:segment(s,*p,*q,h.PALETTE['decomposition']['mid'],2.2)
    txt(s,'A (0,0)',8.36,4.85,2.10,.40,20)
    txt(s,'B (3,0)',10.91,4.85,1.82,.40,20)
    txt(s,'C (0,2)',8.36,2.66,2.10,.40,20)
    txt(s,'Private key WITHHELD · output: native drawing + binding/code checks',.60,5.58,12.13,.38,20,True,h.PALETTE['decomposition']['dark'])

    role(prs,'Blind Solver: solve the student task',
        'Constructed packet: keep what the student receives; remove the author’s proposed answer.',
        [('stem: “2 + 3?”','Defines the problem to solve.'),
         ('choices: A5 / B6 / C7 / D8','Keeps the printed alternatives.'),
         ('Drawings + passages','Preserves required student givens.')],
        'Writer field answer: A → WITHHELD, together with the private solution.',
        'Fresh solving rules → answer + reasoning + solved / ambiguous / unsolvable.',
        'Hide the key; preserve the information needed to solve.',
        'What if the author keeps a necessary condition private?', 'P6',
        'Concrete values are constructed, not a sampled model output. Actual THPT student_view returns id, stem, choices and statement text, with drawing source attached separately. V-ACT includes bound passages/tables. Private answer/solution fields, slots and RAG are withheld. Fresh system rules are not mathematical givens. Own previous solve can appear in Solver-only retry; Writer/Reviewer answers cannot.')

    s=slide(prs,'A hidden condition can leave two valid options',
        'Constructed example: x > 0 is intended privately, but omitted from the printed item.',
        'Investigate the visible task; a mismatch alone does not prove Writer fault.',
        'Which attempt actually needs repair?', 'P6','abstraction',
        'Constructed teaching example, not an observed ASTRA failure or benchmark item. Reviewer must first check all legitimate printed/shared instructions for the missing condition; the Solver may itself err.')
    h.add_shape(s,.60,2.40,4.13,2.90,'F1F5F9',None)
    txt(s,'PRIVATE AUTHORING',.82,2.62,3.69,.43,20,True,h.MUTED)
    txt(s,'Intended: x > 0\nProposed key: A',.82,3.39,3.69,1.08,29,True)
    txt(s,'WITHHELD from Solver',.82,4.71,3.69,.43,22,True,'881337')
    h.add_shape(s,5.09,2.40,7.64,2.90,h.PALETTE['abstraction']['tint'],None)
    txt(s,'PRINTED ITEM',5.31,2.62,7.20,.43,20,True,h.PALETTE['abstraction']['dark'])
    txt(s,'Which value satisfies x² = 9?',5.31,3.25,7.20,.59,29,True)
    txt(s,'A: 3     B: −3     C: 0     D: 1',5.31,4.00,7.20,.53,27)
    txt(s,'3² = (−3)² = 9 → two valid options',5.31,4.70,7.20,.48,24,True,h.PALETTE['abstraction']['dark'])
    txt(s,'First check every instruction the student receives.',.60,5.57,12.13,.43,22,True)

    role(prs,'Reviewer: diagnose before repairing',
        'Compare both attempts and the requirements before choosing the owner of a defect.',
        [('Item + Writer solution','Check the problem and proposed key.'),
         ('Independent reasoning','Recalculate; identify Solver mistakes.'),
         ('Requirements + visuals','Check scope and source consistency.')],
        'Reviewer sees the Writer key. Blind Solver does not.',
        'Output: located issue + evidence + Writer / Solver / unknown target.',
        'Attribute the defect; preserve uncertainty when the evidence is insufficient.',
        'In what order must these jobs run?', 'P7',
        'Full exact packet and attribution remain in matrix and P7 notes. Raw rag_evidence excluded from request dump, but reference_material remains. Explicit Composer target selects writer repair; other discrepancies select Solver retry. No Writer keys or Reviewer answer prose go to Blind Solver. Reviewer once; bounded repair; human inspection afterward.')

    s=slide(prs,'Define dependencies before scheduling',
        'Conceptual sequential reference: process each intact section or shared-stimulus group.',
        'Required content precedes solving; all units precede whole-paper Review.',
        'Must another unit wait while the current one is being drawn or solved?', 'P8',
        extra='Conceptual reference, not the literal measured Sequence trace. That mode already overlaps some section work. Skip visual preparation only when no visual is required. Preserve shared-group boundaries and retain unresolved findings. Structural/coverage checks occur at handoffs; exact details and source pins remain in P8 notes.')
    txt(s,'Repeat for each intact unit',.60,2.18,12.13,.46,24,True,h.PALETTE['algorithm']['dark'])
    top=[('Draft',.60,3.60),('Required visuals',4.85,3.60),('Blind solve',9.10,3.63)]
    for i,(name,x,w) in enumerate(top):
        box(s,name,x,2.91,w,1.07,h.PALETTE['algorithm']['tint'],h.PALETTE['algorithm']['dark'],28)
        if i<2:arrow(s,x+w+.08,3.45,top[i+1][1]-.08,3.45)
    txt(s,'After all units return',.60,4.29,12.13,.46,24,True,h.PALETTE['algorithm']['dark'])
    end=[('Merge',.60,2.50),('Review once',3.53,2.70),('Repair if flagged',6.66,2.87),('Human review',9.96,2.77)]
    for i,(name,x,w) in enumerate(end):
        box(s,name,x,5.00,w,.90,'F1F5F9',h.INK,24)
        if i<3:arrow(s,x+w+.05,5.45,end[i+1][1]-.05,5.45)

    s=slide(prs,'Borrow the CPU idea: overlap independent units',
        'Illustrative slots, not seconds: overlap units while preserving their own order.',
        'Keep Draft → Visuals → Solve, then wait for all units before Review.',
        'Next: what does the measured whole-paper timing comparison show?', 'P9',
        extra='The CPU analogy transfers dependency-preserving overlap only. Equal-duration illustration, not ASTRA stage timing or measured sustained throughput. All shown units require visuals. Real caps/durations vary. Source runtime 3cd28cd; public ARM reference P07; measured configuration comparison belongs to the separate evaluation fragment.')
    colors=[BLUE,GREEN,ORANGE];gx,cw,bw=2.07,1.17,1.04
    configs=[('Fully serial reference — conceptual',2.15,[2.70,3.14,3.58],[(1,2,3),(4,5,6),(7,8,9)]),
             ('Overlap independent units',4.12,[4.66,5.10,5.54],[(1,2,3),(2,3,4),(3,4,5)])]
    for title,hy,ys,occupancy in configs:
        txt(s,title,.60,hy,12.13,.43,23,True,h.PALETTE['algorithm']['dark'])
        for i,(y,slots) in enumerate(zip(ys,occupancy)):
            txt(s,chr(65+i),.60,y,1.12,.37,20,True,colors[i])
            for label,n in zip(['Draft','Visuals','Solve'],slots):box(s,label,gx+(n-1)*cw,y,bw,.36,colors[i],h.WHITE,18)
            for left,right in zip(slots[:-1],slots[1:]):arrow(s,gx+(left-1)*cw+bw+.01,y+.18,gx+(right-1)*cw-.01,y+.18,h.MUTED,.9)
    assert len(prs.slides)==11
    h.save(prs,output)
    return prs


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=HERE/'pipeline-fragment.pptx')
    args=parser.parse_args()
    prs=build(args.output)
    print(json.dumps({'output':str(args.output),'slides':len(prs.slides),
        'bounds_issues':h.check_bounds(prs),'native_tables':sum(1 for s in prs.slides for q in s.shapes if q.has_table),
        'notes_slides':sum(bool(s.notes_slide.notes_text_frame.text.strip()) for s in prs.slides)},indent=2))

if __name__=='__main__': main()
