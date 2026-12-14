#!/usr/bin/env python3
"""Expand the verified Korean industrial MSDS catalog."""
import argparse,hashlib,html,json,os,re,stat,sys,tempfile
from pathlib import Path
import xml.etree.ElementTree as ET
def sha(b):
    return hashlib.sha256(b).hexdigest()

def unique(s,a,b):
    if s.count(a)!=1: raise ValueError('unexpected anchor: '+a[:100])
    return s.replace(a,b,1)

BOARD50='https://www.cretec.kr/mobile/customer/fileboard_view.jsp?itemCd=2103963'
BOARD20='https://www.cretec.kr/mobile/customer/fileboard_view.jsp?itemCd=2103962'
PDF50='https://ctx.cretec.kr/CtxApp/ctx/downloadMsdsFile.do?gcSeqno=406442&itemCd=2103963&attrCls=16&compCd=W&filename=401.PDF'
HENKEL='https://mysds.henkel.com/index.html'
KCCPDF='https://www.kccworld.co.kr/techdoc/c02/cvt/F202511072349212.pdf'
P50='products/0ea8d2830f1dfe36047b2d50.html'
P20='products/b17cdcf263c0ca278b7e378d.html'
PK='products/5f331533ccb71bdecff5cc48.html'
E=html.escape
MESSAGE20='크레텍 20g 게시물의 첨부는 원문 제품명이 Loctite Super Glue Liquid로 표시되어 401 20g과 일치하지 않습니다. 해당 첨부를 이 제품의 MSDS로 사용하지 말고 제조사에서 국문 원문을 확인하세요.'
MESSAGE50='크레텍 50g 제품 게시물에 첨부된 헨켈코리아 국문 SDS입니다. 원문 제품명 LOCTITE 401 BO50G KR · Item No. 234066 · 개정 2024-11-19.'
def cap(src,oldAsset,records):
    js=src.decode()
    inject=('''// Verified product-specific source and synonym rules.
const moaRepair401 = '''+json.dumps(records,ensure_ascii=False,separators=(',',':'))+''';
for (const item of products) {
  const one = moaRepair401[item.url];
  if (item.company !== '크레텍' || !one || !item.name.includes(one.sku)) continue;
  if (one.confirmed) item.verifiedList = item.url;
  else delete item.verifiedList;
  item.url = one.url;
  item.detailPath = '/'+one.path;
  item.label = one.label;
  item.detail = one.detail;
  item.instructions = one.instructions;
}
function moaVerifiedAliases(p) {
  const title=normalizeSearchText(p.name);
  let aliases='';
  if (/(?:loctite|록타이트|로크타이트)/.test(title+' '+normalizeSearchText(p.company))) {
    aliases+=' loctite 록타이트 로크타이트';
    if (/(^|[^0-9])401(?![0-9])/.test(title)) aliases+=' loctite 401 록타이트 401 로크타이트 401';
  }
  if (p.company==='KCC' && title==='에폭시희석제' && p.url==='''+json.dumps(KCCPDF)+''') aliases+=' KCC 에폭시 신나 KCC 에폭시 신너 에폭시 신나 에폭시 신너 유니폭시희석제 AA00017-0000001475';
  return aliases;
}
function moa401Rank(p) {
  const t = normalizeSearchText(p.name).replace(/^\\[[^\\]]*\\]\\s*/,'');
  if (/경화촉진제|목공|wood|accelerator/.test(t)) return -120;
  if (/(?:순간접착제|instant adhesive)/.test(t) && /(^|[^0-9])401(?![0-9])/.test(t) && !/flex|플렉스|gel|젤/.test(t)) {
    if (p.detailPath==='/products/0ea8d2830f1dfe36047b2d50.html') return 260;
    if (p.detailPath==='/products/b17cdcf263c0ca278b7e378d.html') return 230;
    return 140;
  }
  return 0;
}
''')
    js=unique(js,"const query = document.querySelector('#query');",inject+"const query = document.querySelector('#query');")
    anchor="${product.detail || ''} ${verifiedIdentitiesV91[product.url]?.name"
    js=unique(js,anchor,"${product.detail || ''} ${moaVerifiedAliases(product)} ${verifiedIdentitiesV91[product.url]?.name")
    js=unique(js,'    const needle = compact(normalizedQuery);','    const needle = compact(normalizedQuery);\n    const exact401 = /^(?:록타이트|로크타이트|loctite)401(?:순간접착제)?$/.test(compact(terms.join(\' \')));')
    js=unique(js,'      return (name === needle ? 100','      return (exact401 ? moa401Rank(product) : 0) + (name === needle ? 100')
    js=unique(js,'  const terms = normalizedQuery.split(', '  ensureMoaCatalogs(normalizedQuery);\n  const terms = normalizedQuery.split(')
    seq=r"if \(typeof fetch === 'function'\) \{ loadNorooCatalog\(\); loadKccCatalog\(\); loadThreeMCatalog\(\); loadSamhwaCatalog\(\); \}"
    if len(re.findall(seq,js))!=1:raise ValueError('catalog initialization changed')
    js=re.sub(seq,'',js,count=1)
    behavior='''// Start only when a term exists; the requested maker gets the first network slot.
let moaCatalogsStarted = false;
let moaCatalogRenderQueued = false;
function scheduleMoaCatalogRender() {
  if (moaCatalogRenderQueued) return;
  moaCatalogRenderQueued = true;
  setTimeout(() => { moaCatalogRenderQueued = false; render(); }, 0);
}
function ensureMoaCatalogs(term) {
  if (moaCatalogsStarted || typeof fetch !== 'function') return;
  moaCatalogsStarted = true;
  const loads=[loadKccCatalog,loadNorooCatalog,loadThreeMCatalog,loadSamhwaCatalog];
  const lead=/^(?:kcc|케이씨씨)(?:\\s|$)/i.test(term) ? loadKccCatalog
    : /^(?:노루페인트|노루|noroo)(?:\\s|$)/i.test(term) ? loadNorooCatalog
    : /^(?:한국쓰리엠|쓰리엠|3m)(?:\\s|\\d|$)/i.test(term) ? loadThreeMCatalog
    : /^(?:삼화페인트|삼화|samhwa)(?:\\s|$)/i.test(term) ? loadSamhwaCatalog : null;
  if (!lead) { loads.forEach(fn=>fn()); return; }
  let restStarted=false;
  const rest=()=>{ if(restStarted)return;restStarted=true;loads.filter(fn=>fn!==lead).forEach(fn=>fn()); };
  Promise.resolve(lead()).then(rest,rest);
  setTimeout(rest,350);
}
'''
    js=unique(js,'\nquery.addEventListener(\'input\', scheduleSearch);','\n'+behavior+"query.addEventListener('input', scheduleSearch);")
    js,n=re.subn(r'(catalogLoadState\.pending--;\s*)render\(\)',r'\1scheduleMoaCatalogRender()',js)
    if n!=4:raise ValueError('catalog completion handlers changed')
    return js.encode()

def label_quick(s,path,badge):
    rx=r'(<a class="moa-featured__link" href="/'+re.escape(path)+r'">.*?<span class="moa-featured__kind">)[^<]+(</span>)'
    return re.sub(rx,lambda m:m[1]+E(badge)+m[2],s,flags=re.S)

def chapter(s,old,record):
    one=' <p>크레텍 취급 제품의 첨부자료입니다. 제품명·제조사·문서 언어와 개정일을 확인하고 국문 MSDS를 선택하세요.</p>'
    # Replace the narrowly scoped source wording, not generic product safety content.
    original='<p>크레텍 취급 제품의 첨부자료입니다. 제품명·제조사·문서 언어와 개정일을 확인하고 국문 MSDS를 선택하세요.</p>'
    found=record['confirmed']; target=record['url']
    extra=(f'<p>{E(MESSAGE50)} SDS 번호 AA00514-0000234066 · 버전 V001.5. 원문의 현재 유효 여부는 공급처에 확인하세요.</p>' if found else f'<p class="source-note" role="note">{E(MESSAGE20)}</p>')
    s=unique(s,original,extra)
    s=label_quick(label_quick(s,P50,'국문 PDF 확인'),P20,'제조사 조회')
    status='크레텍 첨부 · 헨켈코리아 국문 SDS · 개정 2024-11-19' if found else '제조사 검색 · 등록 공급사 첨부와 제품명 불일치'
    s=s.replace('크레텍 · 공급사 MSDS 자료실 · 첨부자료 조회',status)
    oldCTA=f'<a class="action" href="{E(old)}" target="_blank" rel="noopener noreferrer">MSDS 첨부자료 조회 ↗</a>'
    newCTA=f'<a class="action" href="{E(target)}" target="_blank" rel="noopener noreferrer">{E(record["label"])}</a>'
    if found:
        newCTA+=f' <a class="meta" href="{E(old)}" target="_blank" rel="noopener noreferrer">공급사 게시물 ↗</a>'
    s=unique(s,oldCTA,newCTA)
    if found:
        s=s.replace('이동한 사이트에서 아래 제품명을 다시 조회하고, 제품·등급이 맞는 문서를 선택하세요. 이 버튼 자체가 제품 PDF를 바로 여는 주소는 아닙니다.','위 버튼에서 공급사가 공개한 국문 MSDS PDF를 엽니다. 50g 제품명과 원문 번호를 확인하세요.')
        s=s.replace('현재 등록 표기만으로 문서 언어를 확정할 수 없습니다. 원문에서 확인하세요.','원문은 국문입니다. 개정일 2024-11-19, 제출번호 AA00514-0000234066을 확인했습니다.')
    else:
        s=s.replace('이동한 사이트에서 아래 제품명을 다시 조회하고, 제품·등급이 맞는 문서를 선택하세요. 이 버튼 자체가 제품 PDF를 바로 여는 주소는 아닙니다.','제조사 SDS 검색에서 한국·한국어를 선택하고 LOCTITE 401 20g에 해당하는 자료를 조회하세요. 직접 PDF는 확인하지 못했습니다.')
    from urllib.parse import quote
    orig_assoc=quote(old,safe='')
    new_assoc=quote(target,safe='')
    s=s.replace(orig_assoc,new_assoc)
    # Preserve the optional verified 50g board link, but do not direct the 20g user to its mismatched attachment.
    if found:
        s=s.replace('참고 주소: '+old,'참고 주소: '+E(target))
    else:
        s=s.replace(old,target)
    return s.encode()

def output_from(raw,prior):
    asset=next(k for k in raw if k.startswith('assets/home-search-'))
    fixes={
      BOARD50:dict(sku='1049210',url=PDF50,path=P50,label='국문 MSDS PDF 열기 ↗',detail='헨켈코리아 국문 SDS · 공급사 첨부 · 개정 2024-11-19 · AA00514-0000234066',instructions='LOCTITE 401 BO50G KR · Item No. 234066. 원문 현재 유효 여부는 공급처 확인.',confirmed=True),
      BOARD20:dict(sku='989376',url=HENKEL,path=P20,label='헨켈 SDS 검색 ↗',detail='제조사 검색 · 공급사 첨부와 제품명 불일치',instructions='공급사 첨부는 Loctite Super Glue Liquid로 401 20g과 일치하지 않습니다. 제조사에서 한국·한국어 원문을 확인하세요.',confirmed=False),
    }
    newjs=cap(raw[asset],asset,fixes)
    newname='assets/home-search-'+sha(newjs)[:12]+'.js'
    def ui(s):return label_quick(label_quick(s,P50,'국문 PDF 확인'),P20,'제조사 조회')
    out={newname:newjs,'index.html':unique(ui(raw['index.html'].decode()),'/'+asset,'/'+newname).encode(),
         'manufacturers.html':ui(raw['manufacturers.html'].decode()).encode(),
         'manufacturer-cretec.html':ui(raw['manufacturer-cretec.html'].decode()).encode(),
         P50:chapter(raw[P50].decode(),BOARD50,fixes[BOARD50]),
         P20:chapter(raw[P20].decode(),BOARD20,fixes[BOARD20])}
    k=raw[PK].decode()
    k=unique(k,'<dt>제품명</dt><dd>에폭시희석제</dd>','<dt>제품명</dt><dd>에폭시희석제</dd><dt>현장 검색어</dt><dd>에폭시 신나 · 에폭시 신너 (원문 용도 표기: 신너, 유니폭시희석제)</dd><dt>원문 MSDS 번호</dt><dd>AA00017-0000001475</dd>')
    out[PK]=k.encode()
    if 'manufacturer-cretec-2.html' in raw:
        s=raw['manufacturer-cretec-2.html'].decode()
        from urllib.parse import quote
        for old,new,code in [(BOARD50,PDF50,'1049210'),(BOARD20,HENKEL,'989376')]:
            article=next((r for r in re.findall(r'<article class="row catalog-item"[^>]*>.*?</article>',s,re.S) if old in r and code in r),None)
            if article is None:raise ValueError('Cretec product row missing')
            current=article.replace(old,E(new)).replace(quote(old,safe=''),quote(new,safe=''))
            current=current.replace(' 크레텍 cretec',' LOCTITE 록타이트 크레텍 cretec',1)
            current=unique(current,'MSDS 첨부자료 조회 ↗',fixes[old]['label'])
            current=unique(current,'크레텍 취급 제품의 첨부자료입니다. 제품명·제조사·문서 언어와 개정일을 확인하고 국문 MSDS를 선택하세요.',E(fixes[old]['instructions']))
            current=unique(current,'크레텍 · 공급사 MSDS 자료실 · 첨부자료 조회',E(fixes[old]['detail']))
            if fixes[old]['confirmed']:current=unique(current,'class="download-kind kind-lookup">공식 사이트에서 조회','class="download-kind kind-pdf">PDF')
            s=unique(s,article,current)
        out['manufacturer-cretec-2.html']=s.encode()
    return out

STATES = [{'prior': False, 'n': 0, 'base': {'index.html': '122986594cfa3ab3a2f35845be10b3ff2af3ed2a85be3c5d9e1d0cf24f4b2a95', 'assets/home-search-b215510aeb07.js': 'b215510aeb07b3722082aa97a025e7cc238ec26a0fd0beda5fda40df7bd347f0', 'manufacturers.html': '432f6b8462c24873d97a78cc8954c80041da3d8a14260586670badfae6f41db5', 'manufacturer-cretec.html': '8a9c7a5d1e1a2eb4cf2a2afbdbd719a5c952df6e72d4296d6c05fd5501ff83b6', 'products/0ea8d2830f1dfe36047b2d50.html': '841005dd4ce61788f205c940a404aa3642b6c44a2b3d3f1a97a5d31efdf459bc', 'products/b17cdcf263c0ca278b7e378d.html': '7100bd1533b33507151581cd15056e77343e2067a1349f8b51f7314b55196656', 'products/5f331533ccb71bdecff5cc48.html': 'a9b371883160695f58a860697ee68c3ed034f41d50c9c77a20bc0b3ffd8a582b', 'manufacturer-cretec-2.html': '3129dcbf723fa3472771ae53590b90e6bcbfa674013100daaceb192f0f13fb16'}, 'final': {'assets/home-search-dc414506214b.js': 'dc414506214b0f01210bddbaff6aec43e87a1e627c947e279c0b09fa338bcd6f', 'index.html': 'd2652e63e3867fc49dbb3f67d62d614ed81ea57fd81a9e3e04efc629c76e5f5e', 'manufacturers.html': '1d66dbdff494f0e2c18e2e855ede4d329c5de362ede24fdf3b551a2dade76efa', 'manufacturer-cretec.html': '05be2ebb5dd01e281260fe58d25edf50c72776ec5cfc19ee661d7ba73fa04754', 'products/0ea8d2830f1dfe36047b2d50.html': 'c806054b64b6af86053948a66e76f019ed1a9a170c88990415adcd1bd3de884d', 'products/b17cdcf263c0ca278b7e378d.html': '9ad257e11406e25c2261e93310a5193f4367854620c38f17b3ec139b8f202406', 'products/5f331533ccb71bdecff5cc48.html': 'c416467974726fa1d9b8a91f3d09e89bc0170628065b5f043f47e8f4e88d15df', 'manufacturer-cretec-2.html': '5265648419bc42c6bc60c57fc559b799947c7b488cd6b40fcfa6cb43422d3ccf'}}]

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
    if state is None:raise ValueError('live site differs from the verified search baseline; nothing changed')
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
        planorder={name:1 for name in ('index.html','manufacturers.html','sitemap.xml','manufacturer-octoral.html','manufacturer-debeer-refinish.html','manufacturer-wuerth-korea.html','manufacturer-ckpc.html','manufacturer-cretec.html','manufacturer-kcc.html')}
        for tmp,p in sorted(staged,key=lambda i:planorder.get(str(i[1].relative_to(root)),0)): os.replace(tmp,p)
    finally:
        for tmp,_ in staged: tmp.unlink(missing_ok=True)
    print(f'APPLIED: {len(plan)} files; search and source improvements')

if __name__=='__main__':
    try: main()
    except (OSError,ValueError,ET.ParseError) as e: sys.exit(f'STOP: {e}')
