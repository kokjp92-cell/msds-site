import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import tempfile

NAV = '<nav class="moa-home-nav" aria-label="상단 메뉴"><a class="brand" href="/" aria-label="MSDS 모아 홈"><img src="/favicon.svg" alt="" width="28" height="28"><strong>MSDS 모아</strong></a><div class="moa-desktop-nav"><a id="manufacturer-directory-link" class="moa-nav-link" href="/manufacturers.html">제조사별 자료실</a><a id="top-ghs-label-link" class="moa-nav-link" href="/ghs-label.html">GHS 경고표지</a><a id="top-msds-register-link" class="moa-nav-link" href="/msds-register/">MSDS 관리대장 만들기</a></div><details class="moa-mobile-nav"><summary aria-label="상단 메뉴"><span class="moa-menu-icon" aria-hidden="true"></span></summary><div class="moa-menu-panel"><a class="moa-nav-link" href="/manufacturers.html">제조사별 자료실</a><a class="moa-nav-link" href="/ghs-label.html">GHS 경고표지</a><a class="moa-nav-link" href="/msds-register/">MSDS 관리대장 만들기</a></div></details></nav>'
CSS = '\nheader nav.moa-home-nav{position:relative;flex-wrap:nowrap}\n.moa-home-nav .moa-desktop-nav{display:flex;align-items:center;gap:clamp(10px,2vw,26px)}\n.moa-home-nav .moa-nav-link{display:flex;align-items:center;min-height:44px;color:#ecf9f5!important;text-decoration:none;font-size:14px;font-weight:700;white-space:nowrap}\n.moa-home-nav .moa-nav-link:hover{text-decoration:underline;text-underline-offset:5px}\n.moa-home-nav :is(a,summary):focus-visible{outline:2px solid #a7ebd4;outline-offset:3px}\n.moa-home-nav .moa-mobile-nav{display:none}\n@media(max-width:720px){\n  header nav.moa-home-nav{justify-content:flex-start}\n  .moa-home-nav .moa-desktop-nav{display:none}\n  .moa-home-nav .moa-mobile-nav{display:block}\n  .moa-mobile-nav summary{display:grid;place-items:center;width:44px;min-height:44px;box-sizing:border-box;list-style:none;cursor:pointer;border:1px solid #548078;border-radius:8px;background:#1d4148;color:#e7fbf4}\n  .moa-mobile-nav summary::-webkit-details-marker{display:none}\n  .moa-mobile-nav .moa-menu-icon{display:block;width:18px;height:2px;background:currentColor;box-shadow:0 -6px currentColor,0 6px currentColor}\n  .moa-mobile-nav .moa-menu-panel{position:absolute;z-index:20;top:calc(100% + 6px);inset-inline:0;padding:7px;border:1px solid #d5e4e0;border-radius:12px;background:#fff;box-shadow:0 10px 24px #102c3526}\n  .moa-mobile-nav .moa-nav-link{padding:0 12px;color:#163b3b!important;border-radius:6px;white-space:normal}\n  .moa-mobile-nav .moa-nav-link:hover{background:#eef7f3}\n  .moa-mobile-nav .moa-nav-link:focus-visible{outline-color:#17644f;outline-offset:-2px}\n}\nheader.moa-shared-head{background:#102c35!important;color:#fff!important}\nheader.moa-shared-head .moa-tool-inner{width:100%;max-width:none}\nheader.moa-shared-head nav.moa-home-nav{\n  box-sizing:border-box;display:flex;align-items:center;justify-content:space-between;\n  width:min(calc(100% - 48px),1072px)!important;margin:0 auto!important;\n  min-height:74px!important;padding:8px 0!important;gap:12px!important;\n  border-bottom:1px solid #ffffff24!important\n}\n.moa-home-nav .brand{display:inline-flex;align-items:center;gap:10px;min-height:44px;color:#fff!important;text-decoration:none;font-size:18px;font-weight:700;flex-shrink:0}\n.moa-home-nav .brand img{display:block;flex:none}\n.moa-home-nav .moa-nav-link[aria-current=page]{text-decoration:underline;text-underline-offset:5px}\nheader.moa-shared-head .moa-shared-hero{\n  box-sizing:border-box;width:min(calc(100% - 48px),1072px)!important;\n  max-width:none!important;margin:0 auto!important;padding-inline:0!important\n}\nheader.moa-shared-head .moa-register-hero{padding-block:22px 23px}\nheader.moa-shared-head .moa-register-hero h1{font-size:clamp(26px,4vw,40px);line-height:1.25;margin:0 0 7px}\nheader.moa-shared-head .moa-register-hero p{color:#c8d9de;margin:0}\nbody.moa-register-page header.moa-shared-head{padding:0}\nbody.moa-register-page main.wrap{width:min(calc(100% - 48px),1072px)}\n@media(max-width:720px){\n  header.moa-shared-head nav.moa-home-nav{justify-content:flex-start;min-height:64px!important}\n  header.moa-shared-head nav.moa-home-nav,header.moa-shared-head .moa-shared-hero,body.moa-register-page main.wrap{width:calc(100% - 36px)!important}\n}\nheader.moa-shared-head{padding:0}\n'

CSS_NAME = "site-nav-20261229.css"
CSS_TAG = f'<link rel="stylesheet" href="/{CSS_NAME}">'
HEADER = re.compile(r'<header\b[^>]*>.*?</header>', re.S | re.I)
TOP_NAV = re.compile(r'<nav\b[^>]*>.*?</nav>', re.S | re.I)
HOME_LINK = re.compile(r'href=["\x27](?:\./|/|(?:\.\./)?index\.html)["\x27]')
LOOSE_LINK = '<p><a href="/gas-msds-guide.html">냉매·산업용 가스 MSDS 찾기</a></p>'


def transform(path, original):
    page = original.decode("utf-8")
    if path in ("index.html", "msds-practical-guides.html") and LOOSE_LINK in page:
        link = '<a href="/gas-msds-guide.html">냉매·산업용 가스 MSDS 찾기</a>'
        if path == "index.html":
            anchor = '<div class="mg-faq" aria-label="확인 항목별 바로가기">'
            if page.count(anchor) != 1:
                raise ValueError(f"Home button group changed: {path}")
            end = page.index("</div>", page.index(anchor) + len(anchor))
            page = page[:end] + link + page[end:]
        else:
            anchor = '<a class="button" href="/msds-document-check.html">문서 대조 기록 도구</a>'
            if page.count(anchor) != 1:
                raise ValueError(f"Document-check button changed: {path}")
            page = page.replace(anchor, anchor + ' ' + link.replace('<a ', '<a class="button" ', 1), 1)
        page = page.replace(LOOSE_LINK, "", 1)
    # Older supplier pages use a simple div header instead of nav.
    legacy_links = (
        r'<a\s+href="/"[^>]*>\s*MSDS 모아\s*</a>\s*·\s*'
        r'<a\s+href="/manufacturers\.html"[^>]*>\s*제조사별 자료실\s*</a>'
    )
    legacy_header = re.compile(
        r'(<header class="site-header">)\s*<div class="wrap">\s*'
        + legacy_links + r'\s*</div>\s*</header>', re.S
    )
    page = legacy_header.sub(lambda match: match[1] + '<nav>' +
        '<a href="/">MSDS 모아</a></nav></header>', page, count=1)
    # A few archive pages put their site navigation immediately inside main.
    if not HEADER.search(page):
        archive = re.compile(r'(<body\b[^>]*>)(\s*<main\b[^>]*>)\s*<nav[^>]*>\s*'
                             + legacy_links + r'\s*</nav>', re.S)
        page = archive.sub(lambda match: match[1] + '<header><nav><a href="/">MSDS 모아</a></nav></header>'
                           + match[2], page, count=1)
    header = HEADER.search(page)
    if not header:
        return page.encode("utf-8"), "no header"
    if 'class="moa-home-nav"' in header[0]:
        return page.encode("utf-8"), "shared"
    nav = TOP_NAV.search(header[0])
    if not nav or not HOME_LINK.search(nav[0]):
        return page.encode("utf-8"), "unrecognized header"
    if 'content-security-policy' in page.partition("</head>")[0].lower():
        return original, "review CSP"
    if page.count("</head>") != 1:
        return original, "unrecognized head"
    tag_end = header[0].index(">") + 1
    tag = header[0][:tag_end]
    classes = re.search(r'\bclass=(["\x27])',tag)
    if classes:
        tag = tag[:classes.end()] + "moa-shared-head " + tag[classes.end():]
    else:
        tag = tag[:-1] + ' class="moa-shared-head">'
    replacement = tag + header[0][tag_end:nav.start()] + NAV + header[0][nav.end():]
    page = page[:header.start()] + replacement + page[header.end():]
    return page.replace("</head>", CSS_TAG + "\n</head>", 1).encode("utf-8"), "updated"


def publish(path, data, previous):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as handle:
        handle.write(data)
        staged = Path(handle.name)
    try:
        if previous is None:
            staged.chmod(0o644)
        else:
            shutil.copystat(path, staged)
            if os.geteuid() == 0:
                info = path.stat()
                os.chown(staged, info.st_uid, info.st_gid)
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("site",type=Path)
    parser.add_argument("--apply",action="store_true")
    args = parser.parse_args()
    root = args.site.resolve()
    if not (root/"index.html").is_file() or not (root/"products").is_dir():
        parser.error("Expected the MSDS Moa root and products directory.")
    css_path = root/CSS_NAME
    if css_path.is_symlink() or (css_path.exists() and css_path.read_bytes() != CSS.encode()):
        parser.error("Existing navigation stylesheet differs.")
    changes = []
    shared = 0
    skipped = []
    paths = sorted(root.rglob("*.html"))
    for path in paths:
        if path.is_symlink() or not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        original = path.read_bytes()
        try:
            result, reason = transform(relative,original)
        except UnicodeDecodeError:
            skipped.append((relative,"encoding"))
            continue
        if original != result:
            changes.append((relative,hashlib.sha256(original).digest()))
        elif reason == "shared":
            shared += 1
        else:
            skipped.append((relative,reason))
    print(f"HTML checked: {len(paths)}. Shared: {shared}. To update: {len(changes)}. Other: {len(skipped)}.")
    for name,reason in skipped[:20]:
        print(f"  {reason}: {name}")
    if len(skipped)>20:
        print(f"  {len(skipped)-20} additional files listed in the deployment report.")
    if not args.apply or not changes:
        return
    backup = Path(tempfile.mkdtemp(prefix="msdsmoa-site-header-legacy-",dir=root.parent))
    (backup/"unmodified-pages.txt").write_text("".join(f"{reason}\t{name}\n" for name,reason in skipped),encoding="utf-8")
    css_added = not css_path.exists()
    written = []
    try:
        if css_added:
            publish(css_path,CSS.encode(),None)
        for relative,expected in changes:
            path = root/relative
            original = path.read_bytes()
            if hashlib.sha256(original).digest() != expected:
                raise RuntimeError(f"Page changed during deployment: {relative}")
            result,_ = transform(relative,original)
            saved = backup/relative
            saved.parent.mkdir(parents=True,exist_ok=True)
            try:
                os.link(path,saved)
            except OSError:
                shutil.copy2(path,saved)
            publish(path,result,original)
            written.append(relative)
    except BaseException:
        for relative in reversed(written):
            os.replace(backup/relative,root/relative)
        if css_added:
            css_path.unlink(missing_ok=True)
        raise
    print(f"APPLIED {len(written)} pages. Backup: {backup}")


if __name__ == "__main__":
    main()
