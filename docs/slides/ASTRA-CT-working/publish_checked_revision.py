from pathlib import Path
from hashlib import sha256
from datetime import datetime,timezone
import argparse,json,shutil,subprocess,zipfile
p=argparse.ArgumentParser();p.add_argument('revision');p.add_argument('--pdf',required=True);p.add_argument('--summary',required=True);a=p.parse_args()
root=Path('/Users/huynguyen/Lecturing_Source/docs/slides/ASTRA-CT-working');drive=Path('/Users/huynguyen/Library/CloudStorage/GoogleDrive-ngdmhuy@gmail.com/My Drive/ASTRA-CT-final')
g=json.loads((root/(a.revision+'-publish-guard.json')).read_text());pending=root/(a.revision+'-pending.pptx');dst=drive/'ASTRA-CT-Working-EN.pptx'
assert sha256(pending.read_bytes()).hexdigest()==g['pending_sha256'],'Pending file changed after guard'
with zipfile.ZipFile(pending) as z:assert z.testzip() is None
current=sha256(dst.read_bytes()).hexdigest()
if current!=g['expected_remote_sha256']:
 (root/(a.revision+'-DRIFT.json')).write_text(json.dumps({'expected':g['expected_remote_sha256'],'actual':current},indent=2))
 raise SystemExit('DRIFT_DETECTED: Drive file preserved; merge/rebase required')
shutil.copyfile(pending,dst);assert sha256(dst.read_bytes()).hexdigest()==g['pending_sha256']
shutil.copyfile(pending,root/'ASTRA-CT-Working-EN.pptx')
pdf=drive/'ASTRA-CT-Working-EN.pdf';state=json.loads((root/'local-state.json').read_text())
if pdf.exists() and state.get('pdf_sha256') and sha256(pdf.read_bytes()).hexdigest()!=state['pdf_sha256']:
 print('COLLABORATOR_PDF_CHANGE_PRESERVED')
else:shutil.copyfile(a.pdf,pdf)
status=drive/'WORKING-STATUS.md';s=status.read_text() if status.exists() else '# ASTRA — live working revision\n'
entry='\n## Checked update: '+a.revision+'\n\n'+a.summary+'\n\nWorking slide count: '+str(g['slides'])+'. Earlier unchanged Group1 pages remain under revision.\n'
if '## Checked update: '+a.revision not in s:s+=entry
status.write_text(s);(root/'WORKING-STATUS.md').write_text(s)
state.update({'revision':a.revision,'published_sha256':g['pending_sha256'],'slides':g['slides'],'pdf_sha256':sha256(pdf.read_bytes()).hexdigest(),'updated_utc':datetime.now(timezone.utc).isoformat()})
(root/'local-state.json').write_text(json.dumps(state,indent=2)+'\n')
print('PUBLISHED',a.revision,'HASH_VERIFIED',g['pending_sha256'],'SLIDES',g['slides'])
for q in [dst,pdf,status]:
 r=subprocess.run(['xattr','-p','com.google.drivefs.item-id#S',str(q)],capture_output=True,text=True)
 print(json.dumps({'file':q.name,'drive_id':r.stdout.strip(),'metadata_status':r.returncode}))
