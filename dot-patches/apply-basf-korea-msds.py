#!/usr/bin/env python3
"""Register five verified Korean BASF MSDS records without overwriting other entries."""
import argparse, hashlib, html, json, os, re, stat, sys, tempfile
from pathlib import Path
import xml.etree.ElementTree as ET

RECORDS = [{'name': 'Dispex® AA 4145 MB', 'use': '산업용 분산제', 'id': '30863904', 'date': '2026-11-06', 'version': '5.1', 'keywords': '디스펙스 디스펙스AA4145MB 분산제', 'path': 'products/18063b0752ffc251fb26f676.html', 'url': 'https://download.basf.com/p1/000000000030863904_SDS_GEN_KR/ko_KR/Dispex_AA_4145_MB_30863904_SDS_GEN_KR_ko_5-0.pdf'}, {'name': 'ULTRADUR B6550 LNX R01 UNCOLORED', 'use': '산업 공정용 중합체', 'id': '30835465', 'date': '2025-10-30', 'version': '3.0', 'keywords': '울트라두르 울트라듀어 엔지니어링 플라스틱 플라스틱 수지 중합체 B6550 LNX R01', 'path': 'products/4255f72a017be2a449d0f79c.html', 'url': 'https://download.basf.com/p1/000000000030835465_SDS_GEN_KR/ko_KR/ULD.B6550_LNX_R01_UN_30835465_SDS_GEN_KR_ko_3-0.pdf'}, {'name': 'ecoflex® Batch SL05', 'use': '산업 공정용 소재', 'id': '30527201', 'date': '2025-11-13', 'version': '4.0', 'keywords': '에코플렉스 에코플렉스SL05 SL05', 'path': 'products/aa44bd2c24e498b80d1e5d08.html', 'url': 'https://download.basf.com/p1/000000000030527201_SDS_GEN_KR/ko_KR/ecoflex_Batch_SL05_30527201_SDS_GEN_KR_ko_3-1.pdf'}, {'name': 'Kollicoat® IR', 'use': '제약 제조용 보조제', 'id': '30132288', 'date': '2026-08-04', 'version': '8.0', 'keywords': '콜리코트 콜리코트IR 제약 보조제 의약품 제조', 'path': 'products/65e871e0f764f0f50f5985f6.html', 'url': 'https://download.basf.com/p1/000000000030132288_SDS_GEN_KR/ko_KR/Kollicoat_IR_000000000030132288_SDS_GEN_KR_ko_7-0.pdf'}, {'name': 'Soluplus®', 'use': '제약 제조용 보조제', 'id': '30446233', 'date': '2026-08-04', 'version': '4.1', 'keywords': '솔루플러스 제약 보조제 의약품 제조', 'path': 'products/daa77d46688d28bf0c963d56.html', 'url': 'https://download.basf.com/p1/000000000030446233_SDS_GEN_KR/ko_KR/Soluplus_30446233_SDS_GEN_KR_ko_4-0.pdf'}]
BASE = {'index.html': '43587183f2830bceea91a78647c40419e5631e3e3f31ca15036b9f3048a52652', 'manufacturers.html': 'badfd7795bc26b33a66cebc98bcd776afa6bd29fe021636ac38db7d36e73f20e', 'sitemap.xml': '05e6e80963186b8c155f4b85955008c1078b5c950e40571007acd5fd2bd2baec', 'assets/home-search-623c08345b22.js': '623c08345b229c9285c6d46943ece63f6cd0c56c0f0723ff60ac9ee19e9e5261'}
FINAL = {'assets/home-search-45b56b3646ed.js': '45b56b3646edef23b67ad698cf1e4e01259eeb412e35214bae4abd3be39b1885', 'index.html': '4d90651ba34998a62e278f0aae3c3339a2f2205afaa9332b699f84f186ae1427', 'manufacturers.html': '075a6635b5b333484f1d9c824be2bf45e2a85690e09486d73caaab161f888338', 'sitemap.xml': 'c3ac49ca30d896a4a5cd29e66ab5e7559cc61ff7d18a0694547404fc59ef2203', 'manufacturer-basf-korea.html': 'e8b904fac1493a832baca0eccd1d7137f362eb538604da88cadf263a2322b323', 'products/18063b0752ffc251fb26f676.html': 'b21eac622e2b0f9a5299c98a851cd3c79d03cd6b8eb9c72ec6add6b5bf89af28', 'products/4255f72a017be2a449d0f79c.html': '16150be2f5eddc5e834a6f0a98426445dff08d33fa3cdb5247ccd10cb32b7105', 'products/aa44bd2c24e498b80d1e5d08.html': '893577cf08cd27483d4e41475851518cda6dc9a5f3190425f6702671efd43f8d', 'products/65e871e0f764f0f50f5985f6.html': '05662a45fe76e088f0d99ea37716b8c0d8b942df05b474d118611704269390f0', 'products/daa77d46688d28bf0c963d56.html': '11da3b67fa241740cb6f11bdcda99252118164bc31af4c11ae142b24a5feb617'}
OLD_JS='assets/home-search-623c08345b22.js'
COMPANY='한국바스프'
DIRECTORY='manufacturer-basf-korea.html'
BASE_URL='https://msdsmoa.com/'
CONTACT='https://www.basf.com/kr/ko/legal/contact'
DAY='2026-12-14'
E=html.escape

def sha(b):
    return hashlib.sha256(b).hexdigest()

def unique(s,a,b):
    if s.count(a)!=1: raise ValueError('unexpected anchor: '+a[:100])
    return s.replace(a,b,1)

def patch_js(raw):
    s=raw.decode()
    entries=[]
    for x in RECORDS:
        entries.append({'company':COMPANY,'name':x['name'],'keywords':'BASF 바스프 한국바스프 '+x['keywords']+' '+x['id'],'detail':f"공식 국문 MSDS · PDF · {x['use']} · 원문 개정 {x['date']}",'url':x['url'],'label':'BASF 국문 MSDS PDF 열기 ↗','instructions':'제조사 PDF 첫 페이지에서 제품명과 개정 정보를 확인했습니다. 납품 라벨의 제품명·등급을 대조하세요.','detailPath':'/'+x['path']})
    j=json.dumps(entries,ensure_ascii=False,separators=(',',':'))
    s=unique(s,"const query = document.querySelector('#query');",'// basf-korea-verified-v1\nproducts.push(...'+j+');\n\n'+"const query = document.querySelector('#query');")
    s=unique(s,'const detailPath = index?.[JSON.stringify([product.company, product.name, product.url])] || index?.[detailKey];','const detailPath = product.detailPath || index?.[JSON.stringify([product.company, product.name, product.url])] || index?.[detailKey];')
    s=unique(s,'if (window.msdsDetailIndex) addDetailLink(window.msdsDetailIndex);','if (product.detailPath || window.msdsDetailIndex) addDetailLink(window.msdsDetailIndex);')
    return unique(s,'등록 자료 45,711건','등록 자료 45,716건').encode()

def output_from(raw):
    new_js=patch_js(raw[OLD_JS])
    js_name='assets/home-search-'+sha(new_js)[:12]+'.js'
    out={js_name:new_js}
    s=raw['index.html'].decode()
    if s.count('45,711')!=2: raise ValueError('homepage count mismatch')
    out['index.html']=unique(s.replace('45,711','45,716'),'/'+OLD_JS,'/'+js_name).encode()
    s=raw['manufacturers.html'].decode()
    anchor='<section class="catalog-hub" aria-label="제조사 목록">'
    item=f'<article class="row"><div><h2>한국바스프 (BASF) MSDS</h2><p class="meta">산업 공정용 소재, 분산제, 제약 제조용 보조제의 국문 MSDS 원문입니다.</p><p class="catalog-count">등록 자료 5건</p></div><a class="action" href="{DIRECTORY}">자료 목록 보기 →</a></article>'
    s=unique(s,'총 231개 제조사·브랜드·공급사, 등록 자료 45,711건','총 232개 제조사·브랜드·공급사, 등록 자료 45,716건')
    out['manufacturers.html']=unique(s,anchor,anchor+item).encode()
    s=raw['sitemap.xml'].decode()
    root=ET.fromstring(s)
    namespace='{http://www.sitemaps.org/schemas/sitemap/0.9}'
    locs={x.text for x in root.iter(namespace+'loc')}
    locations=[BASE_URL+DIRECTORY]+[BASE_URL+x['path'] for x in RECORDS]
    if len(locs)+len(locations)>50000 or any(u in locs for u in locations): raise ValueError('sitemap limits or duplicate URL')
    final=unique(s,'</urlset>',''.join(f'<url><loc>{u}</loc></url>' for u in locations)+'</urlset>')
    ET.fromstring(final)
    out['sitemap.xml']=final.encode()
    out[DIRECTORY]=maker()
    for x in RECORDS: out[x['path']]=detail(x)
    return out

def layout(path,title,description,body):
    return (f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} | MSDS 모아</title><meta name="description" content="{E(description)}"><link rel="canonical" href="{BASE_URL}{path}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f4f7f8;color:#142d36;font:16px/1.65 system-ui,sans-serif;overflow-wrap:anywhere}}
.wrap{{width:min(calc(100% - 32px),920px);margin:auto}}header{{background:#102c35;color:#fff;padding:14px 0 22px}}header a{{color:#fff}}header nav{{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap}}
h1{{font-size:clamp(1.55rem,4vw,2.4rem);line-height:1.25}}main{{padding:18px 0 40px}}section,article{{padding:16px 20px;background:#fff;border:1px solid #d5e2e6;border-radius:12px;margin:14px 0}}
h2,h3{{margin-top:0}}dt{{font-weight:650}}dd{{margin:0 0 8px}}a{{color:#075d4a}}.action{{display:inline-block;padding:9px 12px;border-radius:8px;background:#a7ebd4;color:#142d36;font-weight:700;margin-right:.5rem}}
a:focus-visible{{outline:3px solid #137d65;outline-offset:3px}}footer{{background:#e7eff0;padding:18px 0}}footer nav{{display:flex;gap:12px;flex-wrap:wrap}}
</style></head><body><header><div class="wrap"><nav aria-label="상단 메뉴"><a href="/">MSDS 모아</a><a href="/manufacturers.html">제조사별 자료실</a></nav><h1>{E(title)}</h1></div></header>
<main class="wrap">{body}</main><footer><nav class="wrap" aria-label="하단 메뉴"><a href="/about.html">사이트 소개</a><a href="/privacy.html">개인정보 안내</a><a href="/feedback.html">링크 오류 제보</a></nav></footer></body></html>
''').encode()

def detail(x):
    name=E(x['name']); use=E(x['use']); ident=x['id']; date=x['date'];version=x['version']
    desc=f'한국바스프 {x["name"]} 국문 MSDS: 원문 문서 식별번호 {ident}, 개정 {date}, 원문 표시 버전 {version}.'
    card=f'''<nav aria-label="현재 위치"><a href="/manufacturers.html">제조사별 자료실</a> › <a href="/{DIRECTORY}">한국바스프</a></nav>
<section><h2>공식 물질안전보건자료</h2><dl><dt>제품명</dt><dd>{name}</dd><dt>제조사·브랜드</dt><dd>한국바스프</dd><dt>자료 정보</dt><dd>공식 국문 MSDS · PDF · {use}</dd><dt>원문 문서 식별번호</dt><dd>{ident}/SDS_GEN_KR/KO</dd><dt>원문 개정일과 버전</dt><dd><time datetime="{date}">{date}</time> · {version}</dd></dl>
<p><a class="action" href="{E(x['url'])}">BASF 국문 MSDS PDF 열기 ↗</a><a href="{CONTACT}">공급사 문의 안내 ↗</a></p>
<p>원문 확인: <time datetime="{DAY}">{DAY}</time>. 문서 첫 페이지에 적힌 제품명·공급자·언어·개정일을 확인했습니다. 위의 번호는 문서 식별번호로, MSDS 제출번호로 표시한 값이 아닙니다.</p></section>
<p>사용 중인 제품과 등급·공급자가 다르거나, 최신판이 필요한 경우 구매처에 확인하세요. 이 페이지는 제조사 원문을 대신하지 않습니다.</p>'''
    return layout(x['path'],f'한국바스프 {x["name"]} MSDS',desc,card)

def maker():
    cards=[]
    for x in RECORDS:
        cards.append(f'<article><h3><a href="/{x["path"]}">{E(x["name"])} MSDS</a></h3><p>{E(x["use"])} · 국문 PDF · 원문 개정 {x["date"]} · 문서 식별번호 {x["id"]}</p><a href="{E(x["url"])}">BASF 공식 국문 PDF ↗</a></article>')
    title='한국바스프 MSDS 자료실'
    return layout(DIRECTORY,title,'제조사 국문 MSDS 5건과 제품별 원문 식별정보를 확인하세요.',
      '<nav aria-label="현재 위치"><a href="/manufacturers.html">제조사별 자료실</a> › 한국바스프</nav><p>제조사 PDF 첫 장에서 제품명과 개정 정보가 맞는지 대조한 5건입니다. 같은 브랜드라도 라벨에 표시된 제품명·등급이 정확히 맞는 상세를 선택하세요.</p>'+''.join(cards))

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('webroot',type=Path)
    cli.add_argument('--apply',action='store_true')
    a=cli.parse_args(); root=a.webroot.resolve(strict=True)
    def safe(rel):
        p=root/rel
        if p.resolve()!=p or not p.parent.is_dir(): raise ValueError('unexpected site path: '+rel)
        if p.exists() and not p.is_file(): raise ValueError('non-file site path: '+rel)
        return p
    # A rerun only reports success if every expected output matches exactly.
    if all((p:=safe(n)).is_file() and sha(p.read_bytes())==h for n,h in FINAL.items()):
        print('ALREADY APPLIED');return
    raw={}
    for rel,h in BASE.items():
        p=safe(rel); raw[rel]=p.read_bytes()
        if sha(raw[rel])!=h: raise ValueError('site file changed: '+rel)
    result=output_from(raw)
    if {n:sha(x) for n,x in result.items()}!=FINAL: raise ValueError('output checksum mismatch')
    plan=[]
    for rel,new in result.items():
        p=safe(rel);old=p.read_bytes() if p.exists() else None
        if rel in raw and old!=raw[rel]: raise ValueError('file changed while preparing update')
        if rel not in raw and old is not None: raise ValueError('new path already exists: '+rel)
        old_stat=p.stat() if old is not None else None
        plan.append((rel,p,old,new,old_stat));print('READY',rel)
    if not a.apply: print(f'DRY RUN OK: {len(plan)} files');return
    backup=Path(tempfile.mkdtemp(prefix='msdsmoa-basf-sds-',dir='/var/tmp'))
    staged=[]
    try:
        for rel,p,old,new,st in plan:
            if old is not None:
                saved=backup/rel;saved.parent.mkdir(parents=True,exist_ok=True);saved.write_bytes(old)
            attrs=st or p.parent.stat()
            with tempfile.NamedTemporaryFile(dir=p.parent,prefix='.moa-sds-',delete=False) as f:
                tmp=Path(f.name);staged.append((tmp,p))
                f.write(new);f.flush();os.fsync(f.fileno())
                os.fchmod(f.fileno(),stat.S_IMODE(st.st_mode) if st else 0o644)
                now=os.fstat(f.fileno())
                if (now.st_uid,now.st_gid)!=(attrs.st_uid,attrs.st_gid): os.fchown(f.fileno(),attrs.st_uid,attrs.st_gid)
        if any((p.read_bytes() if p.is_file() else None)!=old for _,p,old,_,_ in plan):
            raise ValueError('site changed during staging; no files replaced')
        print('Backup:',backup,flush=True)
        # New targets exist before links to them become visible.
        planorder={name:1 for name in ('index.html','manufacturers.html','sitemap.xml')}
        for tmp,p in sorted(staged,key=lambda i:planorder.get(str(i[1].relative_to(root)),0)): os.replace(tmp,p)
    finally:
        for tmp,_ in staged: tmp.unlink(missing_ok=True)
    print(f'APPLIED: {len(plan)} files; 5 new MSDS records')

if __name__=='__main__':
    try: main()
    except (OSError,ValueError,ET.ParseError) as e: sys.exit(f'STOP: {e}')
