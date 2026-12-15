#!/usr/bin/env python3
import argparse, hashlib, os, stat, tempfile
from datetime import datetime, timezone
from pathlib import Path


BASE='5ce72fe21c0af142d3ec727f4d844bb04eedc10f6278448391bb394a72b2eaad'
MARK='// GHS original review and print lock 2026-12-15'
HTML='<section class="section review-panel" id="sourceReview">\n<div class="section-title"><span class="step">2</span><h2>원문과 경고표지 대조</h2></div>\n<p class="hint" id="reviewIntro">자동으로 채운 내용은 초안이에요. 최신 국문 MSDS 1·2항과 비교하세요.</p>\n<details id="sourcePages" hidden><summary>올린 원문 PDF 펼치기</summary>\n<div class="source-tools">\n<button type="button" class="button" id="sourcePrev" disabled>이전</button>\n<output id="sourcePageNumber" aria-live="polite">원문 준비 중</output>\n<button type="button" class="button" id="sourceNext" disabled>다음</button>\n<a class="button source-file-link" id="sourceOpen" target="_blank" rel="noopener">원문 크게 열기 ↗</a>\n</div>\n<canvas id="sourceCanvas" role="img" aria-label="업로드한 MSDS 원문 페이지" hidden></canvas>\n<p id="sourcePageError" class="status" hidden>이 화면에서 원문을 표시하지 못했어요. ‘원문 크게 열기’ 또는 가지고 계신 PDF에서 직접 확인해 주세요.</p>\n</details>\n<fieldset id="reviewChecks"><legend>원문 대조 완료 항목</legend>\n<label class="checkbox"><input type="checkbox" data-review> 제품명·공급자</label>\n<label class="checkbox"><input type="checkbox" data-review> 그림문자·신호어</label>\n<label class="checkbox"><input type="checkbox" data-review> 유해·위험 문구</label>\n<label class="checkbox"><input type="checkbox" data-review> 예방조치 문구</label>\n</fieldset>\n<p id="reviewCount" class="hint" aria-live="polite"></p>\n</section>\n'
CSS='.review-panel details{padding:9px 11px;background:#f1f8f5;border:1px solid #d3e5df;border-radius:8px;margin:8px 0}\n.review-panel summary{font-weight:740;color:#14574c}\n.source-tools{display:flex;gap:5px;align-items:center;flex-wrap:wrap;margin:8px 0;color:#22564c;font-size:13px}\n.source-tools .button{font:inherit;font-weight:740;padding:5px 8px;min-height:36px}\n.source-file-link{display:inline-flex;align-items:center;text-decoration:none}\n#sourceCanvas{width:100%;height:auto;display:block;background:#fff;border:1px solid #d3e0df;border-radius:5px}\n#reviewChecks{border:1px solid #d7e5e1;border-radius:8px;margin:9px 0 0;padding:6px 9px;min-inline-size:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:3px 8px}\n#reviewChecks legend{color:#315d54;font-size:13px;font-weight:730;padding:0 4px}\n#reviewChecks .checkbox{padding:5px 0;min-height:38px}\n#reviewChecks input[disabled]+span{opacity:.55}\n#reviewCount{margin:6px 0 0}\n.preview-draft{margin:0 0 8px;padding:7px 9px;border-radius:7px;color:#7b351b;background:#fff1df;font-weight:730;font-size:13px}\n@media(max-width:370px){#reviewChecks{grid-template-columns:minmax(0,1fr)}}\n'
REVIEW_JS='// GHS original review and print lock 2026-12-15\nconst reviewBoxes=[...document.querySelectorAll("[data-review]")];\nlet reviewDraftKey="",reviewUrl="",reviewFile=null,reviewSeq=0,reviewPage=1,reviewPages=0,reviewOpened=false;\nfunction clearReviewBoxes(){\n reviewDraftKey="";for(const n of reviewBoxes)n.checked=false;\n}\nfunction reviewMatches(){\n return !!reviewDraftKey&&reviewDraftKey===sourceKey()&&reviewBoxes.every(n=>n.checked);\n}\nfunction comparePresent(){\n return [!!value("name")&&!!value("supplier")&&!!value("phone"),!!value("signal")&&(supportedImgs().length>0||$("noPic").checked),!!value("haz"),!!value("prec")];\n}\nfunction syncReview(){\n const active=mode!=="demo"&&!importedNoGhs&&mode!=="preset";\n $("sourceReview").hidden=!active||(!reviewFile&&!value("name"));\n if(reviewDraftKey&&reviewDraftKey!==sourceKey())clearReviewBoxes();\n const present=comparePresent();\n reviewBoxes.forEach((n,i)=>{n.disabled=!active||!present[i]||(reviewFile!==null&&!reviewOpened);if(n.disabled)n.checked=false});\n const complete=reviewBoxes.filter(n=>n.checked).length;\n $("reviewCount").textContent=reviewFile&&!reviewOpened?"먼저 원문 PDF를 펼치거나 크게 열어 확인하세요.":complete===4?"원문 대조를 확인했어요.":"대조한 항목 "+complete+" / 4";\n}\nfor(const n of reviewBoxes)n.addEventListener("change",()=>{reviewDraftKey=sourceKey();uncheck();render()});\nfunction bindReviewPdf(file){\n reviewSeq++;reviewFile=file;reviewPage=1;reviewPages=0;reviewOpened=false;\n if(reviewUrl)URL.revokeObjectURL(reviewUrl);\n reviewUrl="";clearReviewBoxes();\n $("sourcePages").open=false;$("sourcePages").hidden=!file;\n $("sourcePrev").disabled=true;$("sourceNext").disabled=true;\n $("sourceCanvas").hidden=true;$("sourcePageError").hidden=true;\n $("sourceCanvas").width=1;$("sourceCanvas").height=1;\n $("sourcePageNumber").textContent="원문 준비 중";\n $("sourceOpen").removeAttribute("href");\n if(file){reviewUrl=URL.createObjectURL(file);$("sourceOpen").href=reviewUrl;}\n}\n$("sourceOpen").addEventListener("click",()=>{\n if(reviewFile){reviewOpened=true;render();}\n});\n$("sourcePages").addEventListener("toggle",()=>{\n if($("sourcePages").open&&reviewFile&&!reviewPages)void drawReviewPage(1);\n});\n$("sourcePrev").addEventListener("click",()=>void drawReviewPage(reviewPage-1));\n$("sourceNext").addEventListener("click",()=>void drawReviewPage(reviewPage+1));\nasync function drawReviewPage(wanted){\n const file=reviewFile;\n if(!file||wanted<1||(reviewPages&&wanted>reviewPages))return;\n const ticket=++reviewSeq;\n $("sourcePageNumber").textContent="원문 불러오는 중…";\n $("sourcePrev").disabled=true;$("sourceNext").disabled=true;\n let task,worker,port,timer;\n try{\n  await Promise.race([(async()=>{\n   const bytes=new Uint8Array(await file.arrayBuffer()),lib=await pdfEngine();\n   if(ticket!==reviewSeq) return;\n   port=new Worker(engineWorkerUrl);\n   worker=new lib.PDFWorker({port});\n   task=lib.getDocument({data:bytes,worker,isEvalSupported:false,enableXfa:false,useWasm:false,useWorkerFetch:false,disableAutoFetch:true,disableStream:true});\n   const doc=await task.promise;\n   if(ticket!==reviewSeq) return;\n   reviewPages=doc.numPages;const n=Math.min(wanted,reviewPages),page=await doc.getPage(n);\n   const viewport=page.getViewport({scale:1});\n   const sized=page.getViewport({scale:Math.min(2,1080/Math.max(viewport.width,viewport.height))});\n   const draw=document.createElement("canvas");draw.width=Math.ceil(sized.width);draw.height=Math.ceil(sized.height);\n   await page.render({canvas:draw,viewport:sized}).promise;\n   if(ticket!==reviewSeq)return;\n   const out=$("sourceCanvas");out.width=draw.width;out.height=draw.height;out.getContext("2d").drawImage(draw,0,0);\n   out.hidden=false;$("sourcePageError").hidden=true;\n   reviewPage=n;reviewOpened=true;\n   $("sourcePageNumber").textContent=n+" / "+reviewPages+" 쪽";\n   $("sourcePrev").disabled=n<=1;$("sourceNext").disabled=n>=reviewPages;\n   render();\n  })(),new Promise((_,reject)=>{timer=setTimeout(()=>reject(new Error("source render timeout")),12000)})]);\n }catch{\n  if(ticket===reviewSeq){reviewSeq++;reviewPages=0;$("sourceCanvas").hidden=true;$("sourcePageError").hidden=false;$("sourcePageNumber").textContent="원문 표시 실패";}\n }finally{\n  clearTimeout(timer);if(task)try{await task.destroy()}catch{};if(worker)try{worker.destroy()}catch{};port?.terminate();\n }\n}\n'
def check(ok,msg):
    if not ok: raise SystemExit(msg)
def transform(v):
    if MARK in v: return v
    check(hashlib.sha256(v.encode()).hexdigest()==BASE,'Unexpected GHS page version. Nothing changed.')
    def swap(a,b):
        nonlocal v
        check(v.count(a)==1,'Expected GHS source not found. Nothing changed.')
        v=v.replace(a,b,1)
    swap('</style>\n</head>',CSS+'</style>\n</head>')
    swap('<form id="entry" class="card no-print" autocomplete="off" novalidate>','<form id="entry" class="card no-print" autocomplete="off" novalidate>\n'+HTML)
    swap('<span class="step">2</span><h2>용기 확인</h2>','<h2>용기 확인</h2>')
    swap('최신 국문 MSDS 1·2항과 라벨을 대조했고, 이 크기로 용기에 붙일 수 있어요.','이 크기의 라벨을 용기에 붙일 수 있는지 확인했어요.')
    swap('<div class="actions"><button type="button" class="button primary" id="print" disabled>','<p class="preview-draft" id="draftNotice">검토 전 초안 · 현장 부착 금지</p><div class="actions"><button type="button" class="button primary" id="print" disabled>')
    swap(' fitPreview();\n validate();\n}', ' syncReview();\n fitPreview();\n validate();\n}')
    swap(' if(mode!=="demo"&&(!$("ack").checked||savedKey!==sourceKey())) return "원문 대조를 확인해야 출력할 수 있습니다.";',' if(mode!=="demo"&&!reviewMatches())return "원문 대조 항목 4개를 확인해야 인쇄할 수 있어요.";\n if(mode!=="demo"&&(!$("ack").checked||savedKey!==sourceKey())) return "라벨을 붙일 공간과 실제 인쇄 크기를 확인하세요.";')
    swap(' $("status").classList.toggle("ok",!error);return !error;', ' $("status").classList.toggle("ok",!error);$("draftNotice").hidden=!error||mode==="demo";return !error;')
    swap('function reset(as="manual"){','function reset(as="manual"){\n bindReviewPdf(null);')
    swap('  const fingerprint=crypto.subtle?', '  if(number!==generation)return;bindReviewPdf(file);\n  const fingerprint=crypto.subtle?')
    swap('pf.addEventListener("click",()=>{pf.value=""});\n','')
    swap('\nrender();\n</script>', '\n'+REVIEW_JS+'\nrender();\n</script>')
    return v
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--root',default='/var/www/msdsmoa')
    p.add_argument('--backup-dir',default='/var/backups/msds-moa')
    p.add_argument('--dry-run',action='store_true')
    o=p.parse_args()
    root=Path(o.root).resolve(strict=True)
    f=root/'ghs-label.html'
    check(f.is_file() and not f.is_symlink(),'GHS page not found.')
    old=f.read_bytes()
    new=transform(old.decode('utf-8')).encode('utf-8')
    if new==old:
        print('GHS ORIGINAL REVIEW ALREADY APPLIED');return
    if o.dry_run:
        print('GHS ORIGINAL REVIEW DRY RUN OK');return
    backup=Path(o.backup_dir).resolve()
    check(backup!=root and root not in backup.parents,'Backup must be outside website.')
    backup=backup/('ghs-original-review-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    backup.mkdir(mode=0o700,parents=True)
    (backup/f.name).write_bytes(old)
    meta=f.stat()
    fd,tmp=tempfile.mkstemp(prefix='.ghs-parser-',dir=root)
    try:
        with os.fdopen(fd,'wb') as s:s.write(new);s.flush();os.fsync(s.fileno())
        os.chmod(tmp,stat.S_IMODE(meta.st_mode))
        st=os.stat(tmp)
        if (st.st_uid,st.st_gid)!=(meta.st_uid,meta.st_gid):os.chown(tmp,meta.st_uid,meta.st_gid)
        check(f.read_bytes()==old,'Tool changed during preflight. Nothing applied.')
        os.replace(tmp,f)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    print('GHS ORIGINAL REVIEW OK: ghs-label.html')
    print('Backup:',backup)
if __name__=='__main__': main()
