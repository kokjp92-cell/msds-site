import pathlib as pl,json,re,collections as c,unicodedata as ud,xml.etree.ElementTree as X
from urllib.parse import urlsplit,unquote
from hashlib import sha256
S=next(pl.Path('.').glob('home-search*')).read_text()
I=next(pl.Path('.').glob('detail-index*')).read_text()
D=json.JSONDecoder()
def read(s,key):return D.raw_decode(s[s.index(key)+len(key):].lstrip())[0]
rows=[dict(zip(('company','name','url','detail'),row)) for row in read(S,'const catalog =')]
for m in re.finditer(r'products\.push\(\.\.\.\[',S):
 rows.extend(D.raw_decode(S[m.end()-1:])[0])
for slug,company in [('samhwa','삼화페인트'),('noroo','노루페인트'),('kcc','KCC'),('3m','한국쓰리엠')]:
 for r in json.loads(pl.Path(f'{slug}-products.json').read_bytes()):
  rows.append({**r,'company':company,'source':slug})
assert len(rows)==49448 and all(r.get('company') and r.get('name') for r in rows)
detail={tuple(json.loads(k)):v for k,v in read(I,'window.msdsDetailIndex=').items()}
def loc(f):return [x.text for x in X.parse(f).findall('.//{*}loc')]
maps=[u.rsplit('/',1)[-1] for u in loc('sitemap.xml')]
sitemap={u for f in maps for u in loc(f)}
base='https://msdsmoa.com'
paths={urlsplit(u).path for u in sitemap if '/products/' in u}
for r in rows:
 r['page']=detail.get((r['company'],r['name']),'')
def n(s):
 s=ud.normalize('NFKC',s).casefold()
 s=re.sub(r'[‐‑‒–—−]','-',s)
 return re.sub(r'\s+',' ',s).strip()
def fd(g):
 return [dict(r) for r in g]
names=c.defaultdict(list)
samesupplier=c.defaultdict(list)
for r in rows:
 names[n(r['name'])].append(r)
 samesupplier[(n(r['company']),n(r['name']))].append(r)
cross={a:g for a,g in names.items() if len(set(n(x['company']) for x in g))>1}
multilink={str(a):g for a,g in samesupplier.items() if len({x.get('url','') for x in g if x.get('url')})>1}

# Only a clearly separated component or grade marker. Never merge names or infer equivalence.
PART=re.compile(r'(?:\(\s*(?P<p>[ab])\s*\)|<\s*(?P<q>[ab])부\s*>|(?<![a-z0-9가-힣])(?:part\s*(?P<t>[ab])|(?P<u>[ab])\s*부|(?P<h>주제|경화제)|(?P<w>base|hardener|curing agent))(?=$|[^a-z0-9가-힣]))',re.I)
CONC=re.compile(r'(?<!\d)([<>≥≤≈~]?\s*\d+(?:[.,]\d+)?(?:\s*[-~～–]\s*\d+(?:[.,]\d+)?)?\s*%|\d+(?:\.\d+)?\s*(?:mol(?:/l)?|normality|ppm|wt%))(?=$|[^a-z0-9])',re.I)
COLOR=re.compile(r'(?:\s*[-–]\s*|\s*\(\s*)(흑색|백색|회색|흑|백|회|투명|검정|검정색|clear|black|white|gray|grey)\s*\)?$',re.I)
def family(r,tag):
 s=n(r['name'])
 rx={'components':PART,'strength':CONC,'colors':COLOR}[tag]
 m=list(rx.finditer(s))
 if len(m)!=1:return
 m=m[0]
 if tag=='components':
  v=next(x for x in m.groups() if x);v={'주제':'a','base':'a','경화제':'b','hardener':'b','curing agent':'b'}.get(v,v)
  if v not in 'ab':return
 else:v=m[1].replace(' ','')
 f=re.sub(r'[\s()\[\]<>._-]+',' ',s[:m.start()]+' '+s[m.end():]).strip()
 if len(f)>=3:return f,v
variants={}
for tag in ('components','strength','colors'):
 group=c.defaultdict(list)
 for r in rows:
  hit=family(r,tag)
  if hit:group[(r['company'],hit[0])].append((hit[1],r))
 variants[tag]={str(k):[{'variant':v,**r} for v,r in g] for k,g in group.items() if len({v for v,r in g})>=2}
def grade(r):
 if not re.search(r'(?:kixx|shell|에쓰오일|gs칼텍스|현대오일뱅크|윤활|쉘)',r['company'],re.I):return
 s=n(r['name'])
 m=re.fullmatch(r'(.{4,}?)[ ·-]+(\d{1,4}|[0-9]{1,2}w[- ]?\d{2})(?:\s*(?:(\(p\)|phs|fp)))?',s)
 if m:return m[1],m[2]+(m[3] or '')
gr=c.defaultdict(list)
for r in rows:
 hit=grade(r)
 if hit:gr[(r['company'],hit[0])].append((hit[1],r))
variants['lubricant_grades']={str(k):[{'variant':v,**r} for v,r in g] for k,g in gr.items() if len({v for v,r in g})>=2}
def file_link(r):
 url=r.get('url',''); z=urlsplit(url);p=z.path.lower()
 if not url:return ''
 if re.search(r'\.pdf$',p) or (p.endswith('/file') or 'download' in p or 'mediawebserver' in p):
  if z.scheme in ('https','http'):return url
 return ''
same_file=c.defaultdict(list)
for r in rows:
 f=file_link(r)
 if f:same_file[(r['company'],f)].append(r)
shared={str(a):g for a,g in same_file.items() if len(set(n(x['name']) for x in g))>1}
pairs={}
for k,groups in variants.items():
 pairs[k]={q:g for q,g in groups.items() if any(len({x['variant'] for x in h})>1 for h in c.defaultdict(list,((u,[x for x in g if file_link(x)==u]) for u in {file_link(x) for x in g} if u)).values())}
linked=sum(bool(r['page']) for r in rows)
missing_index_paths={r['page'] for r in rows if r['page'] and r['page'] not in paths}
matchedpaths={r['page'] for r in rows if r['page'] in paths}
summary={'catalog_rows':len(rows),'companies':len(set(r['company'] for r in rows)),'sitemap_urls':len(sitemap),'sitemap_product_urls':len(paths),'catalog_rows_with_exact_detail_index_key':linked,'unique_matched_sitemap_product_urls':len(matchedpaths),'index_paths_outside_sitemap':len(missing_index_paths),'cross_company_same_name_groups':len(cross),'same_company_same_name_different_links_groups':len(multilink),'same_company_distinct_names_same_file_link_groups':len(shared),'variant_groups':{k:len(v) for k,v in variants.items()},'opposite_variants_same_file_link_groups':{k:len(v) for k,v in pairs.items()}}
out={'summary':summary,'variant_groups':variants,'opposite_variants_same_file_link':pairs,'cross_company_same_name':cross,'same_company_same_name_different_links':multilink,'different_names_same_file_url':shared}
pl.Path('out.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps(summary,ensure_ascii=False,indent=2))
for k,groups in variants.items():
 print('\n',k)
 for q,g in list(groups.items())[:3]:print(q,[r['name'] for r in g][:7])
 print('examples with same purported file:')
 for q,g in list(pairs[k].items())[:5]: print(q,[(x['name'], x['url'][-90:]) for x in g][:8])
