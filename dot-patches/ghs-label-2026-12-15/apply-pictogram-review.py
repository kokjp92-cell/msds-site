#!/usr/bin/env python3
# GHS label: source excerpt and manual GHS pictogram comparison.
import hashlib, os, stat, sys, tempfile, time
from pathlib import Path

BASE = 'c02814901ef7b1f4cff8d0ba28c4b9e1250d957f9d8128a9105559b270bbb70e'
FINAL = 'b4138d066361b6960e9ea228de5f032f1a6074569ecb16c70a7e4eb64ab1a8ee'
EDITS = [['</style>\n</head>\n<body>\n<header class="moa-tool-head no-print">', '/* GHS source pictogram review: no automatic classification. */\n#picAssist:not([hidden]){display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:12px;margin:10px 0;padding:11px;border:1px solid #cedfdc;border-radius:9px;background:#f1faf6}\n#picAssist h3{margin:0 0 4px;font-size:.94rem}#picAssist .hint{margin:4px 0 8px}\n#picAssist canvas{display:block;width:100%;height:auto;background:white;border:1px solid #d6e4df;border-radius:5px}#picAssist canvas[hidden]{display:none}\n#picAssist .pick{grid-template-columns:repeat(auto-fit,minmax(min(100%,68px),1fr));gap:4px}\n@media(max-width:780px){#picAssist:not([hidden]){grid-template-columns:minmax(0,1fr)}}\n</style>\n</head>\n<body>\n<header class="moa-tool-head no-print">'], ['<fieldset id="reviewChecks">', '<section id="picAssist" aria-labelledby="picAssistTitle" hidden>\n<div><h3 id="picAssistTitle">MSDS 2항 그림문자</h3>\n<p class="hint" id="picSourceHint" aria-live="polite"></p>\n<canvas id="picExcerpt" role="img" aria-label="원본 MSDS에서 가져온 그림문자 구역" hidden></canvas>\n<button type="button" class="button" id="openPicPage">원문 페이지 전체 보기</button></div>\n<div><h3>원문과 같은 그림만 선택</h3><div id="picAssistControls"></div></div>\n</section>\n<fieldset id="reviewChecks">'], ['<div id="pick" class="pick" role="group" aria-label="GHS 그림문자"></div>\n<label class="checkbox"><input id="noPic" type="checkbox"> 원문에 그림문자 해당 없음</label>', '<div id="picEditorHome"><div id="picControls">\n<div id="pick" class="pick" role="group" aria-label="GHS 그림문자"></div>\n<label class="checkbox"><input id="noPic" type="checkbox"> 원문에 그림문자 해당 없음</label>\n</div></div>'], ['function linesFromPdf(items){', 'function positionedPdfRows(items){'], [' return rows.map(r=>spaces(r.items.sort((a,b)=>a.x-b.x).map(a=>a.val).join(" "))).filter(Boolean);', ' return rows.map(r=>({text:spaces(r.items.sort((a,b)=>a.x-b.x).map(a=>a.val).join(" ")),y:r.y})).filter(r=>r.text);\n}\nfunction linesFromPdf(items){return positionedPdfRows(items).map(r=>r.text);\n}\nfunction pictogramAnchor(rows){\n const {b,c}=headers(rows.map(r=>r.text));\n if(b<0)return null;\n const scope=rows.slice(b+1,c<0?rows.length:c);\n const i=scope.findIndex(r=>/^(?:[가-하][.)])?[○●·•▪-]?그림문자(?:[:：]|$)/.test(compact(r.text)));\n const row=scope[i];\n if(!row)return {page:rows[b].page};\n const next=scope.slice(i+1).find(r=>/^(?:[가-하][.)])?[○●·•▪-]?(?:[신싞]호어|유해[·ㆍ․∙,-]*위험문구)/.test(compact(r.text)));\n if(!next||next.page!==row.page||row.y-next.y<18||row.y-next.y>220)return {page:row.page};\n return {page:row.page,top:row.y+13,bottom:next.y+10};'], ['async function readPageText(reader,p){', 'async function readPageRows(reader,p){'], [' const out=linesFromPdf(data.items);\n page.cleanup();return out;', ' const out=positionedPdfRows(data.items).map(r=>({...r,page:p}));\n page.cleanup();return out;'], [' let task,timer,port,parseWorker;', ' let task,timer,port,parseWorker,pictureLocation=null;'], ['   const lines=[];\n   for(let i=1;i<=Math.min(reader.numPages,8);i++){\n    lines.push(...await readPageText(reader,i));\n    if(headers(lines).c>=0)break;\n   }\n   return parseGhsPdf(lines);', '   const rows=[];\n   for(let i=1;i<=Math.min(reader.numPages,8);i++){\n    rows.push(...await readPageRows(reader,i));\n    if(headers(rows.map(r=>r.text)).c>=0)break;\n   }\n   pictureLocation=pictogramAnchor(rows);\n   return parseGhsPdf(rows.map(r=>r.text));'], ['   if(review.length&&!parsed.noGhs)$("editSource").open=true;', '   if(parsed.missing.length&&!parsed.noGhs)$("editSource").open=true;\n   if(!parsed.noGhs&&(legacyPdfReview||(!recognized&&!parsed.noPic)))showPicAssist(pictureLocation);'], ['const reviewBoxes=[...document.querySelectorAll("[data-review]")];', '// GHS pictogram source side-by-side review 2026-12-15\nconst reviewBoxes=[...document.querySelectorAll("[data-review]")];\nlet picTarget=null;\nfunction clearPicAssist(){\n picTarget=null;\n $("picEditorHome").append($("picControls"));\n $("picAssist").hidden=true;\n $("picExcerpt").hidden=true;\n $("picExcerpt").width=1;$("picExcerpt").height=1;\n}\nfunction showPicAssist(anchor){\n picTarget=anchor||{page:1};\n $("picAssistControls").append($("picControls"));\n $("picAssist").hidden=false;\n $("picSourceHint").textContent=picTarget.top?"원문에서 그림문자 구역을 여는 중…":"아래 버튼으로 원문을 열고 2항을 확인하세요.";\n if(picTarget.top&&!$("sourcePages").open)void drawReviewPage(picTarget.page,true);\n}\n$("openPicPage").addEventListener("click",()=>{\n $("sourcePages").open=true;\n if(!reviewPages||reviewPage!==picTarget?.page)void drawReviewPage(picTarget?.page||1);\n else{$("sourcePages").querySelector("summary").focus();reviewOpened=true;render();}\n});'], ['function bindReviewPdf(file){\n reviewSeq++;', 'function bindReviewPdf(file){\n clearPicAssist();\n reviewSeq++;'], [' if($("sourcePages").open&&reviewFile&&!reviewPages)void drawReviewPage(1);', ' if(!$("sourcePages").open||!reviewFile)return;\n if(!reviewPages)void drawReviewPage(picTarget?.page||1);\n else if(!$("sourceCanvas").hidden){reviewOpened=true;render();}'], ['async function drawReviewPage(wanted){', 'async function drawReviewPage(wanted,excerptOnly=false){'], ['   out.hidden=false;$("sourcePageError").hidden=true;\n   reviewPage=n;reviewOpened=true;', '   out.hidden=false;$("sourcePageError").hidden=true;\n   if(picTarget?.page===n&&picTarget.top&&page.rotate%360===0){\n    const y1=Math.max(0,Math.floor(sized.convertToViewportPoint(0,picTarget.top)[1]));\n    const y2=Math.min(draw.height,Math.ceil(sized.convertToViewportPoint(0,picTarget.bottom)[1]));\n    if(y2-y1>=16){\n     // Trim only empty white margins; no symbol detection or classification.\n     const h=y2-y1, pixels=draw.getContext("2d").getImageData(0,y1,draw.width,h).data;\n     let left=draw.width,right=-1;\n     for(let y=0;y<h;y++)for(let x=0;x<draw.width;x++){\n      const i=(y*draw.width+x)*4;\n      if(pixels[i+3]>128&&Math.min(pixels[i],pixels[i+1],pixels[i+2])<242){left=Math.min(left,x);right=Math.max(right,x)}\n     }\n     const x=right>=left?Math.max(0,left-12):0;\n     const w=right>=left?Math.min(draw.width,right+13)-x:draw.width;\n     const excerpt=$("picExcerpt");excerpt.width=w;excerpt.height=h;\n     excerpt.getContext("2d").drawImage(draw,x,y1,w,h,0,0,w,h);\n     excerpt.hidden=false;\n     $("picSourceHint").textContent="원문 "+n+"쪽 일부입니다. 그림이 잘렸거나 불분명하면 페이지 전체를 확인하세요.";\n    }\n   }\n   if(picTarget?.page===n&&$("picExcerpt").hidden)$("picSourceHint").textContent="원문 페이지 전체에서 2항의 그림문자를 확인하세요.";\n   reviewPage=n;\n   if(!excerptOnly||$("sourcePages").open)reviewOpened=true;'], ['  if(ticket===reviewSeq){reviewSeq++;reviewPages=0;', '  if(ticket===reviewSeq){if(picTarget)$("picSourceHint").textContent="그림문자 구역을 표시하지 못했어요. 원문 전체를 열어 확인하세요.";reviewSeq++;reviewPages=0;'], ['if(!parsed||!Object.values(parsed.candidates).some(Boolean)){$("editSource").open=true;out(', 'if(!parsed||!Object.values(parsed.candidates).some(Boolean)){$("editSource").open=true;render();out('], ['}catch{if(number===generation)$("editSource").open=true;out("이 PDF를 읽지 못했어요.', '}catch{if(number===generation){$("editSource").open=true;render();}out("이 PDF를 읽지 못했어요.']]

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    root=Path('/var/www/msdsmoa')
    backup_root=Path('/var/backups/msdsmoa')
    if len(sys.argv)>1:
        if len(sys.argv)!=3 or sys.argv[1]!='--test-root':
            sys.exit('Unexpected arguments (no changes)')
        root=Path(sys.argv[2])
        backup_root=root.parent/'backup'
    dest=root/'ghs-label.html'
    mode=dest.lstat()
    if not stat.S_ISREG(mode.st_mode):
        sys.exit('Unexpected target type (no changes)')
    before=dest.read_bytes()
    if digest(before)==FINAL:
        print('GHS PICTOGRAM REVIEW OK: already installed')
        return
    if digest(before)!=BASE:
        sys.exit('GHS base checksum mismatch (no changes)')
    text=before.decode('utf-8')
    for old,new in EDITS:
        if text.count(old)!=1:
            sys.exit('Unexpected source anchor (no changes)')
        text=text.replace(old,new,1)
    after=text.encode('utf-8')
    if digest(after)!=FINAL:
        sys.exit('GHS output checksum mismatch (no changes)')
    backup_root.mkdir(mode=0o750,parents=True,exist_ok=True)
    backup=backup_root/('ghs-label.before-source-pictograms-'+str(time.time_ns())+'.html')
    with backup.open('xb') as f:
        f.write(before)
        f.flush()
        os.fsync(f.fileno())
    backup.chmod(0o640)
    with tempfile.NamedTemporaryFile(dir=root,prefix='.ghs-label-',delete=False) as f:
        tmp=Path(f.name)
        try:
            f.write(after)
            f.flush()
            if os.geteuid()==0:
                os.fchown(f.fileno(),mode.st_uid,mode.st_gid)
            os.fchmod(f.fileno(),stat.S_IMODE(mode.st_mode))
            os.fsync(f.fileno())
            if dest.read_bytes()!=before:
                sys.exit('GHS source changed during update (no changes)')
            os.replace(tmp,dest)
        finally:
            tmp.unlink(missing_ok=True)
    print('GHS PICTOGRAM REVIEW OK: ghs-label.html')
    print('Backup:',backup)

if __name__=='__main__':
    main()
