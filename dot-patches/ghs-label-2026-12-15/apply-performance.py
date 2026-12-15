#!/usr/bin/env python3
# Single-page update. Verify the installed base, back up, then replace atomically.
import base64, hashlib, os, re, stat, sys, tempfile, time
from pathlib import Path
BASE='677621a6c203aa8bff8abfc8ea7fcc6bdd885cbd2f1cf263e5c6a70af5361b50'
FINAL='c0b2c35770c77c5af85f5974d35f9cb9be8976f8cd6f6e31d343361f495dfd2d'
EDITS=[('<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src data:; font-src data:; style-src \'unsafe-inline\'; script-src \'unsafe-inline\' blob:; worker-src blob:; form-action \'none\'; base-uri \'none\'">\n<title>GHS 경고표지 시험판 | MSDS 모아</title>\n', '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="국문 MSDS PDF로 GHS 경고표지 초안을 만들고, 원문과 용기 크기를 확인한 뒤 인쇄하거나 PDF로 저장하세요. PDF는 브라우저에서만 읽습니다."><link rel="canonical" href="https://msdsmoa.com/ghs-label.html"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src data:; font-src \'self\' data:; connect-src \'self\'; style-src \'unsafe-inline\'; script-src \'unsafe-inline\' blob:; worker-src blob:; form-action \'none\'; base-uri \'none\'">\n<title>GHS 경고표지 만들기·인쇄 | MSDS 모아</title>\n'), ('@font-face{font-family:"MSDSLabelKR";src:url("__FONT_RAW__") format("opentype");font-style:normal;font-weight:400;font-display:swap}\n', '@font-face{font-family:"MSDSLabelKR";src:url("/ghs-label-font.c1a1a756f6dd525ddfdb.otf") format("opentype");font-style:normal;font-weight:400;font-display:swap}\n'), ('if(document.fonts)document.fonts.ready.then(()=>{fitPreview();validate()});\n', 'if(document.fonts){document.fonts.ready.then(()=>{fitPreview();validate()});document.fonts.addEventListener("loadingdone",()=>{fitPreview();validate()});}\n'), ('__PDF_RAW__\n', 'const ghsEngineUrl = "/ghs-label-engine.df94783a26d3134ea7b7.json";\n'), ('  const module=URL.createObjectURL(new Blob([decodeCode(pdfScripts.api)],{type:"text/javascript"}));\n', '  let pdfScripts; const request=new AbortController(), limit=setTimeout(()=>request.abort(),30000);\n  try{\n   const response=await fetch(ghsEngineUrl,{credentials:"omit",redirect:"error",integrity:"sha256-35R4OibTE06ntx8BPR2dPOZwo5e42rnAkodne+zVF3c=",signal:request.signal});\n   if(!response.ok)throw new Error("asset unavailable");\n   pdfScripts=await response.json();\n   if(typeof pdfScripts.api!=="string"||typeof pdfScripts.worker!=="string")throw new Error("asset invalid");\n  }catch{throw new Error("ghs-engine-resource");}finally{clearTimeout(limit);}\n  const module=URL.createObjectURL(new Blob([decodeCode(pdfScripts.api)],{type:"text/javascript"}));\n'), ('  if(err?.name==="PasswordException"){bindReviewPdf(null);out("암호로 보호된 PDF예요. 공급사가 제공한 암호 없는 사본을 사용해 주세요.");}\n', '  if(err?.message==="ghs-engine-resource"){pf.value="";out("PDF 읽기 도구를 불러오지 못했어요. 인터넷 연결을 확인하고 PDF를 다시 선택해 주세요.");}\n  else if(err?.name==="PasswordException"){bindReviewPdf(null);out("암호로 보호된 PDF예요. 공급사가 제공한 암호 없는 사본을 사용해 주세요.");}\n')]

FONT_RE='data:font/otf;base64,([A-Za-z0-9+/=]+)'
ENGINE_RE='(?m)^const pdfScripts = (\\{"api":"[A-Za-z0-9+/=]+","worker":"[A-Za-z0-9+/=]+"\\});$'
FONT_NAME='ghs-label-font.c1a1a756f6dd525ddfdb.otf'
ENGINE_NAME='ghs-label-engine.df94783a26d3134ea7b7.json'
FONT_SHA='c1a1a756f6dd525ddfdbc6fc6d4e1f2f9a8e59372947d8ac97d6522c6c6e26b6'
ENGINE_SHA='df94783a26d3134ea7b71f013d1d9d3ce670a397b8dab9c09287677becd51777'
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
        for name,digest in [(FONT_NAME,FONT_SHA),(ENGINE_NAME,ENGINE_SHA)]:
            asset=site/name
            if not asset.is_file() or asset.is_symlink() or sha(asset.read_bytes())!=digest:
                sys.exit('GHS installed asset missing or altered; restore backup first.')
        print('GHS PERFORMANCE OK: already installed')
        return
    if sha(old)!=BASE:
        sys.exit('GHS base checksum mismatch; no changes.')
    html=old.decode('utf-8')
    font=re.search(FONT_RE,html)
    engine=re.search(ENGINE_RE,html)
    if not font or not engine:
        sys.exit('Expected embedded resources not found; no changes.')
    parts=[(site/FONT_NAME,base64.b64decode(font[1],validate=True),FONT_SHA),(site/ENGINE_NAME,engine[1].encode('ascii'),ENGINE_SHA)]
    if any(sha(data)!=digest for _,data,digest in parts):
        sys.exit('Embedded resource checksum mismatch; no changes.')
    html=html.replace(font[0],'__FONT_RAW__',1).replace(engine[0],'__PDF_RAW__',1)
    for a,b in EDITS:
        if html.count(a)!=1:
            sys.exit('GHS unexpected text; no changes.')
        html=html.replace(a,b,1)
    changed=html.encode('utf-8')
    if sha(changed)!=FINAL:
        sys.exit('GHS output checksum mismatch; no changes.')
    backup_dir.mkdir(mode=0o750,parents=True,exist_ok=True)
    backup=backup_dir/('ghs-label.before-performance-'+str(time.time_ns())+'.html')
    with backup.open('xb') as f:
        os.fchmod(f.fileno(),0o640)
        f.write(old)
        f.flush()
        os.fsync(f.fileno())
    # Make assets available before replacing the HTML. Never overwrite an existing asset.
    for dest_asset,data,digest in parts:
        if dest_asset.exists() or dest_asset.is_symlink():
            if dest_asset.is_symlink() or not dest_asset.is_file() or sha(dest_asset.read_bytes())!=digest:
                sys.exit('Existing asset has unexpected contents; HTML unchanged.')
    for dest_asset,data,digest in parts:
        if dest_asset.exists():
            continue
        with tempfile.NamedTemporaryFile(dir=site,prefix='.ghs-asset-',delete=False) as f:
            tmp=Path(f.name)
            try:
                f.write(data)
                f.flush()
                os.fchmod(f.fileno(),0o644)
                os.fsync(f.fileno())
                try:
                    os.link(tmp,dest_asset)
                except FileExistsError:
                    if dest_asset.is_symlink() or not dest_asset.is_file() or sha(dest_asset.read_bytes())!=digest:
                        sys.exit('Concurrent asset mismatch; HTML unchanged.')
            finally:
                tmp.unlink(missing_ok=True)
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
    print('GHS PERFORMANCE OK: ghs-label.html')
    print('Backup:',backup)

if __name__=='__main__':
    main()
