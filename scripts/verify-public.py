"""Compare public GitHub Pages assets with the shipped course checkout."""
from pathlib import Path
import argparse,json,hashlib,urllib.request
from datetime import datetime,timezone
p=argparse.ArgumentParser();p.add_argument('--repo',required=True);p.add_argument('--url',required=True);a=p.parse_args()
root=Path(a.repo).resolve();base=a.url.rstrip('/')+'/'
files=['index.html','reading/index.html','python/index.html','assets/app.mjs','assets/engine.mjs','assets/style.css','assets/player.mjs','python/workspace.mjs','python/examples.mjs','python/worker.mjs','downloads/reference.py','downloads/exercise.py','downloads/examples.json','media/versions.json','media/poster.jpg','media/poster.en.jpg']
files += [f'media/lesson.{lang}.{mode}.vtt' for lang in ['zh','en'] for mode in ['bilingual','zh','en']]
checks=[]
for rel in files:
 url=base+rel
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'EDA-Course-Verification'}),timeout=40) as r:
  body=r.read();status=r.status
 expected=(root/'site'/rel).read_bytes()
 assert status==200 and body==expected,(rel,status)
 checks.append({'path':rel,'status':status,'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest(),'matches_source':True})
 print('PASS',rel,status,flush=True)
for rel in ['media/lesson.zh.mp4','media/lesson.en.mp4','vendor/pyodide/pyodide.asm.wasm']:
 local=root/'site'/rel
 with urllib.request.urlopen(urllib.request.Request(base+rel,headers={'Range':'bytes=0-4095','User-Agent':'EDA-Course-Verification'}),timeout=40) as r:
  body=r.read();status=r.status;content_range=r.headers.get('Content-Range')
 assert status==206 and len(body)==4096,(rel,status,len(body))
 with local.open('rb') as f: assert body==f.read(4096),rel
 assert content_range==f'bytes 0-4095/{local.stat().st_size}',content_range
 checks.append({'path':rel,'status':status,'range':content_range,'prefix_matches_source':True})
 print('PASS',rel,status,content_range,flush=True)
report={'status':'passed','base':base,'checked_at_utc':datetime.now(timezone.utc).isoformat(),'checks':checks}
(root/'docs/qa/public-resources.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('Verified',len(checks),'public resources')
