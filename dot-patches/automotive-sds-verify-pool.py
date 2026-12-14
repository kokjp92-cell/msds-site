"""Bounded parallel reads with shared provider pacing, result merge, and stop on 429/503."""
from pathlib import Path
import argparse, concurrent.futures as cf, json, os, re, subprocess, sys, tempfile
p=argparse.ArgumentParser()
p.add_argument('--limit',type=int,default=40)
p.add_argument('--workers',type=int,default=4)
p.add_argument('--brand',choices=['octoral','debeer','sherwin'],action='append')
p.add_argument('--live',default='live')
p.add_argument('--verifier',default='verifier.py')
a=p.parse_args()
if not 1<=a.workers<=4 or not 1<=a.limit<=96: p.error('bounded batches only')
d=Path('bulk-auto'); history=d/'verifier-status.jsonl'
z=[json.loads(t) for t in history.read_text().splitlines()] if history.exists() else []
done={x['url'] for x in z if x['status']!='temporary_error'}
for x in z[-15:]:
 if x['status']=='temporary_error' and re.search(r'429|503',x.get('reason','')):
  p.error('Prior throttling/service error must be reviewed before a new run')
seen=set(); rows=[]; groups={}
for brand in a.brand or ['octoral','debeer']:
 if not (d/(brand+'.json')).exists(): continue
 groups[brand]=[]
 for x in json.loads((d/(brand+'.json')).read_text()):
  if x['url'] in done or x['url'] in seen:continue
  seen.add(x['url']);groups[brand].append(x)
while any(groups.values()) and len(rows)<a.limit:
 for g in groups.values():
  if g and len(rows)<a.limit:rows.append(g.pop(0))
source=Path(a.verifier).read_text()
pat=' run=subprocess.run(['
if source.count(pat)!=1:raise SystemExit('Verifier does not have the checked fetch anchor')
injection=""" with open(os.environ['SDS_RATE_LOCK'],'a+') as pace:
  fcntl.flock(pace,fcntl.LOCK_EX)
  if Path(os.environ['SDS_STOP_FILE']).exists():break
  pace.seek(0); stamp=pace.read().strip()
  if stamp:time.sleep(max(0,float(stamp)+1.15-time.monotonic()))
  pace.seek(0);pace.truncate();pace.write(str(time.monotonic()));pace.flush()
"""
source='import fcntl\n'+source.replace(pat,injection+pat,1)
stopat="  if '429' in msg:break"
if source.count(stopat)!=1:raise SystemExit('Verifier does not have the checked backoff anchor')
source=source.replace(stopat,"  if '429' in msg or '503' in msg:\n   Path(os.environ['SDS_STOP_FILE']).touch();break")
def worker(i,batch,tmp):
 root=tmp/str(i); root.mkdir(); sub=root/'bulk-auto'; sub.mkdir()
 for b in {x['brand'] for x in batch}:
  (sub/(b+'.json')).write_text(json.dumps([x for x in batch if x['brand']==b],ensure_ascii=False))
 (root/'verifier.py').write_text(source)
 env=os.environ|{'MSDS_LIVE_SNAPSHOT':str(Path(a.live).resolve()),'SDS_RATE_LOCK':str(tmp/'rate'),'SDS_STOP_FILE':str(tmp/'stop')}
 run=subprocess.run([sys.executable,'-u','verifier.py','--limit',str(len(batch))],cwd=root,env=env)
 log=sub/'verifier-status.jsonl'
 if run.returncode:print('Worker halted:',i,run.returncode,flush=True)
 return [json.loads(l) for l in log.read_text().splitlines()] if log.exists() else []
if not rows:raise SystemExit('No unchecked candidate')
sha={x['pdf_sha256'] for x in z if x['status']=='verified'}
products={tuple(x['product_key']) for x in z if x['status']=='verified'}
before=len(sha)
with tempfile.TemporaryDirectory(prefix='sds-round-') as t:
 tmp=Path(t).resolve()
 with cf.ThreadPoolExecutor(max_workers=a.workers) as pool:
  fs=[pool.submit(worker,i,rows[i::a.workers],tmp) for i in range(a.workers) if rows[i::a.workers]]
  for f in cf.as_completed(fs):
   for x in f.result():
    if x['status']=='verified':
     k=tuple(x['product_key'])
     if x['pdf_sha256'] in sha or k in products:x['status']='duplicate';x['reason']='Same PDF bytes or Korean supplier/product'
     else:sha.add(x['pdf_sha256']);products.add(k)
    with history.open('a') as h:h.write(json.dumps(x,ensure_ascii=False)+'\n')
print('New unique verified PDFs in this batch:',len(sha)-before)
