#!/usr/bin/env python3
"""Expand the verified Korean industrial MSDS catalog."""
import argparse, hashlib, html, json, os, re, stat, sys, tempfile
from pathlib import Path
import xml.etree.ElementTree as ET

RECORDS = [{'name': 'Dispex® AA 4145 MB', 'use': '산업용 분산제', 'id': '30863904', 'date': '2026-11-06', 'version': '5.1', 'keywords': '디스펙스 디스펙스AA4145MB 분산제', 'path': 'products/18063b0752ffc251fb26f676.html', 'url': 'https://download.basf.com/p1/000000000030863904_SDS_GEN_KR/ko_KR/Dispex_AA_4145_MB_30863904_SDS_GEN_KR_ko_5-0.pdf', 'kind': 'basf', 'submission': ''}, {'name': 'ULTRADUR B6550 LNX R01 UNCOLORED', 'use': '산업 공정용 중합체', 'id': '30835465', 'date': '2025-10-30', 'version': '3.0', 'keywords': '울트라두르 울트라듀어 엔지니어링 플라스틱 플라스틱 수지 중합체 B6550 LNX R01', 'path': 'products/4255f72a017be2a449d0f79c.html', 'url': 'https://download.basf.com/p1/000000000030835465_SDS_GEN_KR/ko_KR/ULD.B6550_LNX_R01_UN_30835465_SDS_GEN_KR_ko_3-0.pdf', 'kind': 'basf', 'submission': ''}, {'name': 'ecoflex® Batch SL05', 'use': '산업 공정용 소재', 'id': '30527201', 'date': '2025-11-13', 'version': '4.0', 'keywords': '에코플렉스 에코플렉스SL05 SL05', 'path': 'products/aa44bd2c24e498b80d1e5d08.html', 'url': 'https://download.basf.com/p1/000000000030527201_SDS_GEN_KR/ko_KR/ecoflex_Batch_SL05_30527201_SDS_GEN_KR_ko_3-1.pdf', 'kind': 'basf', 'submission': ''}, {'name': 'Kollicoat® IR', 'use': '제약 제조용 보조제', 'id': '30132288', 'date': '2026-08-04', 'version': '8.0', 'keywords': '콜리코트 콜리코트IR 제약 보조제 의약품 제조', 'path': 'products/65e871e0f764f0f50f5985f6.html', 'url': 'https://download.basf.com/p1/000000000030132288_SDS_GEN_KR/ko_KR/Kollicoat_IR_000000000030132288_SDS_GEN_KR_ko_7-0.pdf', 'kind': 'basf', 'submission': ''}, {'name': 'Soluplus®', 'use': '제약 제조용 보조제', 'id': '30446233', 'date': '2026-08-04', 'version': '4.1', 'keywords': '솔루플러스 제약 보조제 의약품 제조', 'path': 'products/daa77d46688d28bf0c963d56.html', 'url': 'https://download.basf.com/p1/000000000030446233_SDS_GEN_KR/ko_KR/Soluplus_30446233_SDS_GEN_KR_ko_4-0.pdf', 'kind': 'basf', 'submission': ''}, {'name': 'Ultramid® B27 03', 'use': '산업용 중합체', 'date': '2025-11-08', 'version': '6.0', 'url': 'https://download.basf.com/p1/000000000030056407_SDS_GEN_KR/ko_KR/ULT.B27_03_30056407_SDS_GEN_KR_ko_6-0.pdf', 'id': '30056407', 'kind': 'basf', 'keywords': '울트라미드', 'submission': '', 'path': 'products/05fd604dd495f799cad55958.html'}, {'name': 'ULTRADUR® B 2550 FC NATURAL POLYBUTYLENE TEREPHTHALATE', 'use': '산업용 중합체', 'date': '2025-11-01', 'version': '13.1', 'url': 'https://download.basf.com/p1/000000000030460890_SDS_GEN_KR/ko_KR/ULD.B2550_FC_NAT_30460890_SDS_GEN_KR_ko_13-1.pdf', 'id': '30460890', 'kind': 'basf', 'keywords': '울트라듀어', 'submission': '', 'path': 'products/cbf15273670513ba25bf8537.html'}, {'name': 'Kolliphor® P 407 Geismar', 'use': '제약 제조용 보조제', 'date': '2026-07-17', 'version': '6.4', 'url': 'https://download.basf.com/p1/000000000030631538_SDS_GEN_KR/ko_KR/Kolliphor_P_407_Geismar_000000000030631538_SDS_GEN_KR_ko_5-1.pdf', 'id': '30631538', 'kind': 'basf', 'keywords': '콜리포어', 'submission': '', 'path': 'products/bf2e12e853694656e6518473.html'}, {'name': 'Kolliphor® P 407 micro Geismar', 'use': '제약 제조용 보조제', 'date': '2026-08-04', 'version': '3.1', 'url': 'https://download.basf.com/p1/000000000030631539_SDS_GEN_KR/ko_KR/Kolliphor_P_407_micro_Geismar_30631539_SDS_GEN_KR_ko_3-0.pdf', 'id': '30631539', 'kind': 'basf', 'keywords': '콜리포어', 'submission': '', 'path': 'products/6726d593402c7aa132cdecf4.html'}, {'name': 'Tinuvin® XT 835 FF', 'use': '플라스틱 첨가제', 'date': '2024-02-24', 'version': '3.2', 'url': 'https://download.basf.com/p1/000000000030648494_SDS_GEN_KR/ko_KR/Tinuvin_XT_835_FF_30648494_SDS_GEN_KR_ko_3-2.pdf', 'id': '30648494', 'kind': 'basf', 'keywords': '티누빈', 'submission': '', 'path': 'products/31dcc2cfe3ae4c71a27a497e.html'}, {'name': 'ULTRADUR® B 2550 UNCOLORED', 'use': '산업용 중합체', 'date': '2025-11-01', 'version': '13.1', 'url': 'https://download.basf.com/p1/000000000030799344_SDS_GEN_KR/ko_KR/ULD.B2550_UN_30799344_SDS_GEN_KR_ko_12-0.pdf', 'id': '30799344', 'kind': 'basf', 'keywords': '울트라듀어', 'submission': '', 'path': 'products/58993be99532513de8d087af.html'}, {'name': 'Ultramid® B27 03 BMBcert® M1 I', 'use': '산업용 중합체', 'date': '2025-11-08', 'version': '6.0', 'url': 'https://download.basf.com/p1/000000000030832305_SDS_GEN_KR/ko_KR/ULT.B27_03_BMB_M1_I_30832305_SDS_GEN_KR_ko_6-0.pdf', 'id': '30832305', 'kind': 'basf', 'keywords': '울트라미드', 'submission': '', 'path': 'products/ccf761870c4ea18bebd800e1.html'}, {'name': 'ULTRAMID® 2021SW GREEN19516 POLYAMIDE', 'use': '산업용 중합체', 'date': '2026-02-02', 'version': '2.0', 'url': 'https://download.basf.com/p1/000000000030850988_SDS_GEN_KR/ko_KR/ULT.2021SW_GN19516_30850988_SDS_GEN_KR_ko_2-0.pdf', 'id': '30850988', 'kind': 'basf', 'keywords': '울트라미드', 'submission': '', 'path': 'products/681c7eb38c5386183a7ef9cc.html'}, {'name': 'Shell Naturelle S5 Grease V120P 2', 'use': '자동차 및 산업용 그리스', 'date': '2026-05-13', 'version': '1.9', 'url': 'https://www.epc.shell.com/DocumentManagement/BlobDocumentDownload?DocId=134240012', 'id': '001D9724', 'kind': 'shell', 'keywords': '네이처렐', 'submission': '', 'path': 'products/1cd6d54f10c0ea54c2b5f87d.html'}, {'name': 'Shell Valiant Grease R 2', 'use': '자동차 및 산업용 그리스', 'date': '2026-07-15', 'version': '2.4', 'url': 'https://www.epc.shell.com/DocumentManagement/BlobDocumentDownload?DocId=134572091', 'id': '001B0227', 'kind': 'shell', 'keywords': '밸리언트 발리언트', 'submission': 'AA01506-0000000037', 'path': 'products/85fb831883e9bd092fad24b2.html'}, {'name': 'Shell Hydraulic S1 V 46', 'use': '유압유', 'date': '2026-05-13', 'version': '2.3', 'url': 'https://www.epc.shell.com/DocumentManagement/BlobDocumentDownload?DocId=149071074', 'id': '001G7027', 'kind': 'shell', 'keywords': '하이드롤릭 유압작동유', 'submission': 'AA01506-0000000091', 'path': 'products/3b9a0b0416ba79bb21f51cde.html'}, {'name': 'Luwax® EVA 1 Granules', 'use': '화학-기술 산업용 원재료', 'date': '2025-11-13', 'version': '4.0', 'url': 'https://download.basf.com/p1/000000000030043721_SDS_GEN_KR/ko_KR/Luwax_EVA_1_Gran._30043721_SDS_GEN_KR_ko_4-0.pdf', 'id': '30043721', 'kind': 'basf', 'keywords': '루왁스 루왁스왁스 산업용 왁스', 'submission': '', 'path': 'products/7d9f03d3912528f3365f5b92.html'}, {'name': 'Luwax® EVA 3 Granules', 'use': '화학-기술 산업용 원재료', 'date': '2025-11-13', 'version': '4.0', 'url': 'https://download.basf.com/p1/000000000030043719_SDS_GEN_KR/ko_KR/Luwax_EVA_3_Gran._30043719_SDS_GEN_KR_ko_4-0.pdf', 'id': '30043719', 'kind': 'basf', 'keywords': '루왁스 루왁스왁스 산업용 왁스', 'submission': '', 'path': 'products/68fd3def2307864399623ebe.html'}, {'name': 'Luwax® AL 3 Powder', 'use': '화학-기술 산업용 원재료', 'date': '2025-11-13', 'version': '4.0', 'url': 'https://download.basf.com/p1/000000000030043702_SDS_GEN_KR/ko_KR/Luwax_AL_3_Pwd._30043702_SDS_GEN_KR_ko_3-0.pdf', 'id': '30043702', 'kind': 'basf', 'keywords': '루왁스 루왁스왁스 산업용 왁스', 'submission': '', 'path': 'products/e397924b17c3f41302f253a7.html'}, {'name': 'Luwax® A Granules', 'use': '화학산업용 왁스', 'date': '2025-11-13', 'version': '2.0', 'url': 'https://download.basf.com/p1/000000000030043683_SDS_GEN_KR/ko_KR/Luwax_A_Gran._30043683_SDS_GEN_KR_ko_2-0.pdf', 'id': '30043683', 'kind': 'basf', 'keywords': '루왁스 루왁스왁스 산업용 왁스', 'submission': '', 'path': 'products/0afdb575b6aa4903246701d2.html'}, {'name': 'Luwax® AH 3 Powder', 'use': '화학-기술 산업용 원재료', 'date': '2025-11-13', 'version': '2.0', 'url': 'https://download.basf.com/p1/000000000030043697_SDS_GEN_KR/ko_KR/Luwax_AH_3_Pwd._30043697_SDS_GEN_KR_ko_2-0.pdf', 'id': '30043697', 'kind': 'basf', 'keywords': '루왁스 루왁스왁스 산업용 왁스', 'submission': '', 'path': 'products/d51240a9d7b8a13969b8732b.html'}]
FIRST_PATHS = ['products/18063b0752ffc251fb26f676.html', 'products/4255f72a017be2a449d0f79c.html', 'products/aa44bd2c24e498b80d1e5d08.html', 'products/65e871e0f764f0f50f5985f6.html', 'products/daa77d46688d28bf0c963d56.html']
def sha(b):
    return hashlib.sha256(b).hexdigest()

def unique(s,a,b):
    if s.count(a)!=1: raise ValueError('unexpected anchor: '+a[:100])
    return s.replace(a,b,1)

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

OLD_JS='assets/home-search-623c08345b22.js'
PRIOR_JS='assets/home-search-45b56b3646ed.js'
BASF='manufacturer-basf-korea.html'
SHELL='manufacturer-shell-korea.html'
BASE_URL='https://msdsmoa.com/'
DAY='2026-12-14'
E=html.escape

def company(x):return '한국바스프' if x['kind']=='basf' else '한국쉘석유'
def directory(x):return BASF if x['kind']=='basf' else SHELL
def label(x):return ('BASF' if x['kind']=='basf' else 'Shell')+' 공식 국문 MSDS PDF ↗'

def detail(x):
    c=company(x); name=E(x['name']); day=x['date']; title=f'{c} {x["name"]} MSDS'
    ident=x['id']+('/SDS_GEN_KR/KO' if x['kind']=='basf' else '')
    idlabel='원문 문서 식별번호' if x['kind']=='basf' else '제품 번호'
    submitted=f'<dt>원문 MSDS 제출번호</dt><dd>{E(x["submission"])}</dd>' if x['submission'] else ''
    notice='문서 식별번호는 MSDS 제출번호가 아닙니다.' if x['kind']=='basf' else ''
    body=f'''<nav aria-label="현재 위치"><a href="/manufacturers.html">제조사별 자료실</a> › <a href="/{directory(x)}">{c}</a></nav>
<section><h2>공식 물질안전보건자료</h2><dl><dt>제품명</dt><dd>{name}</dd><dt>공급사</dt><dd>{c}</dd><dt>용도</dt><dd>{E(x["use"])}</dd><dt>{idlabel}</dt><dd>{E(ident)}</dd>{submitted}<dt>원문 개정일과 버전</dt><dd><time datetime="{day}">{day}</time> · {E(x["version"])}</dd></dl>
<p><a class="action" href="{E(x["url"])}">{label(x)}</a></p>
<p>원문 확인: <time datetime="{DAY}">{DAY}</time>. {notice} 사업장 제품 라벨의 제조사·등급·제품명을 PDF 첫 페이지와 대조하세요.</p></section>
<p>이 페이지는 제조사 원문을 대신하지 않습니다. 사업장에 비치하기 전에 구매처 또는 공급사에서 최신 국문 자료인지 확인하세요.</p>'''
    return layout(x['path'],title,f'{title} 국문 원문 PDF, {idlabel} {ident}, 개정 {day}.',body)

def output_from(raw,prior):
    base_count=45716 if prior else 45711
    additions=[x for x in RECORDS if not prior or x['path'] not in FIRST_PATHS]
    basf=[x for x in RECORDS if x['kind']=='basf']; shell=[x for x in RECORDS if x['kind']=='shell']
    total=f'{base_count+len(additions):,}'; before=f'{base_count:,}'
    js0=PRIOR_JS if prior else OLD_JS
    js=raw[js0].decode()
    if not prior:
        js=unique(js,'const detailPath = index?.[JSON.stringify([product.company, product.name, product.url])] || index?.[detailKey];','const detailPath = product.detailPath || index?.[JSON.stringify([product.company, product.name, product.url])] || index?.[detailKey];')
        js=unique(js,'if (window.msdsDetailIndex) addDetailLink(window.msdsDetailIndex);','if (product.detailPath || window.msdsDetailIndex) addDetailLink(window.msdsDetailIndex);')
    rows=[]
    for x in additions:
        c=company(x); aliases='BASF 바스프 한국바스프' if x['kind']=='basf' else 'Shell 쉘 한국쉘석유'
        rows.append(dict(company=c,name=x['name'],keywords=f'{aliases} {x["keywords"]} {x["use"]} {x["id"]} {x["submission"]}',detail=f'공식 국문 MSDS · {x["use"]} · 원문 개정 {x["date"]}',url=x['url'],label=label(x),instructions='납품 라벨의 제품명·등급을 공식 PDF 첫 페이지에서 대조하세요.',detailPath='/'+x['path']))
    anchor="const query = document.querySelector('#query');"
    js=unique(js,anchor,'// industrial-msds-verified\nproducts.push(...'+json.dumps(rows,ensure_ascii=False,separators=(',',':'))+');\n'+anchor)
    js=unique(js,'등록 자료 '+before+'건','등록 자료 '+total+'건').encode()
    asset='assets/home-search-'+sha(js)[:12]+'.js'
    result={asset:js}
    s=raw['index.html'].decode()
    if s.count(before)!=2:raise ValueError('homepage count mismatch')
    result['index.html']=unique(s.replace(before,total),'/'+js0,'/'+asset).encode()
    s=raw['manufacturers.html'].decode()
    count=232 if prior else 231
    s=unique(s,f'총 {count}개 제조사·브랜드·공급사, 등록 자료 {before}건',f'총 232개 제조사·브랜드·공급사, 등록 자료 {total}건')
    def card(name, description, path, n):return f'<article class="row"><div><h2>{name}</h2><p class="meta">{description}</p><p class="catalog-count">등록 자료 {n}건</p></div><a class="action" href="{path}">자료 목록 보기 →</a></article>'
    basfrow=card('한국바스프 (BASF) MSDS','산업 공정용 소재, 첨가제, 제약 제조용 보조제의 국문 MSDS 원문입니다.',BASF,len(basf))
    if prior:
        m=re.search(r'<article class="row"><div><h2>한국바스프 \(BASF\) MSDS</h2>.*?</article>',s)
        if not m:raise ValueError('missing prior BASF card')
        s=unique(s,m[0],basfrow)
    else:
        h='<section class="catalog-hub" aria-label="제조사 목록">'
        s=unique(s,h,h+basfrow)
    m=re.search(r'<article class="row"><div><h2>한국쉘석유 MSDS</h2>.*?</article>',s)
    if not m:raise ValueError('missing Shell card')
    s=unique(s,m[0],unique(m[0],'등록 자료 24건',f'등록 자료 {24+len(shell)}건'))
    result['manufacturers.html']=s.encode()
    s=raw[SHELL].decode()
    s=unique(s,'등록 자료 24건',f'등록 자료 {24+len(shell)}건')
    s=unique(s,'1–24번째',f'1–{24+len(shell)}번째')
    h='<section aria-labelledby="catalog-heading">'
    blocks=[]
    for x in shell:
        blocks.append(f'<article class="row catalog-item" data-search="{E(company(x)+" "+x["name"]+" "+x["id"]+" "+x["keywords"])}"><div><div class="status">한국쉘석유 · {E(x["use"])} · 국문 MSDS · 개정 {x["date"]}</div><h3><a href="/{x["path"]}">{E(x["name"])}</a></h3></div><div class="result-actions"><a class="action" href="{E(x["url"])}" target="_blank" rel="noopener noreferrer">{label(x)}</a></div></article>')
    result[SHELL]=unique(s,h,h+''.join(blocks)).encode()
    cards=''.join(f'<article><h3><a href="/{x["path"]}">{E(x["name"])} MSDS</a></h3><p>{E(x["use"])} · 원문 개정 {x["date"]} · 문서 식별번호 {x["id"]}</p><a href="{E(x["url"])}">{label(x)}</a></article>' for x in basf)
    result[BASF]=layout(BASF,'한국바스프 MSDS 자료실',f'한국바스프 공식 국문 MSDS {len(basf)}건과 제품별 문서 식별정보.', '<p>제조사 원문 첫 페이지에서 제품명과 개정 정보를 확인했습니다. 같은 브랜드라도 등급 표기가 다르면 다른 제품일 수 있습니다.</p>'+cards)
    s=raw['sitemap.xml'].decode()
    locs={x.text for x in ET.fromstring(s).iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
    locations=[BASE_URL+x['path'] for x in additions]+([] if prior else [BASE_URL+BASF])
    if len(locs)+len(locations)>50000 or locs.intersection(locations):raise ValueError('sitemap limits or duplicate URL')
    result['sitemap.xml']=unique(s,'</urlset>',''.join(f'<url><loc>{u}</loc></url>' for u in locations)+'</urlset>').encode()
    ET.fromstring(result['sitemap.xml'])
    for x in additions:result[x['path']]=detail(x)
    return result


EXTRA_COUNT = 5
initial_output_from = output_from
def output_from(raw, prior):
    if prior!='after16':
        return initial_output_from(raw,prior)
    js0=next(a for a in raw if a.startswith('assets/home-search-'))
    new=RECORDS[-EXTRA_COUNT:]
    js=raw[js0].decode()
    rows=[]
    for x in new:
        rows.append(dict(company='한국바스프',name=x['name'],keywords=f'BASF 바스프 {x["keywords"]} {x["id"]} {x["use"]}',detail=f'공식 국문 MSDS · {x["use"]} · 원문 개정 {x["date"]}',url=x['url'],label=label(x),instructions='납품 라벨의 제품명과 등급을 공식 PDF 첫 페이지에서 대조하세요.',detailPath='/'+x['path']))
    anchor="const query = document.querySelector('#query');"
    js=unique(js,anchor,'// luwax-msds-verified\nproducts.push(...'+json.dumps(rows,ensure_ascii=False,separators=(',',':'))+');\n'+anchor)
    end=f'{45727+len(new):,}'
    js=unique(js,'등록 자료 45,727건','등록 자료 '+end+'건').encode()
    asset='assets/home-search-'+sha(js)[:12]+'.js'
    out={asset:js}
    s=raw['index.html'].decode()
    if s.count('45,727')!=2:raise ValueError('homepage count mismatch')
    out['index.html']=unique(s.replace('45,727',end),'/'+js0,'/'+asset).encode()
    s=raw['manufacturers.html'].decode()
    m=re.search(r'<article class="row"><div><h2>한국바스프 \(BASF\) MSDS</h2>.*?</article>',s)
    if not m: raise ValueError('missing BASF card')
    s=unique(s,m[0],unique(m[0],'등록 자료 13건',f'등록 자료 {13+len(new)}건'))
    out['manufacturers.html']=unique(s,'총 232개 제조사·브랜드·공급사, 등록 자료 45,727건',f'총 232개 제조사·브랜드·공급사, 등록 자료 {end}건').encode()
    s=raw[BASF].decode()
    cards=''.join(f'<article><h3><a href="/{x["path"]}">{E(x["name"])} MSDS</a></h3><p>{E(x["use"])} · 원문 개정 {x["date"]} · 문서 식별번호 {x["id"]}</p><a href="{E(x["url"])}">{label(x)}</a></article>' for x in new)
    out[BASF]=unique(s.replace('국문 MSDS 13건',f'국문 MSDS {13+len(new)}건'),'</main>',cards+'</main>').encode()
    s=raw['sitemap.xml'].decode()
    locs={x.text for x in ET.fromstring(s).iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
    locations=[BASE_URL+x['path'] for x in new]
    if len(locs)+len(locations)>50000 or locs.intersection(locations):raise ValueError('sitemap limits or duplicate URL')
    out['sitemap.xml']=unique(s,'</urlset>',''.join(f'<url><loc>{u}</loc></url>' for u in locations)+'</urlset>').encode()
    ET.fromstring(out['sitemap.xml'])
    for x in new:out[x['path']]=detail(x)
    return out

STATES = [{'prior': False, 'n': 21, 'base': {'index.html': '43587183f2830bceea91a78647c40419e5631e3e3f31ca15036b9f3048a52652', 'manufacturers.html': 'badfd7795bc26b33a66cebc98bcd776afa6bd29fe021636ac38db7d36e73f20e', 'sitemap.xml': '05e6e80963186b8c155f4b85955008c1078b5c950e40571007acd5fd2bd2baec', 'assets/home-search-623c08345b22.js': '623c08345b229c9285c6d46943ece63f6cd0c56c0f0723ff60ac9ee19e9e5261', 'manufacturer-shell-korea.html': '2107e90f0151657944489cc74135bdd0c630f9d4d1baa81f63e3933a0ca4879d'}, 'final': {'assets/home-search-6dc121897ab4.js': '6dc121897ab42c004468d4c968e2b88f632e9a4dcbe3d97dcb5d7aac57cb41d8', 'index.html': '4d2b0d8ac5031f8b08649e13fca89f4879b0713f58a2ff7b510b593abfa740c5', 'manufacturers.html': 'f23f6474cc81ea116f0b87783a13abf49cee24616f085e5d075d203de1e7b5ed', 'manufacturer-shell-korea.html': 'dc53e247cd2581a3eb64890cbec85933a6b1db94010ca97604b63fe5679d54f0', 'manufacturer-basf-korea.html': '5324b07326bda24fdec7e5598bbd307786a716e83a20669ba08d98aa7b250f39', 'sitemap.xml': 'ef3779c88824810f06ef14d2846e875840697556c127b128ed90ed62c3587a45', 'products/18063b0752ffc251fb26f676.html': '2901cc5f0b2f393633a250f10f29ab57ffaab0c43ec85923d880647098a87e28', 'products/4255f72a017be2a449d0f79c.html': '468a3581f7d0cc9c737d4366b28e450fc10ccca21172aba77ca6fe67b3a35274', 'products/aa44bd2c24e498b80d1e5d08.html': 'ebf7d6637faaad43a1cb5bc73ae154511680590721ad6f764172167620d35561', 'products/65e871e0f764f0f50f5985f6.html': 'eed59a1a659d140eba76c28f35b1fab26f99bdd38f3260c81c82cfebb0464dec', 'products/daa77d46688d28bf0c963d56.html': '3c5c63942e571a3941e114ccaaa1b01e0829176e69815a9610dcd5e41fe7e621', 'products/05fd604dd495f799cad55958.html': 'ba04daae3a70c05c962483c782e5a8d894de5fb5fd8cf0aaf1f4930f38367871', 'products/cbf15273670513ba25bf8537.html': '2aa63af0c9bb8b0bfea62828299eb92096132862d4a6ce8d66d3a61369386dfd', 'products/bf2e12e853694656e6518473.html': '724c73ea3137501a582b6d21f48963bd3d433e7fc054b446c542a2bc7727f560', 'products/6726d593402c7aa132cdecf4.html': 'ca736c794ea59993ec72e279a3b7728cfe7faae48c0e1223bfd923bace3b3893', 'products/31dcc2cfe3ae4c71a27a497e.html': 'd783f2c8bbc51425bbc2866e3ae5af9af79bf1087c1d9fadeadf113b87cb7285', 'products/58993be99532513de8d087af.html': 'e9bcef724a4528edbcc6c7aa0e81d6794fc2068c012a5a9cd7d362a9bc14aacc', 'products/ccf761870c4ea18bebd800e1.html': '1e2caa4cf9452485518085083fd3f1be6146f07163742e625888074106323664', 'products/681c7eb38c5386183a7ef9cc.html': '2008635127348e0edbd0e1144bb0a38ed2f59c2fb26d3de06e298a0b087800b3', 'products/1cd6d54f10c0ea54c2b5f87d.html': '2f4e62f086ab95e42c93149a2ccdd4b8514d6d45c3dfe96eb67dde133cf90c41', 'products/85fb831883e9bd092fad24b2.html': 'c30d733f2fdfdf74d203b2473c1ff2edeaef3c2b69c86e72afc8480883d5d76d', 'products/3b9a0b0416ba79bb21f51cde.html': '30c8556a22671203fcda91f95f033697823633d32da7dfdd8ea955d3f42a68af', 'products/7d9f03d3912528f3365f5b92.html': '9ee31377912c706b7f13d24d6caa0b05f49b133fef949f884e6c9125ff9412c5', 'products/68fd3def2307864399623ebe.html': '749f003abf69c2266fee909677f26122ad66ec33c8b3e94fc043beab6f7a2519', 'products/e397924b17c3f41302f253a7.html': '88099dc6b26c1182b9778a8b7105ce8db9d14566673cfec640b1f3f5de310c0e', 'products/0afdb575b6aa4903246701d2.html': 'db3594dc63c72b4b30ebb4c45d46b06a09af7a8c96610b0e14dd86a4528b2999', 'products/d51240a9d7b8a13969b8732b.html': 'c49b4d5664a2490175803ddabff60a159b7ef0dce84ce00fe27bfa3ba5db379b'}}, {'prior': True, 'n': 16, 'base': {'assets/home-search-45b56b3646ed.js': '45b56b3646edef23b67ad698cf1e4e01259eeb412e35214bae4abd3be39b1885', 'index.html': '4d90651ba34998a62e278f0aae3c3339a2f2205afaa9332b699f84f186ae1427', 'manufacturers.html': '075a6635b5b333484f1d9c824be2bf45e2a85690e09486d73caaab161f888338', 'sitemap.xml': 'c3ac49ca30d896a4a5cd29e66ab5e7559cc61ff7d18a0694547404fc59ef2203', 'manufacturer-basf-korea.html': 'e8b904fac1493a832baca0eccd1d7137f362eb538604da88cadf263a2322b323', 'products/18063b0752ffc251fb26f676.html': 'b21eac622e2b0f9a5299c98a851cd3c79d03cd6b8eb9c72ec6add6b5bf89af28', 'products/4255f72a017be2a449d0f79c.html': '16150be2f5eddc5e834a6f0a98426445dff08d33fa3cdb5247ccd10cb32b7105', 'products/aa44bd2c24e498b80d1e5d08.html': '893577cf08cd27483d4e41475851518cda6dc9a5f3190425f6702671efd43f8d', 'products/65e871e0f764f0f50f5985f6.html': '05662a45fe76e088f0d99ea37716b8c0d8b942df05b474d118611704269390f0', 'products/daa77d46688d28bf0c963d56.html': '11da3b67fa241740cb6f11bdcda99252118164bc31af4c11ae142b24a5feb617', 'manufacturer-shell-korea.html': '2107e90f0151657944489cc74135bdd0c630f9d4d1baa81f63e3933a0ca4879d'}, 'final': {'assets/home-search-974cfe002987.js': '974cfe002987c4739ced1c185c260366651e5d9343a90ba0464eac2c34435d16', 'index.html': '039649b604820421eada735909b32bbeff7358777f95521b1ff30bff8971ab1c', 'manufacturers.html': 'f23f6474cc81ea116f0b87783a13abf49cee24616f085e5d075d203de1e7b5ed', 'manufacturer-shell-korea.html': 'dc53e247cd2581a3eb64890cbec85933a6b1db94010ca97604b63fe5679d54f0', 'manufacturer-basf-korea.html': '5324b07326bda24fdec7e5598bbd307786a716e83a20669ba08d98aa7b250f39', 'sitemap.xml': '0de350ce3b6b28b28d4e1b3021976f4beb04dacaddba7fe9f84bca61c7ea0095', 'products/05fd604dd495f799cad55958.html': 'ba04daae3a70c05c962483c782e5a8d894de5fb5fd8cf0aaf1f4930f38367871', 'products/cbf15273670513ba25bf8537.html': '2aa63af0c9bb8b0bfea62828299eb92096132862d4a6ce8d66d3a61369386dfd', 'products/bf2e12e853694656e6518473.html': '724c73ea3137501a582b6d21f48963bd3d433e7fc054b446c542a2bc7727f560', 'products/6726d593402c7aa132cdecf4.html': 'ca736c794ea59993ec72e279a3b7728cfe7faae48c0e1223bfd923bace3b3893', 'products/31dcc2cfe3ae4c71a27a497e.html': 'd783f2c8bbc51425bbc2866e3ae5af9af79bf1087c1d9fadeadf113b87cb7285', 'products/58993be99532513de8d087af.html': 'e9bcef724a4528edbcc6c7aa0e81d6794fc2068c012a5a9cd7d362a9bc14aacc', 'products/ccf761870c4ea18bebd800e1.html': '1e2caa4cf9452485518085083fd3f1be6146f07163742e625888074106323664', 'products/681c7eb38c5386183a7ef9cc.html': '2008635127348e0edbd0e1144bb0a38ed2f59c2fb26d3de06e298a0b087800b3', 'products/1cd6d54f10c0ea54c2b5f87d.html': '2f4e62f086ab95e42c93149a2ccdd4b8514d6d45c3dfe96eb67dde133cf90c41', 'products/85fb831883e9bd092fad24b2.html': 'c30d733f2fdfdf74d203b2473c1ff2edeaef3c2b69c86e72afc8480883d5d76d', 'products/3b9a0b0416ba79bb21f51cde.html': '30c8556a22671203fcda91f95f033697823633d32da7dfdd8ea955d3f42a68af', 'products/7d9f03d3912528f3365f5b92.html': '9ee31377912c706b7f13d24d6caa0b05f49b133fef949f884e6c9125ff9412c5', 'products/68fd3def2307864399623ebe.html': '749f003abf69c2266fee909677f26122ad66ec33c8b3e94fc043beab6f7a2519', 'products/e397924b17c3f41302f253a7.html': '88099dc6b26c1182b9778a8b7105ce8db9d14566673cfec640b1f3f5de310c0e', 'products/0afdb575b6aa4903246701d2.html': 'db3594dc63c72b4b30ebb4c45d46b06a09af7a8c96610b0e14dd86a4528b2999', 'products/d51240a9d7b8a13969b8732b.html': 'c49b4d5664a2490175803ddabff60a159b7ef0dce84ce00fe27bfa3ba5db379b'}}, {'prior': 'after16', 'n': 5, 'base': {'assets/home-search-f9e7525e5328.js': 'f9e7525e53280262143ceb6f89bb8881b45072ebbafa4b72aaf613a554c314a3', 'index.html': '7d36d1b421f0ad88b2fb06334fb052e97ac4d8ece0992c04b3fad383f28c2fdf', 'manufacturers.html': '2ac4dc9f3c610225ac68e38fff3dddaa1982dc0abd9acb84efbe7cc5c1881dc4', 'manufacturer-shell-korea.html': 'dc53e247cd2581a3eb64890cbec85933a6b1db94010ca97604b63fe5679d54f0', 'manufacturer-basf-korea.html': 'c531f3c8ec3c8901461d8b2e80a703556a493074591a66a71a3aff910f494064', 'sitemap.xml': '4a2879cd58d9c6b52730add93ac6402077375c3e46e92c75c442c21b668a0498', 'products/18063b0752ffc251fb26f676.html': '2901cc5f0b2f393633a250f10f29ab57ffaab0c43ec85923d880647098a87e28', 'products/4255f72a017be2a449d0f79c.html': '468a3581f7d0cc9c737d4366b28e450fc10ccca21172aba77ca6fe67b3a35274', 'products/aa44bd2c24e498b80d1e5d08.html': 'ebf7d6637faaad43a1cb5bc73ae154511680590721ad6f764172167620d35561', 'products/65e871e0f764f0f50f5985f6.html': 'eed59a1a659d140eba76c28f35b1fab26f99bdd38f3260c81c82cfebb0464dec', 'products/daa77d46688d28bf0c963d56.html': '3c5c63942e571a3941e114ccaaa1b01e0829176e69815a9610dcd5e41fe7e621', 'products/05fd604dd495f799cad55958.html': 'ba04daae3a70c05c962483c782e5a8d894de5fb5fd8cf0aaf1f4930f38367871', 'products/cbf15273670513ba25bf8537.html': '2aa63af0c9bb8b0bfea62828299eb92096132862d4a6ce8d66d3a61369386dfd', 'products/bf2e12e853694656e6518473.html': '724c73ea3137501a582b6d21f48963bd3d433e7fc054b446c542a2bc7727f560', 'products/6726d593402c7aa132cdecf4.html': 'ca736c794ea59993ec72e279a3b7728cfe7faae48c0e1223bfd923bace3b3893', 'products/31dcc2cfe3ae4c71a27a497e.html': 'd783f2c8bbc51425bbc2866e3ae5af9af79bf1087c1d9fadeadf113b87cb7285', 'products/58993be99532513de8d087af.html': 'e9bcef724a4528edbcc6c7aa0e81d6794fc2068c012a5a9cd7d362a9bc14aacc', 'products/ccf761870c4ea18bebd800e1.html': '1e2caa4cf9452485518085083fd3f1be6146f07163742e625888074106323664', 'products/681c7eb38c5386183a7ef9cc.html': '2008635127348e0edbd0e1144bb0a38ed2f59c2fb26d3de06e298a0b087800b3', 'products/1cd6d54f10c0ea54c2b5f87d.html': '2f4e62f086ab95e42c93149a2ccdd4b8514d6d45c3dfe96eb67dde133cf90c41', 'products/85fb831883e9bd092fad24b2.html': 'c30d733f2fdfdf74d203b2473c1ff2edeaef3c2b69c86e72afc8480883d5d76d', 'products/3b9a0b0416ba79bb21f51cde.html': '30c8556a22671203fcda91f95f033697823633d32da7dfdd8ea955d3f42a68af'}, 'final': {'assets/home-search-518929ff21eb.js': '518929ff21eb39bb840ce177a61b119327b0c08f31c47ac8d1f0da3990dc596e', 'index.html': 'd8bf8e3b7ddf0c648647a918856b7178f23170d484d34af01284d7603b219141', 'manufacturers.html': 'f23f6474cc81ea116f0b87783a13abf49cee24616f085e5d075d203de1e7b5ed', 'manufacturer-basf-korea.html': '5324b07326bda24fdec7e5598bbd307786a716e83a20669ba08d98aa7b250f39', 'sitemap.xml': 'c0e2e9e06dcbc968ec1ea91b7a13bb726b73f246e351548abb60140a798cfa41', 'products/7d9f03d3912528f3365f5b92.html': '9ee31377912c706b7f13d24d6caa0b05f49b133fef949f884e6c9125ff9412c5', 'products/68fd3def2307864399623ebe.html': '749f003abf69c2266fee909677f26122ad66ec33c8b3e94fc043beab6f7a2519', 'products/e397924b17c3f41302f253a7.html': '88099dc6b26c1182b9778a8b7105ce8db9d14566673cfec640b1f3f5de310c0e', 'products/0afdb575b6aa4903246701d2.html': 'db3594dc63c72b4b30ebb4c45d46b06a09af7a8c96610b0e14dd86a4528b2999', 'products/d51240a9d7b8a13969b8732b.html': 'c49b4d5664a2490175803ddabff60a159b7ef0dce84ce00fe27bfa3ba5db379b'}}, {'prior': 'after16', 'n': 5, 'base': {'assets/home-search-f8e2ca206a5c.js': 'f8e2ca206a5c4e9a75189b88457bd1f151cb2494c31709b9cc0e1ed76e98730a', 'index.html': '19ab1f5f4fedd6da273f9cf06d5e9498d5b0c15f1ee50124136c63c8c077cdd6', 'manufacturers.html': '2ac4dc9f3c610225ac68e38fff3dddaa1982dc0abd9acb84efbe7cc5c1881dc4', 'manufacturer-shell-korea.html': 'dc53e247cd2581a3eb64890cbec85933a6b1db94010ca97604b63fe5679d54f0', 'manufacturer-basf-korea.html': 'c531f3c8ec3c8901461d8b2e80a703556a493074591a66a71a3aff910f494064', 'sitemap.xml': '57f66d06a5d2cd25f9a29c895643dd8617f57d1e9f7e535b763352be540c5871', 'products/05fd604dd495f799cad55958.html': 'ba04daae3a70c05c962483c782e5a8d894de5fb5fd8cf0aaf1f4930f38367871', 'products/cbf15273670513ba25bf8537.html': '2aa63af0c9bb8b0bfea62828299eb92096132862d4a6ce8d66d3a61369386dfd', 'products/bf2e12e853694656e6518473.html': '724c73ea3137501a582b6d21f48963bd3d433e7fc054b446c542a2bc7727f560', 'products/6726d593402c7aa132cdecf4.html': 'ca736c794ea59993ec72e279a3b7728cfe7faae48c0e1223bfd923bace3b3893', 'products/31dcc2cfe3ae4c71a27a497e.html': 'd783f2c8bbc51425bbc2866e3ae5af9af79bf1087c1d9fadeadf113b87cb7285', 'products/58993be99532513de8d087af.html': 'e9bcef724a4528edbcc6c7aa0e81d6794fc2068c012a5a9cd7d362a9bc14aacc', 'products/ccf761870c4ea18bebd800e1.html': '1e2caa4cf9452485518085083fd3f1be6146f07163742e625888074106323664', 'products/681c7eb38c5386183a7ef9cc.html': '2008635127348e0edbd0e1144bb0a38ed2f59c2fb26d3de06e298a0b087800b3', 'products/1cd6d54f10c0ea54c2b5f87d.html': '2f4e62f086ab95e42c93149a2ccdd4b8514d6d45c3dfe96eb67dde133cf90c41', 'products/85fb831883e9bd092fad24b2.html': 'c30d733f2fdfdf74d203b2473c1ff2edeaef3c2b69c86e72afc8480883d5d76d', 'products/3b9a0b0416ba79bb21f51cde.html': '30c8556a22671203fcda91f95f033697823633d32da7dfdd8ea955d3f42a68af', 'products/18063b0752ffc251fb26f676.html': 'b21eac622e2b0f9a5299c98a851cd3c79d03cd6b8eb9c72ec6add6b5bf89af28', 'products/4255f72a017be2a449d0f79c.html': '16150be2f5eddc5e834a6f0a98426445dff08d33fa3cdb5247ccd10cb32b7105', 'products/aa44bd2c24e498b80d1e5d08.html': '893577cf08cd27483d4e41475851518cda6dc9a5f3190425f6702671efd43f8d', 'products/65e871e0f764f0f50f5985f6.html': '05662a45fe76e088f0d99ea37716b8c0d8b942df05b474d118611704269390f0', 'products/daa77d46688d28bf0c963d56.html': '11da3b67fa241740cb6f11bdcda99252118164bc31af4c11ae142b24a5feb617'}, 'final': {'assets/home-search-6c361c4ba36c.js': '6c361c4ba36c244d1e78cb7553eac25d953615b1ac9b3cce14e2763a1d43b492', 'index.html': '50c7ae19e649d9c5a32edbe1f13aae50757a4f951d9071b96f22238619c9cfed', 'manufacturers.html': 'f23f6474cc81ea116f0b87783a13abf49cee24616f085e5d075d203de1e7b5ed', 'manufacturer-basf-korea.html': '5324b07326bda24fdec7e5598bbd307786a716e83a20669ba08d98aa7b250f39', 'sitemap.xml': '0de350ce3b6b28b28d4e1b3021976f4beb04dacaddba7fe9f84bca61c7ea0095', 'products/7d9f03d3912528f3365f5b92.html': '9ee31377912c706b7f13d24d6caa0b05f49b133fef949f884e6c9125ff9412c5', 'products/68fd3def2307864399623ebe.html': '749f003abf69c2266fee909677f26122ad66ec33c8b3e94fc043beab6f7a2519', 'products/e397924b17c3f41302f253a7.html': '88099dc6b26c1182b9778a8b7105ce8db9d14566673cfec640b1f3f5de310c0e', 'products/0afdb575b6aa4903246701d2.html': 'db3594dc63c72b4b30ebb4c45d46b06a09af7a8c96610b0e14dd86a4528b2999', 'products/d51240a9d7b8a13969b8732b.html': 'c49b4d5664a2490175803ddabff60a159b7ef0dce84ce00fe27bfa3ba5db379b'}}]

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
    def matches(hashes):
        return all((p:=safe(n)).is_file() and sha(p.read_bytes())==h for n,h in hashes.items())
    if any(matches(state["final"]) for state in STATES):
        print('ALREADY APPLIED');return
    state=next((state for state in STATES if matches(state["base"])),None)
    if state is None:raise ValueError('live site differs from both verified baselines; nothing changed')
    raw={name:safe(name).read_bytes() for name in state['base']}
    if {n:sha(x) for n,x in raw.items()}!=state['base']:raise ValueError('base changed while reading')
    result=output_from(raw,state['prior'])
    if {n:sha(x) for n,x in result.items()}!=state['final']:raise ValueError('output checksum mismatch')
    plan=[]
    for rel,new in result.items():
        p=safe(rel);old=p.read_bytes() if p.exists() else None
        if rel in raw and old!=raw[rel]: raise ValueError('file changed while preparing update')
        if rel not in raw and old is not None: raise ValueError('new path already exists: '+rel)
        old_stat=p.stat() if old is not None else None
        plan.append((rel,p,old,new,old_stat));print('READY',rel)
    if not a.apply: print(f'DRY RUN OK: {len(plan)} files');return
    backup=Path(tempfile.mkdtemp(prefix='msdsmoa-industrial-sds-',dir='/var/tmp'))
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
        planorder={name:1 for name in ('index.html','manufacturers.html','sitemap.xml',BASF,SHELL)}
        for tmp,p in sorted(staged,key=lambda i:planorder.get(str(i[1].relative_to(root)),0)): os.replace(tmp,p)
    finally:
        for tmp,_ in staged: tmp.unlink(missing_ok=True)
    print(f'APPLIED: {len(plan)} files; {state['n']} new MSDS records')

if __name__=='__main__':
    try: main()
    except (OSError,ValueError,ET.ParseError) as e: sys.exit(f'STOP: {e}')
