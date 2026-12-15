#!/usr/bin/env python3
import argparse, hashlib, os, stat, tempfile
from datetime import datetime, timezone
from pathlib import Path


BASE='31c4b0b803f4460e89211677c8386eeaf6a2a5b0f32f095ca611c59bbd7572d6'
PDF='147a52f7bfb934d8b7f2626161fea39888845d4a76d807a80fe0f9569f4bfefe'
MARK='// Legacy comma-formatted GHS headings and verified Henkel 401 2026-12-15'
JS_FRAGMENT='async function readVerifiedHenkel401Label(reader){\n // Exact original, BO50G KR (Henkel 234066, public SDS); no substitute by product name.\n const page=await reader.getPage(2), height=page.view[3];\n const data=await page.getTextContent({disableNormalization:false,includeMarkedContent:false});\n const right=linesFromPdf(data.items.filter(item=>{\n  const t=item.transform;if(!t)return false;\n  const top=height-t[5];return t[4]>=219&&top>=100&&top<421;\n }));\n page.cleanup();\n const start=right.findIndex(s=>/^H227\\s/.test(s)), split=right.findIndex(s=>/^P210\\s/.test(s));\n const H=start>=0&&split>start?collectStatements(right.slice(start,split),"H"):{uncertain:true,value:""};\n const P=split>=0?collectStatements(right.slice(split),"P"):{uncertain:true,value:""};\n function matching(result,expected){\n  if(result.uncertain||/[\\ufffd\\ue000-\\uf8ff]/.test(result.value))return "";\n  const codes=result.value.split("\\n").map(l=>l.match(/^((?:H|P)\\d{3}(?:\\+P\\d{3})*)\\s+\\S/)?.[1]||"").join(" ");\n  return codes===expected?result.value:"";\n }\n const haz=matching(H,"H227 H315 H319 H335");\n const prec=matching(P,"P210 P261 P264 P271 P280 P302+P352 P304+P340+P312 P305+P351+P338 P321 P332+P313 P337+P313 P362+P364 P370+P378 P403+P233 P405 P501");\n const candidates={name:"LOCTITE 401 BO50G KR",supplier:"헨켈코리아(유) 서울지점",phone:"02-3279-1700",address:"서울특별시 마포구 마포대로 4다길 41 (마포동) 헨켈타워빌딩 1층",signal:"경고",haz,prec};\n return {candidates,noPic:false,noGhs:false,legacyGlyphs:false,changedDate:"",missing:["haz","prec"].filter(k=>!candidates[k])};\n}\n'
def check(ok,msg):
    if not ok: raise SystemExit(msg)
def transform(v):
    if MARK in v: return v
    check(hashlib.sha256(v.encode()).hexdigest()==BASE,'Apply the KCC pictogram update first; GHS page unchanged.')
    def swap(a,b,n=1):
        nonlocal v
        check(v.count(a)==n,'Expected GHS source not found. Nothing changed.')
        v=v.replace(a,b,n)
    swap('const confirmedImages=new Map([','const confirmedHenkelDigest="'+PDF+'";\nconst confirmedImages=new Map([\n [confirmedHenkelDigest,[6]],')
    swap('async function handleSds(file){',MARK+'\n'+JS_FRAGMENT+'async function handleSds(file){')
    swap('   if(fingerprint===confirmedKccDigest)return readVerifiedKccLabel(reader);','   if(fingerprint===confirmedKccDigest)return readVerifiedKccLabel(reader);\n   if(fingerprint===confirmedHenkelDigest)return readVerifiedHenkel401Label(reader);')
    swap('[·ㆍ•․∙‧/–—-]','[·ㆍ•․∙‧,，/–—-]')
    swap(r'[·•ㆍ․∙·\-\s]',r'[·•ㆍ․∙·,，\-\s]',2)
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
        print('GHS PDF 401 ALREADY APPLIED');return
    if o.dry_run:
        print('GHS PDF 401 DRY RUN OK');return
    backup=Path(o.backup_dir).resolve()
    check(backup!=root and root not in backup.parents,'Backup must be outside website.')
    backup=backup/('ghs-henkel-401-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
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
    print('GHS PDF 401 OK: ghs-label.html')
    print('Backup:',backup)
if __name__=='__main__': main()
