#!/usr/bin/env python3
import argparse, hashlib, os, re, stat, tempfile
from datetime import datetime, timezone
from pathlib import Path
BASE='e334f1830f7c257b58cf3b4450cfb8f544debc83dbe9149f39ad9e84604936d2'
PATCH_ID='// GHS legacy PDF title recognition 2026-12-15'
def check(ok,msg):
    if not ok:
        raise SystemExit(msg)
def transform(v):
    if PATCH_ID in v:return v
    check(hashlib.sha256(v.encode()).hexdigest()==BASE,'Unexpected GHS tool version. Nothing changed.')
    def swap(a,b,n=1):
        nonlocal v
        check(v.count(a)==n,'Expected GHS source not found. Nothing changed.')
        v=v.replace(a,b,n)
    swap('let importedNoGhs = false;',PATCH_ID+'\nlet importedNoGhs = false;\nlet legacyPdfReview = false;')
    swap('화학제품과회사에관한정보|화학제품및회사에관한정보','화학제품(?:과|및)회사에관[한핚]정보')
    swap(r'신\s*호\s*어',r'[신싞]\s*호\s*어',2)
    swap(r'긴\\s*급\\s*(?:연락|전화)\\s*(?:번호|처)?|전\\s*화\\s*번\\s*호',r'긴\\s*급\\s*(?:연락|[전젂]\\s*화)\\s*(?:번호|처)?|[전젂]\\s*화\\s*번\\s*호')
    swap(' const start=two.findIndex', ''' // Recognize mismapped glyphs only at known structural titles, never in warning body text.
 const legacyGlyphs=/관핚\\s*정보/.test(lines[a])||one.some(l=>/젂\\s*화\\s*번\\s*호/.test(l))||two.some(l=>/싞\\s*호\\s*어|예방\\s*조치.*포함핚/.test(l));
 const changedDate=lines.slice(0,a).join(" ").match(/Revision\\s+date\\s*:\\s*(\\d{4}-\\d{2}-\\d{2})/i)?.[1]??"";
 const start=two.findIndex''')
    swap('const noGhs=noPic&&signal','const noGhs=!legacyGlyphs&&noPic&&signal')
    swap(' if(H.uncertain)candidates.haz="";\n if(P.uncertain)candidates.prec="";',''' if(H.uncertain||legacyGlyphs)candidates.haz="";
 if(P.uncertain||legacyGlyphs)candidates.prec="";''')
    swap('return {candidates,noPic,noGhs,complete:c>=0,','return {candidates,noPic,noGhs,legacyGlyphs,changedDate,complete:c>=0,')
    swap('function reset(as="manual"){','function reset(as="manual"){\n legacyPdfReview=false;')
    swap('  fill(parsed.candidates);','  legacyPdfReview=parsed.legacyGlyphs;\n  fill(parsed.candidates);')
    swap('if(recognized)recognized.forEach(i=>{pictos[i].checked=true});','if(recognized&&!legacyPdfReview)recognized.forEach(i=>{pictos[i].checked=true});')
    swap('useSource(parsed.candidates,confirmedImages.get(fingerprint));','useSource(parsed.candidates,legacyPdfReview?null:confirmedImages.get(fingerprint));')
    swap('$("noPic").checked=parsed.noPic&&!recognized?.length;','$("noPic").checked=!legacyPdfReview&&parsed.noPic&&!recognized?.length;')
    swap('if(!recognized&&!parsed.noPic)review.push("그림문자");','if(legacyPdfReview||(!recognized&&!parsed.noPic))review.push("그림문자");')
    swap('  out(parsed.noGhs?', '''  if(legacyPdfReview){
   const date=parsed.changedDate?" 문서 개정일: "+parsed.changedDate+".":"";
   out("한글이 깨지는 PDF예요. 확인 가능한 제품 정보만 채웠어요. 아래에서 최신 국문 원문의 신호어·그림문자와 경고 문구 전체를 확인하고 입력해 주세요."+date);
   return;
  }
  out(parsed.noGhs?''')
    swap(' if (mode==="preset") return', ''' if(legacyPdfReview&&(!value("haz")||!value("prec")||!value("signal")||(!sel.length&&!$("noPic").checked)))return "원문의 그림문자와 경고 문구를 확인해 아래 제품 정보에 입력해 주세요.";
 if (mode==="preset") return''')
    swap('const info=rawPOptions(), allowed=info.unique>=7&&!info.missing;','const info=rawPOptions(), allowed=!legacyPdfReview&&info.unique>=7&&!info.missing;')
    swap('  $("pModeHelp").textContent=allowed?', '  $("pModeHelp").textContent=legacyPdfReview?"이 PDF는 원문 확인이 필요해 예방조치 문구 전체 출력만 제공합니다.":allowed?') if '  $("pModeHelp").textContent=allowed?' in v else swap(' $("pModeHelp").textContent=allowed?', ' $("pModeHelp").textContent=legacyPdfReview?"이 PDF는 원문 확인이 필요해 예방조치 문구 전체 출력만 제공합니다.":allowed?')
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
        print('GHS PDF READER ALREADY APPLIED');return
    if o.dry_run:
        print('GHS PDF READER DRY RUN OK');return
    backup=Path(o.backup_dir).resolve()
    check(backup!=root and root not in backup.parents,'Backup must be outside website.')
    backup=backup/('ghs-pdf-reader-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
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
    print('GHS PDF READER OK: ghs-label.html')
    print('Backup:',backup)
if __name__=='__main__': main()
