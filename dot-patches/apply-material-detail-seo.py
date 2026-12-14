#!/usr/bin/env python3
"""MSDS Moa: bilingual substance names on six existing product pages."""
import argparse, hashlib, html, json, os, re, stat, tempfile, sys
from pathlib import Path

CATALOG = [['694f45bdafad3ee73dad746c', '아세톤 MSDS | 덕산약품 Acetone', '덕산약품 Acetone 국문 물질안전보건자료. CAS 67-64-1과 제품명을 대조하고 덕산약품 공식 목록에서 조회·인쇄하세요.', '아세톤 (Acetone)', '67-64-1', '라벨에 덕산약품과 Acetone이 표시된 제품용 조회 경로입니다. 공식 검색 결과에서 CAS와 제품명이 맞는 행의 인쇄 아이콘을 선택하세요.'], ['0ca7ffd1192a2528e3d444f1', '수산화나트륨 25% MSDS | OCI 가성소다', 'OCI 가성소다 25% 국문 물질안전보건자료. 라벨의 제조사와 농도가 일치하는지 확인하고 OCI 원문을 열어보세요.', '수산화나트륨 (가성소다, Sodium Hydroxide)', '1310-73-2', 'OCI 가성소다 25% 제품 자료입니다. 50% 등 다른 농도나 다른 제조사 제품은 라벨과 공급자가 일치하는 별도 MSDS를 확인하세요.'], ['f4f39a3010d24f8824e02a1a', '수산화나트륨 47% MSDS | 덕산약품 Sodium Hydroxide', '덕산약품 Sodium Hydroxide 47% 국문 물질안전보건자료. CAS 1310-73-2와 농도를 대조한 뒤 공식 목록에서 조회·인쇄하세요.', '수산화나트륨 (가성소다, Sodium Hydroxide)', '1310-73-2', '덕산약품 공식 목록에서 Sodium Hydroxide 47％ 항목을 확인하세요. 같은 CAS가 표시돼도 47%와 다른 농도의 제품 문서는 서로 대신할 수 없습니다.'], ['90f347b9c406adcfee060018', '수산화나트륨 5% MSDS | 대정화금 수용액', '대정화금 수산화나트륨 5% 수용액 국문 물질안전보건자료. CAS 1310-73-2와 라벨의 제품명·농도를 대조하세요.', '수산화나트륨 (가성소다, Sodium Hydroxide)', '1310-73-2', '대정화금의 5%-Sodium hydroxide solution 항목입니다. 제품명에 5% 수용액이 표시돼 있는지 확인하고 고체나 다른 농도의 제품과 구분하세요.'], ['78eae98d57a6ccf45582f2ac', '수산화나트륨 0.1 M MSDS | 덕산약품 N/10', '덕산약품 N/10-Sodium Hydroxide (0.1M) 국문 물질안전보건자료. CAS 1310-73-2와 라벨의 N/10·0.1 M 표기를 확인하세요.', '수산화나트륨 (가성소다, Sodium Hydroxide)', '1310-73-2', '덕산약품 공식 목록에서 N/10-Sodium Hydroxide (0.1M)로 표시된 항목을 확인하세요. 제조사와 CAS가 같아도 다른 농도나 단위의 제품 문서와 구분하세요.']]
BASE = {'index.html': '3e5b2e74ddb2cd57372ad20244904ecffd21924cd3aad528bbbd57460abab1bc', 'products/694f45bdafad3ee73dad746c.html': '1006d92a9be984e1fdbf353f8e60395ad45c48c8ac04f7125db1a457962a33d2', 'products/0ca7ffd1192a2528e3d444f1.html': '86c43e023f19c9ba8d78847b62b73965e8e1f4bbdc8a41f14a72dad9593a29b6', 'products/f4f39a3010d24f8824e02a1a.html': 'bdb93c0e52a170d3d0645826dae52baec6595ea3e54d0a892ba88f342412a386', 'products/90f347b9c406adcfee060018.html': 'a16ef8b1ccbea2eb96697d5bc7d8544a8cd1b96457ce169b192064bc12f658a7', 'products/78eae98d57a6ccf45582f2ac.html': '9e07d57ffcef83734efbd4263577f2d9f4457f72dc6c62a7509979ef0be88c50'}
HOME_MARKER = 'id="material-detail-seo-pilot"'
DETAIL_MARKER = '<!-- material-detail-seo-pilot -->'

def replace_once(s, pattern, output):
    s, n = re.subn(pattern, lambda _: output, s, flags=re.S)
    if n != 1:
        raise ValueError(f'expected 1 anchor, got {n}: {pattern[:90]}')
    return s

def transform(rel, src):
    s=src.decode('utf-8')
    if rel == 'index.html':
        anchor='<section aria-labelledby="msds-law" class="info-section">'
        section=(
            '<section class="info-section" aria-labelledby="material-detail-seo-pilot">'
            '<h2 id="material-detail-seo-pilot">물질명으로 MSDS 상세 보기</h2>'
            '<p>같은 물질도 공급사와 농도가 다르면 해당 제품의 MSDS를 확인하세요.</p>'
            '<ul><li><a href="/products/694f45bdafad3ee73dad746c.html">아세톤 MSDS (덕산약품 Acetone)</a></li>'
            '<li><a href="/products/0ca7ffd1192a2528e3d444f1.html">수산화나트륨 25% MSDS (OCI 가성소다)</a></li>'
            '</ul></section>\n'
        )
        return replace_once(s,re.escape(anchor),section+anchor).encode('utf-8')
    id,title,desc,alias,cas,note=next(r for r in CATALOG if rel==f'products/{r[0]}.html')
    canonical=f'https://msdsmoa.com/{rel}'
    if s.count(f'<link rel="canonical" href="{canonical}">')!=1:
        raise ValueError(f'unexpected canonical: {rel}')
    esc=html.escape
    s=replace_once(s,r'<title>[^<]+</title>',f'<title>{esc(title)} | MSDS 모아</title>')
    s=replace_once(s,r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{esc(desc)}">')
    s=replace_once(s,r'<h1>[^<]+</h1>',f'<h1>{esc(title.replace(" | ", " · "))}</h1>')
    start='<section><h2>공식 물질안전보건자료</h2>'
    s=replace_once(s,re.escape(start),start+DETAIL_MARKER+f'<p><strong>{esc(alias)}</strong> · CAS {cas}</p><p>{esc(note)}</p>')
    pattern=r'(<script type="application/ld\+json" id="seo-v86">)(.*?)</script>'
    match=re.search(pattern,s,re.S)
    if not match: raise ValueError(f'missing metadata: {rel}')
    structured=json.loads(match[2])
    for node in structured['@graph']:
        if node['@type']=='WebPage':
            if node['url']!=canonical: raise ValueError('metadata URL mismatch')
            node.update(name=title,description=desc)
        if node['@type']=='BreadcrumbList':
            item=node['itemListElement'][-1]
            if item['item']!=canonical: raise ValueError('breadcrumb URL mismatch')
            item['name']=title
    s=replace_once(s,pattern,match[1]+json.dumps(structured,ensure_ascii=False,separators=(',',':'))+'</script>')
    return s.encode('utf-8')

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

FINAL = {'index.html': 'eff9e5ffdde71fd50c86ac5cdf1c93176888c88b5c63fb93afc30734a641d658', 'products/694f45bdafad3ee73dad746c.html': '98c0b1a8629fe7f6cfd82dd511217509d801e213c05cdb508daebe0874024089', 'products/0ca7ffd1192a2528e3d444f1.html': '90558ef994c37e3217e4ebcbffd36b49e3ac2cc7209ae1dec081a742de1f545d', 'products/f4f39a3010d24f8824e02a1a.html': '195a2bf84405dfba3c57521694ffbe86e3c891bcb034600584105a3255e7f005', 'products/90f347b9c406adcfee060018.html': '26af857c9dba3ed96ecc23b03f42fa90cb374d91e9cb04845a39757b026ef3eb', 'products/78eae98d57a6ccf45582f2ac.html': '1ffeef0bc9dc9e1a97b7003c6580a8fed756ed5370ebbdc34a2836b26ae83514'}

if __name__=='__main__':
    try: main()
    except (OSError,ValueError,KeyError) as e:
        print(f'STOP: {e}',file=sys.stderr)
        sys.exit(1)
