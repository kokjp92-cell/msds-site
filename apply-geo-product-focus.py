#!/usr/bin/env python3
"""Conservative GEO pilot for the audited MSDS Moa product pages.

Dry run by default. Run against the current deployed/exported site tree, not the
partial GitHub checkout. No downloads, web requests, generated hazard claims,
file deletion, or automatic merging of unreviewed duplicate candidates.
"""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
import hashlib
import json
import os
import re
import shutil
import tempfile
import xml.etree.ElementTree as ET

ORIGIN = 'https://msdsmoa.com/'
REVIEW = 'msds-reviewed-examples.html'
PREFERRED = 'products/33c765909892667051dcfefb.html'
ALIAS = 'products/fbb1622ddc16355f992ea1cc.html'
THINNER = 'products/952db7823f9b495d716a2212.html'
SIKA = 'products/04b52692a4c8838165cbbd87.html'
KIXX_PDF = 'https://www.kixxoil.com/files/2026/2/17706109842713rK6NleUORxw2C8Uk-3203815.pdf'
CK_PDF = 'https://www.ckpc.co.kr/cm/fileDownMan.ck?attcFilSn=10035'
SIKA_PDF = 'https://kor.sika.com/dam/dms/kr01/0/MSDS%20Sikafloor%C2%AE%20E-Lining%20%28A%29_KR_v1_260402_AA09999-0000000244.pdf'

@dataclass(frozen=True)
class Spec:
    heading: str
    title: str
    description: str
    answer: str
    required: tuple[str, ...]
    source: str
    old_heading: str

KIXX = Spec(
    'GS칼텍스 Kixx RD HD 46 MSDS 다운로드',
    'Kixx RD HD 46 MSDS 국문 (구 Rando HD 46) | GS칼텍스 | MSDS 모아',
    'GS칼텍스 Kixx RD HD 46(구 Rando HD 46) 국문 MSDS. 목록번호 LB2767, 원문 개정일 2025-12-31. 제조사 공식 PDF 및 점도·접미어 비교.',
    '<strong>Kixx RD HD 46 (구 Rando HD 46)</strong> — GS칼텍스 국문 MSDS. 원문 목록번호 LB2767, 개정일 2025-12-31. 일반 46과 46 (P)·46 PHS·46 FP는 서로 다른 문서이므로 라벨과 목록번호를 확인하세요.',
    ('Kixx RD HD 46(구 Rando HD 46)', 'LB2767', '2025-12-31', '국문 MSDS'),
    KIXX_PDF, 'GS칼텍스 Kixx Kixx RD HD · 46 MSDS 다운로드')
SPECS = {
    PREFERRED: KIXX,
    ALIAS: KIXX,
    THINNER: Spec(
        '조광페인트 신나 402(하) MSDS 다운로드',
        '조광페인트 신나 402(하) MSDS (TTA157) | MSDS 모아',
        '조광페인트 신나 402(하) MSDS 원문 경로. 제품코드 TTA157, MSDS 번호 AA02666-0000003853. 신나 374 및 402(동)과 구분하세요.',
        '<strong>조광페인트 신나 402(하)</strong> — 제품코드 TTA157, MSDS 번호 AA02666-0000003853. 2026-12-14에 공식 목록과 원문 첫 페이지의 식별정보를 대조한 기록입니다. 신나 374(TTA125) 및 402(동)과 구분하세요.',
        ('신나 402', 'TTA157', 'AA02666-0000003853'), CK_PDF,
        '조광페인트 신나 402 (하) MSDS 다운로드'),
    SIKA: Spec(
        '씨카코리아 Sikafloor E-Lining Part A MSDS 다운로드',
        'Sikafloor E-Lining Part A 국문 MSDS (AA09999-0000000244) | MSDS 모아',
        '씨카코리아 Sikafloor E-Lining Part A(A) 국문 SDS. MSDS 제출번호 AA09999-0000000244, 내부 SDS 번호 100000073117, 개정일 2026-04-02. 공식 PDF 및 A/B 구분.',
        '<strong>Sikafloor E-Lining Part A (A)</strong> — 씨카코리아 국문 SDS. MSDS 제출번호 AA09999-0000000244, 내부 SDS 번호 100000073117, 개정일 2026-04-02. Part B 또는 201 Clear (A)와 다른 문서이므로 용기 라벨을 대조하세요.',
        ('Sikafloor® E-Lining Part A', 'AA09999-0000000244', '100000073117', '2026-04-02', '국문 SDS'),
        SIKA_PDF, '씨카코리아 Sikafloor® E-Lining (A) MSDS 다운로드'),
}
ATTR = re.compile(r'''([\w:-]+)\s*=\s*(["'])(.*?)\2''', re.S)
HEAD = re.compile(r'<head\b[^>]*>.*?</head\s*>', re.I | re.S)
TITLE = re.compile(r'<title\b[^>]*>(.*?)</title\s*>', re.I | re.S)
H1 = re.compile(r'(<h1\b[^>]*>)(.*?)(</h1\s*>)', re.I | re.S)
PARAGRAPH = re.compile(r'(<p\b[^>]*>)(.*?)(</p\s*>)', re.I | re.S)
ANCHOR = re.compile(r'<a\b[^>]*>', re.I | re.S)
PROTECTED = re.compile(r'(<(?:script|style)\b[^>]*>.*?</(?:script|style)\s*>)', re.I | re.S)
SOURCE_ANCHOR = re.compile(r'<a\b([^>]*)>(.*?)</a\s*>', re.I | re.S)
SEO_GRAPH = re.compile(r'(<script\b[^>]*\bid="seo-v86"[^>]*>)(.*?)(</script\s*>)', re.I | re.S)
URL_ELEMENT = re.compile(r'<(?:[\w.-]+:)?url(?:\s[^>]*)?>.*?</(?:[\w.-]+:)?url\s*>', re.S | re.I)
TAG = re.compile(r'<(?:link|meta)\b[^>]*>', re.I | re.S)


def attrs(tag):
    return {k.lower(): unescape(v) for k, _, v in ATTR.findall(tag)}


def plain(s):
    return ' '.join(unescape(re.sub(r'<[^>]*>', ' ', s)).split())


def primary_sources(text):
    marked, legacy = [], []
    for chunk in PROTECTED.split(text)[::2]:
        for match in SOURCE_ANCHOR.finditer(chunk):
            a = attrs(match[1])
            href = a.get('href', '')
            if a.get('data-msds-primary-source') == '1':
                marked.append(href)
            elif 'action' in a.get('class', '').split() and href.startswith(('https://', 'http://')):
                label = plain(match[2]).rstrip(' ↗')
                if re.fullmatch(r'(?:국문 |영문 )?(?:MSDS|SDS)(?: PDF)? (?:다운로드|열기)', label):
                    legacy.append(href)
    return marked or legacy


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.primary = primary_sources(html)
        self.canonical = []
        self.robots = []
        self.text = []
        self.hidden = 0
        self.feed(html)

    def handle_starttag(self, tag, raw):
        a = dict(raw)
        if tag in ('script', 'style'):
            self.hidden += 1
        if tag == 'link' and 'canonical' in (a.get('rel') or '').lower().split():
            self.canonical.append(a.get('href', ''))
        if tag == 'meta' and (a.get('name') or '').lower() in ('robots','googlebot','bingbot'):
            self.robots.append(a.get('content') or '')

    def handle_endtag(self, tag):
        if tag in ('script', 'style') and self.hidden:
            self.hidden -= 1

    def handle_data(self, text):
        if not self.hidden:
            self.text.append(text)


def strict_match(pattern, text, description):
    found = list(pattern.finditer(text))
    if len(found) != 1:
        raise ValueError(f'Expected one {description}, found {len(found)}')
    return found[0]


def change_meta(head, attr_name, key, val):
    found = [m for m in TAG.finditer(head) if m[0].lower().startswith('<meta') and attrs(m[0]).get(attr_name) == key]
    if len(found) != 1:
        raise ValueError(f'Expected one meta {key}, found {len(found)}')
    m = found[0]
    new = f'<meta {attr_name}="{key}" content="{escape(val, quote=True)}">'
    return head[:m.start()] + new + head[m.end():]


def replace_canonical(head, target):
    candidates = [m for m in TAG.finditer(head) if 'canonical' in attrs(m[0]).get('rel','').lower().split()]
    if len(candidates) != 1:
        raise ValueError('Expected exactly one existing canonical')
    m = candidates[0]
    return head[:m.start()] + f'<link rel="canonical" href="{ORIGIN + target}">' + head[m.end():]


def sync_seo_graph(head, name, target, spec):
    matches = list(SEO_GRAPH.finditer(head))
    if not matches:
        return head
    match = strict_match(SEO_GRAPH, head, 'seo-v86 graph')
    graph = json.loads(match[2])
    current, canonical = ORIGIN + name, ORIGIN + target
    for node in graph['@graph']:
        if node.get('@type') == 'WebPage' and node.get('url') in (current, canonical):
            node.update(url=canonical, name=spec.heading, description=spec.description)
            node['@id'] = canonical + '#webpage'
            if isinstance(node.get('breadcrumb'), dict):
                node['breadcrumb']['@id'] = canonical + '#breadcrumb'
        if node.get('@type') == 'BreadcrumbList' and node.get('@id') in (
            current + '#breadcrumb', canonical + '#breadcrumb'
        ):
            node['@id'] = canonical + '#breadcrumb'
            for entry in node.get('itemListElement', []):
                if entry.get('item') in (current, canonical):
                    entry.update(item=canonical, name=spec.heading)
    payload = json.dumps(graph, ensure_ascii=False, separators=(',', ':'))
    payload = payload.replace('<', chr(92) + 'u003c')
    return head[:match.start(2)] + payload + head[match.end(2):]


def verify_product(text, name, spec):
    page = Page(text)
    joined = ' '.join(' '.join(page.text).split())
    if any(token not in joined for token in spec.required):
        missing = [token for token in spec.required if token not in joined]
        raise ValueError(f'Unexpected document identity: {name}: {missing}')
    if page.primary != [spec.source]:
        raise ValueError(f'Primary source changed for {name}: {page.primary!r}. Recheck original before editing.')
    allowed = {ORIGIN + name}
    if name == ALIAS:
        allowed.add(ORIGIN + PREFERRED)
    if len(page.canonical) != 1 or page.canonical[0] not in allowed:
        raise ValueError(f'Unexpected existing canonical for {name}: {page.canonical!r}')
    if any(re.search(r'\bnoindex\b', v, re.I) for v in page.robots):
        raise ValueError(f'Page has noindex: {name}')
    return page


def transform_product(text, name, spec):
    verify_product(text, name, spec)
    h1 = strict_match(H1, text, f'H1 in {name}')
    if plain(h1[2]) not in (spec.old_heading, spec.heading):
        raise ValueError(f'Unexpected H1 in {name}: {plain(h1[2])}')
    text = text[:h1.start()] + h1[1] + escape(spec.heading) + h1[3] + text[h1.end():]
    answers = [m for m in PARAGRAPH.finditer(text) if 'msds-document-quick-answer' in attrs(m[1]).get('class','').split()]
    if len(answers) != 1:
        raise ValueError(f'Expected one existing quick-answer paragraph: {name}, got {len(answers)}')
    m = answers[0]
    # Retain all existing paragraph classes/styles; no new section or duplicate H1.
    answer = spec.answer
    if name == ALIAS:
        answer += f' 동일한 원문의 <a href="/{PREFERRED}" style="color:inherit;text-decoration:underline">대표 자료 페이지</a>도 확인할 수 있습니다.'
    text = text[:m.start()] + m[1] + answer + m[3] + text[m.end():]
    head_match = strict_match(HEAD, text, f'head in {name}')
    head = head_match[0]
    title = strict_match(TITLE, head, f'title in {name}')
    head = head[:title.start()] + '<title>' + escape(spec.title) + '</title>' + head[title.end():]
    for field,key,val in [('name','description',spec.description),('property','og:title',spec.title),('property','og:description',spec.description)]:
        head = change_meta(head,field,key,val)
    target = PREFERRED if name == ALIAS else name
    head = replace_canonical(head, target)
    head = sync_seo_graph(head, name, target, spec)
    text = text[:head_match.start()] + head + text[head_match.end():]
    # A verified document must retain its official download URL.
    verify_product(text,name,spec)
    return text


def site_path(root, name):
    p = root / name
    if p.is_symlink() or not p.is_file() or not p.resolve().is_relative_to(root):
        raise ValueError(f'Missing/unsafe path: {name}')
    return p


def relative_url(url):
    p=urlsplit(url)
    if p.scheme != 'https' or p.netloc != 'msdsmoa.com' or p.query or p.fragment:
        raise ValueError(f'Unexpected sitemap URL: {url}')
    path=p.path.lstrip('/') or 'index.html'
    if '..' in Path(path).parts or '\\' in path or '%' in path:
        raise ValueError(f'Unexpected sitemap path: {path}')
    return path+'index.html' if path.endswith('/') else path


def locs(xml):
    return [x.text.strip() for x in ET.fromstring(xml).iter() if x.tag.rsplit('}',1)[-1]=='loc' and x.text]


def sitemap_inputs(root):
    raw=site_path(root,'sitemap.xml').read_bytes().decode('utf-8')
    children=locs(raw)
    if not children or not all(relative_url(x).endswith('.xml') for x in children):
        raise ValueError('Expected current sitemap index with XML shards')
    sheets={relative_url(x):site_path(root,relative_url(x)).read_bytes().decode('utf-8') for x in children}
    page_names=set()
    hits=Counter()
    for xml in sheets.values():
        for loc in locs(xml):
            path=relative_url(loc)
            hits[path]+=1
            if path.endswith('.html'):
                page_names.add(path)
    if hits[PREFERRED] != 1:
        raise ValueError('Preferred product not uniquely listed in sitemap; inspect before removing alias')
    return sheets,page_names,hits


def drop_alias(xml):
    old=locs(xml)
    target=ORIGIN+ALIAS
    if target not in old:
        return xml
    def transform(m):
        loc=re.search(r'<(?:[\w.-]+:)?loc\b[^>]*>(.*?)</(?:[\w.-]+:)?loc\s*>',m[0],re.I|re.S)
        return '' if loc and unescape(loc[1]).strip()==target else m[0]
    new=URL_ELEMENT.sub(transform,xml)
    if locs(new)!=[x for x in old if x!=target]:
        raise ValueError('Unexpected sitemap changes')
    return new


def points_to_alias(href, name):
    try:
        p=urlsplit(urljoin(ORIGIN+name,href))
        return p.scheme=='https' and p.netloc=='msdsmoa.com' and p.path=='/'+ALIAS and not p.query and not p.fragment
    except ValueError:
        return False


def transform_links(text, name):
    if Path(ALIAS).name not in text:
        return text,0
    # Remove only a simple adjacent-product list item pointing back to itself.
    if name==PREFERRED:
        li=re.compile(r'<li\b[^>]*>\s*(<a\b[^>]*>)[^<]*</a\s*>\s*</li\s*>',re.I|re.S)
        text=li.sub(lambda m:'' if points_to_alias(attrs(m[1]).get('href',''),name) else m[0],text)
    count=0
    def rewrite(m):
        nonlocal count
        if not points_to_alias(attrs(m[0]).get('href',''),name):
            return m[0]
        count+=1
        return re.sub(r'''(\bhref\s*=\s*)(["'])(.*?)\2''',lambda x:x[1]+x[2]+'/'+PREFERRED+x[2],m[0],count=1,flags=re.I|re.S)
    # Do not rewrite string literals or templates inside scripts/styles.
    pieces=PROTECTED.split(text)
    return "".join(ANCHOR.sub(rewrite,p) if i%2==0 else p for i,p in enumerate(pieces)),count


def atomic_write(path, data, restore_stat=None):
    st=path.stat()
    fd,tmp=tempfile.mkstemp(prefix='.geo-',dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(data)
        os.chmod(tmp,st.st_mode&0o777)
        if os.geteuid()==0:
            os.chown(tmp,st.st_uid,st.st_gid)
        if restore_stat is not None:
            os.utime(tmp,ns=(restore_stat.st_atime_ns,restore_stat.st_mtime_ns))
        os.replace(tmp,path)
    finally:
        Path(tmp).unlink(missing_ok=True)


def make_plan(root, audit_duplicates=True):
    sheets,listed,hits=sitemap_inputs(root)
    reviewed=site_path(root,REVIEW).read_text(encoding='utf-8')
    if not all(x in plain(reviewed) for x in ('2026년 12월 14일','TTA157','AA02666-0000003853')):
        raise ValueError('Prior documented 402 source check not found; do not infer a date')
    targets={name:site_path(root,name).read_text(encoding='utf-8') for name in SPECS}
    # Both Kixx variants must have the same recorded manufacturer URL AND identity.
    for name,spec in SPECS.items():
        verify_product(targets[name],name,spec)
    planned={}; walked=0; rewrites=0; missing=[]; groups=defaultdict(list)
    names=listed|set(targets)|{p.relative_to(root).as_posix() for p in (root/'products').glob('*.html')}|{p.name for p in root.glob('*.html')}
    for name in sorted(names):
        p=root/name
        if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(root):
            missing.append(name);continue
        old=p.read_bytes(); text=old.decode('utf-8'); new=text
        if name in SPECS:
            new=transform_product(new,name,SPECS[name])
        new,count=transform_links(new,name);rewrites+=count;walked+=1
        if audit_duplicates and name.startswith('products/'):
            sources = primary_sources(text)
            if len(sources)==1 and sources[0].startswith(('http://','https://')):
                groups[sources[0]].append(name)
        if new!=text:
            planned[name]=(hashlib.sha256(old).hexdigest(),new.encode('utf-8'))
    if missing:
        raise ValueError(f'{len(missing)} listed pages missing/unsafe; use a complete export. Examples: {missing[:5]}')
    for name,old in sheets.items():
        new=drop_alias(old)
        if new!=old:
            planned[name]=(hashlib.sha256(old.encode()).hexdigest(),new.encode())
    candidates=[{'primary_source':source,'pages':sorted(pages)} for source,pages in groups.items() if len(pages)>1 and set(pages)!={PREFERRED,ALIAS}]
    candidates.sort(key=lambda g:(-len(g['pages']),g['primary_source']))
    report={'checked_html':walked,'changed_files':sorted(planned),'updated_internal_links':rewrites,'alias_sitemap_entries_removed':hits[ALIAS],'preferred':PREFERRED,'accessible_alias':ALIAS,'other_same_primary_url_candidates':candidates,'warning':'Candidate groups are not proven duplicates; compare product, code, language, country, version and PDF before any consolidation.'}
    return planned,report


def apply_plan(root,plan):
    # Detect concurrent edits before ANY write; back up originals outside web root.
    for name,(digest,_) in plan.items():
        if hashlib.sha256(site_path(root,name).read_bytes()).hexdigest()!=digest:
            raise RuntimeError(f'Concurrent edit before apply: {name}')
    backup=Path(tempfile.mkdtemp(prefix='msdsmoa-geo-focus-',dir=root.parent))
    written=[]
    try:
        for name,(digest,new) in sorted(plan.items()):
            path=site_path(root,name)
            old=path.read_bytes()
            if hashlib.sha256(old).hexdigest()!=digest:
                raise RuntimeError(f'Concurrent edit: {name}')
            saved=backup/name;saved.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,saved)
            stat=path.stat();atomic_write(path,new);written.append((path,saved,stat))
        # Reparse each target and check every official URL after writing.
        for name,spec in SPECS.items():
            text=site_path(root,name).read_text(encoding='utf-8')
            page=verify_product(text,name,spec)
            if page.canonical!=[ORIGIN+(PREFERRED if name==ALIAS else name)]:
                raise ValueError(f'Unexpected final canonical: {name}')
        _,_,hits=sitemap_inputs(root)
        if hits[ALIAS]:raise ValueError('Alias still listed in sitemap')
    except BaseException:
        for path,saved,stat in reversed(written):atomic_write(path,saved.read_bytes(),stat)
        raise
    return backup


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site',type=Path,help='Current complete site root containing products/ and sitemap.xml')
    parser.add_argument('--apply',action='store_true',help='Write after checks; default is dry run')
    parser.add_argument('--report',type=Path,help='Optional JSON audit report outside the web root (new file only)')
    parser.add_argument('--skip-duplicate-audit',action='store_true',help='Skip collecting other matching primary source URL candidates')
    args=parser.parse_args();root=args.site.resolve()
    if args.report and (args.report.exists() or args.report.resolve().is_relative_to(root)):
        parser.error('--report must be a new path outside the site root')
    plan,report=make_plan(root,not args.skip_duplicate_audit)
    print(json.dumps({k:v for k,v in report.items() if k not in ('changed_files','other_same_primary_url_candidates')},ensure_ascii=False,indent=2))
    print(f'Files to update: {len(plan):,}; other same-source groups (review only): {len(report["other_same_primary_url_candidates"]):,}')
    for name in report['changed_files'][:20]:print(' ',name)
    if args.report:
        with args.report.open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
    if args.apply and plan:print('APPLIED; backup:',apply_plan(root,plan))
    else:print('No site files changed.' if not plan or not args.apply else '')

if __name__=='__main__':main()
