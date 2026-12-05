from pathlib import Path
from hashlib import sha256
import json
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR,PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import native_helpers as H
ROOT=Path('/Users/huynguyen/Lecturing_Source/docs/slides/ASTRA-CT-working')
SRC=Path('/Users/huynguyen/Lecturing_Source/docs/slides/ASTRA-CT-input-development')
REMOTE=Path('/Users/huynguyen/Library/CloudStorage/GoogleDrive-ngdmhuy@gmail.com/My Drive/ASTRA-CT-final/ASTRA-CT-Working-EN.pptx')
raw=REMOTE.read_bytes();expected=sha256(raw).hexdigest();(ROOT/'snapshots/R03-before.pptx').write_bytes(raw)
prs=Presentation(ROOT/'snapshots/R03-before.pptx');H.prs=prs
ab=H.find('From Patterns to Abstraction');anchor=H.find('Decomposing the Exam Workflow')
if any(any(sh.has_text_frame and sh.text=='Input Processing: From Files to Evidence' for sh in s.shapes) for s in prs.slides):raise RuntimeError('Input section already exists; merge rather than duplicate')
unchanged={s.slide_id:H.shash(s) for s in prs.slides}
inputnotes=(SRC/'input-processing-en.md').read_text();workflownotes=(SRC/'workflow-decomposition-en.md').read_text();histnotes=(SRC/'deck-safe-history-summary.md').read_text()
new=[]

def frame(title,description,code,badge):
 s=H.cloneframe(ab);H.replace(H.exact(s,'From Patterns to Abstraction'),title)
 H.replace(H.exact(s,'03   ABSTRACTION'),badge)
 H.desc(s,'The blueprint turns recurring features into configurable rules for a class of exam requests.',description)
 H.replace(H.exact(s,'4'),code)
 s.notes_slide.notes_text_frame.text='Working section '+code+'. '+title+'\n\n'+inputnotes
 new.append(s);return s

def take(s,t):H.rect(s,.6,6.3,12.12,.44,H.PALE,'E9BDC9');H.txt(s,.79,6.35,11.75,.33,t,15)
def table(s,headers,rows,widths,y,row_h,sz=15.75):
 shape=s.shapes.add_table(len(rows)+1,len(headers),Inches(.6),Inches(y),Inches(sum(widths)),Inches(.4+sum(row_h))).table
 for c,w in zip(shape.columns,widths):c.width=Inches(w)
 shape.rows[0].height=Inches(.4)
 for i,h in enumerate(row_h,1):shape.rows[i].height=Inches(h)
 for i,row in enumerate([headers]+rows):
  for j,val in enumerate(row):
   c=shape.cell(i,j);c.margin_left=c.margin_right=Inches(.10);c.margin_top=c.margin_bottom=Inches(.06);c.vertical_anchor=MSO_ANCHOR.TOP
   c.fill.solid();c.fill.fore_color.rgb=RGBColor.from_string(H.INK if i==0 else ('F9EDF1' if i%2 else 'FFFFFF'))
   c.text=str(val);c.text_frame.word_wrap=True
   for p in c.text_frame.paragraphs:
    p.space_before=p.space_after=Pt(0);p.line_spacing=1.0
    for r in p.runs:r.font.name='Calibri';r.font.size=Pt(14.25 if i==0 else sz);r.font.bold=i==0;r.font.color.rgb=RGBColor.from_string('FFFFFF' if i==0 else H.INK)
 return shape

def locator(s):
 xs=[.6,3.73,6.86,9.99]
 for i,(x,t) in enumerate(zip(xs,['Teacher input','2. Process input','Create exam','Return package'])):
  H.rect(s,x,2.04,2.73,.49,H.PALE if i==1 else H.LIGHT,'BD516E' if i==1 else H.BORDER)
  H.txt(s,x+.12,2.15,2.49,.27,t,15.75,i==1,H.ACC if i==1 else H.GRAY)
  if i<3:H.arrow(s,x+2.73,2.29,xs[i+1],2.29)
 H.txt(s,.79,2.74,11.75,.28,'1. Shared ExamModel   |   5. Product Wrapper supports the whole workflow   |   YOU ARE HERE: Input Processing',13.5,False,H.GRAY)

# Shared zoom opener: restate the subproblem once, then develop the rejected alternative.
s=frame('Input Processing: From Files to Evidence','We zoom into Process input: recover what the teacher wants, what each file contributes, and what remains unread or uncertain.','I-00','01   DECOMPOSITION')
locator(s)
for x,w,title,body in [(.6,3.3,'TEACHER INPUT','Request\nExam matrix\nSample paper\nKnowledge references'),(4.38,3.58,'2. INPUT PROCESSING','Interpret the roles\nRecover content and structure\nKeep coverage and findings'),(8.43,4.29,'TO EXAM PLANNING','Structured requirements\nSource-aware content\nRead coverage and findings')]:
 H.rect(s,x,3.48,w,2.03,H.PALE,'E9BDC9');H.txt(s,x+.17,3.65,w-.34,.35,title,16.5,True,H.ACC,'Cambria');H.txt(s,x+.17,4.18,w-.34,1.12,body,17.25)
H.arrow(s,3.9,4.46,4.38,4.46);H.arrow(s,7.96,4.46,8.43,4.46)
H.txt(s,.79,5.79,11.75,.3,'This is a logical handoff inside the adopted input/planning black box, not a claim of separate app calls.',14.25,False,H.GRAY)
take(s,'Planning needs usable information and its limits—not merely the text returned by a file reader.')
s.notes_slide.notes_text_frame.text=workflownotes+'\n\n'+inputnotes.split('## Input slide 1')[0]

s=frame('Why We Reject One LLM for Every Raw File','The obvious shortcut sends the request and every file to one LLM. The documents have different jobs, and their reading cost is uneven.','I-01','INPUT PROCESSING')
for x,w,t in [(.6,5.0,'Prompt + all raw files'),(6.1,2.3,'One LLM'),(8.92,3.8,'One mixed interpretation')]:
 H.rect(s,x,2.04,w,.54,H.LIGHT);H.txt(s,x+.14,2.17,w-.28,.3,t,17.25,True)
H.arrow(s,5.6,2.31,6.1,2.31);H.arrow(s,8.4,2.31,8.92,2.31)
table(s,['Teacher provides','Its job','Risk when roles are mixed'],[
 ['Exam matrix','Counts, topics, difficulty and scoring requirements','Rows can lose which requirement belongs to which question.'],
 ['Sample paper','Examples of wording and question form','Its topics or answers may be mistaken for binding requirements.'],
 ['Reference material','Subject knowledge and supporting context','Irrelevant, incorrect or out-of-scope content can distract the model.']], [2.2,4.05,5.87],2.88,[.82,.82,.82])
H.txt(s,.79,5.94,11.75,.29,'Large files add context and cost; scans, noise and lost structure make omissions harder to diagnose.',15.75)
take(s,'Decision: We do not use “send every raw file to one LLM” as the final input strategy.')

s=frame('Recognizing Input Roles and Reading Complexity','Those failures suggest two classifications: what the document is for, and how its content can be recovered. The same PDF type can serve different roles.','I-02','02   PATTERN RECOGNITION')
table(s,['Document role','Directly recoverable text/structure','Scan, complex layout or visual content'],[
 ['Matrix: requirements','CSV rows retain question addresses and constraints.','A scanned grid may need layout reading; a blurred cell stays unknown.'],
 ['Sample: form and style','Text questions illustrate wording and item types.','Diagrams and shared passages need their relationships preserved.'],
 ['Reference: knowledge','Searchable passages retain source/page locators.','Scanned formulas or figures may need OCR or visual interpretation.']], [2.42,4.82,4.88],2.13,[1.05,1.05,1.05])
H.txt(s,.79,5.83,11.75,.41,'Pattern: Teacher-supplied documents often differ in both the job they serve and the effort needed to recover their content.',15.75)
take(s,'Document role and reading difficulty are separate decisions; extension alone cannot determine the route.')

s=frame('How Input-Core Failures Changed the Design','Tests of the adopted input/planning core exposed different failures. Each prompted a targeted change rather than simply a larger prompt.','I-03','DESIGN ITERATIONS')
table(s,['Development evidence','What it revealed','Resulting design decision'],[
 ['Matrix replay: 40 addressed units retained','A summary count cannot preserve every question’s demand.','Retain row addresses, outcomes and count conflicts.'],
 ['10 image replies; 4 partial; scope resolver timed out','A returned reply is not necessarily a complete read.','Track per-asset coverage; use bounded reading and recovery.'],
 ['199 pages indexed; requested scope still unresolved','An index does not establish the meaning or scope of the task.','Bound admission and select the required source scope.'],
 ['Intake gaps could be flags while planning continued','Candidate planning and source-read completeness are different properties.','Carry findings; check required plan fields separately.']], [3.23,4.43,4.46],2.1,[.81,.81,.81,.81],15)
H.txt(s,.79,5.91,11.75,.24,'Historical development records of the input/planning subsystem adopted intact by ASTRA. Commit details are in the notes.',12.75,False,H.GRAY)
take(s,'More text, more replies or more indexed pages do not by themselves establish a faithful input plan.')
s.notes_slide.notes_text_frame.text=inputnotes+'\n\n'+histnotes

s=frame('Routing Each File to a Suitable Reading Path','We derive a route from the two axes: preserve readable structure, use bounded interpretation where needed, and carry source identity and findings forward.','I-04','04   ALGORITHMIC DESIGN')
H.rect(s,.6,2.28,2.4,1.28,H.PALE,'E9BDC9');H.txt(s,.76,2.42,2.08,.56,'Inventory +\nrole hints',17.25,True,H.ACC,'Cambria');H.txt(s,.76,3.06,2.08,.41,'Identity, purpose,\nsize/page limits',14.25)
d=s.shapes.add_shape(MSO_SHAPE.DIAMOND,Inches(3.5),Inches(2.22),Inches(2.2),Inches(1.38));d.fill.solid();d.fill.fore_color.rgb=RGBColor.from_string('FFFFFF');d.line.color.rgb=RGBColor.from_string(H.ACC)
H.txt(s,3.91,2.64,1.38,.63,'Directly\nrecoverable?',15.75,True,H.INK,align=PP_ALIGN.CENTER)
H.rect(s,6.43,1.99,2.68,.88,H.LIGHT);H.txt(s,6.57,2.17,2.4,.53,'Native text /\nstructured-table reader',16.5,True)
H.rect(s,6.43,3.37,2.68,.91,H.LIGHT);H.txt(s,6.57,3.53,2.4,.58,'OCR/layout +\nbounded visual reading',16.5,True)
H.rect(s,9.62,2.39,3.1,1.38,H.PALE,'E9BDC9');H.txt(s,9.79,2.53,2.76,.34,'Extract by role',18.75,True,H.ACC,'Cambria');H.txt(s,9.79,3.03,2.76,.6,'Constraints, examples\nand knowledge\nwith source locators',15.75)
H.arrow(s,3.0,2.92,3.5,2.92);H.arrow(s,5.7,2.92,6.43,2.43);H.arrow(s,5.7,2.92,6.43,3.82)
H.txt(s,5.82,2.27,.5,.21,'Yes',11.25,False,H.GRAY);H.txt(s,5.72,3.61,.66,.39,'No /\npartial',11.25,False,H.GRAY)
H.arrow(s,9.11,2.43,9.62,2.95);H.arrow(s,9.11,3.82,9.62,3.14);H.arrow(s,11.17,3.77,11.17,4.8)
H.rect(s,.6,4.8,12.12,.83,H.LIGHT);H.txt(s,.8,4.93,11.72,.32,'Evidence packet for planning',18.75,True,H.INK,'Cambria');H.txt(s,.8,5.31,11.72,.25,'Role, addressed requirements, source/page IDs, recovered content, reading coverage and unresolved findings',14.25)
H.txt(s,.79,5.88,11.75,.31,'Planning may build a candidate from this packet; unknown source values and any later estimates stay distinct.',15.75)
take(s,'Plan readiness and source-read completeness are different checks; findings remain attached.')

s=frame('What the Routed Reader Should Return','Apply the route to the Chemistry example: the matrix constrains the paper, the sample illustrates form, and the reference supplies knowledge.','I-05','WORKED EXAMPLE')
H.txt(s,.79,2.02,11.75,.61,'Illustrative request: “Create a medium-difficulty Chemistry exam on organic chemistry. Follow the matrix and use the sample for style.”',17.25)
table(s,['Input','Recovered information','Role in the candidate plan'],[
 ['Scanned matrix','12 example items; Q08 difficulty cannot be read.','Addressed requirements with an unread-cell finding.'],
 ['Sample-paper PDF','Multiple-choice wording and a shared-question layout.','Examples of form and style; not new binding counts.'],
 ['Reference chapter','Relevant organic-chemistry passages with page IDs.','Knowledge evidence with source locators.']], [2.5,4.91,4.71],2.89,[.68,.68,.68],15)
H.txt(s,.79,5.39,11.75,.2,'CONCEPTUAL SOURCE AND CANDIDATE VALUES — NOT A CAPTURED APP RESPONSE',11.25,True,H.GRAY)
for x,title,body in [(.6,'SOURCE: UNKNOWN','Q08 difficulty cannot be read from the matrix.'),(6.78,'PLAN: PROVISIONAL ESTIMATE','Medium from the overall request; not from the matrix.')]:
 H.rect(s,x,5.65,5.94,.58,H.LIGHT);H.txt(s,x+.15,5.73,5.64,.24,title,15.75,True,H.ACC);H.txt(s,x+.15,6.01,5.64,.2,body,12.75)
take(s,'A proposed plan value is not a recovered source value. Keep both the origin and the unresolved finding.')
s.notes_slide.notes_text_frame.text=inputnotes+'\n\nPresentation example clarification: The illustrative request explicitly includes medium difficulty, so an illustrative planner estimate can cite that overall teacher request. This does not recover or settle the unread Q08 matrix requirement. The example is conceptual, not actual API field names or a recorded run.'

s=frame('Evaluating the Input Processor','The route makes testable predictions. Compare it with the one-model shortcut on the same files, checking faithful information before time and cost.','I-06','EVALUATION')
table(s,['Check','What to measure','What would count as a failure'],[
 ['Role fidelity','Requirements, sample features and subject facts stay in their correct roles.','A sample answer or topic becomes an unrequested requirement.'],
 ['Reading fidelity','Human-checked fields recovered by text/table/scan/visual condition; omissions reported.','A missed or blurred value is reported as read and certain.'],
 ['Candidate and status fidelity','Source unknowns, plan estimates, findings and outer missing-field checks stay distinct.','A ready-shaped plan is treated as proof of complete source reading.'],
 ['Efficiency after fidelity','Model calls, tokens, elapsed time and cost on matched inputs.','An apparent saving is achieved by silently dropping required information.']], [2.43,5.02,4.67],2.16,[.85,.85,.85,.85],15)
H.txt(s,.79,6.0,11.75,.22,'Use held-out files, include failures, and report results separately for document role and reading condition.',12.75,False,H.GRAY)
take(s,'A cheaper route wins only after it preserves requirements, source meaning and visible gaps.')
# Place the whole coherent chapter immediately after the revised decomposition.
ids=prs.slides._sldIdLst;nodes=[]
for ss in new:
 node=next(n for n in ids if int(n.id)==ss.slide_id);nodes.append(node)
for node in nodes:ids.remove(node)
ix=next(i for i,s in enumerate(prs.slides) if s.slide_id==anchor.slide_id)+1
for j,node in enumerate(nodes):ids.insert(ix+j,node)
out=ROOT/'R03-pending.pptx';prs.save(out);check=Presentation(out)
for ss in check.slides:
 if ss.slide_id in unchanged:assert H.shash(ss)==unchanged[ss.slide_id],('Unintended change',ss.slide_id)
changed={s.slide_id for s in new};pages=[i+1 for i,s in enumerate(check.slides) if s.slide_id in changed]
for ss in check.slides:
 if ss.slide_id in changed:
  for sh in ss.shapes:assert sh.left>=0 and sh.top>=0 and sh.left+sh.width<=check.slide_width+10 and sh.top+sh.height<=check.slide_height+10,('Bounds',ss.slide_id,sh.shape_id)
  assert 'lecturing' not in ss.notes_slide.notes_text_frame.text.lower()
(ROOT/'R03-publish-guard.json').write_text(json.dumps({'expected_remote_sha256':expected,'pending_sha256':sha256(out.read_bytes()).hexdigest(),'revision':'R03','slides':len(check.slides),'affected_pages':pages,'untouched_slide_count':len(unchanged)},indent=2)+'\n')
visible=[]
for i,ss in enumerate(check.slides,1):
 if i<=14:visible+=['# Slide '+str(i)]+[sh.text for sh in ss.shapes if sh.has_text_frame and sh.text]+['TABLE\n'+'\n'.join(' | '.join(c.text for c in row.cells) for row in sh.table.rows) for sh in ss.shapes if sh.has_table]
(ROOT/'R03-visible-first14.md').write_text('\n\n'.join(visible)+'\n')
print('R03_READY',len(check.slides),'AFFECTED',pages,'UNCHANGED',len(unchanged))
