#!/usr/bin/env python3
"""Add verified Korean SDS and replace catalog-only links with verified PDFs."""
import argparse,base64,fcntl,gzip,hashlib,json,os,re,stat,sys,tempfile
from pathlib import Path
from html import escape
from urllib.parse import quote,urlsplit
BASE='https://msdsmoa.com/'
tpl='<!doctype html>\n<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n@@META@@\n<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n<style>\n*{box-sizing:border-box}body{margin:0;background:#f4f7f8;color:#142d36;font:16px/1.65 system-ui,sans-serif;overflow-wrap:anywhere}\n.wrap{width:min(100% - 40px, 912px);margin-inline:auto}header{background:#102c35;color:white}header nav{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding-block:12px;border-bottom:1px solid #34515a}\n.brand{display:inline-flex;align-items:center;gap:8px;color:white;text-decoration:none;font-weight:700}.hero{padding-block:40px}.hero h1{margin:0;font-size:clamp(1.75rem,4vw,2.5rem);line-height:1.25}\nmain{padding-block:28px 48px}main nav{margin-bottom:18px}section{background:white;border:1px solid #d5e2e6;border-radius:12px;padding:20px}section h2{margin-top:0}dt{font-weight:700}dd{margin:0 0 8px}\na{color:#075d4a}.action{display:inline-block;background:#a7ebd4;color:#142d36;border-radius:8px;padding:10px 16px;font-weight:700;text-decoration:none}\nfooter{background:#e7eff0;border-top:1px solid #d5e2e6;padding-block:24px}footer nav{display:flex;flex-wrap:wrap;gap:8px 18px}\n</style>\n<link rel="stylesheet" href="/ppe-reference.css?v=20261111b"><link rel="stylesheet" href="/site-clean.css?v=20261111-main"><link rel="stylesheet" href="/content-quality-v53.css"><link rel="stylesheet" href="/sitewide-quality-v55.css"><script src="/document-actions-v56.js" defer></script>@@SEO@@</head><body><header><nav class="wrap" aria-label="상단 메뉴"><a class="brand" href="/"><img src="/favicon.svg" alt="" width="28" height="28">MSDS 모아</a><a class="action" href="/manufacturers.html">제조사별 MSDS 자료실 보기</a></nav>\n<div class="wrap hero"><h1>@@TITLE@@</h1></div></header>\n<main class="wrap">@@NAV@@\n<p class="affiliate-disclosure">이 게시물은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>@@CARD@@<details class="msds-reading quality-reference">\n<summary id="msds-reading-title">MSDS에서 먼저 확인할 내용</summary>\n<p>위 공식 자료를 열고 제품명·공급자·제품코드가 실제 사용하는 제품과 맞는지 확인하세요. 문서 개정일과 언어도 함께 확인합니다.</p>\n<dl>\n<dt>2항 · 유해성·위험성</dt><dd>그림문자, 신호어, 유해·위험 문구와 예방조치 문구를 확인합니다.</dd>\n<dt>4항 · 응급조치 요령</dt><dd>흡입, 피부·눈 접촉, 삼킴 등 노출 경로별 조치와 의료진에게 전달할 정보를 확인합니다.</dd>\n<dt>7항 · 취급 및 저장방법</dt><dd>안전한 취급 조건, 저장 조건과 함께 두면 안 되는 물질을 확인합니다.</dd>\n<dt>8항 · 노출방지 및 개인보호구</dt><dd>노출기준, 환기 등 공학적 관리와 호흡기·눈·손·신체 보호에 관한 내용을 확인합니다.</dd>\n<dt>15항 · 법적 규제현황</dt><dd>문서에 기재된 규제 정보를 확인하고, 실제 취급량·용도·작업 조건에 따른 적용 여부와 최신 법령을 대조합니다.</dd>\n</dl><p class="detail-note">이 페이지의 읽는 방법과 아래 보호구·법령 안내는 공통 안내입니다. 제품별 유해성·응급조치·보호구는 위 공식 MSDS에서 확인하세요.</p>\n</details>\n@@ASSIST@@<details class="ppe-selection quality-reference">\n<summary id="ppe-selection-title">보호구를 고르기 전에</summary>\n<p>MSDS 8항을 확인한 뒤 작업 시간, 취급 농도, 튀거나 묻을 가능성, 분진·미스트·가스·증기 발생과 환기 상태를 대조하세요.</p>\n<ul>\n<li><strong>손</strong> — 장갑 모델의 물질·농도별 내화학성, 투과·열화 자료와 접촉 조건을 확인합니다.</li>\n<li><strong>눈·얼굴</strong> — 비말·분진 등 노출 형태에 맞는 보호 성능과 다른 보호구와 함께 착용했을 때의 밀착 상태를 확인합니다.</li>\n<li><strong>호흡기</strong> — 오염물질의 형태와 농도에 맞는 필터·정화통을 확인합니다. 입자용 필터는 가스·증기를 제거하지 못합니다.</li>\n<li><strong>신체·발</strong> — 접촉 범위와 작업 동작에 맞는 보호복·신발의 성능, 연결부와 모델별 인증 정보를 확인합니다.</li>\n</ul><p><a class="action" href="/ppe-guide.html">작업별 보호구 선택 가이드 →</a></p>\n</details>\n<details class="ppe-shopping quality-reference"><summary id="ppe-shopping-title">보호구 구매 바로가기</summary><div class="ppe-buttons"><a class="action" href="https://link.coupang.com/a/iyOv6Yhr9o" target="_blank" rel="sponsored noopener noreferrer">호흡기 보호구 ↗</a><a class="action" href="https://link.coupang.com/a/iyOv602oa4" target="_blank" rel="sponsored noopener noreferrer">눈 보호구 ↗</a><a class="action" href="https://link.coupang.com/a/iyOv64wT3Q" target="_blank" rel="sponsored noopener noreferrer">손 보호구 ↗</a><a class="action" href="https://link.coupang.com/a/iyOv68bzGK" target="_blank" rel="sponsored noopener noreferrer">신체 보호구 ↗</a></div><p>공통 보호구 종류별 쿠팡 검색입니다. 이 제품의 보호구는 상단 공식 SDS 8항에서 확인하세요.</p><p>구매 전 상품의 인증과 작업 조건을 대조하세요.</p></details><div class="ppe-reference"><a href="/ppe-guide.html">산업현장 보호구 선택 가이드</a><span>종류별 선택 기준과 구매 참고</span></div><details class="msds-law quality-reference">\n<summary id="msds-law-title">사업장에서 확인할 관련 법령</summary>\n<p>물질안전보건자료대상물질을 취급하는 경우 역할과 작업 조건에 따라 아래 의무를 확인하세요.</p>\n<dl>\n<dt>제111조 · 물질안전보건자료의 제공</dt><dd>대상물질을 양도하거나 제공하는 자의 MSDS 제공 의무와 변경 자료 제공에 관한 규정을 확인합니다. <a href="https://www.law.go.kr/법령/산업안전보건법/제111조" target="_blank" rel="noopener noreferrer">제111조 원문 ↗</a></dd>\n<dt>제114조 · 게시·관리 요령·교육</dt><dd>사업주의 작업장 내 MSDS 게시 또는 비치, 공정별 관리 요령 게시와 취급 근로자 교육에 관한 규정을 확인합니다. <a href="https://www.law.go.kr/법령/산업안전보건법/제114조" target="_blank" rel="noopener noreferrer">제114조 원문 ↗</a></dd>\n<dt>제115조 · 용기·포장 경고표시</dt><dd>대상물질을 담은 용기·포장의 경고표시 의무와 사업장 사용 용기의 표시 및 예외 요건을 확인합니다. <a href="https://www.law.go.kr/법령/산업안전보건법/제115조" target="_blank" rel="noopener noreferrer">제115조 원문 ↗</a></dd>\n</dl><p>세부 게시 방법·교육 내용·표시 방법은 해당 조문의 위임 규정과 산업안전보건법 시행규칙을 함께 확인하세요.</p>\n<p><a href="https://www.law.go.kr/법령/산업안전보건법시행규칙" target="_blank" rel="noopener noreferrer">산업안전보건법 시행규칙 ↗</a> · <a href="https://msds.kosha.or.kr/MSDSInfo/" target="_blank" rel="noopener noreferrer">안전보건공단 화학물질정보 ↗</a></p>\n<p class="detail-note">법령 안내 확인일 · 2026년 11월 11일. 제품의 규제 대상 여부는 공식 MSDS 15항과 최신 법령, 실제 취급 조건을 함께 확인하세요.</p>\n</details><nav class="quality-nav" aria-label="문서 확인 도움말"><a href="/msds-practical-guides.html">문서 확인 가이드</a><a href="/msds-document-check.html">라벨·문서 대조 도구</a></nav></main><footer><div class="wrap"><strong>MSDS 모아</strong><p>제조사·공급사 공식 물질안전보건자료로 연결합니다.</p>\n<nav aria-label="하단 메뉴"><a href="/about.html">사이트 소개</a><a href="/guide.html">이용 방법</a><a href="/#msds-law">MSDS 관련 법령</a><a href="/privacy.html">개인정보 안내</a><a href="/feedback.html">링크 오류 안내</a><a href="/#faq">자주 묻는 질문</a><a href="/about.html#catalog-policy">자료 등록·업데이트 기준</a><a href="/ppe-guide.html">산업현장 보호구 선택 가이드</a></nav></div></footer></body></html>\n'
def one(a,b,s):
 if s.count(a)!=1:raise ValueError('unexpected template anchor: '+a[:80])
 return s.replace(a,b,1)
def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
def sha(b):return hashlib.sha256(b).hexdigest()
def render(d,near):
 e=escape
 title=d['title']; desc=d['desc']; canonical=BASE+d['path']; brand=d['company']; name=d['name']; url=d['url']; domain=urlsplit(url).hostname
 if 'MSDS 다운로드' not in title:title=title.replace(' MSDS',' MSDS 다운로드',1) if ' MSDS' in title else title+' MSDS 다운로드'
 meta=f'<title>{e(title)} | MSDS 모아</title><meta name="description" content="{e(desc)}">'
 trail=[(BASE+'manufacturers.html','제조사별 자료실'),(BASE+d['maker'].lstrip('/'),brand),(canonical,title)]
 graph={'@context':'https://schema.org','@graph':[{'@type':'BreadcrumbList','@id':canonical+'#breadcrumb','itemListElement':[{'@type':'ListItem','position':i,'name':n,'item':u} for i,(u,n) in enumerate(trail,1)]},{'@type':'WebPage','@id':canonical+'#webpage','url':canonical,'name':title,'description':desc,'inLanguage':'ko','isPartOf':{'@id':BASE+'#website'},'breadcrumb':{'@id':canonical+'#breadcrumb'}}]}
 seo=f'<link rel="canonical" href="{e(canonical)}"><script type="application/ld+json" id="seo-v86">{js(graph)}</script>'
 quality=f'{brand} · 언어 국문(KOR) · 적용 국가 한국(KOR) · 공식 MSDS · PDF'
 card=re.sub(r'^<h2>.*?</h2>','<h2>공식 물질안전보건자료</h2>',d['card'],count=1,flags=re.S)
 card=re.sub(r'<dt>[^<]+</dt><dd>\s*</dd>','',card)
 card=one('</dl>',f'<dt>자료 정보</dt><dd>{e(quality)}</dd></dl>',card)
 card=card.replace(' (원문 항목) (원문 표기)',' (원문 표기)')
 cta=re.sub(r'(<a class="action" href="[^"]+")[^>]*>.*?</a>',r'\1 target="_blank" rel="noopener noreferrer">국문 MSDS PDF 다운로드 ↗</a>',d['cta'],count=1,flags=re.S)
 card=one(d['cta'],cta,card)
 card='<section>'+card+d['notes']+'</section>'
 dg=quote(js({'name':name,'company':brand,'url':url}),safe='')
 related=''
 if near:
  links=''.join(f'<li><a href="/{e(x["path"])}">{e(x["name"])}</a></li>' for x in near)
  related=f'<h3>같은 업체의 다른 등록 자료</h3><p>같은 등록 업체의 다른 문서입니다. 성분·위험성·용도나 대체 가능성이 같다는 뜻은 아닙니다.</p><ul class="related-records">{links}</ul>'
 related+=f'<p><a href="{e(d["maker"])}">같은 업체의 자료 목록 보기 →</a></p>'
 request=f'제품 문서 확인 요청\n등록 업체: {brand}\n제품명: {name}\n참고 주소: {url}\n확인 요청: 실제 구매 제품에 적용되는 최신 국문 MSDS, 제품코드·등급·구성품 범위와 개정 정보를 확인 부탁드립니다.\n라벨 정보와 다른 점: [직접 작성]'
 assist=f'''<!-- product-assistance-v55 start --><section class="product-assistance" aria-labelledby="product-assistance-title"><h2 id="product-assistance-title">이 자료를 선택하기 전에</h2><p>등록 정보와 연결 경로입니다. 원문에 대한 기술 검토나 최신성 인증과는 구분하세요.</p><dl><dt>등록 업체·브랜드·공급사</dt><dd>{e(brand)}</dd><dt>대조할 제품명</dt><dd>{e(name)}</dd><dt>현재 등록된 자료 표기</dt><dd>{e(quality)}</dd><dt>이동 경로 유형</dt><dd>공식 PDF로 연결</dd><dt>연결 대상 도메인</dt><dd>{e(domain)}</dd></dl><p>원문이 열리면 제품명·공급자·제품코드·언어·개정 정보를 실제 라벨 및 현장 자료와 대조하세요.</p><a class="quality-action" href="/msds-document-check.html#document={dg}">이 제품 정보로 문서 대조 시작</a><p class="small-note">제품명·업체·원문 주소만 도구에 채웁니다. 용기 라벨 칸은 사용자가 직접 입력합니다.</p>{related}<details class="request-reference"><summary>공급사에 확인할 내용 준비하기</summary><p>아래 내용을 복사해 실제 라벨 정보와 함께 공급사에 전달하세요. 문의를 자동 전송하지 않습니다.</p><pre>{e(request)}</pre><button type="button" class="request-copy">확인 요청 내용 복사</button><span class="copy-status" role="status" aria-live="polite"></span></details></section><!-- product-assistance-v55 end -->'''
 vals={'META':meta,'SEO':seo,'TITLE':e(title),'NAV':d['nav'],'CARD':card,'ASSIST':assist}
 result=re.sub(r'@@([A-Z]+)@@',lambda m:vals[m[1]],tpl)
 assert canonical in result and e(url) in result and not re.search('KCC 락카신나|www.kccworld.co.kr',result)
 return result
from html import unescape
import xml.etree.ElementTree as ET
OLD_COUNT=46693
M_I='manufacturer-interflon.html'
M_O='manufacturer-osung.html'
M_DIR='manufacturers.html'
def entry(row,previous=None):
    v=dict(previous or {})
    d=row['date']
    search=' '.join(x for x in (v.get('keywords',''),row['company'],row['name'],row.get('exact',''),row.get('submission',''),row.get('supplier',''),row.get('manufacturer','')) if x)
    v.update(company=row['company'],name=row['name'],url=row['url'],verifiedList=row['origin'],keywords=search,detail='공식 국문 MSDS · PDF'+(' · 원문 개정 '+d if d else ''),label='국문 MSDS PDF 다운로드 ↗',instructions='납품 라벨의 제품명·등급과 원문 개정 정보를 확인하세요.',detailPath='/'+row['path'])
    if not previous:v['keywords']+=' 윤활제 산업용 인터플론'
    return v
def card(row):
    e=escape
    attrs=[('제품명',row['name']),('원문 제품명',row.get('exact','')),('원문 공급자',row.get('supplier','')),('원문 제조자',row.get('manufacturer','')),('원문 개정일',row['date']),('원문 표시 버전',row['version']),('원문 MSDS 제출번호',row.get('submission',''))]
    dd=''.join(f'<dt>{e(k)}</dt><dd>{e(v)}</dd>' for k,v in attrs if v)
    cta=f'<a class="action" href="{e(row["url"])}">국문 MSDS PDF 다운로드 ↗</a>'
    body=f'<h2>공식 물질안전보건자료</h2><dl>{dd}</dl><p>{cta} <a href="{e(row["origin"])}" target="_blank" rel="noopener noreferrer">공식 자료 목록 ↗</a></p>'
    nav=f'<nav aria-label="현재 위치"><a href="/manufacturers.html">제조사별 자료실</a> › <a href="{e(row["maker"])}">{e(row["company"])}</a></nav>'
    name=row['name']; company=row['company']; title=f'{company} {name} MSDS'
    return dict(row,title=title,desc=title+' 국문 PDF. 제품명과 공급자, 개정 정보를 원문과 납품 라벨에서 대조하세요.',card=body,nav=nav,cta=cta,notes='<p>문서에 표시된 제품과 실제 취급 제품이 같은지 확인하세요. 최신판이 필요한 경우 공급처에 확인하세요.</p>')
def changes(raw,rs):
    new,up=rs['new'],rs['up']
    home=raw['index.html'].decode()
    old_asset=re.search(r'/(assets/home-search-[a-f0-9]+\.js)',home)[1]
    start=raw[old_asset].decode(); text=start
    n=len(new); total=f'{OLD_COUNT+n:,}'; old_total=f'{OLD_COUNT:,}'
    orig_entry={}
    pat=re.compile(r'\{"company":"오성정밀화학","name":"(?:[^"\\]|\\.)*"(?:[^{}"\\]|"(?:[^"\\]|\\.)*")*\}')
    for m in pat.finditer(start):
        d=json.loads(m[0]); orig_entry.setdefault(d['name'],[]).append((m[0],d))
    for r in up:
        matches=orig_entry[r['name']]
        if len(matches)!=1:raise ValueError('ambiguous search entry '+r['name'])
        orig,d=matches[0]
        if 'o-sung.co.kr/customer/file.asp' not in d.get('url',''):raise ValueError('unexpected baseline link '+r['name'])
        text=one(orig,js(entry(r,d)),text)
    anchor="const query = document.querySelector('#query');"
    text=one(anchor,'// Verified Interflon Korean SDS additions\nproducts.push(...'+js([entry(r) for r in new])+');\n'+anchor,text)
    text=one('등록 자료 '+old_total+'건','등록 자료 '+total+'건',text).encode()
    asset='assets/home-search-'+sha(text)[:12]+'.js'
    if home.count(old_total)!=2:raise ValueError('homepage count changed')
    out={asset:text,'index.html':one('/'+old_asset,'/'+asset,home.replace(old_total,total)).encode()}
    directory=one('등록 자료 '+old_total+'건','등록 자료 '+total+'건',raw[M_DIR].decode())
    marker=re.search(r'<article class="row"><div><h2>인터플론 \(Interflon\) MSDS</h2>.*?</article>',directory,re.S)[0]
    out[M_DIR]=one(marker,one('등록 자료 37건',f'등록 자료 {37+n}건',marker),directory).encode()
    i=raw[M_I].decode()
    i=one('등록 자료 37건',f'등록 자료 {37+n}건',i)
    i=one('1–37번째 자료',f'1–{37+n}번째 자료',i)
    anchor='<article class="row catalog-item"'
    e=escape
    def listing(r):
        d=r['date']
        return f'<article class="row catalog-item" data-search="{e((r["company"]+" "+r["name"]).lower())}"><div><div class="status">{e(r["company"])} · 공식 국문 MSDS</div><h3><a href="/{e(r["path"])}">{e(r["name"])}</a></h3><p>원문 개정일 {e(d)}</p></div><div class="result-actions"><a class="action" href="{e(r["url"])}" target="_blank" rel="noopener noreferrer">국문 MSDS PDF 다운로드 ↗</a></div></article>'
    if i.count(anchor)!=37:raise ValueError('Interflon list size changed')
    i=i.replace(anchor,''.join(map(listing,new))+anchor,1)
    out[M_I]=i.encode()
    o=raw[M_O].decode()
    arts=re.compile(r'<article class="row catalog-item".*?</article>',re.S)
    old_rows={re.search(r'<h3><a href="/(products/[^"]+)">',m[0])[1]:m[0] for m in arts.finditer(o)}
    for r in up:
        a=old_rows[r['path']]
        b=re.sub(r'(<div class="status">)[^<]+',lambda m:m[1]+'오성정밀화학 · 공식 국문 MSDS · PDF',a,count=1)
        b=re.sub(r'<div class="result-actions">.*?</div>',lambda m:f'<div class="result-actions"><a class="action" href="{e(r["url"])}" target="_blank" rel="noopener noreferrer">국문 MSDS PDF 다운로드 ↗</a> <a href="{e(r["origin"])}" target="_blank" rel="noopener noreferrer">공식 자료 목록 ↗</a></div>',b,count=1,flags=re.S)
        o=one(a,b,o)
    out[M_O]=o.encode()
    for group in (new,up):
        for r in group:
            related=[x for x in group if x['path']!=r['path']][:3]
            out[r['path']]=render(card(r),related).encode()
    sitemap=raw['sitemap.xml'].decode()
    loc={x.text for x in ET.fromstring(sitemap).iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
    added=[BASE+r['path'] for r in new]
    if len(loc)+n>50000 or len(set(added))!=n or loc.intersection(added):raise ValueError('sitemap capacity or duplicate product path')
    out['sitemap.xml']=one('</urlset>',''.join(f'<url><loc>{u}</loc></url>' for u in added)+'</urlset>',sitemap).encode()
    return out

ROWS={'new': [{'name': 'Interflon LeafGuard®-Clean OTR', 'url': 'https://static.interflon.com/assets/SDS2/6736_SDS_KR_ko_Interflon_Leaf_Guard_Clean_OTR.pdf?v=1776178172', 'id': '6736', 'date': '2026-02-04', 'version': '2.1', 'supplier': 'Interflon BV', 'maker': '/manufacturer-interflon.html', 'company': '인터플론 (Interflon)', 'origin': 'https://interflon.com/kr/sitemaps-2-section-products-49-sitemap.xml', 'path': 'products/daf46c070166820fc191676e.html'}, {'name': 'Interflon Slide Wax Dry (Aerosol)', 'url': 'https://static.interflon.com/assets/SDS2/8887_SDS_KR_ko_Interflon_Slide_Wax_Dry_Aerosol.pdf?v=1776175231', 'id': '8887', 'date': '2026-02-02', 'version': '4.2', 'supplier': 'Interflon BV', 'maker': '/manufacturer-interflon.html', 'company': '인터플론 (Interflon)', 'origin': 'https://interflon.com/kr/sitemaps-2-section-products-49-sitemap.xml', 'path': 'products/78750da8c8408647e7b4d82b.html'}, {'name': 'Interflon Paste HT1200 (Aerosol)', 'url': 'https://static.interflon.com/assets/SDS2/8805_SDS_KR_ko_Interflon_Paste_HT1200_Aerosol.pdf?v=1775138433', 'id': '8805', 'date': '2026-02-05', 'version': '5.4', 'supplier': 'Interflon BV', 'maker': '/manufacturer-interflon.html', 'company': '인터플론 (Interflon)', 'origin': 'https://interflon.com/kr/sitemaps-2-section-products-49-sitemap.xml', 'path': 'products/fac62866314975c88af48592.html'}, {'name': 'Interflon Grease HTG (Aerosol)', 'url': 'https://static.interflon.com/assets/SDS2/8842_SDS_KR_ko_Interflon_Grease_HTG_Aerosol.pdf?v=1775120098', 'id': '8842', 'date': '2026-02-04', 'version': '5.1', 'supplier': 'Interflon BV', 'maker': '/manufacturer-interflon.html', 'company': '인터플론 (Interflon)', 'origin': 'https://interflon.com/kr/sitemaps-2-section-products-49-sitemap.xml', 'path': 'products/5a3f151c7bfa4623b06dff39.html'}, {'name': 'Interflon Grease OG (Aerosol)', 'url': 'https://static.interflon.com/assets/SDS2/8376_SDS_KR_ko_Interflon_Grease_OG_Aerosol.pdf?v=1775121093', 'id': '8376', 'date': '2026-02-04', 'version': '6.5', 'supplier': 'Interflon BV', 'maker': '/manufacturer-interflon.html', 'company': '인터플론 (Interflon)', 'origin': 'https://interflon.com/kr/sitemaps-2-section-products-49-sitemap.xml', 'path': 'products/d2f484012f1b17253484cc8f.html'}, {'name': 'Interflon Food Grease HD2 (Aerosol)', 'url': 'https://static.interflon.com/assets/SDS2/9174_SDS_KR_ko_Interflon_Food_Grease_HD2_Aerosol.pdf?v=1791964563', 'id': '9174', 'date': '2026-10-08', 'version': '6.8', 'supplier': 'Interflon BV', 'maker': '/manufacturer-interflon.html', 'company': '인터플론 (Interflon)', 'origin': 'https://interflon.com/kr/sitemaps-2-section-products-49-sitemap.xml', 'path': 'products/0d53712367b997737e4ae56b.html'}, {'name': 'Interflon Food Grease HD00', 'url': 'https://static.interflon.com/assets/SDS2/9175_SDS_KR_ko_Interflon_Food_Grease_HD00.pdf?v=1776324929', 'id': '9175', 'date': '2026-02-11', 'version': '7.6', 'supplier': 'Interflon BV', 'maker': '/manufacturer-interflon.html', 'company': '인터플론 (Interflon)', 'origin': 'https://interflon.com/kr/sitemaps-2-section-products-49-sitemap.xml', 'path': 'products/ddd8be740aabb47e17bcef8b.html'}, {'name': 'Interflon Food Grease 2', 'url': 'https://static.interflon.com/assets/SDS2/8037_SDS_KR_ko_Interflon_Food_Grease_2.pdf?v=1776324093', 'id': '8037', 'date': '2026-02-10', 'version': '5.5', 'supplier': 'Interflon BV', 'maker': '/manufacturer-interflon.html', 'company': '인터플론 (Interflon)', 'origin': 'https://interflon.com/kr/sitemaps-2-section-products-49-sitemap.xml', 'path': 'products/a6216b1ce38c62f4db79c3f9.html'}], 'up': [{'name': '오성정밀 순간접착경화촉진제', 'exact': '오성정밀 순간접착경화촉진제', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=368', 'origin': 'https://www.o-sung.co.kr/customer/file.asp', 'id': '368', 'date': '', 'version': '', 'submission': 'AA03613-0000000139', 'supplier': '승현기업㈜', 'manufacturer': '', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/273e32a1b6eca8a7928de15c.html'}, {'name': '매직씰 넘버원 (투명)', 'exact': '매직씰 넘버원 - 투명계열', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=367', 'origin': 'https://www.o-sung.co.kr/customer/file.asp', 'id': '367', 'date': '2025-06-13', 'version': '1.1', 'submission': 'AA01532-0000000112', 'supplier': '오성정밀화학㈜', 'manufacturer': '(주)탑씰', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/55ffd4e891b7c6d8b6e9e346.html'}, {'name': '매직씰 넘버원 (유색)', 'exact': '매직씰 넘버원 [유색계열]', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=366', 'origin': 'https://www.o-sung.co.kr/customer/file.asp', 'id': '366', 'date': '2025-06-13', 'version': '1.2', 'submission': 'AA01532-0000000115', 'supplier': '오성정밀화학㈜', 'manufacturer': '(주)탑씰', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/fc6974cfb2cd4262deccf82e.html'}, {'name': '매직씰 바이오 홈 (BIO HOME)', 'exact': '매직씰 BIO HOME', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=365', 'origin': 'https://www.o-sung.co.kr/customer/file.asp', 'id': '365', 'date': '2025-06-13', 'version': '1.3', 'submission': 'AA01532-0000000029', 'supplier': '오성정밀화학㈜', 'manufacturer': '(주)탑씰', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/89dce36c526dafcd8ee93fd2.html'}, {'name': '돼지표본드 D-5251', 'exact': 'D-5251', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=364', 'origin': 'https://www.o-sung.co.kr/customer/file.asp', 'id': '364', 'date': '2023-12-19', 'version': '1.3', 'submission': 'AA13553-0000000017', 'supplier': '대흥화학공업', 'manufacturer': '', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/ab2ddc61238a34a7fef53c1e.html'}, {'name': '씰업 하이드로스탑 엘라스틱 화이트', 'exact': '씰업 하이드로스탑 엘라스틱 화이트 (Seal Up Hydrostop Elastic White)', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=363', 'origin': 'https://www.o-sung.co.kr/customer/file.asp', 'id': '363', 'date': '', 'version': '', 'submission': '', 'supplier': '원씰', 'manufacturer': '', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/5cbf1bee29037ba2d42a0c9f.html'}, {'name': '씰업 하이드로스탑 (회색)', 'exact': '씰업 하이드로스탑 (Seal Up Hydrostop)회색/투명', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=362', 'origin': 'https://www.o-sung.co.kr/customer/file.asp', 'id': '362', 'date': '', 'version': '', 'submission': 'AA15066-0000000004', 'supplier': '원씰', 'manufacturer': '', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/c718748759cce6f6ae41b56b.html'}, {'name': '매직씰 MS-2000 (백색)', 'exact': '매직씰MS-2000(백색)', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=361', 'origin': 'https://www.o-sung.co.kr/customer/file.asp', 'id': '361', 'date': '2025-11-05', 'version': '13.0', 'submission': 'AA00149-0000000225', 'supplier': '(주)원익큐브(오창-실리콘)', 'manufacturer': '', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/abc701b6e8030b7cf8d0fd5f.html'}, {'name': '매직씰 MS-2000 (녹색)', 'exact': '매직씰MS-2000(녹색)', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=360', 'origin': 'https://www.o-sung.co.kr/customer/file.asp', 'id': '360', 'date': '2025-11-05', 'version': '13.0', 'submission': 'AA00149-0000000315', 'supplier': '(주)원익큐브(오창-실리콘)', 'manufacturer': '', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/da123afe30ee4a3e23c6b777.html'}, {'name': '매직씰 MS-2000 (회색)', 'exact': '매직씰MS-2000(회색)', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=359', 'origin': 'https://www.o-sung.co.kr/customer/file.asp', 'id': '359', 'date': '2025-11-05', 'version': '13.0', 'submission': 'AA00149-0000000314', 'supplier': '(주)원익큐브(오창-실리콘)', 'manufacturer': '', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/638b5a76dfcfc2224299b54a.html'}, {'name': '매직폼 플러스', 'exact': 'Magic Foam Plus 750 ㎖(A)', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=358', 'origin': 'https://www.o-sung.co.kr/customer/file.asp', 'id': '358', 'date': '', 'version': '', 'submission': 'AA03613-0000000160', 'supplier': '승현기업㈜', 'manufacturer': '', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/4d7757deece2f77cc10c67bf.html'}, {'name': '매직씰 OUT DOOR (아웃도어)', 'exact': 'MAGICSIL OUTDOOR AC', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=351', 'origin': 'https://www.o-sung.co.kr/customer/file.asp?page=2&keyword=&cate=&cate2=', 'id': '351', 'date': '', 'version': '', 'submission': 'AA12887-0000000010', 'supplier': '주식회사 백곰', 'manufacturer': '', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/b1cfed220dae59b4d992e8ca.html'}, {'name': '매직씰 IN DOOR (인도어)', 'exact': 'MAGICSIL INDOOR AC', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=350', 'origin': 'https://www.o-sung.co.kr/customer/file.asp?page=2&keyword=&cate=&cate2=', 'id': '350', 'date': '', 'version': '', 'submission': 'AA12887-0000000009', 'supplier': '주식회사 백곰', 'manufacturer': '', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/4d7945c80f68e7952e553afa.html'}, {'name': '매직씰 T89 유색계열', 'exact': 'T89 유색', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=330', 'origin': 'https://www.o-sung.co.kr/customer/file.asp?page=3&keyword=&cate=&cate2=', 'id': '330', 'date': '', 'version': '1.0', 'submission': 'AA01532-0000000156', 'supplier': '(주)탑씰', 'manufacturer': '', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/fd712b7081e1ae8450ce4cef.html'}, {'name': '매직씰 T89 투명계열', 'exact': 'T89 투명', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=329', 'origin': 'https://www.o-sung.co.kr/customer/file.asp?page=3&keyword=&cate=&cate2=', 'id': '329', 'date': '2025-02-26', 'version': '1.1', 'submission': 'AA01532-0000000155', 'supplier': '(주)탑씰', 'manufacturer': '', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/ac711ad6cdeef7a72388bb97.html'}, {'name': '매직씰 HIT-300 회색', 'exact': 'HIT-300', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=322', 'origin': 'https://www.o-sung.co.kr/customer/file.asp?page=4&keyword=&cate=&cate2=', 'id': '322', 'date': '2025-10-20', 'version': '11.0', 'submission': 'AA00149-0000000171', 'supplier': '오성정밀화학㈜', 'manufacturer': '(주)원익큐브(오창-실리콘)', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/a518cd3e0833824e745652b9.html'}, {'name': '매직씰 HIT-300 적색', 'exact': 'HIT-300', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=321', 'origin': 'https://www.o-sung.co.kr/customer/file.asp?page=4&keyword=&cate=&cate2=', 'id': '321', 'date': '2025-10-20', 'version': '11.0', 'submission': 'AA00149-0000000172', 'supplier': '오성정밀화학㈜', 'manufacturer': '(주)원익큐브(오창-실리콘)', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/e8bb46c0a71e03fd8199de19.html'}, {'name': '핫멜트 103', 'exact': 'DA103', 'url': 'https://www.o-sung.co.kr/customer/download.asp?num=310', 'origin': 'https://www.o-sung.co.kr/customer/file.asp?page=4&keyword=&cate=&cate2=', 'id': '310', 'date': '', 'version': '', 'submission': '', 'supplier': '㈜동덕켐', 'manufacturer': '', 'maker': '/manufacturer-osung.html', 'company': '오성정밀화학', 'path': 'products/ebb29f48ff4eff70cdb1d4e4.html'}]}
BEFORE={'index.html': '84e3b85a24f8783afbf9119037d20c01a10da5a8e47cb9c675a99faa7c14bddc', 'assets/home-search-5438800da290.js': '5438800da2900e212c4cd299e4b77297b707b7c3c0b55d67879d2617a4052fbd', 'manufacturer-interflon.html': 'af484f7350ab712b70528523acd15372639e027d4b2ec18cd3c01df524c68a0d', 'manufacturer-osung.html': '496bed470314198e2c729e4c38aeb4c6b1aca6234831c89bac526204db6fa1a9', 'manufacturers.html': '7ab544bd11f3984c05f5b2eb617e29b2b82a3d459dcfa7a7dd0cd0a96e802f6f', 'sitemap.xml': '65babfff17b2cd23e8383d7bb9761854416238dd570d2cca5b35bdea06849d6c', 'products/273e32a1b6eca8a7928de15c.html': '1d54e998bda9bff3bdddf455582f94d74afcb86eaf3bec70e429e0e944fd377f', 'products/55ffd4e891b7c6d8b6e9e346.html': 'd0e87c483b38d028569bcc80b1ba513ae9ea62d68a03326fd89c6f7a1ddb9c31', 'products/fc6974cfb2cd4262deccf82e.html': '92a7f9980eb38404dce3104fd21e1b60b819e8476f38bc3585dd58c6ad2c9b4f', 'products/89dce36c526dafcd8ee93fd2.html': 'bd580ba3c047b9e03e41633aea55fe1e2482ddca0a278444562996b8174d5323', 'products/ab2ddc61238a34a7fef53c1e.html': 'a437e68e5abd914fb2e13e87f460b69398d2f1caab8bba6a370bb8a4ddaa6158', 'products/5cbf1bee29037ba2d42a0c9f.html': '34b177ab94783d8fca610838f849de17d5c8d7ea31aff4c0439f7506c06a8d73', 'products/c718748759cce6f6ae41b56b.html': '7c37cd6ed31ff2810bb162dfab4f5be7c656f21b9cc09588772c34dc3ccd21b4', 'products/abc701b6e8030b7cf8d0fd5f.html': '4992754b599d9dd6cea81d3af76ea052ccb98294f311573c6ebd1bdb7ab7eb60', 'products/da123afe30ee4a3e23c6b777.html': 'cf139a23ff4092e4f74a4bb47a68223d88cbfd8d909b63620031e996a4803d6e', 'products/638b5a76dfcfc2224299b54a.html': '69cc728503a8e16d1337248c2bbe086d0659bfc0b5945607384886ed408946c1', 'products/4d7757deece2f77cc10c67bf.html': 'f7c0803b746b3ee9175e5f26f6f4dff2a222e8630b679dcddd77d057eab924de', 'products/b1cfed220dae59b4d992e8ca.html': '2509bfac034441d6052750970af3124d8bc5d8c45586a96860db3c0c2821d6b5', 'products/4d7945c80f68e7952e553afa.html': '5e500ec7bfbe13c9d131e395281898f21d2391bad01ae2a5e04b37a2cc92daf4', 'products/fd712b7081e1ae8450ce4cef.html': '31a06ff28f03fced68b4ad53c56b992862ef6065e1663fe23f309912a9336577', 'products/ac711ad6cdeef7a72388bb97.html': 'c99f6efd32e59c2d9f20026a1e1f599ae5f60253eb6403a1e39e389019fe905e', 'products/a518cd3e0833824e745652b9.html': '3dfcd000a0bd88c18079efb828353427a29516aea568e8f121671b8096d95337', 'products/e8bb46c0a71e03fd8199de19.html': '6cd8f6ea0488bc64e1f29b595d1913a91a7de8187f3a5e3305b924a800b5817c', 'products/ebb29f48ff4eff70cdb1d4e4.html': '22a1075f15910b46ff6fdfa77e25373686cdcdf4836b22fed33132a581841e02'}
AFTER={'assets/home-search-bb87fe6cc9ae.js': 'bb87fe6cc9ae7b17988fc32f2876a8c5c6884a7a5d29b283fffdff52c35112de', 'index.html': '7013eb471b8527c41204aae011a1f93a8aee76410ba38019b22dd3860fcb714c', 'manufacturers.html': 'a112f3c046d6790819f7ec275b69fc41167161911a07587be1ab820377d5c1d4', 'manufacturer-interflon.html': 'a1af86b4e1011da24ddc4ebea526114ef72726a4088c81ad94f977e13da48435', 'manufacturer-osung.html': '7938ca4efe55ba3aa6ef4cbdb1757faa283df97629f0acb690bb8e8d5a6a2622', 'products/daf46c070166820fc191676e.html': 'ff3288402cffa419fb455bdfda616d1e6d17bb5004b29efbf64084247cf03aa6', 'products/78750da8c8408647e7b4d82b.html': 'c72df8e4291a3516085795847d550a233b10546f46605945178c6b9d205b2d39', 'products/fac62866314975c88af48592.html': '166184d9dd67f45dd87379db7e1efb7af1bb3c50b56bbb34b2ada084df412365', 'products/5a3f151c7bfa4623b06dff39.html': '9d2e3e1dd1219f622281b221182c0fb4141f0952db3f086db0efc1e32f3632f1', 'products/d2f484012f1b17253484cc8f.html': '5b6a1952be9e6bbab563c7e119c9ac9877508224c9d9feeb6b270ce34d0af737', 'products/0d53712367b997737e4ae56b.html': '6eb59c1304be68c6b3ca15ea77ff007e9075ac4c10b2d66f7f71331229e67a96', 'products/ddd8be740aabb47e17bcef8b.html': '9cad12aaf390d556d935cb2b934d060aafb8b3757b29d9c8e6445ce77efca8f1', 'products/a6216b1ce38c62f4db79c3f9.html': 'a0c9e7c9956d158e502bc792fba244d8896c9f817d6c83d6e2eaea03eee4e391', 'products/273e32a1b6eca8a7928de15c.html': '8ec9268a1c8bb60efd691959ff291daa07eaf242a0cfa7e3000637513a666f8a', 'products/55ffd4e891b7c6d8b6e9e346.html': '23bf0fb7b794f8f99b1e129ad6b8c30de28fbc93789e7139a92beac7d9bae3c7', 'products/fc6974cfb2cd4262deccf82e.html': '848f95074fb1f3b69058e18ef539068b664ffb50c4233120e254089627232732', 'products/89dce36c526dafcd8ee93fd2.html': '7b9461c978fc7c460a568f07687b80aeb17f9872342398a90260bfd45f9eff80', 'products/ab2ddc61238a34a7fef53c1e.html': 'b0477687dc991e8f1556a378d9f7183bb6810b1d376f34accf4190d996b8cfbb', 'products/5cbf1bee29037ba2d42a0c9f.html': '10079cff4334d41f371a388721ad9fd52b2edf21990d00166143ce3deb9bc1b7', 'products/c718748759cce6f6ae41b56b.html': '9033fedc0836d3d80815a764720088ddc2ad8e48619664e802138b53b966f2ae', 'products/abc701b6e8030b7cf8d0fd5f.html': 'e071acea65eb941e23574b37f6aa0e50e9de50b33f83657b2dba5c70a7a8086b', 'products/da123afe30ee4a3e23c6b777.html': '1678dbfefc2fd5e12dc8262117cac0ff1dfb394340c3a2ffee36c72b2d9319a1', 'products/638b5a76dfcfc2224299b54a.html': '384c736af34f82c1c99334dcfa4cc379dff125c06d0b193b6d9c5f79dc3946b7', 'products/4d7757deece2f77cc10c67bf.html': '8546f6cf75ad0174454922286eb23656ac24ec89c214889ae1b2ead248bde8b2', 'products/b1cfed220dae59b4d992e8ca.html': 'd650bbf6947833ba78cbbe90745e88d6956bceaaf24086dbf74fd67fd892a520', 'products/4d7945c80f68e7952e553afa.html': '669f8791d276097e7346422d972c99427aa44d2ebd6da0fe062e8d61cd3e21d3', 'products/fd712b7081e1ae8450ce4cef.html': '2082dd99f6a87d254333ad88e09da26e1449d7400bff9fedf81b32759e4d9272', 'products/ac711ad6cdeef7a72388bb97.html': 'f378bcd6acb1f699a97ba55516865a3005ee1a7e233964c65d3c6e6fcea0cd30', 'products/a518cd3e0833824e745652b9.html': '1dfd3972d5394ccbcd9945a5429ff2c892371e69a1d82d8ed71d7bb8752a1e72', 'products/e8bb46c0a71e03fd8199de19.html': '25d76550a0007ddfdc6368800d4e83ba3338fccc7dd55103f45f8aa738a898a9', 'products/ebb29f48ff4eff70cdb1d4e4.html': '40e756a6248895dbe92adf13ca260b4a7e9060e8af789d4c9230373d7b30ddc5', 'sitemap.xml': '9fa65e7e6a79e0a03f60a139422bee03660eef3b5deb0525f1e605844f6e949c'}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('webroot',type=Path);a.add_argument('--apply',action='store_true')
    a=a.parse_args();root=a.webroot.resolve(strict=True)
    def safe(rel):
        p=root/rel
        if p.resolve()!=p or not p.parent.is_dir() or (p.exists() and not p.is_file()):raise ValueError('unexpected site path: '+rel)
        return p
    for x in ('ppe-reference.css','site-clean.css','content-quality-v53.css','sitewide-quality-v55.css','document-actions-v56.js'): 
        if not safe(x).is_file():raise ValueError('existing site asset missing: '+x)
    def matches(hashes):
        return all((p:=safe(k)).is_file() and sha(p.read_bytes())==v for k,v in hashes.items())
    if matches(AFTER):print('ALREADY APPLIED');return
    if not matches(BEFORE):raise ValueError('live files no longer match the verified baseline; no changes made')
    raw={k:safe(k).read_bytes() for k in BEFORE}
    if {k:sha(v) for k,v in raw.items()}!=BEFORE:raise ValueError('baseline changed while reading')
    result=changes(raw,ROWS)
    if {k:sha(v) for k,v in result.items()}!=AFTER:raise ValueError('output checksums differ')
    ready=[]
    for rel,blob in result.items():
        p=safe(rel);before=p.read_bytes() if p.is_file() else None
        if rel in raw and before!=raw[rel]:raise ValueError('file changed: '+rel)
        if rel not in raw and before is not None:raise ValueError('unexpected existing path: '+rel)
        ready.append((rel,p,before,blob,p.stat() if before is not None else None))
    if not a.apply:print(f'DRY RUN: {len(ready)} verified files; no changes');return
    with open(root/'index.html','rb') as lock:
        fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        backup=Path(tempfile.mkdtemp(prefix='msdsmoa-interflon-osung-',dir='/var/tmp'));pending=[];done=[]
        def prep(p,blob,st):
            fd,tmp=tempfile.mkstemp(prefix='.moa-sds-',dir=p.parent)
            try:
                with os.fdopen(fd,'wb') as f:
                    f.write(blob);f.flush()
                    a=st or p.parent.stat()
                    n=os.fstat(f.fileno())
                    if (n.st_uid,n.st_gid)!=(a.st_uid,a.st_gid):os.fchown(f.fileno(),a.st_uid,a.st_gid)
                    os.fchmod(f.fileno(),stat.S_IMODE(st.st_mode) if st else 0o644)
                    os.fsync(f.fileno())
            except BaseException:
                Path(tmp).unlink(missing_ok=True);raise
            return Path(tmp)
        try:
            for rel,p,before,blob,st in ready:
                if before is not None:
                    b=backup/rel;b.parent.mkdir(parents=True,exist_ok=True);b.write_bytes(before)
                pending.append((rel,prep(p,blob,st),p,before,st))
            if any((safe(rel).read_bytes() if p.is_file() else None)!=before for rel,_,p,before,_ in pending):raise ValueError('live files changed during preparation; no files replaced')
            print('Backup:',backup,flush=True)
            for rel,tmp,p,before,st in sorted(pending,key=lambda row:(2 if row[0]=='index.html' else 1 if not row[0].startswith(('assets/','products/')) else 0)):
                os.replace(tmp,p);done.append((p,before,st))
        except (Exception,KeyboardInterrupt):
            for p,before,st in reversed(done):
                if before is None:p.unlink(missing_ok=True)
                else:os.replace(prep(p,before,st),p)
            raise
        finally:
            for _,tmp,_,_,_ in pending:tmp.unlink(missing_ok=True)
    print(f"APPLIED: {len(ROWS['new'])} new MSDS; {len(ROWS['up'])} existing MSDS PDF links updated.")
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,ET.ParseError,KeyboardInterrupt) as e:sys.exit(f'STOP: {e}')
