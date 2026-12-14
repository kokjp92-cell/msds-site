import os, argparse, datetime as d, hashlib, html, json, re, subprocess, sys, time, urllib.parse as u
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--limit',type=int,default=30)
args=p.parse_args()
out=Path('bulk-auto')
rows={}
allowed={'octoral':'sds.octoral.com','sherwin':'sds.sherwin-automotive.com','debeer':'sds.de-beer.com'}
for brand,dom in allowed.items():
 f=out/(brand+'.json')
 if not f.exists():continue
 for x in json.loads(f.read_text()):
  url=u.urlsplit(x['url'])
  if url.scheme=='https' and url.netloc==dom and re.fullmatch(r'/en/download_document/KR-kr/[A-Za-z0-9_-]+/file\.pdf',url.path):
   rows[bk:=(brand,x['id'])]=x
for f in Path('octoral').glob('q*.html'):
 if not f.is_file():continue
 for i,n in re.findall(r'<a[^>]*href="/en/download_document/KR-kr/([^"/]+)/file\.pdf"[^>]*>(.*?)</a>',f.read_text(),re.S|re.I):
  rows.setdefault(('octoral',i),dict(brand='octoral',id=i,title=html.unescape(n).strip(),url='https://sds.octoral.com/en/download_document/KR-kr/'+i+'/file.pdf',origin='https://sds.octoral.com/en/show_localization_products/KR-kr'))
def norm(x):return re.sub(r'[^a-z0-9가-힣]','',x.casefold())
live=Path(os.environ.get('MSDS_LIVE_SNAPSHOT','live'))
files=[*live.glob('*.json'),*live.glob('assets/home-search-*.js')]
if len(files)!=5:sys.exit('Missing full live check inputs')
raw=[q.read_text() for q in files]; corpus=[norm(a) for a in raw]
checked=out/'verifier-status.jsonl'; done=set(); content_hashes=set(); product_keys=set()
if checked.exists():
 for line in checked.read_text().splitlines():
  z=json.loads(line)
  if z['status']!='temporary_error':done.add(z['url'])
  if z['status']=='verified':
   content_hashes.add(z['pdf_sha256'])
   product_keys.add(tuple(z['product_key']))
def dates(s):
 for fmt in ['%m/%d/%Y','%Y-%m-%d','%Y.%m.%d','%d.%m.%Y']:
  try:return d.datetime.strptime(s,fmt).date().isoformat()
  except ValueError:pass
 return ''
watch=0
for x in sorted(rows.values(),key=lambda z:(z['id'],z['brand'])):
 if watch>=args.limit:break
 if x['url'] in done:continue
 x={**x}; b=x['brand'];i=x['id'];f=out/'sample.pdf';f.unlink(missing_ok=True)
 watch+=1
 def mark(st,reason,**kw):
  item=x|dict(status=st,reason=reason)|kw
  with checked.open('a') as z:z.write(json.dumps(item,ensure_ascii=False)+'\n')
  print(st,b,i,reason,flush=True)
 if any(x['url'] in a or (len(norm(x['title']))>=10 and norm(x['title']) in n) for a,n in zip(raw,corpus)):
  mark('duplicate','URL or full portal title on live site');continue
 run=subprocess.run(['curl','-fLsS','--max-time','18','--max-filesize','3500000','--output',str(f),x['url']],capture_output=True)
 if run.returncode:
  msg=run.stderr.decode().strip()
  mark('excluded' if '404' in msg or '403' in msg else 'temporary_error',msg[-150:])
  if '429' in msg:break
  time.sleep(1.1);continue
 data=f.read_bytes()
 if not data.startswith(b'%PDF-'):
  mark('excluded','Not a genuine PDF');time.sleep(1.1);continue
 h=hashlib.sha256(data).hexdigest()
 s=subprocess.run(['pdftotext','-layout','-f','1','-l','1',str(f),'-'],capture_output=True).stdout.decode('utf8','replace')
 m=re.search(r'^\s*가\.\s*제품명\s*[:：]\s*(\S[^\n]*)',s,re.M)
 if '물질안전보건자료' not in s or not m:mark('review_needed','Korean first-page product heading not recognized');time.sleep(1.1);continue
 n=m[1].strip()
 a=re.search(r'^\s*(?:제조자|제조업자|제조자\s*정보|다\.\s*제조자)\s*[:：]\s*(\S[^\n]*)',s,re.M)
 k=re.search(r'^\s*(?:수입자|수입업자|유통업자|공급자)\s*[:：]\s*(\S[^\n]*)',s,re.M)
 namekey=norm(n)
 code=x['title'].split()[0]
 if len(norm(code))<2 or norm(code) not in namekey or not a or not k:mark('review_needed','Portal prefix or Korean supplier uncertain');time.sleep(1.1);continue
 submit=re.search(r'\bAA\d{5}-\d{5,12}\b',s)
 sub=submit[0] if submit else ''
 if any((len(namekey)>=8 and namekey in nc) or (sub and sub in rr) for rr,nc in zip(raw,corpus)):
  mark('duplicate','Exact Korean title or SDS submission number already live');time.sleep(1.1);continue
 date=re.search(r'최종\s*개정일자\s*[:：]\s*(\d{1,4}[./-]\d{1,2}[./-]\d{2,4})',s)
 ver=re.search(r'버[젼전]\s*[:：]\s*([0-9]+(?:\.[0-9]+)*)',s)
 pk=(norm(k[1]),namekey)
 if h in content_hashes or pk in product_keys:
  mark('duplicate','Same PDF bytes or Korean supplier/product in this batch');time.sleep(1.1);continue
 if not date or not dates(date[1]) or not ver:
  mark('review_needed','Revision day or version not recognized');time.sleep(1.1);continue
 content_hashes.add(h);product_keys.add(pk)
 mark('verified','Korean PDF exact grade, suppliers and revision confirmed',name=n,company=k[1].strip(),manufacturer=a[1].strip(),date=dates(date[1]),version=ver[1],submission=sub,pdf_sha256=h,product_key=pk)
 time.sleep(1.1)
f=out/'sample.pdf';f.unlink(missing_ok=True)
print('distinct official index candidates:',len(rows),'new attempts:',watch)
