from pathlib import Path
from copy import deepcopy
from hashlib import sha256
import shutil,json
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR

ROOT=Path('/Users/huynguyen/Lecturing_Source/docs/slides/ASTRA-CT-working')
REMOTE=Path('/Users/huynguyen/Library/CloudStorage/GoogleDrive-ngdmhuy@gmail.com/My Drive/ASTRA-CT-final/ASTRA-CT-Working-EN.pptx')
base=REMOTE.read_bytes(); expected=sha256(base).hexdigest()
(ROOT/'snapshots').mkdir(exist_ok=True)
(ROOT/'snapshots/R01-before.pptx').write_bytes(base)
prs=Presentation(ROOT/'snapshots/R01-before.pptx')

def exact(slide,text):
    xs=[s for s in slide.shapes if s.has_text_frame and s.text==text]
    if len(xs)!=1:raise RuntimeError('Expected one text anchor: '+text)
    return xs[0]

def replace(shape,text):
    tf=shape.text_frame
    sample=next((r for p in tf.paragraphs for r in p.runs),None)
    rp=deepcopy(sample._r.rPr) if sample is not None and sample._r.rPr is not None else None
    pp=deepcopy(tf.paragraphs[0]._p.pPr) if tf.paragraphs[0]._p.pPr is not None else None
    tf.clear()
    for i,line in enumerate(text.split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        if pp is not None:
            old=p._p.pPr
            if old is not None:p._p.remove(old)
            p._p.insert(0,deepcopy(pp))
        r=p.add_run();r.text=line
        if rp is not None:r._r.insert(0,deepcopy(rp))

formal=next(s for s in prs.slides if any(sh.has_text_frame and sh.text=='Formal Problem Definition' for sh in s.shapes))
old_desc='Given the teacher’s request and relevant knowledge, find an exam package ready for teacher review.'
old_app='Relevant curriculum and exam materials\nfrom the application database'
# Fail closed on collaborator edits to the exact spans this revision changes.
exact(formal,old_desc);exact(formal,old_app)
if any(any(sh.has_text_frame and sh.text=="The Teacher's Exam-Writing Problem" for sh in s.shapes) for s in prs.slides):
    raise RuntimeError('R01 already present; do not duplicate')
new=prs.slides.add_slide(formal.slide_layout)
for sh in list(new.shapes):sh._element.getparent().remove(sh._element)
for sh in formal.shapes:new.shapes._spTree.insert_element_before(deepcopy(sh._element),'p:extLst')
if formal._element.cSld.bg is not None:new._element.cSld.insert(0,deepcopy(formal._element.cSld.bg))
for sh in list(new.shapes):
    if sh.top>=Inches(1.65) and sh.top+sh.height<=Inches(6.85):sh._element.getparent().remove(sh._element)
replace(exact(new,'Formal Problem Definition'),"The Teacher's Exam-Writing Problem")
replace(exact(new,old_desc),'Before defining fields or algorithms, we explain what the teacher needs ASTRA to do.')
replace(exact(new,'2'),'A.I')
try:
    color=exact(formal,'Teacher request').text_frame.paragraphs[0].runs[0].font.color.rgb
    ink=color if color is not None else RGBColor.from_string('173B48')
except Exception:ink=RGBColor.from_string('173B48')

def text(x,y,w,h,content,size=20,bold=False,font='Calibri'):
    sh=new.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=sh.text_frame
    tf.word_wrap=True;tf.margin_left=0;tf.margin_right=0;tf.margin_top=0;tf.margin_bottom=0
    for i,line in enumerate(content.split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.space_after=Pt(6);p.line_spacing=1.04
        r=p.add_run();r.text=line;r.font.name=font;r.font.size=Pt(size);r.font.bold=bold;r.font.color.rgb=ink
    return sh
text(.72,1.88,11.9,2.02,
     'Teachers need exams that match their topic, difficulty and format, but writing and checking them takes time.\n'
     'They provide a request and, when useful, an exam matrix or reference files.\n'
     'ASTRA uses these inputs and its approved knowledge to draft the paper, answers and explanations.\n'
     'The teacher reviews the checks and unresolved items, then decides what to approve.',19)
for x,w in [(.6,5.88),(6.72,6.0)]:
    sh=new.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(4.08),Inches(w),Inches(1.94))
    sh.fill.solid();sh.fill.fore_color.rgb=RGBColor.from_string('F0F5F4');sh.line.color.rgb=RGBColor.from_string('CCDCD8')
text(.82,4.25,5.42,.34,'REQUEST',15,True)
text(.82,4.72,5.42,1.02,'“Create a 22-question THPT Mathematics exam: 90 minutes, medium difficulty.”',20)
text(6.94,4.25,5.53,.34,'RECEIVE',15,True)
text(6.94,4.69,5.53,1.12,'A student paper\nA teacher key with worked solutions\nReview findings for the teacher',18)
text(.79,6.32,11.75,.42,'Next: define what ASTRA is given, what it produces, and what the result must satisfy.',15)
new.notes_slide.notes_text_frame.text=('Working revision R01. Added the requested friendly problem statement before the original formal definition. '
    'Target users are teachers. The request/receive pair explains intended deliverables. The supplied ASTRA interface captures use a prepared demonstration fixture, not a newly measured model run. '
    'Original Group1 slide numbers remain source references during this working revision.')
lst=prs.slides._sldIdLst; node=lst[-1];lst.remove(node);lst.insert(1,node)
replace(exact(formal,old_desc),'Given teacher inputs, application knowledge and exam constraints, produce a package for teacher review.')
replace(exact(formal,old_app),'Approved corpus and preprocessed\npassages, profiles and templates')
output=ROOT/'R01-pending.pptx';prs.save(output)
check=Presentation(output);assert len(check.slides)==24
assert any(sh.has_text_frame and sh.text=="The Teacher's Exam-Writing Problem" for sh in check.slides[1].shapes)
assert all(sh.left>=0 and sh.top>=0 and sh.left+sh.width<=prs.slide_width+10 and sh.top+sh.height<=prs.slide_height+10 for sh in check.slides[1].shapes)
(ROOT/'R01-publish-guard.json').write_text(json.dumps({'expected_remote_sha256':expected,'pending_sha256':sha256(output.read_bytes()).hexdigest(),'revision':'R01','slides':24},indent=2)+'\n')
print('R01_READY',len(check.slides),'slides','BASE_HASH',expected)
