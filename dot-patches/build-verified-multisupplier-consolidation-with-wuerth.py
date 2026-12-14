from pathlib import Path
import ast,hashlib,json,re,sys,collections
source=Path('staged94.py').read_text()
tree=ast.parse(source)
def val(k):
 return ast.literal_eval(next(n.value for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id==k))
old=val('ROWS')
base=val('STATES')[0]['base']
raw={k:(Path('base')/k).read_bytes() for k in base}
assert {k:hashlib.sha256(v).hexdigest() for k,v in raw.items()}==base
live='\n'.join([raw['assets/home-search-dc414506214b.js'].decode(),*(x.read_text() for x in Path('base').glob('*-products.json'))])
live_videojet_context='\n'.join(re.findall(r'(?i)videojet.{0,100}',live))
links={x['url'] for x in old}; sub={x['submission'] for x in old if x['submission']}; names=set()
add=[]
for l in [l for p in [Path('videojet-status.jsonl'),Path('axalta-verified.jsonl'),Path('glasurit-verified.jsonl'),Path('jotun-verified.jsonl'), Path('wurth-verified.jsonl')] if p.exists() for l in p.read_text().splitlines()]:
 x=json.loads(l)
 if x.get('status')!='verified' and not (x.get('brand') in ('cromax','spies') and x.get('status') is None and x.get('sha256') and x.get('submission')):continue
 sid=x['submission']
 n=(x['brand'],re.sub(r'[^\w]','',x['code']).lower())
 if n in names or x['url'] in links or x['url'] in live or (sid and (sid in sub or sid in live)):continue
 if x['brand']=='videojet' and live_videojet_context and re.search(r'(?i)videojet.{0,50}'+re.escape(x['code'])+r'[^a-z0-9]',live_videojet_context):continue
 names.add(n);links.add(x['url'])
 if sid:sub.add(sid)
 x['path']='products/'+hashlib.sha256((x['brand']+':'+x['id']).encode()).hexdigest()[:24]+'.html'
 x.pop('status',None);add.append(x)
assert add and len({x['path'] for x in old+add})==len(old+add)
combined=old+add
extra_path='manufacturer-chokwang-jotun.html'
if any(x['brand']=='jotun' for x in add):
 raw[extra_path]=(Path('base')/extra_path).read_bytes()
 assert raw[extra_path].count('공식 국문 MSDS 1건.'.encode())==1
 base=base|{extra_path:hashlib.sha256(raw[extra_path]).hexdigest()}
front=source.split('\nSTATES = ',1)[0]
front=re.sub(r'^ROWS = .*',lambda _: 'ROWS = '+repr(combined),front,count=1,flags=re.M)
extra=('비디오젯코리아 (Videojet)','manufacturer-videojet.html','https://communications.videojet.com/public/SDSStandAlone/')
front=front.replace('GROUPS.update(NEW_GROUPS)',"NEW_GROUPS['videojet']="+repr(extra)+"\nNEW_GROUPS['glasurit']="+repr(('글라슈리트 (Glasurit)','manufacturer-glasurit.html','https://www.glasurit.com/en-int/safety-data-sheets?country=KR&lang=KO'))+"\nGROUPS.update(NEW_GROUPS)")
front=front.replace("if x['brand'] in ('rauh','dowenterprise') else","if x['brand'] in ('rauh','dowenterprise','videojet') else")
front=front.replace("'rauh':'라우화학 슈퍼루브 수퍼루브 SUPERLUBE SUPER LUBE SYNCO'","'rauh':'라우화학 슈퍼루브 수퍼루브 SUPERLUBE SUPER LUBE SYNCO','videojet':'비디오젯 비디오제트 비디오젯코리아 VIDEOJET'") 
front=front.replace("('제품 코드',x['code']),","('제품 코드',x['code']),('원문 제품 번호',x.get('product_number','')),")
front=front.replace("x['code'].replace(' ',''),","x['code'].replace(' ',''),x.get('product_number',''),x.get('stock_id',''),")
front=front.replace("title=f'{name} {x[\"name\"]} MSDS'","title=f'{name} {(x[\"title\"].removeprefix(\"비디오젯 \") if x[\"brand\"]==\"videojet\" else x[\"name\"])} MSDS'")
front=front.replace("name=x['name'],keywords=", "name=(x['title'].removeprefix('비디오젯 ') if x['brand']=='videojet' else x['name']),keywords=")
front=front.replace('GROUPS.update(NEW_GROUPS)','GROUPS.update(NEW_GROUPS)\nGROUPS[\'jotun\']='+repr(('조광요턴','manufacturer-chokwang-jotun.html','https://www.jotun.com/kr-ko/products-and-services/technical-documents')))
g={};exec(front,g)
new=g['output_from'](raw,False)
state=[dict(n=len(combined),prior=False,base=base,final={k:g['sha'](v) for k,v in new.items()})]
tail=source.split('\ndef main():',1)[1]
Path('apply-videojet.py').write_text(front+'\nSTATES = '+repr(state)+'\n\ndef main():'+tail)
Path('combined.json').write_text(json.dumps(combined,ensure_ascii=False,indent=2)+'\n')
target=Path(sys.argv[1]);target.mkdir();(target/'products').mkdir()
for k,v in raw.items():
 f=target/k;f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(v)
print('Total staged:',len(combined),'new:',len(add),'changes:',len(new),collections.Counter(x['brand'] for x in combined))
