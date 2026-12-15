#!/usr/bin/env python3
# Single-page update. Verify the installed base, back up, then replace atomically.
import hashlib, os, stat, sys, tempfile, time
from pathlib import Path
BASE='435bc4491a0fddbff4252e8ccea74325fd9a3024a2bac85e967db345d2249f88'
FINAL='244bce9172db85b49b5e53830979b2e49d3b6b421e1422930cd28e5fe631d862'
EDITS=[['<fieldset id="reviewChecks"><legend>원문 대조 완료 항목</legend>\n<label class="checkbox"><input type="checkbox" data-review> 제품명·공급자</label>\n<label class="checkbox"><input type="checkbox" data-review> 그림문자·신호어</label>\n<label class="checkbox"><input type="checkbox" data-review> 유해·위험 문구</label>\n<label class="checkbox"><input type="checkbox" data-review> 예방조치 문구</label>\n</fieldset>\n<p id="reviewCount" class="hint" aria-live="polite"></p>\n', ''], ['<p class="hint" id="reviewIntro">자동으로 채운 내용은 초안이에요. 최신 국문 MSDS 1·2항과 비교하세요.</p>\n<details id="sourcePages" hidden><summary>올린 원문 PDF 펼치기</summary>', '<details id="sourcePages" hidden><summary>MSDS 원문 보기</summary>'], ['<h2>원문과 경고표지 대조</h2>', '<h2>원문 확인</h2>'], ['<label class="checkbox"><input id="ack" type="checkbox"> 이 크기의 라벨을 용기에 붙일 수 있는지 확인했어요.</label>\n', ''], ['<div class="actions"><button type="button" class="button primary" id="print" disabled>', '<div id="confirmPrint" hidden>\n<p class="hint">원문의 제품·공급자·그림문자·신호어·문구를 화면과 대조하고 부착 공간을 확인하세요.</p>\n<button type="button" class="button" id="openPrintSource" hidden>MSDS 원문 보기</button>\n<label class="checkbox" id="confirmRow"><input id="ack" form="entry" type="checkbox"> 원문과 대조했고, 선택한 크기의 라벨을 용기에 붙일 수 있어요.</label>\n</div>\n<div class="actions"><button type="button" class="button primary" id="print" disabled>'], ['function reason(){', 'function reasonBeforeConfirmation(){'], [' if (!(l>0&&l<=1000000)) return "용기·포장 용량을 입력하세요.";\n if (min===null) return !value("surfaceMode")?"용기 모양을 골라 주세요.":"용기 치수나 옆면적을 입력해 주세요.";\n if (!(w>0&&h>0&&w<=190&&h<=277&&Number.isInteger(w)&&Number.isInteger(h))) return !value("width")&&!value("height")?"인쇄할 라벨 크기를 골라 주세요.":"라벨 가로·세로를 정수 mm로 입력하세요 (최대 190 × 277mm).";\n if (actual+1e-9<min) return "최소 면적보다 작아 출력할 수 없습니다.";\n if(!value("name")||!value("supplier")||!value("phone")) return "제품명, 공급자, 전화번호를 입력하세요.";\n', ' if(!value("name"))return reviewFile?"원문에서 자동으로 읽지 못한 제품 정보와 문구를 입력해야 출력할 수 있어요.":"국문 MSDS PDF를 열어 주세요.";\n const contactMissing=[["supplier","공급자"],["phone","전화번호"]].filter(([id])=>!value(id)).map(([,label])=>label);\n if(contactMissing.length)return "원문 1항에서 "+contactMissing.join("·")+"를 확인해 입력하세요.";\n'], [' const sheet=$("sheet"), content=$("content");\n const available=', ' if (!(l>0&&l<=1000000)) return "용기·포장 용량을 입력하세요.";\n if (min===null) return !value("surfaceMode")?"용기 모양을 골라 주세요.":"용기 치수나 옆면적을 입력해 주세요.";\n if (!(w>0&&h>0&&w<=190&&h<=277&&Number.isInteger(w)&&Number.isInteger(h))) return !value("width")&&!value("height")?"인쇄할 라벨 크기를 골라 주세요.":"라벨 가로·세로를 정수 mm로 입력하세요 (최대 190 × 277mm).";\n if (actual+1e-9<min) return "최소 면적보다 작아 출력할 수 없습니다.";\n const sheet=$("sheet"), content=$("content");\n const available='], [' if(mode!=="demo"&&!reviewMatches())return "원문 대조 항목 4개를 확인해야 인쇄할 수 있어요.";\n if(mode!=="demo"&&(!$("ack").checked||savedKey!==sourceKey())) return "라벨을 붙일 공간과 실제 인쇄 크기를 확인하세요.";\n return "";\n}\nfunction validate(){\n const error=reason(); $("print").disabled=!!error;', ' return "";\n}\n// GHS single confirmation after source and container checks 2026-12-15\nconst confirmationKey=()=>JSON.stringify([sourceKey(),...["litres","surface","width","height","surfaceMode","diam","sideHeight","boxWidth","boxDepth","boxHeight"].map(value)]);\nfunction validate(){\n const baseError=reasonBeforeConfirmation(), ack=$("ack"), confirmNeeded=mode!=="demo"&&!baseError;\n const needsOriginal=!!reviewFile&&!reviewOpened;\n $("confirmPrint").hidden=!confirmNeeded;\n $("openPrintSource").hidden=!confirmNeeded||!needsOriginal;\n $("confirmRow").hidden=!confirmNeeded||needsOriginal;\n ack.disabled=!confirmNeeded||needsOriginal;\n if(ack.disabled||(ack.checked&&savedKey!==confirmationKey()))uncheck();\n const error=baseError||(confirmNeeded?(needsOriginal?"원문을 열어 미리보기와 대조하세요.":!ack.checked?"원문과 라벨 크기를 한 번만 확인하세요.":""):"");\n $("print").disabled=!!error;'], [' if(target.id==="ack")savedKey=target.checked?sourceKey():"";\n render();', ' render();'], ['$("entry").addEventListener("submit",e=>e.preventDefault());', '$("ack").addEventListener("change",()=>{savedKey=$("ack").checked?confirmationKey():"";render();});\n$("entry").addEventListener("submit",e=>e.preventDefault());'], ['const reviewBoxes=[...document.querySelectorAll("[data-review]")];', '$("openPrintSource").addEventListener("click",()=>{\n const pane=$("sourcePages");pane.open=true;\n pane.querySelector("summary").focus();\n});'], ['let reviewDraftKey="",reviewUrl="",reviewFile=null,reviewSeq=0,reviewPage=1,reviewPages=0,reviewOpened=false;\nfunction clearReviewBoxes(){\n reviewDraftKey="";for(const n of reviewBoxes)n.checked=false;\n}\nfunction reviewMatches(){\n return !!reviewDraftKey&&reviewDraftKey===sourceKey()&&reviewBoxes.every(n=>n.checked);\n}\nfunction comparePresent(){\n return [!!value("name")&&!!value("supplier")&&!!value("phone"),!!value("signal")&&(supportedImgs().length>0||$("noPic").checked),!!value("haz"),!!value("prec")];\n}\nfunction syncReview(){\n const active=mode!=="demo"&&!importedNoGhs&&mode!=="preset";\n $("sourceReview").hidden=!active||(!reviewFile&&!value("name"));\n if(reviewDraftKey&&reviewDraftKey!==sourceKey())clearReviewBoxes();\n const present=comparePresent();\n reviewBoxes.forEach((n,i)=>{n.disabled=!active||!present[i]||(reviewFile!==null&&!reviewOpened);if(n.disabled)n.checked=false});\n const complete=reviewBoxes.filter(n=>n.checked).length;\n $("reviewCount").textContent=reviewFile&&!reviewOpened?"먼저 원문 PDF를 펼치거나 크게 열어 확인하세요.":complete===4?"원문 대조를 확인했어요.":"대조한 항목 "+complete+" / 4";\n}\nfor(const n of reviewBoxes)n.addEventListener("change",()=>{reviewDraftKey=sourceKey();uncheck();render()});\n', 'let reviewUrl="",reviewFile=null,reviewSeq=0,reviewPage=1,reviewPages=0,reviewOpened=false;\nfunction syncReview(){\n const active=mode!=="demo"&&!importedNoGhs&&mode!=="preset";\n $("sourceReview").hidden=!active||(!reviewFile&&!value("name"));\n}\n'], [' reviewUrl="";clearReviewBoxes();', ' reviewUrl="";uncheck();'], [' const supplierNames=one.filter(l=>/^(?:[가-하]\\s*[.)]\\s*)?(?:공\\s*급\\s*)?회\\s*사\\s*명\\s*[:：]?/.test(l));\n if(supplierNames.length!==1){candidates.supplier="";candidates.phone="";candidates.address=""}\n', ' const supplierRows=one.map((l,i)=>({l,i})).filter(({l})=>/^(?:[가-하]\\s*[.)]\\s*)?(?:공\\s*급\\s*)?회\\s*사\\s*명\\s*[:：]?/.test(l));\n // Permit repetition only if both contact groups have exactly the same company, address and phones.\n function contactKey(lines){\n  const name=firstTagged(lines,"회\\\\s*사\\\\s*명|공\\\\s*급\\\\s*회\\\\s*사\\\\s*명");\n  const addr=firstTagged(lines,"주\\\\s*소");\n  const tagged=lines.map(l=>compact(l)).filter(l=>/^(?:긴급)?전화번호/.test(l));\n  const numbers=tagged.map(l=>l.match(/^(?:긴급)?전화번호[:：]?(\\d{2,4}-\\d{3,4}-\\d{4})$/)?.[1]);\n  if(!name||!addr||!numbers.length||numbers.some(n=>!n))return "";\n  return JSON.stringify([name,addr,[...new Set(numbers)].sort()]);\n }\n const first=supplierRows.length===2?contactKey(one.slice(supplierRows[0].i,supplierRows[1].i)):"";\n const duplicate=!!first&&first===contactKey(one.slice(supplierRows[1].i));\n if(supplierRows.length!==1&&!duplicate){candidates.supplier="";candidates.phone="";candidates.address=""}\n'], ['</style>\n</head>\n<body>', '#confirmPrint[hidden],#confirmRow[hidden],#openPrintSource[hidden]{display:none!important}\n</style>\n</head>\n<body>']]

def sha(data):
    return hashlib.sha256(data).hexdigest()

def main():
    site=Path('/var/www/msdsmoa')
    backup_dir=Path('/var/backups/msdsmoa')
    if len(sys.argv)>1:
        if len(sys.argv)!=3 or sys.argv[1]!='--test-root':
            sys.exit('Unexpected arguments; no changes.')
        site=Path(sys.argv[2])
        backup_dir=site.parent/'backup'
    dest=site/'ghs-label.html'
    state=dest.lstat()
    if not stat.S_ISREG(state.st_mode):
        sys.exit('Unexpected target type; no changes.')
    old=dest.read_bytes()
    if sha(old)==FINAL:
        print('GHS SIMPLE PRINT OK: already installed')
        return
    if sha(old)!=BASE:
        sys.exit('GHS base checksum mismatch; no changes.')
    html=old.decode('utf-8')
    for a,b in EDITS:
        if html.count(a)!=1:
            sys.exit('GHS unexpected text; no changes.')
        html=html.replace(a,b,1)
    changed=html.encode('utf-8')
    if sha(changed)!=FINAL:
        sys.exit('GHS output checksum mismatch; no changes.')
    backup_dir.mkdir(mode=0o750,parents=True,exist_ok=True)
    backup=backup_dir/('ghs-label.before-simple-print-'+str(time.time_ns())+'.html')
    with backup.open('xb') as f:
        os.fchmod(f.fileno(),0o640)
        f.write(old)
        f.flush()
        os.fsync(f.fileno())
    with tempfile.NamedTemporaryFile(dir=site,prefix='.ghs-validate-',delete=False) as f:
        temp=Path(f.name)
        try:
            if os.geteuid()==0: os.fchown(f.fileno(),state.st_uid,state.st_gid)
            os.fchmod(f.fileno(),stat.S_IMODE(state.st_mode))
            f.write(changed)
            f.flush()
            os.fsync(f.fileno())
            if dest.read_bytes()!=old:
                sys.exit('GHS source changed during update; no changes.')
            os.replace(temp,dest)
        finally:
            temp.unlink(missing_ok=True)
    print('GHS SIMPLE PRINT OK: ghs-label.html')
    print('Backup:',backup)

if __name__=='__main__':
    main()
