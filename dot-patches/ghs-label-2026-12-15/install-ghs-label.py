#!/usr/bin/env python3
"""Install the MSDS Moa GHS beta. No product pages or catalogue files are rewritten."""
import argparse
from datetime import datetime, timezone
import gzip
import hashlib
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile
from urllib.request import Request, urlopen

CHUNKS = [f'payload-{n:02d}' for n in range(6)]
SHA_GZ = '2c513abf46230cdd878635786aebf6c56bebab4914694da82ae429762d862df7'
SHA_HTML = '62fe7db148f6e234a347724e502803aa645080f04cf21bfd1268725991097393'
SHA_JS_ORIGINAL = 'a4368d72543112a97eb5eba786d76f869edb928c9c309c9c487c55a7c42b5bd6'
SHA_JS_APPEND = '793348ef33612aa2da946795a646acba45570718b1e028e2ba38be78f59be1fa'
HOME_LINK = '<a href="/ghs-label.html">GHS 경고표지 만들기</a>'
GUIDES = '<nav class="quality-nav" aria-label="문서 확인 도움말">'
DOC_TOOL = '<a href="/msds-document-check.html">라벨·문서 대조 도구</a>'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def require(ok, msg):
    if not ok:
        raise SystemExit(msg)

def atomic(target, data, template=None):
    fd, tmp = tempfile.mkstemp(prefix='.' + target.name + '.', dir=target.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if template:
            src = template.stat()
            os.chown(tmp, src.st_uid, src.st_gid)
            os.chmod(tmp, stat.S_IMODE(src.st_mode))
        else:
            os.chmod(tmp, 0o644)
        os.replace(tmp, target)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='/var/www/msdsmoa')
    ap.add_argument('--commit')
    ap.add_argument('--bundle', type=Path, help='local test bundle')
    ap.add_argument('--backup-dir', default='/var/backups/msds-moa')
    ap.add_argument('--dry-run', action='store_true')
    op = ap.parse_args()
    require(op.bundle is not None or (op.commit and re.fullmatch(r'[a-f0-9]{40}', op.commit)), 'Full GitHub commit required')
    root = Path(op.root).resolve(strict=True)
    index, js, tool, license_file = [root / f for f in ('index.html','document-actions-v56.js','ghs-label.html','ghs-label-licenses.txt')]
    for f in (index, js, tool, license_file):
        require(not f.is_symlink(), f'Unexpected symlink: {f.name}')
    base = 'https://raw.githubusercontent.com/kokjp92-cell/msds-site/' + str(op.commit) + '/dot-patches/ghs-label-2026-12-15/'
    def get(name, cap):
        if op.bundle is not None:
            data = (op.bundle/name).read_bytes()
        else:
            with urlopen(Request(base+name,headers={'User-Agent':'MSDS-Moa-Release/1.0'}),timeout=30) as response:
                data = response.read(cap+1)
        require(len(data)<=cap, f'Oversized release asset: {name}')
        return data
    code = get('detail-link.js', 2000)
    require(digest(code)==SHA_JS_APPEND,'Detail link checksum mismatch')
    archive = b''.join(get(n,450000) for n in CHUNKS)
    require(digest(archive)==SHA_GZ,'Archived tool checksum mismatch')
    payload = gzip.decompress(archive)
    require(digest(payload)==SHA_HTML,'Tool checksum mismatch')
    licenses = get('LICENSE-Noto.txt',30000)+b'\n\n'+get('LICENSE-PDFjs.txt',30000)
    old_index,index_text = index.read_bytes(), index.read_text(encoding='utf-8')
    require(index_text.count(GUIDES)==1,'Home structure changed: expected exactly one document helpers navigation')
    start=index_text.index(GUIDES) + len(GUIDES)
    end=index_text.index('</nav>',start)
    inner=index_text[start:end]
    require(inner.count(DOC_TOOL)==1 and index_text.count(HOME_LINK)<=1,'Home tool links changed; stopped before writing')
    require(HOME_LINK in inner or HOME_LINK not in index_text,'Existing tool link in unexpected location')
    require(len(old_index)>10000,'Unexpectedly small homepage')
    new_index=old_index if HOME_LINK in inner else old_index.replace((GUIDES+inner+'</nav>').encode(),(GUIDES+inner+HOME_LINK+'</nav>').encode(),1)
    require(new_index!=old_index or HOME_LINK in inner,'Homepage replacement did not match raw input')
    old_js=js.read_bytes()
    if old_js.endswith(code):
        require(digest(old_js[:-len(code)])==SHA_JS_ORIGINAL,'Unexpected existing document action script')
        new_js=old_js
    else:
        require(digest(old_js)==SHA_JS_ORIGINAL,'Existing document action script changed; stopped before writing')
        new_js=old_js+code
    for path, expected in ((tool,payload),(license_file,licenses)):
        require(not path.exists() or path.read_bytes()==expected,f'Existing file differs: {path.name}')
    changes = [(path,data,source) for path,data,source in (
        (tool,payload,None),(license_file,licenses,None),(js,new_js,js),(index,new_index,index))
        if not path.exists() or path.read_bytes()!=data]
    if op.dry_run:
        print('DRY RUN OK:', ', '.join(p.name for p,_,_ in changes) or 'already installed')
        return
    if not changes:
        print('GHS already installed')
        return
    backup_root=Path(op.backup_dir).resolve()
    require(backup_root!=root and root not in backup_root.parents,'Backup must be outside public web root')
    backup=backup_root / ('ghs-label-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    backup.mkdir(parents=True,mode=0o700)
    for path,_,_ in changes:
        if path.exists():
            shutil.copy2(path,backup/path.name)
    require(index.read_bytes()==old_index and js.read_bytes()==old_js,'Site changed during preflight; stopped before writing')
    written=[]
    try:
        for path,data,template in changes:
            atomic(path,data,template)
            written.append(path)
    except OSError:
        for path in reversed(written):
            before = backup/path.name
            if before.exists():
                atomic(path,before.read_bytes(),before)
            else:
                path.unlink()
        raise
    print('GHS INSTALL OK:', ', '.join(p.name for p,_,_ in changes))
    print('Backup:', backup)

if __name__ == '__main__':
    main()
