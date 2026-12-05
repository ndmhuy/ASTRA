from pathlib import Path
from io import BytesIO
from copy import deepcopy
from hashlib import sha256
import json,sys,posixpath
from lxml import etree
from pptx import Presentation
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from pptx.util import Inches
ROOT=Path('docs/slides/ASTRA-CT-working')
TEMPLATE=Path('/Users/huynguyen/Downloads/astra-ct-template.pptx')
RNS='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
def compose(manifest,out):
 dst=Presentation(TEMPLATE)
 for item in list(dst.slides._sldIdLst):dst.part.drop_rel(item.rId);dst.slides._sldIdLst.remove(item)
 layouts={l.name:l for m in dst.slide_masters for l in m.slide_layouts};trace=[];counter=0
 print('LAYOUTS',list(layouts))
 for section,entry in enumerate(manifest,1):
  path=Path(entry['file']);src=Presentation(path);memo={}
  def clonepart(old):
   nonlocal counter
   key=id(old)
   if key in memo:return memo[key]
   counter+=1;oldpath=str(old.partname);folder=posixpath.dirname(oldpath);ext=Path(oldpath).suffix
   newname=folder+'/astraCore'+str(counter)+ext
   new=Part(PackURI(newname),old.content_type,dst.part.package,old.blob);memo[key]=new;ids={}
   for rel in old.rels.values():
    ids[rel.rId]=new.relate_to(rel.target_ref,rel.reltype,True) if rel.is_external else new.relate_to(clonepart(rel.target_part),rel.reltype)
   if ids and ('xml' in old.content_type or ext in ['.xml','.vml']):
    try:
     er=etree.fromstring(old.blob)
     for e in er.iter():
      for k,v in list(e.attrib.items()):
       if k.startswith('{'+RNS+'}') and v in ids:e.set(k,ids[v])
     new._blob=etree.tostring(er,encoding='UTF-8',xml_declaration=True,standalone=True)
    except etree.XMLSyntaxError:pass
   return new
  for index in entry.get('slides',list(range(1,len(src.slides)+1))):
   source=src.slides[index-1];lname=source.slide_layout.name
   target=dst.slides.add_slide(layouts.get(lname,layouts.get('Blank',next(iter(layouts.values())))))
   for sh in list(target.shapes):sh._element.getparent().remove(sh._element)
   ridmap={}
   for rel in source.part.rels.values():
    if rel.reltype.endswith(('/slideLayout','/notesSlide')):continue
    if rel.is_external:ridmap[rel.rId]=target.part.relate_to(rel.target_ref,rel.reltype,True)
    elif rel.reltype.endswith('/image'):
     _,rid=target.part.get_or_add_image_part(BytesIO(rel.target_part.blob));ridmap[rel.rId]=rid
    else:ridmap[rel.rId]=target.part.relate_to(clonepart(rel.target_part),rel.reltype)
   for shape in source.shapes:
    e=deepcopy(shape._element)
    for n in e.iter():
     for k,v in list(n.attrib.items()):
      if k.startswith('{'+RNS+'}') and v in ridmap:n.set(k,ridmap[v])
    target.shapes._spTree.insert_element_before(e,'p:extLst')
   if source._element.cSld.bg is not None:
    old=target._element.cSld.bg
    if old is not None:target._element.cSld.remove(old)
    target._element.cSld.insert(0,deepcopy(source._element.cSld.bg))
   target.notes_slide.notes_text_frame.text=source.notes_slide.notes_text_frame.text if source.has_notes_slide else ''
   page=len(dst.slides)
   for sh in target.shapes:
    if sh.has_text_frame and sh.left>Inches(11.8) and sh.top>Inches(6.85) and len(sh.text)<9:sh.text=str(page)
   trace.append({'page':page,'source':str(path),'source_slide':index,'source_sha256':sha256(path.read_bytes()).hexdigest(),'title':next((sh.text for sh in target.shapes if sh.has_text_frame and sh.text.strip()),'')})
 dst.save(out);read=Presentation(out);assert len(read.slides)==len(trace)
 Path(out).with_suffix('.trace.json').write_text(json.dumps(trace,indent=2,ensure_ascii=False)+'\n')
 print('NATIVE_COMPOSED',len(read.slides),sha256(Path(out).read_bytes()).hexdigest())
if __name__=='__main__':compose(json.loads(Path(sys.argv[1]).read_text()),sys.argv[2])
