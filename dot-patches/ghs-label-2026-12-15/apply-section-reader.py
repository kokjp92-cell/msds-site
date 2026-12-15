#!/usr/bin/env python3
import argparse, hashlib, os, stat, tempfile
from datetime import datetime, timezone
from pathlib import Path


BASE='cf6ab336f7824ff77f80d1b6ba498a576fc2e90bc38ba1bb2917f2eabc95ce28'
MARK='// GHS section layout and page-break handling 2026-12-15'
def check(ok,msg):
    if not ok: raise SystemExit(msg)
def transform(v):
    if MARK in v: return v
    check(hashlib.sha256(v.encode()).hexdigest()==BASE,'Unexpected live GHS version. Nothing changed.')
    def swap(a,b,n=1):
        nonlocal v
        check(v.count(a)==n,'Expected GHS source not found. Nothing changed.')
        v=v.replace(a,b,n)
    swap('function parseGhsPdf(lines){',MARK+'\nfunction parseGhsPdf(lines){')
    swap(' const one=lines.slice(a+1,b), two=lines.slice(b+1,c);',''' const one=lines.slice(a+1,b), two=lines.slice(b+1,c);
 const productNameTag=String.raw`(?:제\x5c\x5cs*품\x5c\x5cs*명|품\x5c\x5cs*명)(?=\x5c\x5cs|[:：]|$)`;
 const labelProductName=firstTagged(one,productNameTag);'''.replace('\\\\','\\'))
    swap(r'^(?:[가-하]\s*[.)]\s*)?(?:유\s*해|분\s*류)',r'^(?:(?:[가-하]\s*[.)]|2\s*\.\s*3\s*[.)]?)\s*)?(?:유\s*해|분\s*류)')
    swap(' const block=two.slice(start+1,other<0?two.length:other);',r''' const block=two.slice(start+1,other<0?two.length:other).filter(line=>{
  // Omit only known standalone page furniture, never characters inside safety text.
  const k=compact(line);
  if(labelProductName&&k===compact(labelProductName))return false;
  return !/^(?:[_─━‐—–=]{3,}|페이지[:：]?\d+의\d+|\d+\/\d+|SOM-\d+-\d+-\d+\(\d+\)|S-OIL:CompanyUseOnly(?:\d+|에쓰-오일주식회사)?|에쓰-오일주식회사|물질안전보건자료(?:\(MaterialSafetyDataSheet\))?|버전최종개정일자[:：]SDS번호\(내부\)[:：]지난작성일자[:：]-?|[0-9.]+\d{2}\.\d{2}\.\d{4}\d{6,}최초작성일자[:：]\d{2}\.\d{2}\.\d{4}|\uf071)$/i.test(k);
 });''')
    swap(r'[·•ㆍ․∙·,，\-\s]',r'[·•ㆍ․∙▪·,，\-\s]',2)
    swap(r'const nm=firstTagged(one,"제\\s*품\\s*명"), supplier=',r'const nm=labelProductName, supplier=')
    swap(r'|[전젂]\\s*화\\s*번\\s*호)";',r'|[전젂]\\s*화\\s*번\\s*호|전\\s*화(?=\\s*[:：]))";') if r'|[전젂]\\s*화\\s*번\\s*호)";' in v else swap(r'|[전젂]\\s*화\\s*번\\s*호)");',r'|[전젂]\\s*화\\s*번\\s*호|전\\s*화(?=\\s*[:：]))");')
    swap('const confirmedImages=new Map([','''const confirmedImages=new Map([
 ["01464029eeefc15a1d1ddbbc3c5380678a7f44b4535b958ba95b00f2f321fcb3",[1,5,6,7]],
 ["49eb35575a072fe60b2a2d568472e6f0e6994c538dd3f4979712853d0392f06d",[1,6,7,8]],
 ["2806ec1288b5020d5ad7d99992e2693ef0b9609ac0d2b2b05b1a673f43bae925",[4,5,7,8]],''')
    swap('+" 다음은 용량을 입력해 주세요.");','+(review.length?" 안내된 항목을 원문에서 확인해 주세요.":" 다음은 용량을 입력해 주세요."));')
    swap('let importedNoGhs = false;', 'let importedNoGhs = false;\nlet importedSourceConcern="";')
    swap('function reset(as="manual"){','function reset(as="manual"){\n importedSourceConcern="";')
    swap(' if(originalSource&&!importedNoGhs', ' if(importedSourceConcern)return importedSourceConcern;\n if(originalSource&&!importedNoGhs')
    swap('  legacyPdfReview=parsed.legacyGlyphs;',r"""  legacyPdfReview=parsed.legacyGlyphs;
  // Known source conflict: preserve original text, never silently repair the supplier's SDS.
  const mismatched=parsed.candidates.prec.split("\n").some(line=>/^P337\+P313\s/.test(line)&&/미지근한\s*물.*(?:언\s*부분|얼어)/.test(line));
  if(fingerprint==="49eb35575a072fe60b2a2d568472e6f0e6994c538dd3f4979712853d0392f06d"||mismatched){
   importedSourceConcern="원문 P337+P313 코드와 문구가 서로 맞지 않아 인쇄를 보류합니다. 공급사에 정정본을 요청하세요.";
  }""")
    swap('  if(legacyPdfReview){','  if(importedSourceConcern){out(importedSourceConcern);return;}\n  if(legacyPdfReview){')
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
        print('GHS SECTION READER ALREADY APPLIED');return
    if o.dry_run:
        print('GHS SECTION READER DRY RUN OK');return
    backup=Path(o.backup_dir).resolve()
    check(backup!=root and root not in backup.parents,'Backup must be outside website.')
    backup=backup/('ghs-section-reader-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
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
    print('GHS SECTION READER OK: ghs-label.html')
    print('Backup:',backup)
if __name__=='__main__': main()
