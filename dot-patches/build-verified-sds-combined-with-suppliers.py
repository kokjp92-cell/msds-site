import re,json,hashlib
from pathlib import Path
d=Path('/tmp/moa-1510/drop')
fix=Path('/tmp/moa-search-fix/test')
source=(d/'apply-afternoon-delta.py').read_text()
rows=json.loads((d/'verified-delta.json').read_text())
known={x['submission'] for x in rows if x['submission']}
for l in [l for f in (Path('axalta-verified.jsonl'),Path('spies/axalta-verified.jsonl'),Path('suppliers-verified.jsonl')) if f.exists() for l in f.read_text().splitlines()]:
    x=json.loads(l)
    if not x['submission'] or x['submission'] in known:continue
    known.add(x['submission'])
    x['path']='products/'+hashlib.sha256((x['brand']+':'+x['id']).encode()).hexdigest()[:24]+'.html'
    rows.append(x)
assert len(rows)>48 and len(rows)==len({x['path'] for x in rows})==len({x['url'] for x in rows})
g=dict(rauh=('라우화학 (Super Lube)','manufacturer-rauh-super-lube.html','https://rauh.kr/sub1/sub1_6.htm'),cromax=('크로맥스 (Cromax)','manufacturer-axalta-cromax.html','https://www.cromax.com/kr/ko_KR/products/tds-sds/msds.html'),spies=('스피스헤커 (Spies Hecker)','manufacturer-axalta-spies-hecker.html','https://www.spieshecker.com/kr/ko_KR/products/tds-sds/msds.html'))
pfx=source.split('\nROWS = ',1)[0]+'\nROWS = '+repr(rows)+'\n'
core=(d/'delta1510-core.py').read_text()
core=core.replace('def output_from(raw,prior):','NEW_GROUPS='+repr(g)+'\nGROUPS.update(NEW_GROUPS)\ndef output_from(raw,prior):')
core=core.replace("name,p,url=GROUPS[x['brand']]","name,p,url=GROUPS[x['brand']]\n        original=x.get('origin',url)\n        label=x.get('date_label','개정일')\n        date=x['date']\n        provider=x.get('supplier_role','공급자')\n        pdf_cta='공급사 국문 MSDS 원문 PDF' if x['brand']=='rauh' else '공식 국문 MSDS 원문 PDF'")
core=core.replace("('공급자',x['company'])","(provider,x['company'])")
core=core.replace('제조사 국문 MSDS 원문 PDF ↗','{E(pdf_cta)} ↗')
core=core.replace("label='제조사 국문 MSDS PDF ↗'","label=pdf_cta+' ↗'")
core=core.replace('href="{E(original)}">제조사 공식 목록','href="{E(original)}">공식 원문 목록')
core=core.replace("('원문 개정일',x['date'])","(label+' (원문 표기)',date)").replace("for k,v in rows)","for k,v in rows if v)")
core=core.replace('href="{E(url)}">공식 자료실','href="{E(original)}">제조사 공식 목록')
core=core.replace('원문 개정 {x["date"]}','{E(label)} {E(date)}',1).replace('원문 개정 '+chr(39)+'+x[\'date\']',chr(39)+'+label+\' \'+date')
core=core.replace('title,f\'{title} 국문 원문 PDF · {E(label)} {E(date)}.\'','title,f\'{title} 국문 원문 PDF · {label} {date}.\'')
core=core.replace("'드비어 디비어 디비어리피니시' if x['brand']=='debeer' else ''","{'debeer':'드비어 디비어 디비어리피니시','cromax':'크로맥스 크로막스 엑솔타 Axalta','spies':'스피스헤커 스피스해커 엑솔타 Axalta','rauh':'라우화학 슈퍼루브 수퍼루브 SUPERLUBE SUPER LUBE SYNCO'}.get(x['brand'],'')")
core=core.replace("m=re.search(r'총 \\d+개 제조사·브랜드·공급사, 등록 자료 45,871건',s)","m=re.search(r'총 (\\d+)개 제조사·브랜드·공급사, 등록 자료 45,871건',s)")
core=core.replace("s=unique(s,m[0],m[0].replace('45,871',total))","s=unique(s,m[0],m[0].replace('45,871',total).replace('총 '+m[1]+'개','총 '+str(int(m[1])+sum(b in NEW_GROUPS for b in groups))+'개'))")
begin=core.index('        h=raw[p]')
end=core.index('        h=unique(h,m[0]',begin)
core=core[:begin]+'''        listings=''.join(f'<article><h3><a href="/{x["path"]}">{E(x["name"])} MSDS</a></h3><p>{E(x["company"])} · 국문 PDF · {E(x.get("date_label","원문 개정일"))} {E(x["date"])}</p><a class="action" href="{E(x["url"])}">공식 국문 MSDS PDF ↗</a></article>' for x in rs)
        if b in NEW_GROUPS:
            intro=f'<p>공식 목록과 원문에서 확인한 국문 MSDS {len(rs)}건입니다. 제품 식별 코드가 일치하는지 확인하세요.</p><p><a href="{E(url)}">공식 자료실 ↗</a></p>'
            out[p]=decorate(layout(p,name+' MSDS',f'{name} 공식 국문 MSDS {len(rs)}건.',intro+listings))
            a='<article class="row"><div><h2>옥토랄 (Octoral) MSDS</h2>'
            card=f'<article class="row"><div><h2>{E(name)} MSDS</h2><p class="meta">제품별 공식 국문 MSDS 원문이 있습니다.</p><p class="catalog-count">등록 자료 {len(rs)}건</p></div><a class="action" href="/{p}">자료 목록 보기 →</a></article>'
            s=unique(s,a,card+a)
            continue
        h=raw[p].decode()
        m=re.search(r'공식 국문 MSDS (\\d+)건\\.',h)
        if not m:raise ValueError('maker record count missing: '+b)
        prev=int(m[1])
'''+core[end:]
core=core.replace("loc=[BASE_URL+x['path'] for x in ROWS]","loc=[BASE_URL+x['path'] for x in ROWS]+[BASE_URL+NEW_GROUPS[b][1] for b in groups if b in NEW_GROUPS]")
pfx+=core
z={}
exec(pfx,z)
raw={k:(d/k).read_bytes() for k in ('sitemap.xml','manufacturer-octoral.html','manufacturer-debeer-refinish.html','manufacturer-wuerth-korea.html')}
raw['manufacturers.html']=Path('live-makers.html').read_bytes()
assert raw['manufacturers.html']==(fix/'manufacturers.html').read_bytes()
raw['index.html']=(fix/'index.html').read_bytes()
active=re.search(rb'/(assets/home-search-[a-f0-9]+\.js)',raw['index.html'])[1].decode()
raw[active]=Path('active.js').read_bytes()
new=z['output_from'](raw,False)
sha=z['sha']
states=[dict(n=len(rows),prior=False,base={k:sha(v) for k,v in raw.items()},final={k:sha(v) for k,v in new.items()})]
end=source.split('\ndef main():',1)[1].replace("print(f'APPLIED: {len(plan)} files; {state['n']} new MSDS records')",'''print(f"APPLIED: {len(plan)} files; {state['n']} new MSDS records")''')
Path('apply-combined.py').write_text(pfx+'\nSTATES = '+repr(states)+'\n\ndef main():'+end)
Path('records-combined.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
p=Path('test')
if p.exists():raise SystemExit('remove or move only your previous local test')
(p/'products').mkdir(parents=True)
for k,v in raw.items():
 f=p/k;f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(v)
print('ROWS',len(rows),'FILE CHANGES',len(new))
