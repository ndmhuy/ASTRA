from pathlib import Path
from copy import deepcopy
from hashlib import sha256
import json
from lxml import etree
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE,MSO_CONNECTOR
from pptx.oxml.xmlchemy import OxmlElement
ROOT=Path('/Users/huynguyen/Lecturing_Source/docs/slides/ASTRA-CT-working')
REMOTE=Path('/Users/huynguyen/Library/CloudStorage/GoogleDrive-ngdmhuy@gmail.com/My Drive/ASTRA-CT-final/ASTRA-CT-Working-EN.pptx')
base=REMOTE.read_bytes();expected=sha256(base).hexdigest();(ROOT/'snapshots/R02-before.pptx').write_bytes(base)
prs=Presentation(ROOT/'snapshots/R02-before.pptx');orig=Presentation(ROOT/'R01-pending.pptx')
INK='17243B';ACC='A8123C';PALE='FBE6EC';GRAY='536176';BORDER='CCD5E0';LIGHT='F4F7FA'

def shash(s):return sha256(etree.tostring(s._element,method='c14n',exclusive=True)).hexdigest()
def find(title):
 xs=[s for s in prs.slides if any(sh.has_text_frame and sh.text==title for sh in s.shapes)]
 if len(xs)!=1:raise RuntimeError('Missing/ambiguous slide anchor: '+title)
 return xs[0]
def exact(s,t):
 xs=[x for x in s.shapes if x.has_text_frame and x.text==t]
 if len(xs)!=1:raise RuntimeError('Missing/changed text anchor: '+t)
 return xs[0]
def replace(sh,t):
 tf=sh.text_frame;f=next(r for p in tf.paragraphs for r in p.runs);rp=deepcopy(f._r.rPr);pp=deepcopy(tf.paragraphs[0]._p.pPr)
 tf.clear()
 for i,line in enumerate(t.split('\n')):
  p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
  if pp is not None:
   if p._p.pPr is not None:p._p.remove(p._p.pPr)
   p._p.insert(0,deepcopy(pp))
  r=p.add_run();r.text=line
  if rp is not None:r._r.insert(0,deepcopy(rp))
def txt(s,x,y,w,h,t,sz=17.25,bold=False,color=INK,font='Calibri',align=None):
 sh=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=sh.text_frame;tf.word_wrap=True
 tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
 for i,line in enumerate(t.split('\n')):
  p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.space_after=Pt(0);p.line_spacing=1.04
  if align is not None:p.alignment=align
  r=p.add_run();r.text=line;r.font.name=font;r.font.size=Pt(sz);r.font.bold=bold;r.font.color.rgb=RGBColor.from_string(color)
 return sh
def rect(s,x,y,w,h,fill=LIGHT,line=BORDER):
 sh=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h));sh.fill.solid();sh.fill.fore_color.rgb=RGBColor.from_string(fill);sh.line.color.rgb=RGBColor.from_string(line);sh.line.width=Pt(.75);return sh
def arrow(s,x1,y1,x2,y2,dash=False,color=GRAY):
 sh=s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(x1),Inches(y1),Inches(x2),Inches(y2));sh.line.color.rgb=RGBColor.from_string(color);sh.line.width=Pt(1.4)
 ln=sh._element.spPr.get_or_add_ln()
 if dash:
  e=OxmlElement('a:prstDash');e.set('val','dash');ln.append(e)
 e=OxmlElement('a:tailEnd');e.set('type','triangle');e.set('w','sm');e.set('len','sm');ln.append(e)
 return sh
def clearbody(s):
 for sh in list(s.shapes):
  if sh.top>=Inches(1.65) and sh.top+sh.height<=Inches(6.85):sh._element.getparent().remove(sh._element)
def desc(s,old,new):
 sh=exact(s,old);replace(sh,new);sh.height=Inches(.61);sh.text_frame.word_wrap=True
def cloneframe(template):
 s=prs.slides.add_slide(template.slide_layout)
 for sh in list(s.shapes):sh._element.getparent().remove(sh._element)
 for sh in template.shapes:s.shapes._spTree.insert_element_before(deepcopy(sh._element),'p:extLst')
 if template._element.cSld.bg is not None:s._element.cSld.insert(0,deepcopy(template._element.cSld.bg))
 clearbody(s);return s

ab=find('From Patterns to Abstraction');exact(ab,'E = Φ(T, K; θ)')
dc=find('Decomposing the Exam Generation Problem')
baseline_dc=next(s for s in orig.slides if any(sh.has_text_frame and sh.text=='Decomposing the Exam Generation Problem' for sh in s.shapes))
if shash(dc)!=shash(baseline_dc):raise RuntimeError('DECOMPOSITION_CHANGED_BY_COLLABORATOR: merge required; no publish')
unchanged={s.slide_id:shash(s) for s in prs.slides if s.slide_id!=dc.slide_id}
# W1 continues the existing abstraction without reselecting the user's patterns.
w1=cloneframe(ab)
replace(exact(w1,'From Patterns to Abstraction'),'From Exam Abstraction to a Workflow')
replace(exact(w1,'03   ABSTRACTION'),'04   ALGORITHMIC DESIGN')
desc(w1,'The blueprint turns recurring features into configurable rules for a class of exam requests.',
     'The abstraction defines what an exam package contains. We now arrange the work needed to turn teacher inputs and application knowledge into that package.')
replace(exact(w1,'4'),'W1')
xs=[.6,3.73,6.86,9.99];ww=2.73
cards=[('Teacher input','Request, matrix and\noptional references'),('Process input','Usable requirements,\nsource content and findings'),('Create exam','Plan what to test,\nthen draft and check'),('Return package','Paper, teacher key,\nexplanations and findings')]
for x,(title,body) in zip(xs,cards):
 rect(w1,x,2.34,ww,1.8,PALE,'E9BDC9');txt(w1,x+.17,2.52,ww-.34,.62,title,20.25,True,ACC,'Cambria');txt(w1,x+.17,3.22,ww-.34,.85,body,17.25)
for i in range(3):arrow(w1,xs[i]+ww,3.2,xs[i+1],3.2)
rect(w1,.6,4.77,6.0,.85,LIGHT);txt(w1,.78,4.9,5.64,.25,'APPLICATION INPUTS',12,True,ACC)
txt(w1,.78,5.2,5.64,.3,'Relevant knowledge, profiles, curriculum metadata and rules',15.75)
arrow(w1,5.3,4.77,5.3,4.25,True);arrow(w1,6.3,4.77,8.22,4.25,True)
txt(w1,7.0,4.86,5.52,.75,'Application data supports input interpretation and exam creation; teachers do not have to supply everything.',16.5)
rect(w1,.6,6.29,12.12,.45,PALE,'E9BDC9');txt(w1,.79,6.35,11.75,.32,'The order is now clear. Each box still hides a different problem that we must solve.',15)
w1.notes_slide.notes_text_frame.text=Path('docs/slides/ASTRA-CT-input-development/workflow-decomposition-en.md').read_text().split('## W2')[0]
# Expand the original decomposition in place, keeping its slide identity.
clearbody(dc);replace(exact(dc,'Decomposing the Exam Generation Problem'),'Decomposing the Exam Workflow')
desc(dc,'The mapping becomes three connected responsibilities.',
     'Reading files does not decide what to test, and a plan is not a verified exam. We separate these jobs, with a shared exam model and support for the teacher throughout.')
rect(dc,.6,1.98,12.12,3.53,'FAFBFD',BORDER)
txt(dc,.8,2.11,5.0,.35,'5. Product Wrapper',20.25,True,ACC,'Cambria')
txt(dc,5.35,2.16,7.12,.27,'Workspace, assistant, progress, saved work and teacher decisions',14.25)
positions=[(.8,1.8),(2.9,2.15),(5.35,2.25),(7.9,2.3),(10.5,2.0)]
for x,w,title in [(.8,1.8,'TEACHER INPUT'),(2.9,2.15,'PROCESS INPUT'),(5.35,4.85,'CREATE EXAM'),(10.5,2.0,'RETURN PACKAGE')]:txt(dc,x,2.67,w,.24,title,11.25,True,GRAY)
items=[('Teacher interaction','Capture the request\nand supplied files'),('2. Input\nProcessing','Recover requirements,\nsource content and gaps'),('3. Plan + Retrieve','Decide question coverage\nand select evidence'),('4. Generate + Verify','Draft questions, keys\nand explanations; check'),('Teacher review','Inspect, revise,\napprove and export')]
for (x,w),(title,body) in zip(positions,items):
 rect(dc,x,3.03,w,1.55,PALE,'E9BDC9');txt(dc,x+.12,3.18,w-.24,.56,title,16.5,True,ACC,'Cambria');txt(dc,x+.12,3.8,w-.24,.70,body,14.25)
for i in range(4):arrow(dc,positions[i][0]+positions[i][1],3.83,positions[i+1][0],3.83)
txt(dc,.82,4.95,11.65,.35,'The Wrapper supports teachers before, during and after generation; revision returns work to the affected core.',15.75)
rect(dc,.6,5.73,12.12,.62,LIGHT,BORDER)
txt(dc,.8,5.83,4.15,.34,'1. Exam Modeling — shared contract',17.25,True,INK,'Cambria')
txt(dc,5.1,5.82,7.38,.43,'Requirements, question/group IDs, sources, key links and review/version state',15)
txt(dc,.79,6.51,11.75,.31,'One workflow, five responsibilities—not five sequential runtime steps.',15,True,ACC)
dc.notes_slide.notes_text_frame.text=Path('docs/slides/ASTRA-CT-input-development/workflow-decomposition-en.md').read_text().split('## W2',1)[1].split('## W3',1)[0]
# Insert W1 after the original abstraction; W2 is the original decomposition, expanded in place.
lst=prs.slides._sldIdLst;node=lst[-1];lst.remove(node);index=next(i for i,s in enumerate(prs.slides) if s.slide_id==ab.slide_id);lst.insert(index+1,node)
out=ROOT/'R02-pending.pptx';prs.save(out);check=Presentation(out)
for s in check.slides:
 if s.slide_id in unchanged:assert shash(s)==unchanged[s.slide_id],('Unintended slide change',s.slide_id)
changed_ids={w1.slide_id,dc.slide_id};pages=[i+1 for i,s in enumerate(check.slides) if s.slide_id in changed_ids]
for s in check.slides:
 if s.slide_id in changed_ids:
  for sh in s.shapes:assert sh.left>=0 and sh.top>=0 and sh.left+sh.width<=check.slide_width+10 and sh.top+sh.height<=check.slide_height+10
(ROOT/'R02-publish-guard.json').write_text(json.dumps({'expected_remote_sha256':expected,'pending_sha256':sha256(out.read_bytes()).hexdigest(),'revision':'R02','slides':len(check.slides),'affected_pages':pages,'untouched_slide_count':len(unchanged)},indent=2)+'\n')
print('R02_READY',len(check.slides),'AFFECTED_PAGES',pages,'UNTOUCHED_SLIDES_VERIFIED',len(unchanged))
