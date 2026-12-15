#!/usr/bin/env python3
"""Build a staged additive Canon-only review bundle; never writes into production."""
import argparse,hashlib,html,json,re
from pathlib import Path
import xml.etree.ElementTree as ET
a=argparse.ArgumentParser();a.add_argument('baseline',type=Path);a.add_argument('preview',type=Path);a.add_argument('out',type=Path);args=a.parse_args()
b=args.baseline; o=args.out
assert o.resolve()!=b.resolve() and not o.exists(), 'Use a fresh separate staging directory'
base='https://msdsmoa.com/'
search='assets/home-search-64b79b2fad0e.js'; detail='assets/detail-index-5ff04b6d8f41.js'
archive='manufacturer-canon-production-printing.html'
brand='캐논 프로덕션 프린팅'
ns='{http://www.sitemaps.org/schemas/sitemap/0.9}'
def sha(v):return hashlib.sha256(v).hexdigest()
def rep(s,target,replacement):
 assert s.count(target)==1,target
 return s.replace(target,replacement,1)
def jt(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def js(v):return jt(v).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
def urls(data):return [x.text for x in ET.fromstring(data).iter(ns+'loc')]
seed=['index.html','manufacturers.html',search,detail,'sitemap.xml','sitemap-pages.xml',*(f'sitemap-products-00{i}.xml' for i in range(1,4))]
data={f:(b/f).read_bytes() for f in seed}
assert sha(data[search]).startswith('64b79b2fad0e') and sha(data[detail]).startswith('5ff04b6d8f41')
rows=json.loads((args.preview/'canon-content-records.json').read_text())
assert rows and all(r['company']==brand and r['maker']=='/'+archive for r in rows)
assert len({r['path'] for r in rows})==len(rows)
index_prefix='window.msdsDetailIndex='
d=data[detail].decode();assert d.startswith(index_prefix)
old_index=json.loads(d[len(index_prefix):].strip().removesuffix(';'));idx=old_index.copy();existing=set(idx.values());entries=[];output={}
for r in rows:
 path=r['path'];pair=jt([brand,r['name']]);key=jt([brand,r['name'],r['url']])
 assert re.fullmatch('products/[0-9a-f]{24}\\.html',path) and '/'+path not in existing and pair not in idx and key not in idx
 idx[pair]=idx[key]='/'+path; existing.add('/'+path)
 assert r['url'] not in data[search].decode()
 entries.append(dict(company=brand,name=r['name'],url=r['url'],detailPath='/'+path,verifiedList=r['origin'],keywords=' '.join([brand,r['name'],r['exact'],r['code'],*r['aliases']]),detail='국문 MSDS · 공식 PDF · 원문 개정 '+r['date'],label='국문 MSDS PDF 다운로드 ↗',instructions=r['notes']))
 output[path]=(args.preview/path).read_bytes()
 assert ('href="https://msdsmoa.com/'+path+'"').encode() in output[path]
assert all(idx[k]==v for k,v in old_index.items())
d=(index_prefix+jt(idx)+';\n').encode();dn='assets/detail-index-'+sha(d)[:12]+'.js'
old='49,448';new=f'{49448+len(rows):,}';s=data[search].decode()
anchor="const query = document.querySelector('#query');"
s=rep(s,anchor,'products.push(...'+js(entries)+');\n'+anchor)
s=rep(s,'등록 자료 '+old+'건','등록 자료 '+new+'건').encode()
sn='assets/home-search-'+sha(s)[:12]+'.js'
home=data['index.html'].decode()
assert home.count(old)==2 and archive not in home
home=rep(rep(home,'/'+search,'/'+sn),'/'+detail,'/'+dn).replace(old,new)
output.update({'index.html':home.encode(),sn:s,dn:d})
h=html.escape; origin=rows[0]['origin']; title=brand+' 국문 MSDS'
card=(f'<article class="row"><div><h2>{title}</h2><p class="meta">산업용 인쇄 잉크, 현상액, 토너</p>'
      f'<p class="catalog-count">등록 자료 {len(rows)}건</p></div><a class="action" href="/{archive}">자료실 열기 ↗</a></article>')
directory=data['manufacturers.html'].decode();assert archive not in directory
directory=rep(directory,'등록 자료 '+old+'건','등록 자료 '+new+'건')
m=re.search(r'총 (\d+)개 제조사·브랜드·공급사',directory);assert m
directory=rep(directory,m[0],f'총 {int(m[1])+1}개 제조사·브랜드·공급사')
mark='<section class="catalog-hub" aria-label="제조사 목록">'
output['manufacturers.html']=rep(directory,mark,mark+card).encode()
listed=''.join(f'<article class="row catalog-item"><h2><a href="/{h(r["path"])}">{h(r["name"])}</a></h2><p>{h(r["supplier_role"])}: {h(r["supplier"])} · 원문 개정 {h(r["date"])}</p><p><a class="action" href="{h(r["url"])}" rel="noopener noreferrer" target="_blank">국문 MSDS PDF 다운로드 ↗</a></p></article>' for r in rows)
output[archive]=(f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} | MSDS 모아</title><link rel="canonical" href="{base+archive}"><link rel="stylesheet" href="/site-clean.css"><style>main,header{{max-width:960px;margin:auto;padding:16px}}article{{border-bottom:1px solid #cbd5e1;padding:10px 0}}article h2{{overflow-wrap:anywhere}}</style></head><body><header><nav><a href="/">홈</a> · <a href="/manufacturers.html">제조사별 자료실</a></nav><h1>{title}</h1><p>등록 자료 {len(rows)}건. <a href="{h(origin)}">캐논 공식 자료실</a>의 한국용 국문 원문입니다.</p></header><main>{listed}</main></body></html>').encode()
shards=urls(data['sitemap.xml']); files=[v.removeprefix(base) for v in shards];assert set(files)==set(seed[5:])
existing=set()
for f in files:
 old_urls=urls(data[f]);assert len(old_urls)==len(set(old_urls)) and not existing.intersection(old_urls)
 existing.update(old_urls)
assert len(existing)==49784
for f,paths in [('sitemap-pages.xml',[archive]),('sitemap-products-003.xml',[r['path'] for r in rows])]:
 extra=[base+u for u in paths]; prev=urls(data[f])
 assert not set(extra)&existing and len(prev)+len(extra)<=50000
 tail=''.join(f'<url><loc>{h(u)}</loc></url>' for u in extra)
 staged=rep(data[f].decode(),'</urlset>',tail+'</urlset>').encode()
 assert urls(staged)==prev+extra
 output[f]=staged;existing.update(extra)
assert len(existing)==49785+len(rows)
for f,c in output.items():
 path=o/f;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(c)
(o/'stage-manifest.json').write_text(jt(dict(state='offline staging only, do not deploy this snapshot directly',new_products=len(rows),live_home_baseline=old,staged_home=new,sitemap_total=len(existing),baseline={f:sha(v) for f,v in data.items()},overlay={f:sha(c) for f,c in output.items()}))+'\n')
print(f'Staged {len(rows)} pages; catalog {new}; sitemap {len(existing)}; unchanged sitemap index')
