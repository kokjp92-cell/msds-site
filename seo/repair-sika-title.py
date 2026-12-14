#!/usr/bin/env python3
"""Restore the HTML heads of two confirmed Sika product pages only."""
import argparse, hashlib, html, os, re, stat, sys, tempfile
from pathlib import Path

CASES = [('products/03476a74df749bf16be335f6.html', '씨카코리아 Sikafloor® E-Lining (B) MSDS (AA09999-0000000245) | MSDS 모아', 'e01b06fccfad34d7434eab86e231d2540592ac84ad801ac357eecaefdb8da5c2', '1d8dd60c08d7159395686a6276c6fcd0ddd5cf53a16222cf604553ff3b1b7c56'), ('products/04b52692a4c8838165cbbd87.html', '씨카코리아 Sikafloor® E-Lining (A) MSDS (AA09999-0000000244) | MSDS 모아', '7064e9d10cb07bdf0597062d31dd144eea2c5aded67a3e51708b62dbdc35429c', '17b020b24e7d253e54583216d74c2453e9d2ff4d3963720c1585f77a07af0f96')]

def sha(data):
    return hashlib.sha256(data).hexdigest()

def fix(src, rel, title):
    s=src.decode('utf-8')
    if s.count('<link rel="canonical" href="https://msdsmoa.com/'+rel+'">')!=1:
        raise ValueError(f'unexpected canonical: {rel}')
    pat=r'(<html lang="ko"><head>)<me씨카코리아 [^<>]+</title>(?=<meta name="description")'
    s,n=re.subn(pat,lambda m:m[1]+'<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title)+'</title>',s)
    if n!=1 or len(re.findall(r'<title\b[^>]*>[^<]+</title>',s,re.I))!=1:
        raise ValueError(f'title repair validation failed: {rel}')
    return s.encode('utf-8')

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('webroot',type=Path)
    cli.add_argument('--apply',action='store_true')
    a=cli.parse_args()
    root=a.webroot.resolve(strict=True)
    plan=[]
    for rel,title,before,after in CASES:
        f=root/rel
        if f.resolve()!=f or not f.is_file(): raise ValueError(f'invalid file: {rel}')
        old=f.read_bytes()
        if sha(old)==after:
            print('ALREADY',rel); continue
        if sha(old)!=before: raise ValueError(f'file changed; no edits: {rel}')
        new=fix(old,rel,title)
        if sha(new)!=after: raise ValueError(f'output validation failed: {rel}')
        plan.append((rel,f,old,new,f.stat()))
        print('READY',rel)
    if not a.apply or not plan:
        print(f'DRY RUN OK: {len(plan)} files' if not a.apply else 'ALREADY APPLIED')
        return
    backup=Path(tempfile.mkdtemp(prefix='msdsmoa-sika-title-',dir='/var/tmp'))
    (backup/'products').mkdir()
    staged=[]
    try:
        for rel,f,old,new,st in plan:
            (backup/rel).write_bytes(old)
            with tempfile.NamedTemporaryFile(dir=f.parent,prefix='.sika-title-',delete=False) as t:
                staged.append((Path(t.name),f))
                t.write(new);t.flush();os.fsync(t.fileno())
                now=os.fstat(t.fileno())
                if (now.st_uid,now.st_gid)!=(st.st_uid,st.st_gid):
                    os.fchown(t.fileno(),st.st_uid,st.st_gid)
                os.fchmod(t.fileno(),stat.S_IMODE(st.st_mode))
        if any(f.read_bytes()!=old for _,f,old,_,_ in plan): raise ValueError('site changed during staging; no edits')
        print('Backup:',backup,flush=True)
        for tmp,f in staged: os.replace(tmp,f)
    finally:
        for tmp,_ in staged: tmp.unlink(missing_ok=True)
    print(f'APPLIED: {len(plan)} files')

if __name__=='__main__':
    try: main()
    except (OSError,ValueError) as e: sys.exit(f'STOP: {e}')
