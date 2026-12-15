#!/usr/bin/env python3
"""Build non-public previews for checked Canon sourced records. This does not update the site."""
from pathlib import Path
from urllib.parse import urlsplit
import importlib.util,argparse,hashlib,html,json,re
parser=argparse.ArgumentParser()
parser.add_argument('records',type=Path)
parser.add_argument('template',type=Path)
parser.add_argument('out',type=Path)
args=parser.parse_args()
pin='132380d6d0e164b242c7bbeee4185379ca78bd903c849f6d74356aecfdc7b8cc'
if hashlib.sha256(args.template.read_bytes()).hexdigest()!=pin:raise SystemExit('Unexpected reference template')
m=importlib.util.spec_from_file_location('locked_template',args.template);p=importlib.util.module_from_spec(m);m.loader.exec_module(p)
data=json.loads(args.records.read_text())
rows=[]
for d in data['rows']:
 name=d['display_product_name'].strip()
 brand='캐논 프로덕션 프린팅'
 url=d['pdf_url']
 host=urlsplit(url)
 assert host.scheme=='https' and host.netloc=='filesdownload.cpp.canon' and '/?downloadFile=true&id=' in url
 assert re.fullmatch(r'\d{4}-\d\d-\d\d',d['revision_date'])
 path='products/'+hashlib.sha256((brand+'\x1f'+name.casefold()).encode()).hexdigest()[:24]+'.html'
 rows.append(dict(name=name,company=brand,path=path,maker='/manufacturer-canon-production-printing.html',url=url,origin=data['source'],exact=d['exact_product_name'].strip(),code='; '.join(d['article_codes']),supplier=d['provider'],supplier_role=d['provider_role'],manufacturer='',date=d['revision_date'],version='',display_source='캐논 공식 원문',aliases=['Canon','Canon Production Printing',d['category'],*d['article_codes']],priority_group='산업용 인쇄 소모품',notes='캐논 공식 자료실에서 Republic of Korea / Korean을 선택한 원문입니다. 현장에서 쓰는 제품명과 품목 번호를 대조하고, 최신본은 실제 납품 공급자에게 확인하세요.'+(' 원문 제조자/수입자/유통업자 항목: '+d['original_named_company']+'.' if d['original_named_company'] else '')))
assert len({x['path'] for x in rows})==len(rows)
out=args.out
for r in rows:
 txt=p.doc(r,rows).decode()
 assert '<html lang="ko">' in txt and '/manufacturers.html' in txt and r['supplier_role'] in txt
 assert f'<link rel="canonical" href="https://msdsmoa.com/{r["path"]}">' in txt
 assert html.escape(r['url']) in txt and html.escape(r['name']) in txt
 assert 'class="msds-verified-document-facts"' in txt and 'product-assistance' in txt
 assert '원문 개정' in txt and '같은 업체의 다른 등록 자료' in txt
 f=out/r['path'];f.parent.mkdir(parents=True,exist_ok=True);f.write_text(txt)
(out/'canon-content-records.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
print('non-public tested static preview pages',len(rows))
