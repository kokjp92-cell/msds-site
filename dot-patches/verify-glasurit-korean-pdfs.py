from pathlib import Path
import argparse, concurrent.futures as cf, datetime, hashlib, json, re, subprocess, tempfile, threading, time, unicodedata
p=argparse.ArgumentParser()
p.add_argument('--limit',type=int,default=80)
p.add_argument('--attempts',type=int,default=110)
a=p.parse_args()
if not 1<=a.limit<=120 or not 1<=a.attempts<=150: p.error('bounded batches only')
origin='https://www.glasurit.com/en-int/safety-data-sheets?country=KR&lang=KO'
urlbase='https://msds.glasurit.com/files/'
index=json.loads(Path('glasurit-compact.json').read_text())
assert index['origin']==origin
log=Path('glasurit-verified.jsonl')
past=[json.loads(z) for z in log.read_text().splitlines()] if log.exists() else []
known={z['url'] for z in past if z['status'] not in {'temporary','backoff'}}
known_sha={z['sha256'] for z in past if z['status']=='verified'}
known_sub={z['submission'] for z in past if z['status']=='verified' and z.get('submission')}
norm=lambda x: ''.join(c.lower() for c in unicodedata.normalize('NFKC',x) if c.isalnum())
known_grade={(norm(z['company']),norm(z['code'])) for z in past if z['status']=='verified'}
pool=[]; known_ids=set()
for sku,pn,code,name,n,page in index['candidates']:
 assert re.fullmatch(r'\d{6,15}',n) and pn.lstrip('0')==n.lstrip('0')
 u=urlbase+n+'_MSDS_KR_KO.PDF'
 if u in known or u in known_ids:continue
 pool.append((sku,pn,code,name,u,page));known_ids.add(u)
stop=threading.Event(); pace=threading.Lock(); last=0
def verify(z):
 global last
 sku,pn,code,listed,u,page=z
 with pace:
  if stop.is_set():return None
  time.sleep(max(0,1.45-(time.monotonic()-last)))
  if stop.is_set():return None
  last=time.monotonic()
 b=dict(url=u,code=code,status='skipped')
 with tempfile.TemporaryDirectory(prefix='glasurit-original-') as td:
  file=Path(td)/'source.pdf'
  r=subprocess.run(['curl','-sS','--max-time','14','--max-filesize','15000000','-o',str(file),'-w','%{http_code}',u],capture_output=True,text=True)
  status=r.stdout.strip()
  if status in {'429','503','401','403'}:
   stop.set();return b|dict(status='backoff',reason='HTTP '+status)
  if r.returncode or status not in {'200','404','410'}:return b|dict(status='temporary',reason='HTTP/status '+status)
  if status!='200' or not file.is_file():return b|dict(reason='No original PDF')
  data=file.read_bytes()
  if not data.startswith(b'%PDF-'):return b|dict(reason='No original PDF')
  t=subprocess.run(['pdftotext','-f','1','-l','1','-layout',str(file),'-'],capture_output=True,text=True)
  s=t.stdout
  if t.returncode or not re.search(r'산업안전보건법\s*(?:제\s*)?110',s):return b|dict(reason='Korean jurisdiction first-page marker failed')
  n=re.search(r'제품명\s*:\s*([^\r\n]+)',s)
  i=re.search(r'제품\s*번호\s*:\s*([\d]+)',s)
  m=re.search(r'(?m)^\s*(\d+[.]\d+)\s+(20\d\d[/.-]\d\d[/.-]\d\d)\s+((?:AA\d{5})?[-–]\d{10})',s)
  k=re.search(r'공급자\s*정보\s+(Surventis Technology \(Shanghai\) Co\.,\s*Ltd\.?|BASF\s+Coatings\s+GmbH|BASF\s+Coatings\s+Technology\s*\(Shanghai\)\s*Co\.,\s*Ltd\.?|한국바스프\s*(?:주식회사|\(주\)|㈜)?|BASF\s+Company\s+Ltd\.?)',s,re.I)
  if not (n and i and m and k):return b|dict(reason='Exact name, original product ID, revision or supplier unconfirmed')
  if norm(n[1])!=norm(listed) or pn.lstrip('0')!=i[1].lstrip('0'):return b|dict(reason='Index does not match exact product in PDF')
  d=re.sub(r'[/.-]','-',m[2])
  if not datetime.date(2000,1,1)<=datetime.date.fromisoformat(d)<=datetime.date(2026,12,14):return b|dict(reason='Document date beyond window')
  ref=m[3].replace('–','-') if m[3].startswith('AA') else ''
  nm=n[1].strip()
  return b|dict(status='verified',brand='glasurit',id=pn,title=nm,name=nm,company=re.sub(r'\s+',' ',k[1]).strip(),supplier_role='원문상 공급자',manufacturer='',date=d,date_label='최종 개정일자',version=m[1],submission=ref,origin=origin+'&page='+str(page),stock_id=sku,product_number=pn,sha256=hashlib.sha256(data).hexdigest())
count=0
with log.open('a',encoding='utf8') as out, cf.ThreadPoolExecutor(max_workers=3) as workers:
 futures=[workers.submit(verify,z) for z in pool[:a.attempts]]
 for fut in cf.as_completed(futures):
  r=fut.result()
  if r is None:continue
  if r['status']=='verified':
   grade=(norm(r['company']),norm(r['code']))
   ref=r['submission']
   if grade in known_grade or r['sha256'] in known_sha or (ref and ref in known_sub):
    r['status']='duplicate';r['reason']='same supplier + model, exact document ID, or PDF bytes'
   else:
    count+=1;known_grade.add(grade);known_sha.add(r['sha256'])
    if ref:known_sub.add(ref)
    if count>=a.limit:stop.set()
  out.write(json.dumps(r,ensure_ascii=False)+'\n');out.flush()
  print(count,r['status'],r['code'],r.get('reason',''),flush=True)
print('New verified Korean originals:',count,flush=True)
