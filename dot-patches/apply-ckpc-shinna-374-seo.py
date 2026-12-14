#!/usr/bin/env python3
"""MSDS Moa: SEO and verified source details for Chokwang Paint Shinna 374."""
import argparse, hashlib, html, json, os, re, stat, tempfile, sys
from pathlib import Path

BASE = {'products/c1e52a86fa7bfab589ac8617.html': 'caba6c4d66c6d62b95ce40dae61ddb3ea5005350bbdde43542ef04318f588e40', 'manufacturer-ckpc.html': 'a14a6c7326fbb2bd528f9b2011bf62b468fb68f42d66ee7e5e75868453954cc0'}

def replace_once(s, pattern, output):
    s, n = re.subn(pattern, lambda _: output, s, flags=re.S)
    if n != 1:
        raise ValueError(f'expected 1 anchor, got {n}: {pattern[:90]}')
    return s

def transform(rel, src):
    s=src.decode('utf-8')
    path='products/c1e52a86fa7bfab589ac8617.html'
    if rel=='manufacturer-ckpc.html':
        link=f'<a href="{path}">신나 374</a>'
        new=f'<a href="{path}">신나 374 (TTA125) MSDS</a>'
        return replace_once(s,re.escape(link),new).encode('utf-8')
    if rel!=path: raise ValueError(f'unexpected path: {rel}')
    canonical=f'https://msdsmoa.com/{rel}'
    if s.count(f'<link rel="canonical" href="{canonical}">')!=1:
        raise ValueError('canonical mismatch')
    title='조광페인트 신나 374 MSDS (TTA125)'
    desc='조광페인트 신나 374(제품코드 TTA125) 국문 MSDS 원문. 제조사 PDF에 적힌 MSDS 번호 AA02666-0000035574와 최종 개정일 2025-07-24를 확인할 수 있습니다.'
    detail='<p>이 자료는 조광페인트 <strong>신나 374 (TTA125)</strong> 국문 MSDS입니다. 용기 라벨에 적힌 제품명과 코드가 모두 맞는지 확인하세요.</p>'
    dates='<dt>원문 MSDS 번호</dt><dd>AA02666-0000035574</dd><dt>원문에 표기된 최종 개정일</dt><dd><time datetime="2025-07-24">2025-07-24</time></dd>'
    s=replace_once(s,r'<title>[^<]+</title>',f'<title>{title} | MSDS 모아</title>')
    s=replace_once(s,r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{description(desc)}">')
    s=replace_once(s,r'<h1>[^<]+</h1>',f'<h1>{title}</h1>')
    start='<section><h2>공식 물질안전보건자료</h2>'
    s=replace_once(s,re.escape(start),start+detail)
    anchor='<dd>조광페인트 · 공식 MSDS · 제품코드 TTA125 · PDF</dd></dl>'
    s=replace_once(s,re.escape(anchor),anchor[:-5]+dates+'</dl>')
    s=replace_once(s,r'>MSDS PDF 열기 ↗</a>', '>조광페인트 국문 MSDS PDF 열기 ↗</a>')
    pattern=r'(<script type="application/ld\+json" id="seo-v86">)(.*?)</script>'
    match=re.search(pattern,s,re.S)
    if not match: raise ValueError('missing metadata')
    structured=json.loads(match[2])
    for node in structured['@graph']:
        if node['@type']=='WebPage':
            if node['url']!=canonical: raise ValueError('metadata URL mismatch')
            node.update(name=title,description=desc)
        if node['@type']=='BreadcrumbList':
            item=node['itemListElement'][-1]
            if item['item']!=canonical: raise ValueError('breadcrumb URL mismatch')
            item['name']=title
    return replace_once(s,pattern,match[1]+json.dumps(structured,ensure_ascii=False,separators=(',',':'))+'</script>').encode('utf-8')

def description(s):
    return html.escape(s)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('webroot',type=Path)
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    root=args.webroot.resolve(strict=True)
    plan=[]
    # Validate the complete scope before writing anything. Unexpected revisions abort.
    for rel,h in BASE.items():
        p=root/rel
        if p.resolve()!=p or not p.is_file(): raise ValueError(f'not a regular site path: {p}')
        old=p.read_bytes()
        if digest(old)==h: plan.append((rel,p,old,transform(rel,old),p.stat()))
        elif digest(old)==FINAL[rel]: print('ALREADY',rel)
        else: raise ValueError(f'file differs from verified live revision: {rel}')
    if not plan:
        print('ALREADY APPLIED'); return
    for rel,_,_,new,_ in plan:
        if digest(new)!=FINAL[rel]: raise ValueError(f'transform test failed: {rel}')
        print('READY',rel)
    if not args.apply:
        print(f'DRY RUN OK: {len(plan)} files'); return
    backup=Path(tempfile.mkdtemp(prefix='msdsmoa-material-seo-',dir='/var/tmp'))
    staged=[]
    try:
        for rel,p,old,new,st in plan:
            original=backup/rel
            original.parent.mkdir(parents=True,exist_ok=True)
            original.write_bytes(old)
            with tempfile.NamedTemporaryFile(dir=p.parent,prefix='.msdsmoa-seo-',delete=False) as f:
                tmp=Path(f.name)
                staged.append((tmp,p))
                f.write(new)
                f.flush()
                os.fsync(f.fileno())
                os.fchmod(f.fileno(),stat.S_IMODE(st.st_mode))
                new_st=os.fstat(f.fileno())
                if (new_st.st_uid,new_st.st_gid)!=(st.st_uid,st.st_gid):
                    os.fchown(f.fileno(),st.st_uid,st.st_gid)
        if any(digest(p.read_bytes())!=BASE[rel] for rel,p,_,_,_ in plan):
            raise ValueError('site changed during staging; no replacements made')
        print('Backup:',backup,flush=True)
        for tmp,p in staged: os.replace(tmp,p)
    finally:
        for tmp,_ in staged: tmp.unlink(missing_ok=True)
    print(f'APPLIED: {len(plan)} files')

FINAL = {'products/c1e52a86fa7bfab589ac8617.html': '5a97db83aaa914fc9c60a2741dd721ab3e719fdc2ce32af9662389e96a31c81c', 'manufacturer-ckpc.html': 'ac07c99e324469b73f45ba569db8a91a63e68c59fe8b6018424083289905024b'}

if __name__=='__main__':
    try: main()
    except (OSError,ValueError,KeyError) as e:
        print(f'STOP: {e}',file=sys.stderr)
        sys.exit(1)
