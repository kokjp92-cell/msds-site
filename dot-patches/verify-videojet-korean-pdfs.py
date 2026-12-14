from pathlib import Path
import threading,time,concurrent.futures as cf,tempfile,json,re,hashlib,subprocess,argparse
from datetime import datetime,date
p=argparse.ArgumentParser()
p.add_argument('--verified-limit',type=int,default=90)
p.add_argument('--attempt-limit',type=int,default=120)
p.add_argument('--workers',type=int,default=3)
a=p.parse_args()
assert 1<=a.workers<=4 and 1<=a.verified_limit<=120 and 1<=a.attempt_limit<=190
origin='https://communications.videojet.com/public/SDSStandAlone/'
pattern='https://communications.videojet.com/Public/DownloadSDS/'
x=json.loads(Path('videojet-index.json').read_text())
logs=Path('videojet-status.jsonl')
ledger=[json.loads(l) for l in logs.read_text().splitlines()] if logs.exists() else []
norm=lambda s:re.sub(r'[^0-9a-z가-힣]','',s.lower())
known_links={r['url'] for r in ledger if r['status'] not in ('temporary','backoff')}
known_sub={r['submission'] for r in ledger if r['status']=='verified' and r['submission']}
known_sha={r['sha256'] for r in ledger if r['status']=='verified'}
known_prod={norm(r['code']) for r in ledger if r['status']=='verified'}
candidates=[]
for r in x:
 if r['url'] in known_links or norm(r['part']) in known_prod:continue
 assert re.fullmatch(re.escape(pattern)+r'[0-9a-f-]{36}',r['url'])
 assert 'Republic of Korea - Korean (KP-KR)' in r['fields']
 candidates.append(r)
stop=threading.Event();pace=threading.Lock();last=0
def verify(r):
 global last
 u=r['url'];code=r['part']
 b=dict(status='skipped',url=u,code=code)
 with pace:
  if stop.is_set():return None
  time.sleep(max(0,1.05-(time.monotonic()-last)))
  if stop.is_set():return None
  last=time.monotonic()
 with tempfile.TemporaryDirectory(prefix='videojet-sds-') as d:
  f=Path(d)/'source.pdf'
  dl=subprocess.run(['curl','-sS','--max-time','13','--max-filesize','12000000','-o',str(f),'-w','%{http_code}',u],capture_output=True,text=True)
  status=dl.stdout.strip()
  if status in {'429','503','401','403'}:
   stop.set();return b|dict(status='backoff',reason='HTTP '+status)
  if dl.returncode or status not in ('200','404','410'):
   return b|dict(status='temporary',reason='HTTP/status '+status)
  if status!='200' or not f.exists():return b|dict(reason='Official PDF missing ('+status+')')
  data=f.read_bytes()
  if not data.startswith(b'%PDF-'):return b|dict(reason='Not direct PDF')
  q=subprocess.run(['pdftotext','-f','1','-l','1','-layout',str(f),'-'],capture_output=True,text=True)
  text=q.stdout
  if q.returncode or len(re.findall('[가-힣]',text))<100 or not re.search(r'(?:GHS\s*\(KR\)|한국어|대한민국|산업안전보건법)',text):return b|dict(reason='First page Korean jurisdiction unconfirmed')
  name=re.search(r'제품명\s*:\s*([^\r\n]+)',text)
  supplier=re.search(r'(?im)^\s*(Videojet\s+Korea|\(?주\)?\s*비디오젯\s*코리아)\b',text)
  version=re.search(r'개정\s*횟수\s*:\s*([\d.]+)',text)
  dt=re.search(r'(최초\s*작성일자\s*/\s*최종\s*개정일자|최종\s*개정일자|개정일자)\s*:\s*(\d{1,4}[./-]\d{1,2}[./-]\d{1,4})',text)
  if not (name and supplier and version and dt):return b|dict(reason='First page exact identity/issue metadata unconfirmed')
  name=name[1].strip()
  if norm(name)!=norm(code):return b|dict(reason='Official index and original exact product code differ')
  when=None
  month=re.search(r'\d{4}/\d{2}',' '.join(r['fields']))
  for pattern in ('%m/%d/%Y','%Y-%m-%d','%Y.%m.%d','%Y/%m/%d','%d/%m/%Y'):
   try:test=datetime.strptime(dt[2],pattern).date()
   except ValueError:continue
   if date(2000,1,1)<=test<=date(2026,12,14) and (not month or test.strftime('%Y/%m')==month[0]):when=test;break
  if not when:return b|dict(reason='Original issue date and published month unresolved')
  ref=re.search(r'(?:SDS|MSDS)\s*(?:제출\s*)?번호\s*:\s*(AA\d{5}-\d{10})',text)
  ref=ref[1] if ref else ''
  topic=next((s for s,t in [('산업용 잉크',r'(?im)^\s*Ink\s*$'),('산업용 메이크업액',r'(?im)^\s*Make\s*[- ]?up\s*$'),('세정액',r'(?im)^\s*(?:Cleaner|Cleaning Solution)\s*$')] if re.search(t,text)),'')
  show='비디오젯 '+code+(' '+topic if topic else '')
  return b|dict(status='verified',brand='videojet',id=ref or 'videojet-'+code,name=code,title=show,code=code,company='Videojet Korea',supplier_role='국내 공급자',manufacturer='',date=when.isoformat(),date_label='최초 작성일자 / 최종 개정일자 (원문 항목)',version=version[1],submission=ref,origin=origin,sha256=hashlib.sha256(data).hexdigest())
with cf.ThreadPoolExecutor(max_workers=a.workers) as pool:
 fs=[pool.submit(verify,r) for r in candidates[:a.attempt_limit]]
 recorded=0;passed=0
 f=logs.open('a',encoding='utf8')
 for future in cf.as_completed(fs):
  row=future.result()
  if row is None:continue
  if row['status']=='verified':
   h=row['sha256'];prod=norm(row['code']);sid=row['submission']
   if h in known_sha or prod in known_prod or (sid and sid in known_sub):
    row['status']='duplicate';row['reason']='same exact product, ID or PDF bytes'
   else:
    known_sha.add(h);known_prod.add(prod)
    if sid:known_sub.add(sid)
    passed+=1
    if passed>=a.verified_limit:stop.set()
  f.write(json.dumps(row,ensure_ascii=False)+'\n');f.flush();recorded+=1
  print(recorded,passed,row['status'],row['code'],row.get('reason',''),flush=True)
 print('Completed attempted=',recorded,'verified=',passed,flush=True)
