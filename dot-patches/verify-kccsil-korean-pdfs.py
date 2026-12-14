from pathlib import Path
import argparse,concurrent.futures as cf,datetime as D,hashlib,json,re,subprocess,tempfile,threading,time,unicodedata
p=argparse.ArgumentParser()
p.add_argument('--limit',type=int,default=108)
p.add_argument('--attempts',type=int,default=140)
a=p.parse_args()
assert 1<=a.limit<=130 and 1<=a.attempts<=165
raw=json.load(open('kccsil-korean-index.json'))
base='https://www.kccsilicone.com/techDoc/c02/cvt/'
assert raw['origin']=='https://www.kccsilicone.com/technicArticle/searchCenter.do'
idx=[row for row in raw['rows'] if re.fullmatch(r'F\d{12,17}',row[0]) and row[1]]
norm=lambda s:''.join(c.casefold() for c in unicodedata.normalize('NFKC',s) if c.isalnum())
log=Path('kccsil-verified.jsonl')
hist=[json.loads(s) for s in log.read_text().splitlines()] if log.exists() else []
done={r['doc_ref'] for r in hist if r['status'] not in {'temporary','backoff'}}
skipname={norm(r['name']) for r in hist if r['status']=='verified'}
sids={r['submission'] for r in hist if r['status']=='verified' and r['submission']}
sha={r['sha256'] for r in hist if r['status']=='verified'}
seen_live=set()
for p0 in [Path('base/assets/home-search-dc414506214b.js'),*Path('base').glob('*-products.json')]:
 if p0.is_file():seen_live.update(re.findall(r'AA00078-\d{10}',p0.read_text()))
todo=[]
for r in sorted(idx,key=lambda x:x[3],reverse=True):
 if r[0] in done or norm(r[1]) in skipname:continue
 todo.append(r)
lock=threading.Lock(); stop=threading.Event(); last=0
def check(x):
 global last
 doc,listed,code,_=x; u=base+doc+'.pdf'
 b=dict(doc_ref=doc,url=u,status='skipped')
 with lock:
  if stop.is_set():return None
  time.sleep(max(0,1.45-(time.monotonic()-last)))
  if stop.is_set():return None
  last=time.monotonic()
 with tempfile.TemporaryDirectory(prefix='kccsil-pdf-') as d:
  f=Path(d)/'doc.pdf'
  dl=subprocess.run(['curl','-sS','--max-time','16','--max-filesize','15000000','-o',str(f),'-w','%{http_code}',u],capture_output=True,text=True)
  status=dl.stdout.strip()
  if status in {'429','503','401','403'}:
   stop.set();return b|dict(status='backoff',reason='HTTP '+status)
  if dl.returncode or status not in {'200','404','410'}:return b|dict(status='temporary',reason='HTTP/status '+status)
  if status!='200' or not f.exists() or not f.read_bytes().startswith(b'%PDF-'):return b|dict(reason='Official path not direct PDF')
  q=subprocess.run(['pdftotext','-f','1','-l','1','-layout',str(f),'-'],capture_output=True,text=True)
  s=q.stdout
  if q.returncode or '물질안전보건자료' not in s:return b|dict(reason='Korean first-page document not confirmed')
  n=re.search(r'제품명\s*(?:[:：]\s*|\n\s*[-－]\s*)([^\r\n]+)',s)
  k=re.search(r'회사명\s*[:：]\s*([^\r\n]*?(?:케이씨씨\s*실리콘|KCC\s*Silicone)[^\r\n]*)',s,re.I)
  m=re.search(r'MSDS\s*번호\s*[:：]\s*(AA\d{5}-\d{10})',s)
  if not(n and k and m) or norm(n[1]) not in {norm(listed),norm(code)}:return b|dict(reason='Exact catalog title, KCC Silicone company and Korean filing number not confirmed')
  t=subprocess.run(['pdftotext','-layout',str(f),'-'],capture_output=True,text=True)
  mt=re.search(r'개정\s*횟수\s*및\s*최종\s*개정일자\s*(?:[:：]\s*|\n\s*[-－]\s*)(\d+)\s*회\s*[,，]\s*(20\d{2}[-./]\d{1,2}[-./]\d{1,2})',t.stdout)
  if not mt:return b|dict(reason='Printed revision date and version ambiguous')
  try:y=D.datetime.strptime(re.sub(r'[./]','-',mt[2]),'%Y-%m-%d').date()
  except ValueError:return b|dict(reason='Printed date invalid')
  if y>D.date(2026,12,14):return b|dict(reason='Printed date beyond this check date')
  role='제조자' if re.search(r'제조자\s*정보\s*\n\s*[-－]\s*회사명\s*:\s*[^\n]*케이씨씨\s*실리콘',s) else '원문상 기재 회사'
  name=n[1].strip()
  return b|dict(status='verified',brand='kccsil',id=m[1],name=name,title=name,code=code or name,company=k[1].strip(),manufacturer='',supplier_role=role,date=y.isoformat(),date_label='최종 개정일자',version=mt[1]+'회',submission=m[1],origin=raw['origin'],sha256=hashlib.sha256(f.read_bytes()).hexdigest())
n=0
with cf.ThreadPoolExecutor(max_workers=3) as pool, log.open('a',encoding='utf8') as f:
 prev=[pool.submit(check,r) for r in todo[:a.attempts]]
 for future in cf.as_completed(prev):
  x=future.result()
  if x is None:continue
  if x['status']=='verified':
   si=x['submission'];h=x['sha256']; nm=norm(x['name'])
   if si in sids or si in seen_live or h in sha or nm in skipname:
    x['status']='duplicate';x['reason']='Same product grade, submission ID or PDF'
   else:
    n+=1;sids.add(si);sha.add(h);skipname.add(nm)
    if n>=a.limit:stop.set()
  f.write(json.dumps(x,ensure_ascii=False)+'\n');f.flush()
  print(n,x['status'],x['doc_ref'],x.get('name',''),x.get('reason',''),flush=True)
print('New verified:',n,flush=True)
