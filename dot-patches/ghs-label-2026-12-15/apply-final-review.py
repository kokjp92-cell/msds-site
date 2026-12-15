#!/usr/bin/env python3
# Single-page update. Verify the installed base, back up, then replace atomically.
import hashlib, os, stat, sys, tempfile, time
from pathlib import Path
BASE='244bce9172db85b49b5e53830979b2e49d3b6b421e1422930cd28e5fe631d862'
FINAL='677621a6c203aa8bff8abfc8ea7fcc6bdd885cbd2f1cf263e5c6a70af5361b50'
EDITS=[('#confirmPrint[hidden],#confirmRow[hidden],#openPrintSource[hidden]{display:none!important}', '#confirmPrint[hidden],#confirmRow[hidden],#openPrintSource[hidden]{display:none!important}\n/* Final review card; no changes to data, review or print logic. */\n#confirmPrint{margin:10px 0 12px;padding:12px 14px;border:1px solid #e7c77e;border-inline-start:4px solid #b56b02;border-radius:9px;background:#fff7df;color:#452e0b}\n#confirmPrint .final-review-title{margin:0 0 3px;font-size:.95rem;line-height:1.4;font-weight:800;color:#59400f}\n#confirmPrint .hint{margin:0 0 6px;color:#59400f}\n#confirmRow{align-items:flex-start;gap:9px;min-height:44px;padding:9px 7px;margin:0;border-radius:5px;font-weight:750;cursor:pointer}\n#confirmRow:hover,#confirmRow:focus-within{background:#faedc3}\n#ack{accent-color:#145f53;flex:none;width:18px;height:18px;margin:1px 0 0}\n#ack:focus-visible{outline:2px solid #185e55;outline-offset:3px}\n@media(max-width:420px){#confirmPrint{padding:10px 11px}#confirmRow{padding-inline:4px}}'), ('<div id="confirmPrint" hidden>\n<p class="hint">', '<div id="confirmPrint" aria-labelledby="finalReviewTitle" hidden>\n<h3 class="final-review-title" id="finalReviewTitle">인쇄 전 마지막 확인</h3>\n<p class="hint">')]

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
        print('GHS FINAL REVIEW OK: already installed')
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
    backup=backup_dir/('ghs-label.before-final-review-'+str(time.time_ns())+'.html')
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
    print('GHS FINAL REVIEW OK: ghs-label.html')
    print('Backup:',backup)

if __name__=='__main__':
    main()
