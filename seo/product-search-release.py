#!/usr/bin/env python3
"""MSDS Moa post-build product search checks. Dry-run unless --apply."""
import argparse, collections, hashlib, html, json, os, re, stat, sys, tempfile, unicodedata
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, urljoin
import xml.etree.ElementTree as ET

ORIGIN = 'https://msdsmoa.com/'
NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'
P = re.compile(r'products/[a-f0-9]{24}\.html\Z')
M = re.compile(r'manufacturer-[a-z0-9-]+\.html\Z')
GENERIC = {'상세', '상세 보기', '상세보기', '제품 상세', '제품 상세 보기', '자세히 보기', '보기', 'MSDS', 'SDS'}

def squash(s):
    return ' '.join(s.split())

def key(s):
    return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold() if c.isalnum())

def plain(s):
    return squash(html.unescape(re.sub(r'<[^>]*>', '', s)))

def route(href, parent='index.html'):
    if not href or href.startswith(('#', '?')): return None
    u=urlsplit(urljoin(ORIGIN+parent,href))
    if u.scheme!='https' or u.netloc!='msdsmoa.com' or u.query: return None
    return u.path.lstrip('/') or 'index.html'

class Page(HTMLParser):
    def __init__(self,s):
        super().__init__(convert_charrefs=True)
        self.links=[]; self.canon=[]; self.robots=[]
        self.hidden=0; self.anchor=None; self.text=[]
        self.feed(s); self.close()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag in ('script','style','template','noscript'): self.hidden+=1
        if self.hidden: return
        if tag=='link' and 'canonical' in (a.get('rel') or '').lower().split(): self.canon.append(a.get('href') or '')
        if tag=='meta' and (a.get('name') or '').lower() in ('robots','googlebot','yeti','bingbot'):
            self.robots.extend(re.split(r'[\s,]+',(a.get('content') or '').lower()))
        if tag=='a' and a.get('href'):
            self.anchor=a['href'];self.text=[]
    def handle_data(self,s):
        if not self.hidden and self.anchor is not None: self.text.append(s)
    def handle_endtag(self,tag):
        if tag in ('script','style','template','noscript') and self.hidden: self.hidden-=1
        if tag=='a' and self.anchor is not None:
            self.links.append((self.anchor,squash(''.join(self.text))))
            self.anchor=None

def read(root, rel):
    p=root/rel
    if p.resolve()!=p or not p.is_file(): return None
    return p.read_bytes().decode('utf-8')

def texts(s,tag):
    return [plain(t) for t in re.findall(r'<'+tag+r'\b[^>]*>(.*?)</'+tag+r'\s*>',s,re.I|re.S)]

META = re.compile(r'<meta\s+name="description"\s+content="([^"]*)"\s*/?>',re.I)
PAIR = re.compile(r'<dt\b[^>]*>(.*?)</dt>\s*<dd\b[^>]*>(.*?)</dd>',re.I|re.S)

def identity(s):
    # Use only the public main document card. Never infer a substance from words or aliases.
    part=re.search(r'<section\b[^>]*>\s*<h2>공식 물질안전보건자료</h2>(.*?)</section>',s,re.S)
    if not part: return None
    fields={plain(a):plain(b) for a,b in PAIR.findall(part[1])}
    company=fields.get('제조사·브랜드',''); product=fields.get('제품명','')
    if not company or not product or len(company)>150 or len(product)>400: return None
    return company,product,fields.get('자료 정보','')

def inspect(s, rel):
    p=Page(s)
    if {'noindex','none'}.intersection(p.robots): return 'excluded_robots',None
    if p.canon!=[ORIGIN+rel]:
        return ('excluded_alias' if len(p.canon)==1 and P.fullmatch(route(p.canon[0]) or '') else 'invalid_canonical'),None
    ident=identity(s)
    if not ident: return 'unrecognized_document_card',None
    title=texts(s,'title'); heading=texts(s,'h1')
    if len(title)!=1 or len(heading)!=1: return 'missing_or_duplicate_heading',None
    return 'ok',(ident,title[0],heading[0])

def missing_parts(text, company, product):
    k=key(text.split(' | MSDS 모아')[0])
    return any(x not in k for x in (key(company),key(product),'msds'))

def patch_detail(src, ident, title, heading):
    company,product,info=ident
    base=f'{company} {product} MSDS'
    # Do not replace existing product names, verified identifiers or published wording.
    # Repair only empty/generic headings; nontrivial mismatches stay in the audit.
    def generic(s):
        return key(s.split(' | MSDS 모아')[0]) in ('','msds','sds','제품상세','공식물질안전보건자료')
    if generic(title):
        src=re.sub(r'<title\b[^>]*>.*?</title>',lambda _:f'<title>{html.escape(base)} | MSDS 모아</title>',src,count=1,flags=re.I|re.S)
    if generic(heading):
        src=re.sub(r'(<h1\b[^>]*>).*?(</h1>)',lambda m:m[1]+html.escape(base)+m[2],src,count=1,flags=re.I|re.S)
    if META.search(src) and not squash(html.unescape(META.search(src)[1])):
        desc=f'{base}. '+(info+'. ' if info else '')+'제품 라벨과 비교하고 등록된 자료 경로를 확인하세요.'
        src=META.sub(lambda _:f'<meta name="description" content="{html.escape(desc)}">',src,count=1)
    if (generic(title) or generic(heading)) and texts(src,'h1')==[base]:
        def structured(match):
            obj=json.loads(match[2])
            for n in obj.get('@graph',[]):
                if n.get('@type')=='WebPage': n['name']=base
                if n.get('@type')=='BreadcrumbList' and n.get('itemListElement'):
                    n['itemListElement'][-1]['name']=base
            return match[1]+json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+match[3]
        src=re.sub(r'(<script type="application/ld\+json" id="seo-v86">)(.*?)(</script>)',structured,src,count=1,flags=re.S)
    return src

ANCHORS=re.compile(r'(<a\b[^>]*\bhref="([^"]+)"[^>]*>)([^<>]+)(</a>)',re.I)

def sitemap(root):
    xml=read(root,'sitemap.xml')
    if xml is None: raise ValueError('missing sitemap.xml')
    tree=ET.fromstring(xml)
    if tree.tag!='{'+NS+'}urlset': raise ValueError('unexpected sitemap format; no write')
    entries=[x.text for x in tree.iter('{'+NS+'}loc')]
    if len(entries)!=len(set(entries)): raise ValueError('duplicate sitemap entries; no write')
    if xml.count('</urlset>')!=1: raise ValueError('unexpected sitemap closing tag')
    return xml,set(entries)

def run(root, args):
    xml, urls=sitemap(root)
    lists=sorted(p.name for p in root.glob('manufacturer-*.html') if M.fullmatch(p.name))
    if not lists or read(root,'manufacturers.html') is None: raise ValueError('missing manufacturers.html or manufacturer-*.html')
    # Graph from real hrefs, not from sitemap or JavaScript results.
    starts=['index.html','manufacturers.html']
    pages={}
    refs=collections.defaultdict(set)
    graph={}
    for rel in starts+lists:
        src=read(root,rel)
        if src is None: continue
        pages[rel]=src
        links={r for h,_ in Page(src).links if (r:=route(h,rel))}
        graph[rel]=links
        for p in links:
            if P.fullmatch(p): refs[p].add(rel)
    reached=set(starts)
    todo=starts[:]
    while todo:
        for n in graph.get(todo.pop(),()):
            if n in graph and n not in reached: reached.add(n);todo.append(n)
    public_inventory={u[len(ORIGIN):] for u in urls if u.startswith(ORIGIN) and P.fullmatch(u[len(ORIGIN):])}
    products=sorted(set(refs)|public_inventory|{f'products/{p.name}' for p in (root/'products').glob('*.html') if P.fullmatch(f'products/{p.name}')})
    stats=collections.Counter()
    examples=collections.defaultdict(list)
    def record(k,v):
        stats[k]+=1
        if len(examples[k])<20: examples[k].append(v)
    edits={}
    identity_map={}
    additions=[]
    for rel in products:
        src=read(root,rel)
        if src is None:
            record('missing_local_file',rel);continue
        state,data=inspect(src,rel)
        if state!='ok':
            record(state,rel)
            if rel in public_inventory: record('sitemap_url_needs_review',rel)
            continue
        stats['self_canonical_products_checked']+=1
        ident,title,heading=data
        anchor=any(M.fullmatch(x) and x in reached for x in refs.get(rel,()))
        if not anchor: record('no_reachable_manufacturer_link',rel)
        if missing_parts(title,*ident[:2]) or missing_parts(heading,*ident[:2]):
            record('title_or_heading_needs_review',rel)
        description=META.search(src)
        if not description or not squash(html.unescape(description[1])):
            record('description_missing_or_empty',rel)
        fixed=patch_detail(src,ident,title,heading)
        if fixed!=src:
            edits[rel]=(src,fixed)
            _,data=inspect(fixed,rel); _,title,heading=data
        if missing_parts(title,*ident[:2]) or missing_parts(heading,*ident[:2]): continue
        if anchor:
            identity_map[rel]=ident
            if rel not in public_inventory: additions.append(rel)
    failures=[]
    for rel in args.require:
        if not P.fullmatch(rel) or rel not in identity_map or (rel not in public_inventory and rel not in additions):
            failures.append(rel)
    if failures: raise ValueError('required product not publishable: '+', '.join(failures))
    for rel,src in pages.items():
        if not M.fullmatch(rel) or rel not in reached: continue
        def link(match):
            target=route(match[2],rel)
            if target not in identity_map or plain(match[3]) not in GENERIC: return match[0]
            co,product,_=identity_map[target]
            return match[1]+html.escape(f'{product} MSDS')+match[4]
        fixed=ANCHORS.sub(link,src)
        if fixed!=src: edits[rel]=(src,fixed)
    if additions:
        if len(urls)+len(additions)>50000:
            raise ValueError('sitemap would exceed 50,000 URLs; split sitemap before writing')
        xmlplus=''.join(f'<url><loc>{ORIGIN}{p}</loc></url>' for p in sorted(additions))
        new=xml.replace('</urlset>',xmlplus+'</urlset>')
        ET.fromstring(new)
        edits['sitemap.xml']=(xml,new)
    report=dict(manufacturer_pages=len(lists),reachable_manufacturer_pages=len(reached.intersection(lists)), sitemap_products=len(public_inventory),products_discovered=len(products),checks=dict(stats),examples=dict(examples), sitemap_additions=len(additions),planned_files=len(edits))
    if args.report:
        path=args.report.resolve()
        if path.is_relative_to(root): raise ValueError('write the report outside the public webroot')
        path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    visible={k:v for k,v in report.items() if k!='examples'} if args.report else report
    print(json.dumps(visible,ensure_ascii=False,indent=2))
    if args.report: print('Report:',args.report.resolve())
    if not args.apply: print('DRY RUN ONLY');return
    if len(edits)>args.max_changes:
        raise ValueError(f'{len(edits)} changes exceeds reviewed cap {args.max_changes}')
    if not edits: print('NO CHANGES NEEDED');return
    execute(root,edits)

def execute(root, edits):
    backup=Path(tempfile.mkdtemp(prefix='msdsmoa-search-release-',dir='/var/tmp'))
    staged=[]
    try:
        for rel,(old,new) in edits.items():
            p=root/rel
            if read(root,rel)!=old: raise ValueError(f'site changed during planning: {rel}')
            st=p.stat()
            b=backup/rel;b.parent.mkdir(parents=True,exist_ok=True);b.write_text(old,encoding='utf-8')
            with tempfile.NamedTemporaryFile(dir=p.parent,prefix='.moa-seo-',delete=False) as f:
                staged.append((Path(f.name),p))
                f.write(new.encode('utf-8'));f.flush();os.fsync(f.fileno())
                now=os.fstat(f.fileno())
                if (now.st_uid,now.st_gid)!=(st.st_uid,st.st_gid): os.fchown(f.fileno(),st.st_uid,st.st_gid)
                os.fchmod(f.fileno(),stat.S_IMODE(st.st_mode))
        if any(read(root,rel)!=old for rel,(old,_) in edits.items()):
            raise ValueError('site changed during staging; nothing written')
        print('Backup:',backup,flush=True)
        for tmp,p in staged: os.replace(tmp,p)
    finally:
        for tmp,_ in staged: tmp.unlink(missing_ok=True)
    print(f'APPLIED: {len(edits)} files')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('webroot',type=Path)
    cli.add_argument('--apply',action='store_true')
    cli.add_argument('--report',type=Path)
    cli.add_argument('--max-changes',type=int,default=50)
    cli.add_argument('--require',action='append',default=[],metavar='PRODUCT_PATH',help='fail if a newly published detail cannot meet the search checklist; can be repeated')
    try:
        a=cli.parse_args()
        run(a.webroot.resolve(strict=True),a)
    except (OSError,ValueError,ET.ParseError) as e:
        sys.exit(f'STOP: {e}')
