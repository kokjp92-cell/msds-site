#!/usr/bin/env python3
"""Move GHS discovery into the homepage masthead without changing search or product files."""
import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
import stat
import tempfile

NAV = '<nav aria-label="상단 메뉴">'
DIRECTORY = '<a id="manufacturer-directory-link" class="header-directory" href="manufacturers.html">제조사별 MSDS 자료실 보기</a>'
LOWER = '<a href="/ghs-label.html">GHS 경고표지 만들기</a>'
BUTTON = '<a id="top-ghs-label-link" href="/ghs-label.html">GHS 경고표지 만들기</a>'
GROUP = '<div class="moa-header-tools">' + BUTTON + DIRECTORY + '</div>'
STYLE = """<style id="ghs-home-top-style">
header nav .moa-header-tools{display:flex;align-items:stretch;gap:10px;min-width:0}
header nav #top-ghs-label-link{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:8px 14px;border:1px solid #83c7ab;border-radius:8px;color:#d7fff0!important;background:#ffffff0b;text-decoration:none;font-weight:700;font-size:14px;line-height:1.35;text-align:center}
header nav #top-ghs-label-link:hover{background:#ffffff21;color:#fff!important}
header nav #top-ghs-label-link:focus-visible{outline:2px solid #a9efd7;outline-offset:3px}
@media(max-width:540px){
 header nav .moa-header-tools{width:100%;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px}
 header nav .moa-header-tools .header-directory,header nav #top-ghs-label-link{font-size:13px;line-height:1.25;padding:8px;max-width:100%;white-space:normal;box-sizing:border-box}
}
</style>
"""

def require(condition, message):
    if not condition:
        raise SystemExit(message)

def transform(original):
    require(original.count(NAV)==1 and original.count('</head>')==1, 'Unexpected homepage structure; nothing changed.')
    start=original.index(NAV)
    end=original.index('</nav>', start)
    nav=original[start:end]
    if GROUP in nav and STYLE in original:
        return original
    require(BUTTON not in original and 'id="ghs-home-top-style"' not in original and nav.count(DIRECTORY)==1 and LOWER in original, 'Unexpected current navigation; nothing changed.')
    return (original[:start]+nav.replace(DIRECTORY,GROUP,1)+original[end:]).replace('</head>',STYLE+'</head>',1)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',default='/var/www/msdsmoa')
    parser.add_argument('--backup-dir',default='/var/backups/msds-moa')
    parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    root=Path(args.root).resolve(strict=True)
    target=root/'index.html'
    require(target.is_file() and not target.is_symlink(), 'Homepage not a regular file.')
    require((root/'ghs-label.html').is_file(), 'The GHS tool is missing; homepage unchanged.')
    before=target.read_bytes()
    after=transform(before.decode('utf-8')).encode('utf-8')
    if before==after:
        print('GHS HOME TOP ALREADY APPLIED');return
    require(after.replace(GROUP.encode(),DIRECTORY.encode(),1).replace(STYLE.encode(),b'',1)==before,'Homepage preservation check failed.')
    if args.dry_run:
        print('GHS HOME TOP DRY RUN OK: index.html only');return
    backup_dir=Path(args.backup_dir).resolve()
    require(backup_dir!=root and root not in backup_dir.parents,'Backup must be outside the public directory.')
    b=backup_dir / ('ghs-home-top-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    b.mkdir(parents=True,mode=0o700)
    (b/'index.html').write_bytes(before)
    fd,tmp=tempfile.mkstemp(prefix='.ghs-home-top-',dir=root)
    try:
        with os.fdopen(fd,'wb') as out:
            out.write(after)
            out.flush()
            os.fsync(out.fileno())
        meta=target.stat()
        os.chmod(tmp,stat.S_IMODE(meta.st_mode))
        if (os.getuid(),os.getgid())!=(meta.st_uid,meta.st_gid):
            os.chown(tmp,meta.st_uid,meta.st_gid)
        require(target.read_bytes()==before,'Homepage changed during the check; stopped without writing.')
        os.replace(tmp,target)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    print('GHS HOME TOP OK: index.html')
    print('Backup:',b)

if __name__=='__main__':
    main()
