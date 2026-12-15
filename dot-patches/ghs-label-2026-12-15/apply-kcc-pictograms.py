#!/usr/bin/env python3
import argparse, hashlib, os, stat, tempfile
from datetime import datetime, timezone
from pathlib import Path

BASE='212e17542dae6b4afa5ee05b59413824ec8c8c3ed0d0e60f7f8e57ff6ebe93af'
KCC='38ef4d207e77f5eb9090494cae91e62c3352a370a528c7e3b7dd18cf32488866'
MARK='// Verified KCC label pictograms 2026-12-15'
JS_FRAGMENT='async function readVerifiedKccLabel(reader){\n // The geometry below applies only to the exact KCC PDF already visually verified.\n async function rightColumn(n,topMin,topMax){\n  const page=await reader.getPage(n), height=page.view[3];\n  const data=await page.getTextContent({disableNormalization:false,includeMarkedContent:false});\n  const lines=linesFromPdf(data.items.filter(item=>{\n   const t=item.transform;if(!t)return false;\n   const top=height-t[5];\n   return t[4]>232&&top>=topMin&&top<topMax;\n  }));\n  page.cleanup();return lines;\n }\n const left=await rightColumn(1,561,842), tail=await rightColumn(2,0,469);\n const h=left.findIndex(l=>/^H225\\s/.test(l)), p=left.findIndex(l=>/^P201\\s/.test(l));\n const H=h>=0&&p>h?collectStatements(left.slice(h,p),"H"):{uncertain:true,value:""};\n const P=p>=0?collectStatements([...left.slice(p),...tail],"P"):{uncertain:true,value:""};\n function validateRows(result,expected){\n  if(result.uncertain||/[\\ufffd\\ue000-\\uf8ff]/.test(result.value))return "";\n  const match=result.value.split("\\n").map(line=>line.match(/^((?:H|P)\\d{3}(?:\\+P\\d{3})*)\\s+\\S/)?.[1]??"").join(" ");\n  return match===expected?result.value:"";\n }\n const haz=validateRows(H,"H225 H302 H304 H312 H315 H318 H336 H361 H371 H373");\n const prec=validateRows(P,"P201 P202 P210 P233 P240 P241 P242 P243 P260 P261 P264 P270 P271 P280 P301+P310 P301+P312 P302+P352 P303+P361+P353 P304+P340 P305+P351+P338 P308+P311 P308+P313 P310 P312 P314 P330 P331 P332+P313 P362+P364 P370+P378 P403+P233 P403+P235 P405 P501");\n // Original labels explicitly separate the supplier from the manufacturer.\n const candidates={name:"KCC락카신나",supplier:"㈜케이씨씨",phone:"02-3480-5000",address:"서울특별시 서초구 사평대로 344",signal:"위험",haz,prec};\n return {candidates,noPic:false,noGhs:false,legacyGlyphs:false,changedDate:"",missing:["haz","prec"].filter(k=>!candidates[k])};\n}\n'
def check(ok,msg):
    if not ok: raise SystemExit(msg)
def transform(v):
    if MARK in v: return v
    check(hashlib.sha256(v.encode()).hexdigest()==BASE,'Apply the legacy PDF update first; GHS page unchanged.')
    def swap(a,b):
        nonlocal v
        check(v.count(a)==1,'Expected GHS source not found. Nothing changed.')
        v=v.replace(a,b,1)
    swap('const confirmedImages=new Map([','const confirmedKccDigest="'+KCC+'";\nconst confirmedImages=new Map([\n [confirmedKccDigest,[1,6,7]],')
    swap('async function handleSds(file){', MARK+'\n'+JS_FRAGMENT+'async function handleSds(file){')
    swap('   const reader=await task.promise;const lines=[];','   const reader=await task.promise;\n   if(fingerprint===confirmedKccDigest)return readVerifiedKccLabel(reader);\n   const lines=[];')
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
        print('GHS KCC PICTOGRAMS ALREADY APPLIED');return
    if o.dry_run:
        print('GHS KCC PICTOGRAMS DRY RUN OK');return
    backup=Path(o.backup_dir).resolve()
    check(backup!=root and root not in backup.parents,'Backup must be outside website.')
    backup=backup/('ghs-kcc-pictograms-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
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
    print('GHS KCC PICTOGRAMS OK: ghs-label.html')
    print('Backup:',backup)
if __name__=='__main__': main()
