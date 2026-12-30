import argparse
from html import escape, unescape
import os
from pathlib import Path
import re
import shutil
import tempfile

GUIDES = {
    "msds-practical-guides.html": (
        "제품 라벨과 MSDS 원문 1항에서 제품명·공급사·제품코드를 먼저 대조하세요. 일치하면 원문에 표시된 개정일·언어·적용 범위와 실제 작업에 필요한 항목을 확인하세요.",
        "제품 라벨과 MSDS 원문 1항에서 제품명·공급사·제품코드를 대조하는 방법입니다. 개정일, 언어, 주제·경화제 구분을 실제 등록 사례로 확인하세요.",
    ),
    "msds-label-check.html": (
        "용기 라벨의 제품명·공급사·제품 식별정보를 MSDS 원문 1항과 비교하세요. 제품명이 비슷하면 등급·제품코드·구성품 표시까지 대조하세요.",
        "용기 라벨의 제품명·공급사·제품코드를 MSDS 1항과 대조하는 방법입니다. 이름이 비슷한 제품과 제조사·공급사가 다르게 표시된 사례를 확인하세요.",
    ),
    "msds-components.html": (
        "도료나 접착제의 주제와 경화제는 각 용기에 적힌 제품명·코드로 문서를 찾으세요. 혼합 후 자료가 필요하다면 문서가 실제 혼합물과 작업 단계에 적용되는지 공급사에 확인하세요.",
        "도료·접착제의 주제와 경화제는 구성품별 이름과 코드로 MSDS를 찾으세요. 혼합 전후 문서의 적용 범위와 공급사 문의 요령을 안내합니다.",
    ),
    "msds-reading-order.html": (
        "제품 확인은 1항, 주요 유해성은 2항, 취급·보관은 7항, 노출 방지와 보호구는 8항에서 찾으세요. 응급조치·화재·누출 대응은 각각 4항·5항·6항을 확인하세요.",
        "MSDS에서 제품 정보는 1항, 유해성은 2항, 취급·보관은 7항, 보호구는 8항에서 확인하세요. 응급조치·화재·누출 정보가 있는 항목도 안내합니다.",
    ),
    "msds-version-language.html": (
        "MSDS 판본을 비교할 때는 자료실 게시일과 PDF 원문의 최종 개정일·개정번호를 구분하세요. 원문 언어와 적용 국가도 함께 확인하세요.",
        "자료실 게시일과 MSDS 원문의 작성일·최종 개정일·개정번호를 구분하세요. 언어와 적용 국가가 다른 SDS를 비교하는 방법을 사례로 확인할 수 있습니다.",
    ),
}

def replace_once(text, pattern, replacement):
    updated, count = re.subn(pattern, replacement, text, flags=re.S)
    if count != 1:
        raise ValueError(f"Expected one match for {pattern}, found {count}")
    return updated

def metadata(text, key, value, field="name"):
    pattern = rf'(<meta {field}="{re.escape(key)}" content=")[^"]*(")'
    return replace_once(text, pattern, lambda m: m[1] + escape(value, quote=True) + m[2])

def guide(text, answer, description):
    text = replace_once(text, r'(<h1[^>]*>.*?</h1>\s*)<p>.*?</p>',
                        lambda m: m[1] + '<p>' + escape(answer) + '</p>')
    text = metadata(text, "description", description)
    if 'property="og:description"' in text:
        text = metadata(text, "og:description", description, "property")
    return text

def publish(path, payload):
    fd, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as file:
            file.write(payload)
        shutil.copystat(path, temp)
        if os.geteuid() == 0:
            owner = path.stat()
            os.chown(temp, owner.st_uid, owner.st_gid)
        os.replace(temp, path)
    finally:
        Path(temp).unlink(missing_ok=True)

from collections import Counter
from urllib.parse import unquote, urlsplit
import hashlib
import xml.etree.ElementTree as ET

ORIGIN = "https://msdsmoa.com"
ATTR = re.compile(r"""([\w:-]+)\s*=\s*(["'])(.*?)\2""", re.S)
HEAD = re.compile(r'<head\b[^>]*>.*?</head\s*>', re.I | re.S)
TITLE = re.compile(r'<title\b[^>]*>(.*?)</title\s*>', re.I | re.S)
TAG = re.compile(r'<(?:meta|link)\b[^>]*>', re.I)
FIELD = re.compile(r'<(?:dt|th)\b[^>]*>(.*?)</(?:dt|th)>\s*<(?:dd|td)\b[^>]*>(.*?)</(?:dd|td)>', re.I | re.S)

def plain(value):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", value)).split())

def meta(head, name, property_name=False):
    key = 'property' if property_name else 'name'
    for tag in TAG.finditer(head):
        attrs = {n.lower(): unescape(v) for n, _, v in ATTR.findall(tag[0])}
        if attrs.get(key, '').lower() == name:
            yield tag, attrs.get("content", "")

def update_meta(head, key, value, optional=False):
    matches = list(meta(head, key, optional))
    if len(matches) > 1:
        return head
    if not matches and optional:
        return head
    field = 'property' if optional else 'name'
    tag = f'<meta {field}="{key}" content="{escape(value, quote=True)}">'
    if not matches:
        return head[:head.rindex('</')] + tag + head[head.rindex('</'):]
    match, existing = matches[0]
    if existing == value:
        return head
    return head[:match.start()] + tag + head[match.end():]

def parts(text):
    fields = {}
    for key, value in FIELD.findall(text):
        fields.setdefault(plain(key), plain(value))
    get = lambda *keys: next((fields[k] for k in keys if fields.get(k)), '')
    name = get('제품명','대조할 제품명')
    company = get('제조사·공급사','제조사·브랜드','등록 업체·브랜드·공급사')
    code = get('제품코드','등록 제품코드','등록 SDS 번호','자료 식별 코드')
    if code:
        name = name.removesuffix(f' ({code})')
        if len(code)>100 or code in {'미확인','확인 필요','제품명으로 식별','-'}:
            code=''
    return company, name, code, get('문서 범위','자료 정보','이동 경로 유형')

def source_path(url):
    parsed = urlsplit(url)
    if parsed.scheme not in {'http','https'} or parsed.netloc != 'msdsmoa.com' or parsed.query or parsed.fragment:
        return None
    path = unquote(parsed.path).lstrip('/')
    if '..' in Path(path).parts or '\\' in path:
        return None
    if not path or path.endswith('/'):
        path += 'index.html'
    return path

def public_paths(root):
    index = ET.parse(root / 'sitemap.xml')
    children = (x.text for x in index.iter() if x.tag.endswith('}loc'))
    listed = set()
    for url in children:
        path = source_path(url)
        if not path or not path.endswith('.xml'):
            continue
        tree = ET.parse(root / path)
        for item in tree.iter():
            if item.tag.endswith('}loc') and item.text:
                page = source_path(item.text)
                if page and page.endswith('.html'):
                    listed.add(page)
    products = {p.relative_to(root).as_posix() for p in (root/'products').glob('*.html')}
    return listed, products

def transform(text, name, public, reasons):
    match = HEAD.search(text)
    if not match:
        reasons['missing-head'] += 1
        return text

    head = match[0]
    robots = [value for key in ('robots','googlebot','bingbot') for _,value in meta(head,key)]
    if any(re.search(r'\bnoindex\b', value, re.I) for value in robots):
        reasons['noindex'] += 1
        return text
    canonical = []
    for tag in TAG.finditer(head):
        attrs = {k.lower(): unescape(v) for k,_,v in ATTR.findall(tag[0])}
        if 'canonical' in attrs.get('rel','').lower().split():
            canonical.append(attrs.get('href',''))
    if canonical and (len(canonical)!=1 or source_path(canonical[0])!=name):
        reasons['canonical-review'] += 1
        return text

    if name in GUIDES:
        text = guide(text, *GUIDES[name])
        match = HEAD.search(text)
        head = match[0]

    headings = [plain(s) for s in re.findall(r'<h1\b[^>]*>(.*?)</h1>',text,re.I|re.S)]
    title = TITLE.search(head)
    existing_title = plain(title[1]) if title else ''
    descs = list(meta(head,'description'))
    desc = plain(descs[0][1]) if len(descs)==1 else ''
    product = name.startswith('products/')
    if product:
        company, label, code, document = parts(text)
        if company and label:
            identity = f'{company} {label}' if not label.casefold().startswith(company.casefold()) else label
            qualifier = ('영문 ' if '영문' in document else '국문 ' if '국문' in document else '')
            if (not existing_title or company.casefold() not in existing_title.casefold()
                or '…' in existing_title or existing_title.endswith('...')):
                proposed = identity
                suffix = f' [{code}]' if code and code not in proposed and len(code)<=36 and len(proposed)<=36 else ''
                value=f'{proposed} {qualifier}MSDS{suffix} | MSDS 모아'
                head = TITLE.sub(lambda m:f'<title>{escape(value)}</title>',head,count=1) if title else head.replace('</head>',f'<title>{escape(value)}</title></head>',1)
                head=update_meta(head,'og:title',value,optional=True)
            if not desc or desc in {'MSDS','MSDS 다운로드','물질안전보건자료','공식 MSDS'}:
                detail = f'{identity}의 {qualifier}물질안전보건자료(MSDS)와 제조사 자료 경로를 확인하세요.'
                if code:
                    detail += f' 제품 식별번호 {code}.'
                head=update_meta(head,'description',detail)
                head=update_meta(head,'og:description',detail,optional=True)
        else:
            reasons['product-fields-review'] += 1
    elif not desc and headings:
        name_text=headings[0]
        if name.startswith('manufacturer-'):
            detail=f'{name_text}에서 등록 제품별 물질안전보건자료(MSDS)와 제조사 제공 경로를 확인하세요.'
        else:
            intro=re.search(r'</h1>\s*<p\b[^>]*>(.*?)</p>',text,re.I|re.S)
            detail=f'{name_text}. {plain(intro[1])}' if intro and plain(intro[1]) else ''
        if detail:
            head=update_meta(head,'description',detail)
            head=update_meta(head,'og:description',detail,optional=True)
    if not canonical and public:
        public_url=ORIGIN+'/'+name.removesuffix('index.html') if name=='index.html' or name.endswith('/index.html') else ORIGIN+'/'+name
        finish=head.rindex('</')
        head=head[:finish]+f'<link rel="canonical" href="{escape(public_url,quote=True)}">'+head[finish:]
    if len(list(meta(head,'description'))) != 1:
        reasons['description-review'] += 1
    return text[:match.start()]+head+text[match.end():]

def search_keys(text):
    head = HEAD.search(text)
    if not head:
        return "", ""
    title = TITLE.search(head[0])
    desc = list(meta(head[0], "description"))
    return (plain(title[1]) if title else "",
            plain(desc[0][1]) if len(desc) == 1 else "")

def prevent_new_duplicates(changes, baseline, planned):
    held = 0
    while True:
        rejected = []
        for name, (_, old_keys, new_keys) in changes.items():
            if any(new and old != new and planned[i][new] > max(1, baseline[i][new])
                   for i, (old, new) in enumerate(zip(old_keys, new_keys))):
                rejected.append(name)
        if not rejected:
            return held
        for name in rejected:
            _, old_keys, new_keys = changes.pop(name)
            for i, (old, new) in enumerate(zip(old_keys, new_keys)):
                planned[i][new] -= 1
                planned[i][old] += 1
        held += len(rejected)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('site',type=Path)
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    root=args.site.resolve()
    listed,products=public_paths(root)
    names=sorted(listed|products)
    counts=Counter()
    reasons=Counter()
    changes={}
    baseline=(Counter(),Counter())
    planned=(Counter(),Counter())
    for name in names:
        path=root/name
        if not path.is_file() or not path.resolve().is_relative_to(root):
            counts['missing']+=1
            continue
        old=path.read_bytes()
        original=old.decode('utf-8')
        updated=transform(original,name,name in listed,reasons)
        old_keys=search_keys(original)
        new_keys=search_keys(updated)
        for i, (prior, proposed) in enumerate(zip(old_keys,new_keys)):
            baseline[i][prior]+=1
            planned[i][proposed]+=1
        counts['product' if name.startswith('products/') else 'other']+=1
        if original!=updated:
            changes[name]=(hashlib.sha256(old).digest(),old_keys,new_keys)
    held=prevent_new_duplicates(changes,baseline,planned)
    if held:
        reasons['new-metadata-collision-held']=held
    print(f"Sitemap pages: {len(listed):,}. Local product files: {len(products):,}.")
    print('Checked:',dict(counts),'Needs review:',dict(reasons))
    print('Duplicate groups:', {'title':sum(n>1 for key,n in planned[0].items() if key),
                                'description':sum(n>1 for key,n in planned[1].items() if key)})
    print(f"Files to update: {len(changes):,}.")
    if not args.apply or not changes:
        return
    backup=Path(tempfile.mkdtemp(prefix='msdsmoa-ai-search-sitewide-',dir=root.parent))
    written=[]
    try:
        for name,(digest,_,_) in changes.items():
            path=root/name
            old=path.read_bytes()
            if hashlib.sha256(old).digest()!=digest:
                raise RuntimeError(f'Concurrent edit: {name}')
            new=transform(old.decode('utf-8'),name,name in listed,Counter()).encode()
            saved=backup/name
            saved.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(path,saved)
            publish(path,new)
            written.append((path,saved))
    except BaseException:
        for path,saved in reversed(written):
            publish(path,saved.read_bytes())
        raise
    print(f"APPLIED {len(written):,} files. Backup: {backup}")

if __name__ == '__main__':
    main()
