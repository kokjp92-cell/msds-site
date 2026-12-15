#!/usr/bin/env python3
# Single-page update. Verify the installed base, back up, then replace atomically.
import hashlib, os, stat, sys, tempfile, time
from pathlib import Path
BASE='b4138d066361b6960e9ea228de5f032f1a6074569ecb16c70a7e4eb64ab1a8ee'
FINAL='435bc4491a0fddbff4252e8ccea74325fd9a3024a2bac85e967db345d2249f88'
EDITS=[['async function handleSds(file){', '// GHS import states and source consistency 2026-12-15\nlet pdfReading=false;\nfunction inspectSourceRows(lines){\n const {a,b,c}=headers(lines);\n if(a<0||b<0||c<0)return {};\n const section=lines.slice(b+1,c);\n const label=section.findIndex(l=>/^(?:[가-하][.)])?예방조치문구를?포함(?:한|핚)경고표지항목/.test(compact(l)));\n if(label<0)return {};\n const classes=section.slice(0,label).map(compact);\n const labelRows=section.slice(label+1);\n const h=labelRows.findIndex(l=>/^[○●▪•-]?유해[·ㆍ․∙,-]*위험문구/.test(compact(l)));\n if(h<0)return {};\n const p=labelRows.findIndex((l,i)=>i>h&&/^[○●▪•-]?예방조치문구/.test(compact(l)));\n const hazards=labelRows.slice(h,p<0?labelRows.length:p).join(" ");\n const codes=new Set(Array.from(hazards.matchAll(/\\bH(?:314|315|318|319)\\b/g),v=>v[0]));\n const checks=[\n  [/^피부부식성(?:\\/피부자극성|\\/자극성)?[:：]구분1(?:[ABC])?[.]?$/i,"H315","H314","피부 부식성 분류(구분 1)와 유해·위험문구 H315가 다릅니다."],\n  [/^심한눈손상성\\/(?:눈)?자극성[:：]구분2(?:[AB])?[.]?$/i,"H318","H319","눈 자극성 분류(구분 2)와 유해·위험문구 H318이 다릅니다."]\n ];\n const issues=checks.filter(([re,wrong,right])=>classes.some(l=>re.test(l))&&codes.has(wrong)&&!codes.has(right)).map(x=>x[3]);\n return {issues,layoutBroken:labelRows.slice(h).some(l=>/\\s\\/(?:\\s*\\/)+\\s*[.]?$/.test(l))};\n}\nasync function handleSds(file){'], [' if(importedSourceConcern)return importedSourceConcern;', ' if(pdfReading)return "PDF를 읽는 중입니다. 끝날 때까지 기다려 주세요.";\n if(importedSourceConcern)return importedSourceConcern;'], [' const number=++generation;\n reset();importedNoGhs=false;', ' const number=++generation;\n reset();importedNoGhs=false;pdfReading=true;'], [' const out=(s)=>{if(number===generation)result.textContent=s};\n if(!/\\.pdf$/i.test(file.name)||file.size>20*1024*1024||file.size<5){out("20MB 이하 PDF를 골라 주세요. 자동 입력하지 않았습니다.");return}\n let task,timer,port,parseWorker,pictureLocation=null;', ' const out=(s)=>{if(number===generation){pdfReading=false;result.textContent=s;render();if(!value("name"))$("previewBlank").textContent="라벨 초안을 만들지 않았어요. 파일 선택 아래의 안내를 확인해 주세요.";}};\n if(file.size>20*1024*1024){out("PDF 파일 크기가 20MB를 넘어요. 20MB 이하 파일을 선택해 주세요.");return}\n if(file.size===0){out("내용이 없는 파일이에요. 원본을 다시 선택해 주세요.");return}\n let task,timer,port,parseWorker,pictureLocation=null,docOpened=false,detectedText=false,issue={};'], ['  if(new TextDecoder().decode(data.slice(0,5))!=="%PDF-"){out("PDF 형식이 아닙니다. 자동 입력하지 않았습니다.");return}', '  if(!/^[\\t\\r\\n ]{0,32}%PDF-\\d\\.\\d/.test(new TextDecoder().decode(data.slice(0,48)))){out("이 파일에서 PDF 형식을 확인하지 못했어요. 확장자만 바꾸지 말고 실제 PDF 원본을 선택해 주세요.");return}'], ['   const reader=await task.promise;\n   if(fingerprint===confirmedKccDigest)', '   const reader=await task.promise;docOpened=true;\n   if(fingerprint===confirmedKccDigest)'], ['   return parseGhsPdf(rows.map(r=>r.text));', '   const lines=rows.map(r=>r.text);\n   detectedText=lines.some(l=>/[가-힣A-Za-z]{1}/.test(l));\n   issue=inspectSourceRows(lines);\n   return parseGhsPdf(lines);'], ['  if(!parsed||!Object.values(parsed.candidates).some(Boolean)){$("editSource").open=true;render();out("국문 MSDS 1·2항을 확실히 읽지 못했어요. 스캔본·암호 파일·다른 형식은 원문을 보고 직접 입력해 주세요.");return}', '  if(issue.issues?.length){\n   importedSourceConcern="원문 2항의 분류와 경고문구가 일치하지 않아 인쇄를 보류합니다. "+issue.issues.join(" ")+" 공급사의 최신 MSDS 또는 공식 경고표지를 확인하세요.";\n   $("sourcePages").open=true;\n   out(importedSourceConcern);return;\n  }\n  if(issue.layoutBroken||!parsed||!Object.values(parsed.candidates).some(Boolean)){\n   $("editSource").open=true;\n   if(pictureLocation)showPicAssist(pictureLocation);\n   out(!detectedText\n    ?"PDF는 열렸지만 앞부분에서 읽을 수 있는 글자 정보가 없어요. 이미지로 된 PDF일 수 있어요. 원문을 확인하거나 글자를 선택할 수 있는 MSDS를 사용하세요."\n    :"PDF는 정상적으로 열렸지만, MSDS 1·2항의 경고표지 내용을 정확히 추출하지 못했어요. 자동 입력하지 않았으니 원문을 열어 확인해 주세요.");\n   return;\n  }'], [' }catch{if(number===generation){$("editSource").open=true;render();}out("이 PDF를 읽지 못했어요. 암호가 없고 글자를 선택할 수 있는 국문 MSDS를 사용하거나 직접 입력해 주세요.")}', ' }catch(err){\n  if(number!==generation)return;\n  if(err?.name==="PasswordException"){bindReviewPdf(null);out("암호로 보호된 PDF예요. 공급사가 제공한 암호 없는 사본을 사용해 주세요.");}\n  else if(err?.name==="InvalidPDFException"){bindReviewPdf(null);out("PDF 형식은 확인했지만 문서를 열 수 없어요. 손상되지 않은 원본을 다시 받아 주세요.");}\n  else if(err?.message==="read-timeout"){out(docOpened?"PDF는 열렸지만 내용을 읽는 시간이 초과됐어요. 원문을 열어 대조해 주세요.":"PDF를 여는 시간이 초과됐어요. 원본 파일을 다시 선택해 주세요.");}\n  else{out(docOpened?"PDF는 열렸지만 글자 읽기 중 오류가 났어요. 원문을 열어 확인해 주세요.":"PDF를 열지 못했어요. 원본이 다른 PDF 뷰어에서 열리는지 확인해 주세요.");}\n }'], ['$(id).addEventListener("click",()=>{generation++;importedNoGhs=false;pf.value=""', '$(id).addEventListener("click",()=>{generation++;pdfReading=false;importedNoGhs=false;pf.value=""'], ['function reset(as="manual"){\n importedSourceConcern="";', 'function reset(as="manual"){\n importedSourceConcern="";\n $("previewBlank").textContent="PDF를 열면 여기서 경고표지를 미리 볼 수 있어요.";']]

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
        print('GHS VALIDATION OK: already installed')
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
    backup=backup_dir/('ghs-label.before-validation-'+str(time.time_ns())+'.html')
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
    print('GHS VALIDATION OK: ghs-label.html')
    print('Backup:',backup)

if __name__=='__main__':
    main()
