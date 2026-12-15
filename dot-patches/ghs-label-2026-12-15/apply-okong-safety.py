#!/usr/bin/env python3
import argparse, hashlib, os, stat, tempfile
from datetime import datetime, timezone
from pathlib import Path


BASE='ee9cbbc83e35f06b34998900ba0fd82bd1850b1936190577bfc3ce6eaf13a54b'
PDF='eb762572384841c5e153a3aa38494083819f80fb26e9e894d57ebbd931f79893'
MARK='// GHS layout completeness guard and verified Okong PDF 2026-12-15'
JS_FRAGMENT='async function readVerifiedOkongLabel(reader){\n // Geometry is limited to the exact manufacturer PDF already visually audited.\n async function right(n,topMin,topMax){\n  const page=await reader.getPage(n), height=page.view[3];\n  const data=await page.getTextContent({disableNormalization:false,includeMarkedContent:false});\n  const rows=linesFromPdf(data.items.filter(x=>x.transform&&x.transform[4]>235&&height-x.transform[5]>=topMin&&height-x.transform[5]<topMax));\n  page.cleanup();return rows;\n }\n const first=await right(1,522,802), second=await right(2,137,368);\n const h=first.findIndex(x=>/^H220\\s/.test(x)), p=first.findIndex(x=>/^P201\\s/.test(x));\n const H=h>=0&&p>h?collectStatements(first.slice(h,p),"H"):{value:"",uncertain:true};\n const P=p>=0?collectStatements([...first.slice(p),...second],"P"):{value:"",uncertain:true};\n function checked(parsed,codes){\n  if(parsed.uncertain||/[\\ufffd\\ue000-\\uf8ff]/.test(parsed.value))return "";\n  const actual=parsed.value.split("\\n").map(x=>x.match(/^([HP]\\d{3}(?:\\+P\\d{3})*)\\s+\\S/)?.[1]||"").join(" ");\n  return actual===codes?parsed.value:"";\n }\n const haz=checked(H,"H220 H225 H280 H340 H350 H411");\n const prec=checked(P,"P201 P202 P210 P233 P240 P241 P242 P243 P273 P280 P303+P361+P353 P308+P313 P370+P378 P377 P381 P391 P403 P403+P235 P405 P410+P403 P501");\n const candidates={name:"실리콘 스프레이",supplier:"㈜오공",phone:"032-821-5074",address:"인천 남동구 함박뫼로 341",signal:"위험",haz,prec};\n return {candidates,noPic:false,noGhs:false,legacyGlyphs:false,changedDate:"",missing:["haz","prec"].filter(k=>!candidates[k])};\n}\n'
def check(ok,msg):
    if not ok: raise SystemExit(msg)
def transform(v):
    if MARK in v: return v
    check(hashlib.sha256(v.encode()).hexdigest()==BASE,'Apply the 401 PDF update first; GHS page unchanged.')
    def swap(a,b):
        nonlocal v
        check(v.count(a)==1,'Expected GHS source not found. Nothing changed.')
        v=v.replace(a,b,1)
    swap('const confirmedImages=new Map([','const confirmedOkongDigest="'+PDF+'";\nconst confirmedImages=new Map([\n [confirmedOkongDigest,[1,3,7,8]],')
    swap('async function handleSds(file){',MARK+'\n'+JS_FRAGMENT+'async function handleSds(file){')
    swap('   if(fingerprint===confirmedHenkelDigest)return readVerifiedHenkel401Label(reader);','   if(fingerprint===confirmedHenkelDigest)return readVerifiedHenkel401Label(reader);\n   if(fingerprint===confirmedOkongDigest)return readVerifiedOkongLabel(reader);')
    swap(' if(H.uncertain||legacyGlyphs)candidates.haz="";\n if(P.uncertain||legacyGlyphs)candidates.prec="";',r""" // Detect centered row headings that hide earlier statement rows. Do not import a truncated block.
 const all=(type,parts)=>Array.from(parts.join("\n").matchAll(type==="H"?/\b(?:EUH|H)\s*\d{3}[a-z]?/gi:/\bP\s*\d{3}[a-z]?/gi),m=>m[0].replace(/\s/g,"").toUpperCase()).join(" ");
 const sourceH=all("H",block), sourceP=all("P",block);
 const weakH=!!sourceH&&(all("H",[H.value])!==sourceH||!/^\s*(?:EUH|H)\s*\d{3}/i.test(H.value));
 const weakP=!!sourceP&&(all("P",[P.value])!==sourceP||!/^\s*P\s*\d{3}/i.test(P.value));
 if(H.uncertain||legacyGlyphs||weakH)candidates.haz="";
 if(P.uncertain||legacyGlyphs||weakP)candidates.prec="";""")
    swap(' const {l,w,h,min,actual}=stats(), sel=supportedImgs();',''' const {l,w,h,min,actual}=stats(), sel=supportedImgs();
 if(originalSource&&!importedNoGhs&&(!value("haz")||!value("prec")))return "자동으로 읽지 못한 경고 문구가 있어요. 원문 2항을 대조해 전체를 입력해 주세요.";''')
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
        print('GHS OKONG SAFETY ALREADY APPLIED');return
    if o.dry_run:
        print('GHS OKONG SAFETY DRY RUN OK');return
    backup=Path(o.backup_dir).resolve()
    check(backup!=root and root not in backup.parents,'Backup must be outside website.')
    backup=backup/('ghs-okong-reviewed-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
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
    print('GHS OKONG SAFETY OK: ghs-label.html')
    print('Backup:',backup)
if __name__=='__main__': main()
