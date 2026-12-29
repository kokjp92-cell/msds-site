import argparse
import re
import xml.etree.ElementTree as ET
import os
from pathlib import Path
import shutil
import tempfile

NAV = '<nav class="moa-home-nav" aria-label="상단 메뉴"><a class="brand" href="/" aria-label="MSDS 모아 홈"><img src="/favicon.svg" alt="" width="28" height="28"><strong>MSDS 모아</strong></a><div class="moa-desktop-nav"><a id="manufacturer-directory-link" class="moa-nav-link" href="/manufacturers.html">제조사별 자료실</a><a id="top-ghs-label-link" class="moa-nav-link" href="/ghs-label.html">GHS 경고표지</a><a id="top-msds-register-link" class="moa-nav-link" href="/msds-register/">MSDS 관리대장 만들기</a></div><details class="moa-mobile-nav"><summary aria-label="상단 메뉴"><span class="moa-menu-icon" aria-hidden="true"></span></summary><div class="moa-menu-panel"><a class="moa-nav-link" href="/manufacturers.html">제조사별 자료실</a><a class="moa-nav-link" href="/ghs-label.html">GHS 경고표지</a><a class="moa-nav-link" href="/msds-register/">MSDS 관리대장 만들기</a></div></details></nav>'
STYLE = '<style id="moa-shared-navigation-v2">\nheader nav.moa-home-nav{position:relative;flex-wrap:nowrap}\n.moa-home-nav .moa-desktop-nav{display:flex;align-items:center;gap:clamp(10px,2vw,26px)}\n.moa-home-nav .moa-nav-link{display:flex;align-items:center;min-height:44px;color:#ecf9f5!important;text-decoration:none;font-size:14px;font-weight:700;white-space:nowrap}\n.moa-home-nav .moa-nav-link:hover{text-decoration:underline;text-underline-offset:5px}\n.moa-home-nav :is(a,summary):focus-visible{outline:2px solid #a7ebd4;outline-offset:3px}\n.moa-home-nav .moa-mobile-nav{display:none}\n@media(max-width:720px){\n  header nav.moa-home-nav{justify-content:flex-start}\n  .moa-home-nav .moa-desktop-nav{display:none}\n  .moa-home-nav .moa-mobile-nav{display:block}\n  .moa-mobile-nav summary{display:grid;place-items:center;width:44px;min-height:44px;box-sizing:border-box;list-style:none;cursor:pointer;border:1px solid #548078;border-radius:8px;background:#1d4148;color:#e7fbf4}\n  .moa-mobile-nav summary::-webkit-details-marker{display:none}\n  .moa-mobile-nav .moa-menu-icon{display:block;width:18px;height:2px;background:currentColor;box-shadow:0 -6px currentColor,0 6px currentColor}\n  .moa-mobile-nav .moa-menu-panel{position:absolute;z-index:20;top:calc(100% + 6px);inset-inline:0;padding:7px;border:1px solid #d5e4e0;border-radius:12px;background:#fff;box-shadow:0 10px 24px #102c3526}\n  .moa-mobile-nav .moa-nav-link{padding:0 12px;color:#163b3b!important;border-radius:6px;white-space:normal}\n  .moa-mobile-nav .moa-nav-link:hover{background:#eef7f3}\n  .moa-mobile-nav .moa-nav-link:focus-visible{outline-color:#17644f;outline-offset:-2px}\n}\nheader.moa-shared-head{background:#102c35!important;color:#fff!important}\nheader.moa-shared-head .moa-tool-inner{width:100%;max-width:none}\nheader.moa-shared-head nav.moa-home-nav{\n  box-sizing:border-box;display:flex;align-items:center;justify-content:space-between;\n  width:min(calc(100% - 48px),1072px)!important;margin:0 auto!important;\n  min-height:74px!important;padding:8px 0!important;gap:12px!important;\n  border-bottom:1px solid #ffffff24!important\n}\n.moa-home-nav .brand{display:inline-flex;align-items:center;gap:10px;min-height:44px;color:#fff!important;text-decoration:none;font-size:18px;font-weight:700;flex-shrink:0}\n.moa-home-nav .brand img{display:block;flex:none}\n.moa-home-nav .moa-nav-link[aria-current=page]{text-decoration:underline;text-underline-offset:5px}\nheader.moa-shared-head .moa-shared-hero{\n  box-sizing:border-box;width:min(calc(100% - 48px),1072px)!important;\n  max-width:none!important;margin:0 auto!important;padding-inline:0!important\n}\nheader.moa-shared-head .moa-register-hero{padding-block:22px 23px}\nheader.moa-shared-head .moa-register-hero h1{font-size:clamp(26px,4vw,40px);line-height:1.25;margin:0 0 7px}\nheader.moa-shared-head .moa-register-hero p{color:#c8d9de;margin:0}\nbody.moa-register-page header.moa-shared-head{padding:0}\nbody.moa-register-page main.wrap{width:min(calc(100% - 48px),1072px)}\n@media(max-width:720px){\n  header.moa-shared-head nav.moa-home-nav{justify-content:flex-start;min-height:64px!important}\n  header.moa-shared-head nav.moa-home-nav,header.moa-shared-head .moa-shared-hero,body.moa-register-page main.wrap{width:calc(100% - 36px)!important}\n}\nheader.moa-shared-head{padding:0}\n</style>'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("site", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    root = args.site.resolve()
    changes = []
    files = ("index.html","msds-practical-guides.html","msds-document-check.html","gas-msds-guide.html")
    loose = '<p><a href="/gas-msds-guide.html">냉매·산업용 가스 MSDS 찾기</a></p>'
    for filename in files:
        path = root / filename
        original = path.read_bytes()
        page = original.decode("utf-8")
        if filename in files[:2] and loose in page:
            page = page.replace(loose,"",1)
            if filename == "index.html":
                target = '<div class="mg-faq" aria-label="확인 항목별 바로가기">'
                if page.count(target) != 1:
                    parser.error("Could not locate home shortcut buttons.")
                start = page.index(target)+len(target)
                end = page.index("</div>",start)
                link = '<a href="/gas-msds-guide.html">냉매·산업용 가스 MSDS 찾기</a>'
                page = page[:end]+link+page[end:]
            else:
                target = '<a class="button" href="/msds-document-check.html">문서 대조 기록 도구</a>'
                if page.count(target) != 1:
                    parser.error("Could not locate the document check button.")
                link = ' <a class="button" href="/gas-msds-guide.html">냉매·산업용 가스 MSDS 찾기</a>'
                page = page.replace(target,target+link,1)
        if filename != "index.html" and 'id="moa-shared-navigation-v2"' not in page:
            page, replaced = re.subn(r"<header><nav\b[^>]*>.*?</nav></header>",
                lambda _: '<header class="moa-shared-head">'+NAV+'</header>',page,count=1,flags=re.S)
            if replaced != 1 or page.count("</head>") != 1:
                parser.error(f"Could not locate the header in {filename}.")
            page = page.replace("</head>",STYLE+"\n</head>",1)
        if filename in files[:2] and 'href="/gas-msds-guide.html"' not in page:
            parser.error(f"Gas guide link is missing in {filename}.")
        result = page.encode("utf-8")
        if result != original:
            changes.append((path,original,result))
    print(f"To update: {len(changes)} files.")
    if not args.apply or not changes:
        return
    backup = Path(tempfile.mkdtemp(prefix="msdsmoa-guide-ui-", dir=root.parent))
    with tempfile.TemporaryDirectory(prefix=".guide-ui-", dir=root) as stage:
        for path, original, result in changes:
            relative = path.relative_to(root)
            saved = backup / relative
            saved.parent.mkdir(parents=True, exist_ok=True)
            if original is not None:
                shutil.copy2(path, saved)
            staged = Path(stage) / relative
            staged.parent.mkdir(parents=True, exist_ok=True)
            staged.write_bytes(result)
            if original is not None:
                shutil.copystat(path, staged)
            else:
                staged.chmod(0o644)
            if original is not None and os.geteuid() == 0:
                stat = path.stat()
                os.chown(staged, stat.st_uid, stat.st_gid)
        for path, original, _ in changes:
            if (path.read_bytes() if path.exists() else None) != original:
                parser.error(f"{path.name} changed during installation")
        for path, _, _ in changes:
            os.replace(Path(stage) / path.relative_to(root), path)
    print(f"APPLIED {len(changes)} files. Backup: {backup}")


if __name__ == "__main__":
    main()
