import argparse,ast,hashlib,html,json,re,shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--test',default='test');a=p.parse_args()
source=Path('staged73.py').read_text()
front=source.split('\nSTATES = ',1)[0]
tail=source.split('\ndef main():',1)[1]
g={};exec(front,g)
rows=g['ROWS'].copy()
prior={x['url'] for x in rows}
prior_id={x['submission'] for x in rows if x['submission']}
live=Path('active.js').read_text()+''.join(x.read_text() for x in Path('base').glob('*-products.json'))
suppliers={
 'dowenterprise':('다우기업','manufacturer-dow-enterprise.html','https://www.dowenterprise.com/pc/center/center03.php?cat=1'),
 'universaloils':('유니버셜오일','manufacturer-universal-oils.html','https://www.universaloils.co.kr/bbs/board.php?bo_table=datas'),
}
more=[]
for f in ('axalta-verified.jsonl','dow-verified.jsonl','uo-verified.jsonl'):
 if not Path(f).is_file():continue
 for l in Path(f).read_text().splitlines():
  x=json.loads(l)
  if x['url'] in prior or (x['submission'] and x['submission'] in prior_id) or x['url'] in live or (x['submission'] and x['submission'] in live):continue
  x['path']='products/'+hashlib.sha256((x['brand']+':'+x['id']).encode()).hexdigest()[:24]+'.html'
  prior.add(x['url'])
  if x['submission']:prior_id.add(x['submission'])
  more.append(x)
assert more and len({x['path'] for x in rows+more})==len(rows)+len(more)
new=json.dumps(rows+more,ensure_ascii=False)
front=re.sub(r'^ROWS = .*',lambda _: 'ROWS = '+new,front,count=1,flags=re.M)
present={x['brand'] for x in more}&set(suppliers)
groups={k:suppliers[k] for k in sorted(present)}
front=front.replace('GROUPS.update(NEW_GROUPS)','GROUPS.update(NEW_GROUPS)\nCATALOG_GROUPS='+repr(groups)+'\nGROUPS.update(CATALOG_GROUPS)')
front=front.replace("if x['brand']=='rauh' else","if x['brand'] in ('rauh','dowenterprise') else")
front=front.replace('제조사 공식 목록 ↗','공식 원문 목록 ↗')
special='''        if b in CATALOG_GROUPS:
            h=raw[p].decode()
            m=re.search(r'<h2 id="catalog-heading">등록 자료 (\\d+)건</h2>',h)
            if not m:raise ValueError('catalog record count missing: '+b)
            prev=int(m[1]); newnum=prev+len(rs)
            h=unique(h,m[0],m[0].replace(f'등록 자료 {prev}건',f'등록 자료 {newnum}건'))
            h=unique(h,f'1–{prev}번째 자료',f'1–{newnum}번째 자료')
            first='<article class="row catalog-item"'
            i=h.find(first)
            if i<0:raise ValueError('catalog row anchor missing: '+b)
            escaped=lambda v: E(v,quote=True)
            insert=''.join(f'<article class="row catalog-item" data-search="{escaped((name+" "+x["name"]+" "+x["code"]+" "+x["submission"]).lower())}"><div><div class="status">{escaped(name)} · 공식 국문 MSDS</div><h3><a href="/{escaped(x["path"])}">{escaped(x["name"])}</a></h3><p>원문 {escaped(x["date_label"])} {escaped(x["date"])}</p></div><div class="result-actions"><a class="action" href="{escaped(x["url"])}" target="_blank" rel="noopener noreferrer">국문 MSDS PDF ↗</a></div></article>' for x in rs)
            out[p]=(h[:i]+insert+h[i:]).encode()
            card=re.search(r'<article class="row"><div><h2>'+re.escape(name)+r' MSDS</h2>.*?</article>',s)
            if not card:raise ValueError('catalog directory row missing: '+b)
            s=unique(s,card[0],unique(card[0],f'등록 자료 {prev}건',f'등록 자료 {newnum}건'))
            continue
'''
front=front.replace('        h=raw[p].decode()\n',special+'        h=raw[p].decode()\n',1)
scope=set(g['STATES'][0]['base']) if 'STATES' in g else set(ast.literal_eval(re.search(r'^STATES = (.*)$',source,re.M)[1])[0]['base'])
scope.update(v[1] for v in groups.values())
raw={k:(Path('base')/k).read_bytes() for k in sorted(scope)}
expected=ast.literal_eval(re.search(r'^STATES = (.*)$',source,re.M)[1])[0]['base']
for k,sha in expected.items():assert hashlib.sha256(raw[k]).hexdigest()==sha,k
n={};exec(front,n);new=n['output_from'](raw,False)
sha=n['sha']
state=[dict(n=len(rows+more),prior=False,base={k:sha(v) for k,v in raw.items()},final={k:sha(v) for k,v in new.items()})]
tail=tail.replace("planorder={name:1 for name in ('index.html','manufacturers.html','sitemap.xml','manufacturer-octoral.html','manufacturer-debeer-refinish.html','manufacturer-wuerth-korea.html')}","planorder={name:1 for name in raw if not name.startswith('assets/')}")
Path('apply-1540.py').write_text(front+'\nSTATES = '+repr(state)+'\n\ndef main():'+tail)
Path('combined.json').write_text(json.dumps(rows+more,ensure_ascii=False,indent=2)+'\n')
dest=Path(a.test);dest.mkdir()
(dest/'products').mkdir()
for k,v in raw.items():
 f=dest/k; f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(v)
print('New this run',len(more),'overall staged',len(rows+more),'files',len(new))
