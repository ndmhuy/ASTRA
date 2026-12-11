from pathlib import Path
from copy import deepcopy
from hashlib import sha256
from lxml import etree
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE,MSO_CONNECTOR
from pptx.oxml.xmlchemy import OxmlElement
INK='17243B';ACC='A8123C';PALE='FBE6EC';GRAY='536176';BORDER='CCD5E0';LIGHT='F4F7FA'
prs=None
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
