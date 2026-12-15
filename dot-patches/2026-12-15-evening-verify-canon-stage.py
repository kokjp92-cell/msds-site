from pathlib import Path
import argparse,json,hashlib,subprocess
import xml.etree.ElementTree as ET
p=argparse.ArgumentParser();p.add_argument('root',type=Path);a=p.parse_args()
m=json.loads((a.root/'stage-manifest.json').read_text())
def get(f):
 b=(a.root/f).read_bytes();assert hashlib.sha256(b).hexdigest()==m['overlay'][f],f
 return b
for f in m['overlay']:get(f)
search=next(f for f in m['overlay'] if f.startswith('assets/home-search-'))
detail=next(f for f in m['overlay'] if f.startswith('assets/detail-index-'))
for f in (search,detail):subprocess.run(['node','--check',str(a.root/f)],check=True)
t=get(search).decode();anchor=");\nconst query = document.querySelector('#query');";end=t.index(anchor)
start=t.rindex('products.push(...',0,end)+len('products.push(...')
entries=json.loads(t[start:end]);assert len(entries)==m['new_products']
d=json.loads(get(detail).decode().strip().removeprefix('window.msdsDetailIndex=').removesuffix(';'))
archive=get('manufacturer-canon-production-printing.html').decode()
h=get('index.html').decode();assert '/'+search in h and '/'+detail in h
ns='{http://www.sitemaps.org/schemas/sitemap/0.9}'
locs={x.text for x in ET.fromstring(get('sitemap-products-003.xml')).iter(ns+'loc')}
for r in entries:
 for key in ([r['company'],r['name']],[r['company'],r['name'],r['url']]):
  assert d[json.dumps(key,separators=(',',':'),ensure_ascii=False)]==r['detailPath']
 path=r['detailPath'].lstrip('/')
 assert path in m['overlay'] and 'https://msdsmoa.com/'+path in locs and r['detailPath'] in archive
 txt=get(path)
 assert b'product-assistance' in txt and b'verified-document' in txt
print(len(entries),'search entries, canonical routes, detail templates, and sitemap links match')
