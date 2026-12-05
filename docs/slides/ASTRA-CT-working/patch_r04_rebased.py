from pathlib import Path
from copy import deepcopy
from hashlib import sha256
from pptx import Presentation
from pptx.util import Inches,Pt
from lxml import etree
import json
import native_helpers as H
ROOT=Path('/Users/huynguyen/Lecturing_Source/docs/slides/ASTRA-CT-working');REMOTE=Path('/Users/huynguyen/Library/CloudStorage/GoogleDrive-ngdmhuy@gmail.com/My Drive/ASTRA-CT-final/ASTRA-CT-Working-EN.pptx')
raw=(ROOT/'snapshots/R05-current-collaborator.pptx').read_bytes();expected=sha256(raw).hexdigest();(ROOT/'snapshots/R04-before.pptx').write_bytes(raw)
prs=Presentation(ROOT/'snapshots/R04-before.pptx');H.prs=prs;base=Presentation(ROOT/'R03-pending.pptx')
ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
def norm(s):
 e=deepcopy(s._element)
 for tx in list(e.findall('.//p:txBody',ns)):
  cc=list(tx)
  if len(cc)==2 and cc[0].tag.endswith('bodyPr') and not cc[0].attrib and len(cc[0])==0 and cc[1].tag.endswith('p') and not cc[1].attrib and len(cc[1])==0:tx.getparent().remove(tx)
 return sha256(etree.tostring(e,method='c14n',exclusive=True)).hexdigest()
def find(t):return H.find(t)
def change(s,old,new,sz=None,height=None,top=None):
 sh=H.exact(s,old);H.replace(sh,new);sh.text_frame.word_wrap=True
 if sz:
  for p in sh.text_frame.paragraphs:
   for r in p.runs:r.font.size=Pt(sz)
 if height is not None:sh.height=Inches(height)
 if top is not None:sh.top=Inches(top)
 return sh
# Materialize text identically before checks; slide IDs may be rewritten by Office.
for deck in [prs,base]:
 for sl in deck.slides:
  for sh in sl.shapes:
   if sh.has_text_frame:_=sh.text
all_before={s.slide_id:norm(s) for s in prs.slides};changed=set()
def mark(s):changed.add(s.slide_id);return s
# Clarify the original abstraction without changing its purpose.
s=mark(find('From Patterns to Abstraction'))
change(s,'Exact wording of past questions\nYear and school identifiers\nCosmetic layout details','Exact wording of past questions\nYear and school identifiers\nDecorative layout details only;\nretain meaningful layout relationships',height=1.15)
# Progressive disclosure: keep Create Exam closed until its own zoom.
s=mark(find('Decomposing the Exam Workflow'));baseline=next(x for x in base.slides if any(sh.has_text_frame and sh.text=='Decomposing the Exam Workflow' for sh in x.shapes))
# Compare the owned diagram before rebuilding it, preserving any collaborator edits.
def visible_signature(sl):
 return [(int(sh.left),int(sh.top),int(sh.width),int(sh.height),sh.text if sh.has_text_frame else '') for sh in sl.shapes]
if visible_signature(s)!=visible_signature(baseline):raise RuntimeError('COLLABORATOR_CHANGED_OVERVIEW: no automatic replacement')
H.clearbody(s)
change(s,'Reading files does not decide what to test, and a plan is not a verified exam. We separate these jobs, with a shared exam model and support for the teacher throughout.',
 'Capturing a request, interpreting its files and creating an exam are distinct jobs. Shared exam records and teacher support keep their results connected.',height=.61)
H.rect(s,.6,1.98,12.12,3.53,'FAFBFD',H.BORDER)
H.txt(s,.8,2.1,5.1,.35,'Product Wrapper — teacher support',20.25,True,H.ACC,'Cambria')
H.txt(s,6.05,2.16,6.38,.27,'Workspace, AI assistant, saved work and teacher decisions',14.25)
xs=[.8,3.75,6.7,9.65];ww=2.86
heads=['TEACHER INPUT','PROCESS INPUT','CREATE EXAM','RETURN PACKAGE']
items=[('Teacher interaction','Capture requests\nand supplied files'),('Input Processing','Recover requirements,\nsource content and gaps'),('Exam Creation','Turn requirements into\nquestions, keys and checks'),('Teacher review','Inspect, revise,\napprove and export')]
for x,h,(title,body) in zip(xs,heads,items):
 H.txt(s,x,2.67,ww,.23,h,11.25,True,H.GRAY);H.rect(s,x,3.03,ww,1.55,H.PALE,'E9BDC9');H.txt(s,x+.13,3.2,ww-.26,.5,title,17.25,True,H.ACC,'Cambria');H.txt(s,x+.13,3.87,ww-.26,.64,body,15)
for i in range(3):H.arrow(s,xs[i]+ww,3.83,xs[i+1],3.83)
H.txt(s,.82,4.94,11.65,.45,'Teacher support saves progress, shows findings, records decisions and returns revisions to the work they affect.',15.75)
H.rect(s,.6,5.73,12.12,.62,H.LIGHT,H.BORDER)
H.txt(s,.8,5.83,4.1,.34,'Exam Modeling — shared record',17.25,True,H.INK,'Cambria')
H.txt(s,5.05,5.8,7.43,.49,'Keep each question linked to its requirements, sources, answer, solution and review status after edits.',14.25)
H.txt(s,.79,6.49,11.75,.33,'Open one stage at a time. We reveal Planner and Generation/Verification when we zoom into Exam Creation.',15,True,H.ACC)
s.notes_slide.notes_text_frame.text=('Latest author guidance: reveal Planner versus Generation/Verification only at the Exam Creation zoom. This overview intentionally keeps that parent closed. The final five functional responsibilities remain in the problem tree; they emerge progressively rather than as five sequential runtime calls.\n\nThe Wrapper is the teacher interaction spanning input, progress, review and export. Exam Modeling is necessary so a revision can preserve links from a question to its requirement, source, key, explanation and review status.')
# Input section: plain-language links, fair baseline, explicit scope and source/plan distinction.
s=mark(find('Input Processing: From Files to Evidence'))
for a,b in [
 ('2. Process input','Process input'),
 ('1. Shared ExamModel   |   5. Product Wrapper supports the whole workflow   |   YOU ARE HERE: Input Processing','Shared exam record   |   Teacher support spans the workflow   |   YOU ARE HERE: Input Processing'),
 ('2. INPUT PROCESSING','INPUT PROCESSING'),
 ('Interpret the roles\nRecover content and structure\nKeep coverage and findings','Identify each file’s purpose\nRead content and structure\nRecord gaps and conflicts'),
 ('Structured requirements\nSource-aware content\nRead coverage and findings','Structured requirements\nContent with its file/page\nWhat was read and what was not'),
 ('This is a logical handoff inside the adopted input/planning black box, not a claim of separate app calls.','This shows what planning needs, not a separate application call for every box.'),
 ('Planning needs usable information and its limits—not merely the text returned by a file reader.','The handoff preserves each file’s purpose, recovered content and anything still unknown.')]:change(s,a,b)
s=mark(find('Why We Reject One LLM for Every Raw File'))
change(s,'Why We Reject One LLM for Every Raw File','The Shortcut: One LLM Reads Every File')
change(s,'The obvious shortcut sends the request and every file to one LLM. The documents have different jobs, and their reading cost is uneven.',
 'A well-instructed model may keep roles separate. The shortcut still asks one call to recover layouts, interpret content and resolve exam constraints together.',height=.61)
change(s,'One LLM','One AI model (LLM)')
change(s,'One mixed interpretation','One model-based interpretation')
change(s,'Large files add context and cost; scans, noise and lost structure make omissions harder to diagnose.',
 'Routing sets limits on pages, attempts and reading cost. Whether it improves results needs the matched-file test.',sz=15)
change(s,'Decision: We do not use “send every raw file to one LLM” as the final input strategy.',
 'Decision: We do not use one LLM for every raw file; comparative benefits still need measurement.')
s=mark(find('Recognizing Input Roles and Reading Complexity'))
change(s,'Those failures suggest two classifications: what the document is for, and how its content can be recovered. The same PDF type can serve different roles.',
 'We classify both purpose and recoverability. Start from the teacher’s stated use; one file can contain a matrix, questions and reference content.',height=.61)
for sh in s.shapes:
 if sh.has_table:
  for row in sh.table.rows:
   for c in row.cells:
    if c.text=='Scanned formulas or figures may need OCR or visual interpretation.':
     c.text='Scanned formulas/figures may need text recognition (OCR) or visual interpretation.'
     for pp in c.text_frame.paragraphs:
      pp.space_after=Pt(0);pp.line_spacing=1.0
      for rr in pp.runs:rr.font.name='Calibri';rr.font.size=Pt(15.75)
change(s,'Pattern: Teacher-supplied documents often differ in both the job they serve and the effort needed to recover their content.',
 'Pattern: Across matrices, samples and references, we repeatedly encounter direct text/table recovery or content needing layout/visual interpretation. Preserve the document’s role in either case.',sz=14.25,height=.46,top=5.78)
s=mark(find('How Input-Core Failures Changed the Design'))
change(s,'How Input-Core Failures Changed the Design','What Input-Core Development Taught Us')
change(s,'Tests of the adopted input/planning core exposed different failures. Each prompted a targeted change rather than simply a larger prompt.',
 'Development observations motivate the safeguards: preserve individual requirements, report incomplete reads, identify requested content and separate plan status from reading coverage.',height=.61)
rows=[
 ['Development observation','What it shows','Design response'],
 ['Matrix replay retained 40 question/statement requirements','A check must inspect individual requirements, not only the total.','Preserve addresses, requirements and conflicts.'],
 ['Ten image replies included four partial reads; the requested-content step timed out','Receiving a reply does not prove complete reading or scope understanding.','Track coverage, limit recovery attempts and retain unresolved findings.'],
 ['All 199 pages were indexed, but the requested content remained unresolved','A page index alone does not identify the content the teacher requested.','Identify the requested content before using it as plan evidence.'],
 ['A draft plan could be formed while input gaps stayed flagged','A proposed plan can exist while its source evidence is incomplete.','Report plan completeness and reading gaps separately.']]
for sh in s.shapes:
 if sh.has_table:
  for row,vals in zip(sh.table.rows,rows):
   for c,t in zip(row.cells,vals):
    sample=next(r for pp in c.text_frame.paragraphs for r in pp.runs);sz=sample.font.size;bold=sample.font.bold;col=sample.font.color.rgb;c.text=t
    for pp in c.text_frame.paragraphs:
     pp.space_after=Pt(0);pp.line_spacing=1.0
     for rr in pp.runs:rr.font.name='Calibri';rr.font.size=sz;rr.font.bold=bold;rr.font.color.rgb=col
change(s,'Historical development records of the input/planning subsystem adopted intact by ASTRA. Commit details are in the notes.',
 'Development observations from the input/planning core used by ASTRA. Sources and scope are in the notes.')
s=mark(find('Routing Each File to a Suitable Reading Path'))
change(s,'Inventory +\nrole hints','Purpose +\nrequested content')
change(s,'Identity, purpose,\nsize/page limits','File identity;\nreading limits')
change(s,'Evidence packet for planning','Information for planning')
change(s,'Planning may build a candidate from this packet; unknown source values and any later estimates stay distinct.',
 'Read selected content within the stated limits. If its scope is unclear, retain that uncertainty; do not substitute other material.',sz=14.25,height=.30,top=5.76)
H.txt(s,.79,6.07,11.75,.2,'Anything still unread stays unknown. Record what was read, what was not and where each result came from.',12.75)
change(s,'Plan readiness and source-read completeness are different checks; findings remain attached.',
 'Different purposes need different treatment; different reading conditions need different readers; gaps stay visible.')
s=mark(find('What the Routed Reader Should Return'))
change(s,'Apply the route to the Chemistry example: the matrix constrains the paper, the sample illustrates form, and the reference supplies knowledge.',
 'Consider a new, illustrative Chemistry request. Each file’s reading condition changes the action and the information passed to planning.',height=.61)
rows=[
 ['Input condition','Reading action','What planning receives'],
 ['Scanned matrix; Q08 difficulty remains illegible','Read the grid and preserve cell links; leave the illegible value unknown.','Twelve question rows, recovered requirements and a specific Q08 finding.'],
 ['Sample PDF with text and a shared-question layout','Recover wording and preserve which questions share the material.','Examples of form/style, without adding binding counts or topics.'],
 ['Relevant Chemistry passages are recoverable','Read the selected passages and retain their page references.','Supporting subject material traceable to its source.']]
for sh in s.shapes:
 if sh.has_table:
  for row,vals in zip(sh.table.rows,rows):
   for c,t in zip(row.cells,vals):
    rr=next(r for pp in c.text_frame.paragraphs for r in pp.runs);sz=rr.font.size;bold=rr.font.bold;col=rr.font.color.rgb;c.text=t
    for pp in c.text_frame.paragraphs:
     pp.space_after=Pt(0);pp.line_spacing=1.0
     for r in pp.runs:r.font.name='Calibri';r.font.size=sz;r.font.bold=bold;r.font.color.rgb=col
change(s,'PLAN: PROVISIONAL ESTIMATE','PLAN: COMPLIANCE UNRESOLVED')
change(s,'Medium from the overall request; not from the matrix.','An overall “medium” request does not determine Q08’s level.')
change(s,'A proposed plan value is not a recovered source value. Keep both the origin and the unresolved finding.',
 'Report “Q08 matrix compliance unresolved,” even if every draft-plan field has a value.')
s=mark(find('Evaluating the Input Processor'))
change(s,'The route makes testable predictions. Compare it with the one-model shortcut on the same files, checking faithful information before time and cost.',
 'This is the evaluation plan. Compare both routes on the same new files; measure information preservation before claiming a time or cost benefit.',height=.61)
for sh in s.shapes:
 if sh.has_table:
  replacements={
   'Candidate and status fidelity':'Honest plan and reading status',
   'Source unknowns, plan estimates, findings and outer missing-field checks stay distinct.':'Keep unread source values, plan suggestions, findings and checks for required plan fields distinct.',
   'A ready-shaped plan is treated as proof of complete source reading.':'A filled-in draft plan is treated as proof of complete reading or matrix compliance.',
   'Human-checked fields recovered by text/table/scan/visual condition; omissions reported.':'Human-checked fields by reading condition. Q08: correctly reporting “unread” preserves the gap.',
   'A missed or blurred value is reported as read and certain.':'A guessed Q08 level is labelled as recovered from the blurred matrix cell.'}
  for row in sh.table.rows:
   for c in row.cells:
    if c.text in replacements:
     t=replacements[c.text];rr=next(r for pp in c.text_frame.paragraphs for r in pp.runs);sz=rr.font.size;bold=rr.font.bold;col=rr.font.color.rgb;c.text=t
     for pp in c.text_frame.paragraphs:
      pp.space_after=Pt(0);pp.line_spacing=1.0
      for r in pp.runs:r.font.name='Calibri';r.font.size=sz;r.font.bold=bold;r.font.color.rgb=col
change(s,'Use held-out files, include failures, and report results separately for document role and reading condition.',
 'Use files not used to design the route, include failures, and separate results by purpose and reading condition.')
# Replace only our unchanged notes, keeping collaborators' notes if they differ from R03.
notes={
'I-00':'The subproblem is to recover teacher intent, document purposes, content and limits. These are logical responsibilities in the input/planning black box, not separate application APIs. A draft plan may be made from usable teacher scope while retaining findings; do not interpret this as complete source reading.',
'I-01':'The all-files-to-one-model route is a considered baseline. A strong prompt can preserve document roles; the design does not assume every single model must mix them. We chose routing for explicit control of recovery methods, limits and traceability. The author explicitly rejects this as the final input strategy. A measured accuracy/cost advantage requires matched files, instructions and evaluation; it is not established by the historical matrix/vision/indexing observations alone.',
'I-02':'Pattern statements: teachers often use matrices to constrain exams, sample papers to illustrate form, and references to supply knowledge. Across these purposes, we repeatedly encounter directly recoverable text/structure and content requiring layout or visual interpretation. The teacher designation and read content inform provisional roles; a mixed document can contain several kinds of material. Text recognition (OCR) is one tool for images. Reading effort is constrained by pages, retries and cost, not an assurance that visual reading always succeeds.',
'I-03':'Historical development of the input/planning subsystem copied intact into ASTRA. dd331c58d, SH12-MATRIX-FIDELITY-20261114.md:3–5,22–27: the revised offline replay preserved forty addressed answer units and outcomes, with no provider calls. These are question/statement units, not forty whole questions. The older eight application items and forty addressed units must not be advertised as a same-denominator accuracy multiplier. 32447b02f, INTAKE-WORK-QUEUE-20261115.md:61–82: the November16 observation returned ten image results in four batches, four remained partial and scope resolution timed out. 3907f8fce, BOOK-INTAKE-20261116.md:64–80,90–96:199 pages were locally indexed, but semantic scope remained unresolved;29b0ff498 records the later smaller-input policy. f1e86571c keeps intake gaps as flags while planning may continue from teacher scope. These are source-bound module observations, not a controlled comparison of reader architectures or a new live ASTRA run.',
'I-04':'The algorithm first identifies document purpose and requested content, inventories identities and limits, inspects recoverability, chooses a suitable reader, and preserves role-specific content with source/page references and reading findings. Anything still unread stays unknown; unresolved scope is not permission to substitute other material. f1e86571c made intake findings nonblocking flags in the inherited planner. The standalone wrapper at7c01e06:src/astra_mas/runtime.py:73–96 blocks missing cell topics/requirements. Candidate readiness and filled fields do not certify complete source reading; there is no verified universal stop for every unread optional reference. The conceptual route does not introduce a new teacher approval gate.',
'I-05':'This is a constructed Chemistry example, extending the author’s original organic-chemistry request. The illustrative matrix has twelve question rows; this is not an assertion about an official exam format or captured API response. Q08 difficulty remains unread. An overall medium-difficulty exam may contain mixed item levels; it does not establish Q08’s required level. A planner can offer a provisional suggestion but must not label it recovered from the matrix. Keep Q08 matrix compliance unresolved even if every candidate field is filled. The inherited planner may form a candidate with findings; its separate structural readiness rule does not certify this unread requirement. The table demonstrates reading condition -> recovery action -> the information retained for planning.',
'I-06':'This is a proposed matched-input evaluation, not measured superiority. Use documents not used for designing the route and human-checked expected fields, including role mixtures, native tables, scans, formulas, partial images and contradictory requirements. Score recovery and role fidelity, explicit reading gaps, provenance of plan suggestions and required-field status separately. For Q08, correctly reporting unread preserves the gap; a guessed value labelled as recovered fails even if cheaper. Only compare model calls, tokens, time and cost after minimum information fidelity; retain failed and partial attempts in the denominator.'}
basebycode={code:x for x in base.slides for code in notes if any(sh.has_text_frame and sh.text==code for sh in x.shapes)}
for s in prs.slides:
 code=next((sh.text for sh in s.shapes if sh.has_text_frame and sh.text in notes),None)
 if code:
  old=basebycode[code].notes_slide.notes_text_frame.text
  if s.notes_slide.notes_text_frame.text!=old:raise RuntimeError('COLLABORATOR_CHANGED_NOTES: '+code)
  s.notes_slide.notes_text_frame.text=notes[code]
# Add the purpose boundary to the original abstraction's existing notes.
s=find('From Patterns to Abstraction');s.notes_slide.notes_text_frame.text+='\n\nR04 clarification: the blueprint abstraction may ignore decoration, but must retain layout relationships carrying meaning (tables, figures, shared passages and question groups) during reading or solving.'
out=ROOT/'R04-pending.pptx';prs.save(out);check=Presentation(out)
for s in check.slides:
 if s.slide_id not in changed:assert norm(s)==all_before[s.slide_id],('Unintended body change',s.slide_id)
for s in check.slides:
 if s.slide_id in changed:
  for sh in s.shapes:assert sh.left>=0 and sh.top>=0 and sh.left+sh.width<=check.slide_width+10 and sh.top+sh.height<=check.slide_height+10
for sl in check.slides:
 if any(sh.has_text_frame and sh.text in notes for sh in sl.shapes):assert len(sl.notes_slide.notes_text_frame.text)>200
pages=[i+1 for i,s in enumerate(check.slides) if s.slide_id in changed]
(ROOT/'R04-publish-guard.json').write_text(json.dumps({'expected_remote_sha256':expected,'pending_sha256':sha256(out.read_bytes()).hexdigest(),'revision':'R04','slides':len(check.slides),'affected_pages':pages},indent=2)+'\n')
visible=[]
for i,s in enumerate(check.slides,1):
 if i<=15:visible+=['# Slide '+str(i)]+[sh.text for sh in s.shapes if sh.has_text_frame and sh.text]+['TABLE\n'+'\n'.join(' | '.join(c.text for c in row.cells) for row in sh.table.rows) for sh in s.shapes if sh.has_table]
(ROOT/'R04-visible-first14.md').write_text('\n\n'.join(visible)+'\n')
print('R04_READY',len(check.slides),'AFFECTED',pages,'UNTTOUCHED',len(check.slides)-len(changed),'NOTES_PER_SLIDE_VERIFIED')
