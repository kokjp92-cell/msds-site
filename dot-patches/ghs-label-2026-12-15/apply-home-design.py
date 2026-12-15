#!/usr/bin/env python3
import argparse, base64, hashlib, os, re, shutil, stat, tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

GHS_OLD = '62fe7db148f6e234a347724e502803aa645080f04cf21bfd1268725991097393'
SECTION_OLD = '02837cead9945909003d9f35bf3e66ac5d495ae59d23b84c080a238f49fedefe'
LOGO = 'PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA2NCA2NCI+PHJlY3Qgd2lkdGg9IjY0IiBoZWlnaHQ9IjY0IiByeD0iMTQiIGZpbGw9IiMxMDJjMzUiLz48cGF0aCBkPSJNMjAgMTBoMTRsMTIgMTJ2MjRhNSA1IDAgMCAxLTUgNUgyMGE1IDUgMCAwIDEtNS01VjE1YTUgNSAwIDAgMSA1LTVaIiBmaWxsPSIjZmZmIi8+PHBhdGggZD0iTTM0IDEwdjEyaDEyWiIgZmlsbD0iI2E5ZWRjZiIvPjxwYXRoIGQ9Ik0yMyAyN2gxME0yMyAzM2g2IiBzdHJva2U9IiMxMDJjMzUiIHN0cm9rZS13aWR0aD0iMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIi8+PGNpcmNsZSBjeD0iMzkiIGN5PSI0MCIgcj0iMTAiIGZpbGw9IiMxMDJjMzUiIHN0cm9rZT0iI2E5ZWRjZiIgc3Ryb2tlLXdpZHRoPSI0Ii8+PHBhdGggZD0ibTQ3IDQ4IDggOCIgc3Ryb2tlPSIjYTllZGNmIiBzdHJva2Utd2lkdGg9IjYiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIvPjwvc3ZnPg=='
HOME_CSS = """<style id="moa-home-design-v1">
header nav .moa-header-tools{display:flex;align-items:stretch;gap:10px;min-width:0}
header nav .moa-header-tools .header-directory{white-space:nowrap;font-weight:650}
header nav .moa-header-tools .header-directory:focus-visible{outline:2px solid #e3fff5;outline-offset:3px}
#practical-guides-v53.moa-guide-panel{padding:clamp(18px,3.3vw,30px);background:#fff;border:1px solid #d0e0e0;border-radius:14px}
#practical-guides-v53 .mg-kicker{display:inline-block;background:#e6f5ee;color:#155947;border-radius:99px;padding:4px 10px;font-size:12px;font-weight:750;letter-spacing:.015em;margin:0 0 9px}
#practical-guides-v53 h2{font-size:clamp(21px,3vw,27px);line-height:1.3;margin:0}
#practical-guides-v53 .mg-intro{color:#48636a;margin:9px 0 20px}
#practical-guides-v53 .mg-actions,#practical-guides-v53 .mg-cases{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
#practical-guides-v53 .mg-tile{display:grid;grid-template-columns:40px minmax(0,1fr) 16px;align-items:center;gap:12px;padding:15px;border:1px solid #c8e0d9;border-radius:11px;background:#f3faf7;color:#125a4e!important;text-decoration:none!important;min-width:0}
#practical-guides-v53 .mg-tile strong,#practical-guides-v53 .mg-tile small,#practical-guides-v53 .mg-case strong,#practical-guides-v53 .mg-case small{display:block}
#practical-guides-v53 .mg-tile small,#practical-guides-v53 .mg-case small{font-size:13px;color:#48636a;line-height:1.44;margin-top:4px}
#practical-guides-v53 .mg-symbol{display:grid;place-items:center;width:40px;height:40px;border-radius:10px;background:#e0f1ea;color:#195e52;}
#practical-guides-v53 .mg-symbol svg{width:21px;height:21px;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
#practical-guides-v53 .mg-faq{display:flex;flex-wrap:wrap;gap:7px;margin:14px 0 0}
#practical-guides-v53 .mg-faq a{display:inline-flex;align-items:center;min-height:38px;padding:5px 10px;border:1px solid #dae7e5;border-radius:7px;background:#fff;color:#255951!important;text-decoration:none!important;font-size:13px;font-weight:650}
#practical-guides-v53 .mg-examples{padding-top:17px;margin-top:22px;border-top:1px solid #dce8e7}
#practical-guides-v53 .mg-examples h3{font-size:17px;margin:0 0 9px}
#practical-guides-v53 .mg-case{min-width:0;display:block;padding:12px 13px;background:#f6f8f8;border:1px solid #e1e9e8;border-radius:9px;text-decoration:none!important;color:#17594d!important}
#practical-guides-v53 .mg-tile:hover,#practical-guides-v53 .mg-faq a:hover,#practical-guides-v53 .mg-case:hover{background:#e6f5ee;border-color:#9ec8b9}
#practical-guides-v53 a:focus-visible{outline:2px solid #176b59;outline-offset:2px}
#practical-guides-v53 .mg-all{display:inline-flex;align-items:center;min-height:39px;margin-top:10px;font-weight:700}
@media(max-width:650px){#practical-guides-v53 .mg-actions,#practical-guides-v53 .mg-cases{grid-template-columns:minmax(0,1fr);gap:8px}}
@media(max-width:540px){
 header nav .moa-header-tools{width:100%;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px}
 header nav .moa-header-tools .header-directory{font-size:13px;line-height:1.25;padding:8px;max-width:100%;white-space:normal;box-sizing:border-box}
}
</style>"""
SECTION = """<section id="practical-guides-v53" class="quality-home moa-guide-panel" aria-labelledby="moa-guide-title">
<span class="mg-kicker">문서 확인 가이드</span>
<h2 id="moa-guide-title">찾은 문서가 내 제품에 맞는지 확인하세요</h2>
<p class="mg-intro">제품명과 등급부터 원문의 언어·개정일까지, 실제 사례와 함께 대조해 보세요.</p>
<div class="mg-actions">
<a class="mg-tile" href="/msds-practical-guides.html"><span class="mg-symbol" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M6 3h8l4 4v14H6z M14 3v5h4 M9 12h6 M9 16h6"/></svg></span><span><strong>문서 확인 가이드</strong><small>제품코드와 개정일을 어디서 확인하는지 알려드려요.</small></span><span aria-hidden="true">›</span></a>
<a class="mg-tile" href="/msds-document-check.html"><span class="mg-symbol" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M3 5h7v14H3z M14 5h7v14h-7z M5 9h3 M5 13h3 M16 10l2 2 2-3"/></svg></span><span><strong>라벨·문서 대조 도구</strong><small>용기에 적힌 정보와 MSDS 정보를 나란히 비교해요.</small></span><span aria-hidden="true">›</span></a>
</div>
<div class="mg-faq" aria-label="확인 항목별 바로가기">
<a href="/msds-label-check.html">라벨·제품코드 확인</a><a href="/msds-components.html">주제·경화제 구분</a><a href="/msds-version-language.html">개정일·언어·국가 구분</a><a href="/msds-reading-order.html">원문에서 필요한 항목 찾기</a>
</div>
<div class="mg-examples">
<h3>실제 제품으로 문서 찾기</h3>
<div class="mg-cases">
<a class="mg-case" href="/msds-reviewed-examples.html#same-name-v1"><strong>같은 제품명, 다른 제조사</strong><small>Absorbent Paper Points에서 제조사와 코드를 구분한 사례</small></a>
<a class="mg-case" href="/msds-reviewed-examples.html#link-check-v1"><strong>직접 PDF와 공식 조회의 차이</strong><small>3M #77과 #1175의 원문 확인 경로 비교</small></a>
<a class="mg-case" href="/msds-reviewed-examples.html#sika-e-lining-v1"><strong>개정일은 같지만 문서가 다른 씨카 A/B</strong><small>제품명과 구성품을 확인한 사례</small></a>
<a class="mg-case" href="/msds-reviewed-examples.html#ckpc-twin-check-v1"><strong>조광페인트 신나 374 문서 찾기</strong><small>제품코드로 비슷한 이름의 신나와 구분한 사례</small></a>
</div>
<a class="mg-all" href="/msds-reviewed-examples.html#reviewed-documents-v1">원문 대조 제품 36건 보기 <span aria-hidden="true">→</span></a>
</div>
</section>"""
TOOL_CSS = """<style id="moa-ghs-header-v1">
@media screen{
 body{background:#f1f5f6}
 .shell{max-width:1122px;padding-top:20px}
 .moa-tool-head{background:#102c35;color:#fff}
 .moa-tool-inner{width:min(calc(100% - 50px),1072px);margin:auto}
 .moa-tool-nav{min-height:74px;display:flex;align-items:center;justify-content:space-between;gap:12px;border-bottom:1px solid #ffffff24}
 .moa-tool-brand{display:inline-flex;align-items:center;gap:9px;color:#fff;text-decoration:none;font-size:17px;font-weight:800}
 .moa-tool-brand img{width:28px;height:28px;display:block}
 .moa-tool-home{display:inline-flex;align-items:center;min-height:44px;padding:8px 14px;border:1px solid #83c7ab;border-radius:8px;background:#a6ecd6;color:#133d35;text-decoration:none;font-size:14px;font-weight:650}
 .moa-tool-home:hover{background:#c5f5e6}
 .moa-tool-head a:focus-visible{outline:2px solid #e4fff6;outline-offset:3px}
 .moa-tool-hero{padding:22px 0 23px}
 .moa-tool-kicker{font-size:12px;font-weight:750;letter-spacing:.045em;color:#b6f2de;margin:0 0 6px}
 .moa-tool-hero h1{font-size:clamp(26px,4.8vw,43px);line-height:1.14;letter-spacing:-.035em}
 .moa-tool-hero p:last-child{color:#d1ebeb;font-size:14px;margin-top:7px}
 .import-panel{margin-top:0}
}
@media screen and (max-width:800px){
 .moa-tool-inner{width:calc(100% - 28px)}
 .moa-tool-nav{min-height:62px}
 .moa-tool-hero{padding:17px 0 18px}
 .shell{padding-top:12px}
}
</style>"""
TOOL_OLD = '''<main class="shell">
<header class="no-print">
<div class="brand"><a class="site-home" href="/" aria-label="MSDS 모아 홈"><span class="mark" aria-hidden="true">M</span> MSDS 모아</a><span class="chip">현장 도구 · 베타</span></div>
<div class="intro"><h1>GHS 경고표지 만들기</h1><p class="sub">PDF 열기 → 용기 확인 → 인쇄</p></div>
'''
TOOL_NEW = '''<header class="moa-tool-head no-print">
<div class="moa-tool-inner">
<nav class="moa-tool-nav" aria-label="상단 메뉴">
<a class="moa-tool-brand" href="/" aria-label="MSDS 모아 홈"><img width="28" height="28" alt="" src="data:image/svg+xml;base64,'''+LOGO+'''">MSDS 모아</a>
<a class="moa-tool-home" href="/">MSDS 검색</a>
</nav>
<div class="moa-tool-hero"><p class="moa-tool-kicker">현장 도구 · 베타</p><h1>GHS 경고표지 만들기</h1><p>PDF 열기 → 용기 확인 → 인쇄</p></div>
</div>
</header>
<main class="shell">
<header class="no-print">
'''
def check(ok,message):
    if not ok:
        raise SystemExit(message)
def sha(v): return hashlib.sha256(v.encode('utf-8')).hexdigest()
def home(v):
    if 'id="moa-home-design-v1"' in v:
        check(SECTION in v and HOME_CSS in v,'Unexpected previous homepage UI.')
        return v
    style=re.search(r'<style id="ghs-home-top-style">[\s\S]+?</style>',v)
    sec=re.search(r'<section id="practical-guides-v53" class="quality-home">[\s\S]*?</section>',v)
    old='<a id="top-ghs-label-link" href="/ghs-label.html">'
    check(style and sec and v.count(old)==1 and sha(sec[0])==SECTION_OLD,'Homepage structure changed. Nothing installed.')
    links=lambda s: Counter(re.findall(r'href="([^"]+)"',s))
    check(links(sec[0])==links(SECTION)+Counter(['/ghs-label.html']),'Homepage guide link mismatch.')
    v=v.replace(style[0],HOME_CSS,1).replace(sec[0],SECTION,1)
    return v.replace(old,'<a id="top-ghs-label-link" class="header-directory" href="/ghs-label.html">',1)
def tool(v):
    if 'id="moa-ghs-header-v1"' in v:
        check(TOOL_CSS in v and TOOL_NEW in v,'Unexpected previous tool header.')
        return v
    check(sha(v)==GHS_OLD and v.count(TOOL_OLD)==1 and v.count('</head>')==1,'Tool version changed. Nothing installed.')
    new=v.replace('</head>',TOOL_CSS+'\n</head>',1).replace(TOOL_OLD,TOOL_NEW,1)
    check(new.replace(TOOL_CSS+'\n</head>','</head>',1).replace(TOOL_NEW,TOOL_OLD,1)==v,'Tool logic or markup outside the header changed.')
    return new
def atomic(p,data,meta):
    fd,tmp=tempfile.mkstemp(prefix='.moa-design-',dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as fp:
            fp.write(data);fp.flush();os.fsync(fp.fileno())
        os.chmod(tmp,stat.S_IMODE(meta.st_mode))
        current=os.stat(tmp)
        if (current.st_uid,current.st_gid)!=(meta.st_uid,meta.st_gid):
            os.chown(tmp,meta.st_uid,meta.st_gid)
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--root',default='/var/www/msdsmoa')
    p.add_argument('--backup-dir',default='/var/backups/msds-moa')
    p.add_argument('--dry-run',action='store_true')
    o=p.parse_args()
    root=Path(o.root).resolve(strict=True)
    changed=[]
    for name,transform in [('ghs-label.html',tool),('index.html',home)]:
        f=root/name
        check(f.is_file() and not f.is_symlink(),f'Missing regular page: {name}')
        prev=f.read_bytes()
        nxt=transform(prev.decode('utf-8')).encode('utf-8')
        if nxt!=prev:
            changed.append((f,prev,nxt,f.stat()))
    if not changed:
        print('MSDS MOA DESIGN ALREADY APPLIED'); return
    if o.dry_run:
        print('MSDS MOA DESIGN DRY RUN OK:',', '.join(row[0].name for row in changed));return
    bd=Path(o.backup_dir).resolve()
    check(bd!=root and root not in bd.parents,'Use a backup directory outside the website.')
    bd=bd/('moa-design-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    bd.mkdir(mode=0o700,parents=True)
    for f,prev,nxt,meta in changed: shutil.copy2(f,bd/f.name)
    check(all(f.read_bytes()==prev for f,prev,nxt,meta in changed),'Live files changed during preflight. Stopped.')
    done=[]
    try:
        for f,prev,nxt,meta in changed: atomic(f,nxt,meta);done.append((f,prev,meta))
    except OSError:
        for f,prev,meta in reversed(done): atomic(f,prev,meta)
        raise
    print('MSDS MOA DESIGN OK:',', '.join(row[0].name for row in changed))
    print('Backup:',bd)
if __name__=='__main__':main()
