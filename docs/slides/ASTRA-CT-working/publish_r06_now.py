from pathlib import Path
from hashlib import sha256
from pptx import Presentation
from io import BytesIO
import shutil,json
root=Path('/Users/huynguyen/Lecturing_Source/docs/slides/ASTRA-CT-working')
folder=Path('/Users/huynguyen/Library/CloudStorage/GoogleDrive-ngdmhuy@gmail.com/My Drive/ASTRA-CT-final')
src=root/'R06-pending.pptx';dst=folder/'ASTRA-CT-Working-EN.pptx'
assert len(Presentation(src).slides)==47
old=dst.read_bytes();oldhash=sha256(old).hexdigest();Presentation(BytesIO(old))
archive=folder/'Archive';archive.mkdir(exist_ok=True);backup=archive/('Before-R06-'+oldhash[:12]+'.pptx')
if not backup.exists():backup.write_bytes(old)
assert sha256(backup.read_bytes()).hexdigest()==oldhash
assert sha256(dst.read_bytes()).hexdigest()==oldhash,'Concurrent edit; main preserved'
shutil.copyfile(src,dst)
new=dst.read_bytes();assert sha256(new).hexdigest()==sha256(src.read_bytes()).hexdigest()
assert len(Presentation(BytesIO(new)).slides)==47
state=json.loads((root/'local-state.json').read_text());previous_pdf=folder/'ASTRA-CT-Working-EN.pdf'
if previous_pdf.exists() and sha256(previous_pdf.read_bytes()).hexdigest()==state.get('pdf_sha256'):
 target=folder/'ASTRA-CT-Working-EN-R03-Previous.pdf'
 if not target.exists():previous_pdf.rename(target)
status=folder/'WORKING-STATUS.md';prior=status.read_text() if status.exists() else ''
status.write_text('# CURRENT: R06 — 47-slide core\n\nOpen ASTRA-CT-Working-EN.pptx. Includes template adaptation, formal I/O and data types, explicit patterns/abstraction, diagram-based input processing, planning/retrieval/mutation, all agent contexts, six benchmark slides (36–41), workspace/review/chat and team metadata. Reviews run after integration. Original shared bytes are in Archive. The earlier PDF is labelled Previous; no matching whole-core PDF yet because macOS LibreOffice startup currently fails.\n\n'+prior)
state.update(revision='R06',slides=47,published_sha256=sha256(new).hexdigest(),visual_export='pending',previous_shared_sha256=oldhash)
(root/'local-state.json').write_text(json.dumps(state,indent=2)+'\n');shutil.copyfile(src,root/'ASTRA-CT-Working-EN.pptx')
print('UPDATED_SHARED_R06',47,sha256(new).hexdigest(),flush=True)
