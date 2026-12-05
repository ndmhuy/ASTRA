from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as E
from copy import deepcopy
from hashlib import sha256
import posixpath,json,argparse
NS={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
R='http://schemas.openxmlformats.org/package/2006/relationships';C='http://schemas.openxmlformats.org/package/2006/content-types'
def parse(b):return E.fromstring(b)
def dump(e):return E.tostring(e,encoding='UTF-8',xml_declaration=True,standalone=True)
def rn(n):return posixpath.join(posixpath.dirname(n),'_rels',posixpath.basename(n)+'.rels')
def resolve(n,t):return t.lstrip('/') if t.startswith('/') else posixpath.normpath(posixpath.join(posixpath.dirname(n),t))
def zipread(p):
 with ZipFile(p) as z:return {n:z.read(n) for n in z.namelist()}
def ordered(parts):
 rr={r.get('Id'):resolve('ppt/presentation.xml',r.get('Target')) for r in parse(parts[rn('ppt/presentation.xml')])}
 return [rr[n.get('{'+NS['r']+'}id')] for n in parse(parts['ppt/presentation.xml']).find('p:sldIdLst',NS)]
def title(b):
 rr=parse(b)
 for sh in rr.findall('p:cSld/p:spTree/p:sp',NS):
  t='\n'.join(sh.xpath('.//a:t/text()',namespaces=NS))
  if t.strip():return t
 return ''
def compose(manifest,output):
 template=Path('/Users/huynguyen/Downloads/astra-ct-template.pptx');parts=zipread(template);pres=parse(parts['ppt/presentation.xml']);rels=parse(parts[rn('ppt/presentation.xml')]);ct=parse(parts['[Content_Types].xml']);slides=pres.find('p:sldIdLst',NS)
 for n in list(slides):slides.remove(n)
 # Retain only root relationships that do not point at old example slides.
 for n in list(rels):
  if n.get('Type').endswith('/slide'):rels.remove(n)
 masterlist=pres.find('p:sldMasterIdLst',NS);mastermax=max([int(n.get('id')) for n in masterlist]+[2147483648]);nslide=255;nextrel=9000;trace=[]
 overrides={n.get('PartName') for n in ct if n.tag.endswith('Override')};defaults={n.get('Extension') for n in ct if n.tag.endswith('Default')}
 for mi,m in enumerate(manifest):
  source=Path(m['file']);incoming=zipread(source);srcslides=ordered(incoming);prefix='ppt/fragments/s'+str(mi+1)+'/';mapping={}
  def take(name):
   if name in mapping:return mapping[name]
   if name not in incoming:raise RuntimeError('Missing dependency '+name)
   new=prefix+name;mapping[name]=new;parts[new]=incoming[name]
   rr=rn(name)
   if rr in incoming:
    er=parse(incoming[rr])
    for rel in er:
     if rel.get('TargetMode')=='External':continue
     dest=take(resolve(name,rel.get('Target')));rel.set('Target',posixpath.relpath(dest,posixpath.dirname(new)))
    parts[rn(new)]=dump(er)
   return new
  indices=m.get('slides',list(range(1,len(srcslides)+1)))
  for index in indices:
   sourcepart=srcslides[index-1];newpart=take(sourcepart);nslide+=1;nextrel+=1;rid='rIdCore'+str(nextrel)
   E.SubElement(rels,'{'+R+'}Relationship',Id=rid,Type=NS['r']+'/slide',Target=posixpath.relpath(newpart,'ppt'))
   E.SubElement(slides,'{'+NS['p']+'}sldId',id=str(nslide),attrib={'{'+NS['r']+'}id':rid})
   trace.append({'page':nslide-255,'source':str(source),'source_slide':index,'source_sha256':sha256(source.read_bytes()).hexdigest(),'title':title(incoming[sourcepart]),'part':newpart})
  # Make imported master graph visible to native PowerPoint editing.
  sp=parse(incoming['ppt/presentation.xml']);sr={n.get('Id'):resolve('ppt/presentation.xml',n.get('Target')) for n in parse(incoming[rn('ppt/presentation.xml')])}
  for item in sp.findall('p:sldMasterIdLst/p:sldMasterId',NS):
   old=sr[item.get('{'+NS['r']+'}id')]
   if old not in mapping:continue
   nextrel+=1;rid='rIdCore'+str(nextrel);mastermax+=1
   E.SubElement(rels,'{'+R+'}Relationship',Id=rid,Type=NS['r']+'/slideMaster',Target=posixpath.relpath(mapping[old],'ppt'))
   E.SubElement(masterlist,'{'+NS['p']+'}sldMasterId',id=str(mastermax),attrib={'{'+NS['r']+'}id':rid})
  ict=parse(incoming['[Content_Types].xml'])
  for item in ict:
   if item.tag.endswith('Default'):
    if item.get('Extension') not in defaults:ct.append(deepcopy(item));defaults.add(item.get('Extension'))
   elif item.get('PartName','').lstrip('/') in mapping:
    new='/'+mapping[item.get('PartName').lstrip('/')]
    if new not in overrides:E.SubElement(ct,'{'+C+'}Override',PartName=new,ContentType=item.get('ContentType'));overrides.add(new)
 # Replace fragment-local page labels with actual ordered numbers, preserving native fields elsewhere.
 for row in trace:
  er=parse(parts[row['part']]);changed=False
  for sh in er.findall('p:cSld/p:spTree/p:sp',NS):
   name=sh.find('p:nvSpPr/p:cNvPr',NS);off=sh.find('p:spPr/a:xfrm/a:off',NS)
   if off is not None and int(off.get('x','0'))>int(11.8*914400) and int(off.get('y','0'))>int(6.85*914400):
    tt=sh.findall('.//a:t',NS)
    if len(tt)==1 and (len(tt[0].text or '')<9):tt[0].text=str(row['page']);changed=True
  if changed:parts[row['part']]=dump(er)
 parts['ppt/presentation.xml']=dump(pres);parts[rn('ppt/presentation.xml')]=dump(rels);parts['[Content_Types].xml']=dump(ct)
 if 'docProps/app.xml' in parts:
  ap=parse(parts['docProps/app.xml'])
  for n in ap:
   if E.QName(n).localname in ['Slides','Notes']:n.text=str(len(trace))
  parts['docProps/app.xml']=dump(ap)
 output=Path(output)
 with ZipFile(output,'w',ZIP_DEFLATED) as z:
  for name,data in parts.items():z.writestr(name,data)
 # Every nonexternal relationship must resolve; duplicate IDs are disallowed.
 with ZipFile(output) as z:
  assert z.testzip() is None
  names=set(z.namelist())
  for name in names:
   if not name.endswith('.rels'):continue
   base='' if name=='_rels/.rels' else posixpath.join(posixpath.dirname(posixpath.dirname(name)),posixpath.basename(name)[:-5])
   er=parse(z.read(name));ids=[]
   for rel in er:
    ids.append(rel.get('Id'))
    if rel.get('TargetMode')!='External':assert resolve(base,rel.get('Target')) in names,(name,rel.get('Target'))
   assert len(ids)==len(set(ids)),('Duplicate relationship',name)
 output.with_suffix('.trace.json').write_text(json.dumps(trace,indent=2,ensure_ascii=False)+'\n')
 return trace
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('manifest');p.add_argument('output');a=p.parse_args();t=compose(json.loads(Path(a.manifest).read_text()),a.output);print('COMPOSED',len(t),a.output)
