#!/usr/bin/env python3
# GHS label: standalone GS Caltex page counters and precaution group headings.
import hashlib, os, stat, sys, tempfile, time
from pathlib import Path

BASE = 'b2a7e9364aa3a497bace129c344ae82866a6dc021b1f2de55e146c0fb434fea9'
FINAL = 'c02814901ef7b1f4cff8d0ba28c4b9e1250d957f9d8128a9105559b270bbb70e'
EDITS = [(' const cleaned=lines.map(l=>spaces(l.replace(/^(?:예방|대응|저장|폐기|일반)\\s*(?:[:：]\\s*|(?=[HP]\\s*\\d))/,""))).filter(l=>!/^(?:예방|대응|저장|폐기|일반|해당\\s*없음|[-–—])[:：]?$/.test(l));\n', ' // Between precautionary statements, omit only whole numbered category headings.\n if(type==="P")lines=lines.filter(l=>!/^\\s*[1-4]\\s*[.)]\\s*(?:예방|대응|저장|폐기)\\s*[:：]?\\s*$/.test(l));\n const cleaned=lines.map(l=>spaces(l.replace(/^(?:예방|대응|저장|폐기|일반)\\s*(?:[:：]\\s*|(?=[HP]\\s*\\d))/,""))).filter(l=>!/^(?:예방|대응|저장|폐기|일반|해당\\s*없음|[-–—])[:：]?$/.test(l));\n'), ('  return !/^(?:[_─━‐—–=]{3,}|페이지[:：]?\\d+의\\d+|\\d+\\/\\d+|SOM-\\d+-\\d+-\\d+\\(\\d+\\)|S-OIL:CompanyUseOnly(?:\\d+|에쓰-오일주식회사)?|에쓰-오일주식회사|물질안전보건자료(?:\\(MaterialSafetyDataSheet\\))?|버전최종개정일자[:：]SDS번호\\(내부\\)[:：]지난작성일자[:：]-?|[0-9.]+\\d{2}\\.\\d{2}\\.\\d{4}\\d{6,}최초작성일자[:：]\\d{2}\\.\\d{2}\\.\\d{4}|\\uf071)$/i.test(k);\n', '  return !/^(?:[_─━‐—–=]{3,}|페이지[:：]?\\d+의\\d+|Page\\d+of\\d+|\\d+\\/\\d+|SOM-\\d+-\\d+-\\d+\\(\\d+\\)|S-OIL:CompanyUseOnly(?:\\d+|에쓰-오일주식회사)?|에쓰-오일주식회사|물질안전보건자료(?:\\(MaterialSafetyDataSheet\\))?|버전최종개정일자[:：]SDS번호\\(내부\\)[:：]지난작성일자[:：]-?|[0-9.]+\\d{2}\\.\\d{2}\\.\\d{4}\\d{6,}최초작성일자[:：]\\d{2}\\.\\d{2}\\.\\d{4}|\\uf071)$/i.test(k);\n'), (' ["01464029eeefc15a1d1ddbbc3c5380678a7f44b4535b958ba95b00f2f321fcb3",[1,5,6,7]],\n', ' ["478556f9edb12485d88983c61f0c511d1833408e919ac1e6cfd4b3060cc6c62c",[1,6,7]],\n ["01464029eeefc15a1d1ddbbc3c5380678a7f44b4535b958ba95b00f2f321fcb3",[1,5,6,7]],\n')]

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
        print('GHS GS CALTEX OK: already installed')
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
    backup=backup_root/('ghs-label.before-gs-caltex-'+str(time.time_ns())+'.html')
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
    print('GHS GS CALTEX OK: ghs-label.html')
    print('Backup:',backup)

if __name__=='__main__':
    main()
