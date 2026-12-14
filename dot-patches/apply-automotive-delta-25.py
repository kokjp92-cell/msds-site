#!/usr/bin/env python3
"""Expand the verified Korean industrial MSDS catalog."""
import argparse, hashlib, html, json, os, re, stat, sys, tempfile
from pathlib import Path
import xml.etree.ElementTree as ET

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


ROWS = [{'title': 'H20 Octocoat Hardener', 'name': 'H20 Octocoat Hardener', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '202123', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/202123/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'H20', 'path': 'products/293741515979bc2d22b0b062.html'}, {'title': 'TR80 Octobase Eco Gun Cleaner', 'name': 'TR80 Octobase ECO Gun Cleaner', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '302306', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/302306/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'TR80', 'path': 'products/bb3bdf3b9e809582dee09011.html'}, {'title': 'TW80 Octobase Eco Thinner', 'name': 'TW80 Octobase ECO Thinner', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '306103', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/306103/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'TW80', 'path': 'products/b01589b01749990fe2568f50.html'}, {'title': 'TW81 Octobase Eco Thinner Slow', 'name': 'TW81 Octobase ECO Thinner Slow', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '306104', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/306104/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'TW81', 'path': 'products/1f501a905f68892d3ec43bd5.html'}, {'title': 'HW65 Octobase Eco Plus Hardener', 'name': 'HW65 옥토베이스에코플러스 경화제', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '306201', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/306201/file.pdf', 'date': '2025-06-17', 'version': '1', 'code': 'HW65', 'path': 'products/c5afc900e6b95f4b1d7f9c19.html'}, {'title': 'TF00 Octocoat Thinner Fast', 'name': 'TF00 Octocoat Thinner Fast', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '308100', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/308100/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'TF00', 'path': 'products/8675242fd7868cae9b66c837.html'}, {'title': 'TF10 Octocoat Thinner Medium', 'name': 'TF10 Octocoat Thinner Medium', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '308101', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/308101/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'TF10', 'path': 'products/c8be162f386ac4d919caf2e0.html'}, {'title': 'TF20 Octocoat Thinner Slow', 'name': 'TF20 Octocoat Thinner Slow', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '308102', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/308102/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'TF20', 'path': 'products/8beb98aa1f7dc785597c7c61.html'}, {'title': 'TD80 Octobase Eco Degreaser', 'name': 'TD80 옥토베이스에코 탈지제', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '311103', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/311103/file.pdf', 'date': '2025-11-04', 'version': '1', 'code': 'TD80', 'path': 'products/9c4bfce6c271c54ba76405bb.html'}, {'title': 'B15 Octobase System Metallic Fine', 'name': 'B15 Octobase System Metallic Fine', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '510015', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/510015/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'B15', 'path': 'products/99d0479836906217d3441126.html'}, {'title': 'B16 Octobase System Metallic Bright', 'name': 'B16 Octobase System Metallic Bright', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '510016', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/510016/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'B16', 'path': 'products/0bbca9cc9fa9c26079495c0f.html'}, {'title': 'B17 Octobase System Metallic Very Fine', 'name': 'B17 Octobase System Metallic Very Fine', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '510017', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/510017/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'B17', 'path': 'products/2f8b2c55b07446e07452e9cb.html'}, {'title': 'B18 Octobase System Metallic Very Coarse', 'name': 'B18 Octobase System Metallic Very Coarse', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '510018', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/510018/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'B18', 'path': 'products/74fe346e336b117e65f6a6f7.html'}, {'title': 'B19 Octobase System Metallic Coarse', 'name': 'B19 Octobase System Metallic Coarse', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '510019', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/510019/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'B19', 'path': 'products/1c823a2b706e8351537a71dc.html'}, {'title': 'B20 Octobase System Metallic', 'name': 'B20 Octobase System Metallic', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '510020', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/510020/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'B20', 'path': 'products/1bff4455ca6256d4937e1950.html'}, {'title': 'B22 Octobase System Mica White Very Fine', 'name': 'B22 Octobase System Mica White Very Fine', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '510022', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/510022/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'B22', 'path': 'products/afa67e0dd303c03a8eb19167.html'}, {'title': 'B23 Octobase System Base Additive', 'name': 'B23 Octobase System Base Additive', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '510023', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/510023/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'B23', 'path': 'products/ca4eaf2f1c25fff01932eef8.html'}, {'title': 'B26 Octobase System Xirallic Green', 'name': 'B26 Octobase System Xirallic Green', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '510026', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/510026/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'B26', 'path': 'products/a380b6973bcb23a4e41c22ee.html'}, {'title': 'B27 Octobase System Xirallic Gold', 'name': 'B27 Octobase System Xirallic Gold', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '510027', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/510027/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'B27', 'path': 'products/53cc27abafc729dcea33aa92.html'}, {'title': 'B28 Octobase System Xirallic Blue', 'name': 'B28 Octobase System Xirallic Blue', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '510028', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/510028/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'B28', 'path': 'products/645307ff70f964fcccf2a338.html'}, {'title': 'B29 Octobase System Xirallic White', 'name': 'B29 Octobase System Xirallic White', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '510029', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/510029/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'B29', 'path': 'products/47a506aae6a5fc886b146fd5.html'}, {'title': 'B31 Octobase System Xirallic Red', 'name': 'B31 Octobase System Xirallic Red', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '510031', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/510031/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'B31', 'path': 'products/837a872caffe4718b436f36b.html'}, {'title': 'B33 Octobase System Metallic Gold', 'name': 'B33 Octobase System Metallic Gold', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '510033', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/510033/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'B33', 'path': 'products/d062b8c0882a634aeac244cb.html'}, {'title': 'B34 Octobase System Mica Copper', 'name': 'B34 Octobase System Mica Copper', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '510034', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/510034/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'B34', 'path': 'products/dc0182fc5b804f1c261f1bca.html'}, {'title': 'B35 Octobase System Mica Purple', 'name': 'B35 Octobase System Mica Purple', 'submission': '', 'company': '(주)클라텍', 'manufacturer': 'Valspar b.v.', 'brand': 'octoral', 'id': '510035', 'url': 'https://sds.octoral.com/en/download_document/KR-kr/510035/file.pdf', 'date': '2023-10-18', 'version': '1', 'code': 'B35', 'path': 'products/b6369c810f660020668de966.html'}]
BASE_URL='https://msdsmoa.com/'
E=html.escape
MAKERS={
'octoral':('옥토랄 (Octoral)','manufacturer-octoral.html','https://sds.octoral.com/en/show_localization_products/KR-kr'),
'debeer':('디비어 리피니시 (DeBeer)','manufacturer-debeer-refinish.html','https://sds.de-beer.com/en/show_localization_products/KR-kr')}
def pdf(x):
    return f'<a class="action" href="{E(x["url"])}">제조사 국문 MSDS 원문 PDF ↗</a>'
def output_from(raw,prior):
    total=f'{45788+len(ROWS):,}'
    old_asset='assets/home-search-92bb0995fcf6.js'
    go={}
    entries=[]
    grouped={}
    for x in ROWS:
        name,page,source=MAKERS[x['brand']]
        title=name+' '+x['name']+' MSDS'
        grouped.setdefault(x['brand'],[]).append(x)
        attrs=[('제품명',x['name']),('공급자',x['company']),('제조자',x['manufacturer']),('제품 코드',x['code']),('원문 개정일',x['date']),('원문 표시 버전',x['version'])]
        if x['submission']:attrs.append(('원문 표시 MSDS 제출번호',x['submission']))
        details=''.join(f'<dt>{E(k)}</dt><dd>{E(v)}</dd>' for k,v in attrs)
        body=f'<nav aria-label="현재 위치"><a href="/manufacturers.html">제조사별 자료실</a> › <a href="/{page}">{E(name)}</a></nav><section><h2>공식 국문 물질안전보건자료</h2><dl>{details}</dl><p>{pdf(x)} <a href="{E(source)}">공식 자료실 ↗</a></p></section><p>제품 라벨의 제조사·제품명·등급이 원문과 일치하는지 확인하세요.</p>'
        go[x['path']]=layout(x['path'],title,f'{title} 국문 공식 원문 PDF · 원문 개정 {x["date"]}.',body)
        entries.append(dict(company=name,name=x['name'],keywords=' '.join(x[k] for k in ['title','name','code','submission','company','manufacturer']),detail=f'공식 국문 PDF · 원문 개정 {x["date"]}',url=x['url'],label='제조사 국문 MSDS PDF ↗',instructions='납품 라벨의 제품명과 등급을 PDF 원문의 첫 페이지와 대조하세요.',detailPath='/'+x['path']))
    js=raw[old_asset].decode()
    anchor="const query = document.querySelector('#query');"
    js=unique(js,anchor,'// more-automotive-kr-v1\nproducts.push(...'+json.dumps(entries,ensure_ascii=False,separators=(',',':'))+');\n'+anchor)
    js=unique(js,'등록 자료 45,788건','등록 자료 '+total+'건').encode()
    asset='assets/home-search-'+sha(js)[:12]+'.js'
    go[asset]=js
    home=raw['index.html'].decode()
    if home.count('45,788')!=2:raise ValueError('homepage data count changed')
    go['index.html']=unique(home.replace('45,788',total),'/'+old_asset,'/'+asset).encode()
    s=raw['manufacturers.html'].decode()
    m=re.search(r'총 (\d+)개 제조사·브랜드·공급사, 등록 자료 45,788건',s)
    if not m:raise ValueError('manufacturer total changed')
    s=unique(s,m[0],m[0].replace('45,788',total))
    for b,rs in grouped.items():
        name,page,source=MAKERS[b]
        h=raw[page].decode()
        oldn=h.count('<article>')
        records=''.join(f'<article><h3><a href="/{x["path"]}">{E(x["name"])} MSDS</a></h3><p>{E(x["company"])} · 국문 PDF · 원문 개정 {x["date"]}</p>{pdf(x)}</article>' for x in rs)
        h=unique(h,f'공식 국문 MSDS {oldn}건.',f'공식 국문 MSDS {oldn+len(rs)}건.')
        go[page]=unique(h,'</main>',records+'</main>').encode()
        card=re.search(r'<article class="row"><div><h2>'+re.escape(name)+r' MSDS</h2>.*?</article>',s)
        if not card:raise ValueError('manufacturer row missing for '+b)
        s=unique(s,card[0],unique(card[0],f'등록 자료 {oldn}건',f'등록 자료 {oldn+len(rs)}건'))
    go['manufacturers.html']=s.encode()
    s=raw['sitemap.xml'].decode()
    locs={x.text for x in ET.fromstring(s).iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
    locations=[BASE_URL+x['path'] for x in ROWS]
    if len(locs)+len(locations)>50000 or locs.intersection(locations) or len(set(locations))!=len(locations):raise ValueError('sitemap limits or duplicate URL')
    go['sitemap.xml']=unique(s,'</urlset>',''.join(f'<url><loc>{u}</loc></url>' for u in locations)+'</urlset>').encode()
    ET.fromstring(go['sitemap.xml'])
    return go

STATES = [{'n': 25, 'prior': False, 'base': {'index.html': '1ea21c812a03f9e4840998b97bad1844209153d0d1b61d769c0c603adbdaaf1b', 'assets/home-search-92bb0995fcf6.js': '92bb0995fcf6d70c8872325a0a73713625beec63d777e96038ba9c896eda64f1', 'manufacturers.html': 'c36470a5250abf39ffc7fac77d7e4c1c3da5f8190aeb184f1fa166aa180a6724', 'sitemap.xml': '516c7b4b441b420bdb915a1548250381df4de7e9bea6bf71f7e010cc25095ef1', 'manufacturer-octoral.html': 'c02903617ce50507a972c499abd2b2b2b35c6289092ca0978dc44d85c6b9d452'}, 'final': {'products/293741515979bc2d22b0b062.html': '222cfb6aeffa3e53e17099edaaa8cb7aa67d071d0b64f079d9a73f0f5300c7db', 'products/bb3bdf3b9e809582dee09011.html': '75a35a69b8f70eb17f42ff814edd372c8b3dc709c4bb48bb536641043d8f183c', 'products/b01589b01749990fe2568f50.html': '5d57a9fb2eba801ba6d6475b156eac04abf49749ddd2503996b4c72efb27b45c', 'products/1f501a905f68892d3ec43bd5.html': '2fe5f9ed45ad4358d9b84a1bd81b042f9ea8da3abd136ea32057ea5485ccf3e4', 'products/c5afc900e6b95f4b1d7f9c19.html': '00d1566ab4879f2287e580db5efbeac57bec3bd6391add23a463cb315edb8236', 'products/8675242fd7868cae9b66c837.html': '1832aa55da23a1ebaf4dba85ed9a4aa122cd2872cba960c1716ff0cab35c7835', 'products/c8be162f386ac4d919caf2e0.html': 'a4a21501623dce674d52e6857c943ab757c75d324da398ff6f4ce052298a10f3', 'products/8beb98aa1f7dc785597c7c61.html': '89485a27fd8031805f192f0305756f62b6ed3accff7663aa29cf3d626c791bfe', 'products/9c4bfce6c271c54ba76405bb.html': 'ead4f8822284ec85265fc33fac70137af79369077392cd287d014e6ca6f0e670', 'products/99d0479836906217d3441126.html': '3d3551758b577025e1e8518dc4548adbc951bcaede99a3d4ebb9820ace156073', 'products/0bbca9cc9fa9c26079495c0f.html': '6be87e2fb5086968dbe01a54891c0a1b23f7c3f4e6834a37eb7c5d0b22ad691c', 'products/2f8b2c55b07446e07452e9cb.html': '3a26ea692cb9ed242654077bf76cc46926a864aecd68337f521d82787d76aac1', 'products/74fe346e336b117e65f6a6f7.html': '69d4dbae105b544d3591508a00123ed6ee3043d3ffcc8a57b7252b7dfe07cd41', 'products/1c823a2b706e8351537a71dc.html': '17886974417fc903164c2e53e5a6c4a93b5e0cf741235567da58309d7ac08549', 'products/1bff4455ca6256d4937e1950.html': 'eb766dea67897f971703bb15c1632cdf306e0f58a970f60694102379e807c33a', 'products/afa67e0dd303c03a8eb19167.html': '219a8c8b10ae615f4534d66b0998677f1d99c9c33dce849b8ca750d1afcab3eb', 'products/ca4eaf2f1c25fff01932eef8.html': '36ca6a96b7523f32ea4537dd6f2147a38783f684fecd9de21807f0969f622125', 'products/a380b6973bcb23a4e41c22ee.html': '2258f9f56e6c7e2290e2b92c1067dfbd45fcaa7abd5cbd6ffcbc9070ed63b6d8', 'products/53cc27abafc729dcea33aa92.html': 'e8b66f561c49c1d3165198768dee9e58ddce3e8b3e41704ab465a74d6cc81de8', 'products/645307ff70f964fcccf2a338.html': 'd4443ee07ea90eb314a85342825deb6862efde17e6f7d34123bcac10cc97d843', 'products/47a506aae6a5fc886b146fd5.html': 'e082a060829d805b85f66c1e7e3b0efcdc358ad21ef0433382f7654cb37f9116', 'products/837a872caffe4718b436f36b.html': '4f902107a12e7c8f559e612eb36df7df42018d862b2d550467909d861ae16e81', 'products/d062b8c0882a634aeac244cb.html': 'fbc389bf63ad0d59647a97959a1e396686204ce3d7a7092ae79e8d069e53ee55', 'products/dc0182fc5b804f1c261f1bca.html': '0363b26d9d6c96257c71b94e5f7db1cc9002970a4b7ed8e1df842635a3e470c1', 'products/b6369c810f660020668de966.html': 'def23a61b168b428baa5c61319538406e92ad4fbd40d0b5b818d80738bb3fda4', 'assets/home-search-0b7904d25edd.js': '0b7904d25edd8e79678faee7700fb4b40f61e644adb16cc439268d33c08a0253', 'index.html': '784b7ba6a93a0d97c7ec9f7d4f1a199b14e9198ec4f5f01d2036cca7ea6ada6a', 'manufacturer-octoral.html': '8931be3dda46e493906c9c7cea3ffe528fb409e464b9240f13b6902de7286485', 'manufacturers.html': 'f43e7575b229e408649e7511e0edb0ba1daf46b823e68ac8bdc1b9cca50d9497', 'sitemap.xml': 'f1f21bb0ff9a589d14a0ec710c90781f480a31d47d1328fdbbdc1df090b92552'}}]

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
    if state is None:raise ValueError('live site differs from the verified 45,788-record baseline; nothing changed')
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
        planorder={name:1 for name in ('index.html','manufacturers.html','sitemap.xml','manufacturer-octoral.html','manufacturer-debeer-refinish.html')}
        for tmp,p in sorted(staged,key=lambda i:planorder.get(str(i[1].relative_to(root)),0)): os.replace(tmp,p)
    finally:
        for tmp,_ in staged: tmp.unlink(missing_ok=True)
    print(f'APPLIED: {len(plan)} files; {state['n']} new MSDS records')

if __name__=='__main__':
    try: main()
    except (OSError,ValueError,ET.ParseError) as e: sys.exit(f'STOP: {e}')
