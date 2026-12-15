#!/usr/bin/env python3
"""Present verified SDS identifiers on the same existing product page, with no URL changes."""
import argparse
import base64
from collections import Counter
import fcntl
import hashlib
import html
import json
import os
from pathlib import Path
import re
import stat
import tempfile
import zlib

MANIFEST_SHA = "27301aaa67b449cb05909479ab4f8053307e2b51b11b34935fa3c6095383c1cb"
RECORD_COUNT = 1584
ID = re.compile(r"[0-9a-f]{24}")
ANCHOR = re.compile(r'<a\b(?P<attrs>[^<>]*?)>(?P<label>[^<>]*)</a>', re.I)
ATTR = re.compile(r'\b(href|class)\s*=\s*(["\'])(.*?)\2', re.I)
STYLE = ("margin:14px 0 10px;padding:12px 14px;border:1px solid #bfdbfe;"
         "border-left:4px solid #1d4ed8;border-radius:8px;background:#eff6ff;"
         "color:#172554;overflow-wrap:anywhere;line-height:1.55")
FIELDS = {"제품코드","MSDS 제출번호","문서번호","원문 표기일","원문 작성일"}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def load(path):
    raw=path.read_bytes()
    if digest(raw)!=MANIFEST_SHA:
        raise ValueError("Unexpected verification manifest checksum")
    data=json.loads(zlib.decompress(base64.b64decode(raw)))
    if len(data)!=RECORD_COUNT:
        raise ValueError("Unexpected verification manifest size")
    for identity,pair in data.items():
        if (not ID.fullmatch(identity) or len(pair)!=2 or
                not pair[0].startswith(("http://","https://")) or
                not pair[1] or set(pair[1])-FIELDS or
                any(not isinstance(v,str) or not 0<len(v)<80 for v in pair[1].values())):
            raise ValueError("Unexpected verification manifest record")
    return data

def update(data, url, fields):
    # Do not duplicate the existing curated comparison guidance or our own box.
    if "msds-document-choice" in data:
        return "existing_comparison",data
    if "msds-verified-document-facts" in data:
        return "already_formatted",data
    # Match both role and the exact independently verified target. A lookup is not a PDF.
    matches=[]
    for m in ANCHOR.finditer(data):
        a={k.lower():html.unescape(v) for k,_,v in ATTR.findall(m["attrs"])}
        if ("action" in a.get("class","").split() and
                "PDF" in html.unescape(m["label"]).upper() and
                a.get("href")==url):
            matches.append(m)
    if len(matches)!=1:
        return "source_or_template_mismatch",data
    pos=matches[0].start()
    if data[:pos].endswith("<p>"):
        pos-=3  # new aside is a sibling, never inside the button paragraph
    elif not re.search(r'</(?:p|dl)>\s*$',data[:pos],re.I):
        return "source_or_template_mismatch",data
    values=" · ".join(f"{html.escape(k)} <strong>{html.escape(v)}</strong>"
                      for k,v in fields.items())
    block=(f'<aside class="msds-verified-document-facts" aria-label="원문에서 확인한 정보" style="{STYLE}">'
           '<strong>원문에서 확인한 정보</strong>'
           f'<p style="margin:4px 0 0">{values}</p></aside>\n')
    return "eligible",data[:pos]+block+data[pos:]

def read(p):
    if not stat.S_ISREG(p.lstat().st_mode):
        raise ValueError(f"Not a regular product file: {p.name}")
    return p.read_bytes()

def stage(p,b,mode):
    fd,n=tempfile.mkstemp(dir=p.parent,prefix=".msds-facts-")
    t=Path(n)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(b)
            f.flush()
            os.fchmod(f.fileno(),mode)
            os.fsync(f.fileno())
        return t
    except BaseException:
        t.unlink(missing_ok=True)
        raise

def run(root, manifests, apply, fixture=False):
    folder=root/"products"
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("Expected the regular products directory")
    all_ids={p.stem for p in folder.iterdir() if p.suffix==".html" and ID.fullmatch(p.stem) and not p.is_symlink() and p.is_file()}
    if not fixture and len(all_ids)<49000:
        raise ValueError("This does not look like the full MSDS Moa catalogue")
    totals=Counter({"no_verified_record":len(all_ids-manifests.keys()),
                    "verified_page_not_present":len(manifests.keys()-all_ids)})
    plan={}
    for identity in sorted(all_ids & manifests.keys()):
        p=folder/(identity+".html")
        old=read(p)
        label,new=update(old.decode("utf-8"),*manifests[identity])
        totals[label]+=1
        if label=="eligible":plan[p]=(old,new.encode(),stat.S_IMODE(p.stat().st_mode))
    print(f"PRODUCT PAGES SCANNED: {len(all_ids):,}")
    for k,v in sorted(totals.items()):print(f"{k}: {v:,}")
    if not apply:
        print(f"DRY RUN: {len(plan):,} ready; no files changed.")
        return
    if not plan:
        print("NO CHANGES: no eligible pages needing this layout.")
        return
    if not fixture and len(plan)<100 and totals["already_formatted"]<100:
        raise ValueError("Too few eligible templates; stopping to inspect")
    backup=Path(tempfile.mkdtemp(prefix="msdsmoa-verified-document-backup-"))
    staged={}
    swapped=[]
    try:
        hashes={}
        for p,(old,new,mode) in plan.items():
            (backup/p.name).write_bytes(old)
            staged[p]=stage(p,new,mode)
            hashes[p.name]={"before_sha256":digest(old),"after_sha256":digest(new)}
        (backup/"change-manifest.json").write_text(json.dumps(hashes,indent=2)+"\n")
        for p,(old,_,_) in plan.items():
            if read(p)!=old:
                raise ValueError(f"Concurrent change: {p.name}")
        for p,t in staged.items():
            os.replace(t,p)
            swapped.append(p)
        for p,(_,new,_) in plan.items():
            if read(p)!=new:
                raise ValueError(f"Readback mismatch: {p.name}")
    except BaseException:
        for p in reversed(swapped):
            old,_,mode=plan[p]
            os.replace(stage(p,old,mode),p)
        raise
    finally:
        for q in staged.values():
            q.unlink(missing_ok=True)
    print(f"Backup: {backup}")
    print(f"APPLIED: {len(plan):,} detail pages; PDF links, catalogue and sitemap unchanged.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("--evidence",required=True,type=Path)
    p.add_argument("--apply",action="store_true")
    a=p.parse_args()
    try:
        manifest=load(a.evidence)
        fd=os.open(a.root,os.O_RDONLY|os.O_DIRECTORY)
        try:
            fcntl.flock(fd,fcntl.LOCK_EX)
            run(a.root,manifest,a.apply)
        finally:
            os.close(fd)
    except (ValueError,OSError) as e:
        p.exit(1,f"NOT APPLIED: {e}\n")

if __name__=="__main__":
    main()
