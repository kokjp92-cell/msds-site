from pathlib import Path
import argparse, collections, hashlib, html, json, re, subprocess, tempfile, time
from urllib.parse import unquote, urljoin, urlsplit, quote
a=argparse.ArgumentParser()
a.add_argument('--limit',type=int,default=46)
a.add_argument('--brand',choices=('spies','cromax'))
args=a.parse_args()
n=args.limit
assert 1<=n<=60
hosts={'www.cromax.com','www.spieshecker.com'}
raw=Path('active.js').read_text()
norm=lambda s:re.sub(r'[^a-z0-9가-힣]','',s.lower())
seen=set(re.findall(r'AA\d{5}-\d{10}',raw))
live_links={unquote(html.unescape(k)) for k in re.findall(r'https?://[^"\s]+',raw)}
manifest=json.load(open('axalta.json'))
known_pdf=set()
db=Path('axalta-verified.jsonl')
out=db.open('a',encoding='utf8')
if db.stat().st_size:
 for l in db.read_text().splitlines():
  v=json.loads(l); live_links.add(unquote(v['url']));seen.add(v['submission']);known_pdf.add(v['sha256'])
verified=0
sources=collections.defaultdict(list)
for b,p,f in manifest['candidates']:
 if not args.brand or args.brand==b:sources[(b,p)].append(f)
def request(u,p):
 host=urlsplit(u).hostname
 assert host in hosts
 t=subprocess.run(['curl','--fail','--silent','--show-error','--max-time','13','--max-filesize','14000000',u,'-o',str(p)],capture_output=True)
 if t.returncode and re.search(rb'429|503',t.stderr): raise RuntimeError('Provider returned 429/503; stopping this run')
 return t.returncode==0
with tempfile.TemporaryDirectory() as d:
 d=Path(d); p=d/'page'; pdf=d/'product.pdf'
 for (brand,page),files in sources.items():
  if verified>=n: break
  if not request(page,p): continue
  links={urlsplit(unquote(a)).path.rsplit('/',1)[-1]:urljoin(page,html.unescape(a)) for a in re.findall(r'href="([^"]+\.pdf)"',p.read_text(errors='replace'),re.I)}
  for f in files:
   if verified>=n:break
   if f not in links:continue
   u=links[f]; decoded=unquote(u)
   if decoded in live_links or urlsplit(u).hostname not in hosts:continue
   time.sleep(0.85)
   u=quote(decoded,safe=":/%?=&+#-_.~")
   if not request(u,pdf) or not pdf.read_bytes().startswith(b'%PDF-'): continue
   h=hashlib.sha256(pdf.read_bytes()).hexdigest()
   if h in known_pdf:continue
   t=subprocess.run(['pdftotext','-f','1','-l','1','-layout',str(pdf),'-'],capture_output=True,text=True)
   if t.returncode:continue
   s=t.stdout
   if not ('한국어' in s and '엑솔타 코팅 시스템즈 코리아 유한회사' in s and re.search(r'물질\s*안전\s*보건\s*자료|화학제품과 회사에 관한 정보',s)):continue
   name=re.search(r'제품\s*(?:식별명|명칭|명)\s*:\s*(\S[^\r\n]*)',s)
   alt=re.search(r'다른 식별명\s*:\s*(\S[^\r\n]*)',s)
   dt=re.search(r'(최초\s*작성일자|최종\s*개정일자|개정일자)\s*:\s*([\d./-]+)',s)
   ver=re.search(r'(?:버전|버젼)\s*:\s*([\d.]+)',s)
   ident=re.search(r'MSDS\s*(?:제출\s*)?번호\s*:\s*(AA\d{5}-\d{10})',s)
   if not (name and dt and ver and ident): continue
   code=Path(f).stem.split('_AXTA')[0]
   product_name=re.split(r'\s+MSDS\s*번호',name[1],maxsplit=1)[0].strip()
   if norm(code)!=norm(product_name) and not (alt and re.search(r'(?<![a-zA-Z0-9])'+re.escape(code)+r'(?![a-zA-Z0-9])',alt[1],re.I)):continue
   if ident[1] in seen:continue
   name=product_name; seen.add(ident[1]); known_pdf.add(h);live_links.add(decoded)
   row={'brand':brand,'id':ident[1],'name':name,'title':name,'code':code,'company':'엑솔타 코팅 시스템즈 코리아 유한회사','manufacturer':'','date':dt[2],'date_label':re.sub(r'\s+',' ',dt[1]),'version':ver[1],'submission':ident[1],'url':u,'origin':page,'sha256':h}
   out.write(json.dumps(row,ensure_ascii=False)+'\n');out.flush();verified+=1
   print(verified,brand,code,ident[1],flush=True)
print('New verified exact products:',verified)
