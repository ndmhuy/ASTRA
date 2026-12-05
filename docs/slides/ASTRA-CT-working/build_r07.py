from pathlib import Path
from hashlib import sha256
from io import BytesIO
from copy import deepcopy
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
import json,sys
ROOT=Path(__file__).resolve().parent;S=ROOT.parent;O=S/'ASTRA-CT-opening-r05'
DRIVE=Path('/Users/huynguyen/Library/CloudStorage/GoogleDrive-ngdmhuy@gmail.com/My Drive/ASTRA-CT-final/ASTRA-CT-Working-EN.pptx')
snap=ROOT/'snapshots/R07';snap.mkdir(parents=True,exist_ok=True)
raw=DRIVE.read_bytes();current=Presentation(BytesIO(raw));(snap/'current-main.pptx').write_bytes(raw);baseline=Presentation(ROOT/'R06-pending.pptx');trace=json.loads((ROOT/'R06-pending.trace.json').read_text())
def texts(sl):
 out=[]
 for sh in sl.shapes:
  if sh.has_text_frame and sh.text.strip():out.append(sh.text)
  if sh.has_table:out.append(repr([[c.text for c in row.cells] for row in sh.table.rows]))
 return out
def title(sl):return next((sh.text for sh in sl.shapes if sh.has_text_frame and sh.text.strip()),'')
basebytitle={title(sl):(sl,row) for sl,row in zip(baseline.slides,trace)}
owned={'patterns-fragment.pptx','input-visual-fragment.pptx','pipeline-fragment.pptx','evaluation-fragment.pptx'}
files={};manifest=[];meta=[];kept=[]
def snapshot(path):
 path=Path(path)
 if str(path) in files:return files[str(path)]
 data=path.read_bytes();Presentation(BytesIO(data));out=snap/(str(len(files)+1)+'-'+path.name);out.write_bytes(data);files[str(path)]=out;return out
model=snapshot(O/'exam-model-fragment.pptx');obs=O/'observation-only-fragment.pptx';obspath=snapshot(obs) if obs.exists() else None
obsn=len(Presentation(obspath).slides) if obspath else 0
for i,sl in enumerate(current.slides,1):
 t=title(sl);old=basebytitle.get(t);source=snap/'current-main.pptx';idx=i;origin={'source':str(source),'source_slide':i,'title':t}
 if old:
  oldslide,row=old;path=Path(row['source']);origin=row
  if path.name in owned and texts(oldslide)==texts(sl):
   fresh=snapshot(path)
   if row['source_slide']<=len(Presentation(fresh).slides):source=fresh;idx=row['source_slide'];origin=row
  elif texts(oldslide)!=texts(sl):kept.append({'title':t,'reason':'current collaborator wording preserved'})
 if old and obspath and obsn>=1 and Path(old[1]['source']).name=='input-visual-fragment.pptx' and old[1]['source_slide']==3:
  source=obspath;idx=1;origin={'kind':'pure input observation','source':str(obspath),'source_slide':1,'title':t}
 # Observation-only insertions precede the separate design/abstraction step.
 if old and obspath and obsn>=2 and Path(old[1]['source']).name=='pipeline-fragment.pptx' and old[1]['source_slide']==4:
  manifest.append({'file':str(obspath),'slides':[2]});meta.append({'kind':'pure committee observation'})
 if old and obspath and obsn>=3 and Path(old[1]['source']).name=='wrapper-fragment.pptx' and old[1]['source_slide']==4:
  manifest.append({'file':str(obspath),'slides':[3]});meta.append({'kind':'pure command observation'})
 manifest.append({'file':str(source),'slides':[idx]});meta.append(origin)
 if old and Path(old[1]['source']).name=='patterns-fragment.pptx' and old[1]['source_slide']==5:
  manifest.append({'file':str(model)});meta.extend([{'kind':'exam model','source_slide':x} for x in range(1,5)])
# Group adjacent entries, retaining slide order.
grouped=[]
for e in manifest:
 if grouped and grouped[-1]['file']==e['file'] and 'slides' in e and 'slides' in grouped[-1]:grouped[-1]['slides'].extend(e['slides'])
 else:grouped.append(e)
(ROOT/'R07-manifest.json').write_text(json.dumps(grouped,indent=2))
sys.path.insert(0,str(ROOT));from compose_native import compose
out=ROOT/'R07-pending.pptx';compose(grouped,out);d=Presentation(out);moved=[]
# Derive original provenance for targeted retags / removal of repeated mini-maps.
def source_identity(row):
 source=row.get('source','');name=Path(source).name
 return name,row.get('source_slide')
for page,(sl,origin) in enumerate(zip(d.slides,meta),1):
 notes=sl.notes_slide.notes_text_frame;name,si=source_identity(origin)
 haslocator=any(sh.has_text_frame and 'Shared ExamModel:' in sh.text and sh.top<Inches(2.9) for sh in sl.shapes)
 newpillar=None
 if name=='planning-fragment.pptx' and si==5:newpillar='PILLAR_ALGO'
 if name=='pipeline-fragment.pptx' and si==4:newpillar='PILLAR_DECOMP'
 if name=='wrapper-fragment.pptx' and si==4:newpillar='PILLAR_ABSTRACT'
 if newpillar:
  layout=next(l for m in d.slide_masters for l in m.slide_layouts if l.name==newpillar)
  old=next(r for r in sl.part.rels.values() if r.reltype.endswith('/slideLayout'))
  if old.target_part!=layout.part:sl.part.drop_rel(old.rId);sl.part.relate_to(layout.part,old.reltype)
 remove=[]
 for sh in list(sl.shapes):
  tx=sh.text if sh.has_text_frame else ''
  if sh.name=='ASTRA level' or (sh.shape_type==1 and getattr(sh,'auto_shape_type',None)==MSO_AUTO_SHAPE_TYPE.OVAL and sh.top>Inches(6.9) and sh.width<Inches(.13)):
   remove.append(sh);continue
  if sh.name=='ASTRA transition':
   if tx.strip():notes.text+='\n\nSpoken transition: '+tx;moved.append({'slide':page,'text':tx,'reason':'spoken transition moved out of crowded frame'})
   remove.append(sh);continue
  if sh.name=='ASTRA connecting description':sh.height=Inches(.55)
  if sh.name=='ASTRA conclusion band':sh.top=Inches(5.99);sh.height=Inches(.74)
  if sh.name=='ASTRA takeaway':
   sh.top=Inches(6.10);sh.height=Inches(.55)
   for p in sh.text_frame.paragraphs:
    for r in p.runs:r.font.size=Pt(18)
  if sh.has_text_frame and sh.top<Inches(.7) and sh.width>Inches(7) and len(tx)>52:
   for p in sh.text_frame.paragraphs:
    for r in p.runs:r.font.size=Pt(28)
  # Remove tiny nonessential provenance captions, retaining numerical-scope qualifications.
  fs=[r.font.size.pt for p in sh.text_frame.paragraphs for r in p.runs if r.font.size] if sh.has_text_frame else []
  essential=any(w in tx.lower() for w in ['reported','suite ','n=','three ','22-question','not measured','end-to-end','post-composer','resumed','not a matched'])
  if fs and max(fs)<=12 and Inches(5.67)<=sh.top<Inches(6.0) and not essential:
   notes.text+='\n\nDetail moved from the slide: '+tx;moved.append({'slide':page,'text':tx,'reason':'tiny detail retained in notes'});remove.append(sh);continue
  if haslocator and name=='pipeline-fragment.pptx' and si and si>1 and Inches(1.94)<=sh.top and sh.top+sh.height<=Inches(2.84):remove.append(sh)
 for sh in remove:
  if sh._element.getparent() is not None:sh._element.getparent().remove(sh._element)
 if haslocator and name=='pipeline-fragment.pptx' and si and si>1:
  for sh in sl.shapes:
   if sh.top>=Inches(2.85) and sh.top+sh.height<=Inches(5.96):sh.top-=Inches(.5)
 notes.text=notes.text.replace('/Users/huynguyen/Lecturing_Source/','adopted-core/').replace('Lecturing','adopted core').replace('LECTURING','ADOPTED_CORE')
d.save(out);check=Presentation(out)
assert len(check.slides)==len(meta)
for sl in check.slides:
 for sh in sl.shapes:
  assert sh.left>=-100 and sh.top>=-100 and sh.left+sh.width<=check.slide_width+100 and sh.top+sh.height<=check.slide_height+100,(title(sl),sh.name,'out of bounds')
vis=[]
for i,sl in enumerate(check.slides,1):
 vis.append('# Slide '+str(i))
 for sh in sl.shapes:
  if sh.has_text_frame and sh.text.strip():vis.append(sh.text)
  if sh.has_table:vis.append('\n'.join(' | '.join(c.text for c in row.cells) for row in sh.table.rows))
  if sh.has_chart:
   ch=sh.chart
   try:vis.append('CHART: '+repr({'categories':[c.label for c in ch.plots[0].categories],'series':[{'name':s.name,'values':list(s.values)} for s in ch.series]}))
   except Exception as e:vis.append('Chart data read: '+str(e))
(ROOT/'R07-visible.md').write_text('\n\n'.join(vis)+'\n')
(ROOT/'R07-cleanup.json').write_text(json.dumps({'moved_to_notes':moved,'preserved_collaborator_edits':kept,'slide_metadata':meta},indent=2,ensure_ascii=False))
(ROOT/'R07-publish-guard.json').write_text(json.dumps({'revision':'R07','expected_remote_sha256':sha256(raw).hexdigest(),'pending_sha256':sha256(out.read_bytes()).hexdigest(),'slides':len(check.slides)},indent=2))
print('R07_READY',len(check.slides),'details moved',len(moved),'collaborator edits preserved',len(kept),'observations',obsn)
for i,sl in enumerate(check.slides,1):
 if sl.slide_layout.name=='PILLAR_PATTERN':print('PATTERN_ONLY_CHECK',i,title(sl))
