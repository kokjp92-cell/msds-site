import argparse
import html
import os
from pathlib import Path
import re
import shutil
import tempfile

STYLE = """<style id="moa-shared-navigation-v2">
header nav.moa-home-nav{position:relative;flex-wrap:nowrap}
.moa-home-nav .moa-desktop-nav{display:flex;align-items:center;gap:clamp(10px,2vw,26px)}
.moa-home-nav .moa-nav-link{display:flex;align-items:center;min-height:44px;color:#ecf9f5!important;text-decoration:none;font-size:14px;font-weight:700;white-space:nowrap}
.moa-home-nav .moa-nav-link:hover{text-decoration:underline;text-underline-offset:5px}
.moa-home-nav :is(a,summary):focus-visible{outline:2px solid #a7ebd4;outline-offset:3px}
.moa-home-nav .moa-mobile-nav{display:none}
@media(max-width:720px){
  header nav.moa-home-nav{justify-content:flex-start}
  .moa-home-nav .moa-desktop-nav{display:none}
  .moa-home-nav .moa-mobile-nav{display:block}
  .moa-mobile-nav summary{display:grid;place-items:center;width:44px;min-height:44px;box-sizing:border-box;list-style:none;cursor:pointer;border:1px solid #548078;border-radius:8px;background:#1d4148;color:#e7fbf4}
  .moa-mobile-nav summary::-webkit-details-marker{display:none}
  .moa-mobile-nav .moa-menu-icon{display:block;width:18px;height:2px;background:currentColor;box-shadow:0 -6px currentColor,0 6px currentColor}
  .moa-mobile-nav .moa-menu-panel{position:absolute;z-index:20;top:calc(100% + 6px);inset-inline:0;padding:7px;border:1px solid #d5e4e0;border-radius:12px;background:#fff;box-shadow:0 10px 24px #102c3526}
  .moa-mobile-nav .moa-nav-link{padding:0 12px;color:#163b3b!important;border-radius:6px;white-space:normal}
  .moa-mobile-nav .moa-nav-link:hover{background:#eef7f3}
  .moa-mobile-nav .moa-nav-link:focus-visible{outline-color:#17644f;outline-offset:-2px}
}
header.moa-shared-head{background:#102c35!important;color:#fff!important}
header.moa-shared-head .moa-tool-inner{width:100%;max-width:none}
header.moa-shared-head nav.moa-home-nav{
  box-sizing:border-box;display:flex;align-items:center;justify-content:space-between;
  width:min(calc(100% - 48px),1072px)!important;margin:0 auto!important;
  min-height:74px!important;padding:8px 0!important;gap:12px!important;
  border-bottom:1px solid #ffffff24!important
}
.moa-home-nav .brand{display:inline-flex;align-items:center;gap:10px;min-height:44px;color:#fff!important;text-decoration:none;font-size:18px;font-weight:700;flex-shrink:0}
.moa-home-nav .brand img{display:block;flex:none}
.moa-home-nav .moa-nav-link[aria-current=page]{text-decoration:underline;text-underline-offset:5px}
header.moa-shared-head .moa-shared-hero{
  box-sizing:border-box;width:min(calc(100% - 48px),1072px)!important;
  max-width:none!important;margin:0 auto!important;padding-inline:0!important
}
header.moa-shared-head .moa-register-hero{padding-block:22px 23px}
header.moa-shared-head .moa-register-hero h1{font-size:clamp(26px,4vw,40px);line-height:1.25;margin:0 0 7px}
header.moa-shared-head .moa-register-hero p{color:#c8d9de;margin:0}
body.moa-register-page header.moa-shared-head{padding:0}
body.moa-register-page main.wrap{width:min(calc(100% - 48px),1072px)}
@media(max-width:720px){
  header.moa-shared-head nav.moa-home-nav{justify-content:flex-start;min-height:64px!important}
  header.moa-shared-head nav.moa-home-nav,header.moa-shared-head .moa-shared-hero,body.moa-register-page main.wrap{width:calc(100% - 36px)!important}
}
</style>"""

ITEMS = (
    ("manufacturer-directory-link", "/manufacturers.html", "제조사별 자료실"),
    ("top-ghs-label-link", "/ghs-label.html", "GHS 경고표지"),
    ("top-msds-register-link", "/msds-register/", "MSDS 관리대장 만들기"),
)



PAGES = {
    "index.html": "/",
    "manufacturers.html": "/manufacturers.html",
    "ghs-label.html": "/ghs-label.html",
    "msds-register/index.html": "/msds-register/",
}


def links(current, desktop):
    items = []
    for element_id, url, label in ITEMS:
        identifier = f' id="{element_id}"' if desktop else ""
        active = ' aria-current="page"' if url == current else ""
        items.append(f'<a{identifier} class="moa-nav-link" href="{url}"{active}>{html.escape(label)}</a>')
    return "".join(items)


def updated(page, current):
    if 'id="moa-shared-navigation-v2"' in page:
        return page

    def add_class(tag, name):
        if 'class="' in tag:
            return tag.replace('class="', f'class="{name} ', 1)
        return tag[:-1] + f' class="{name}">'

    header = re.search(r'(<header\b[^>]*>)(.*?)(</header>)', page, re.S)
    if not header or page.count("</head>") != 1:
        raise ValueError("Expected one header and head closing tag")
    menu = (
        '<nav class="moa-home-nav" aria-label="상단 메뉴">'
        '<a class="brand" href="/" aria-label="MSDS 모아 홈">'
        '<img src="/favicon.svg" alt="" width="28" height="28"><strong>MSDS 모아</strong></a>'
        '<div class="moa-desktop-nav">' + links(current, True) + '</div>'
        '<details class="moa-mobile-nav"><summary aria-label="상단 메뉴">'
        '<span class="moa-menu-icon" aria-hidden="true"></span></summary>'
        '<div class="moa-menu-panel">' + links(current, False) + '</div></details></nav>'
    )
    inner = header[2]
    if current == "/msds-register/":
        register = re.fullmatch(r'\s*<div class="wrap">\s*<a href="/">MSDS 모아</a>(.*?)</div>\s*', inner, re.S)
        if not register:
            raise ValueError("Unexpected register header")
        inner = menu + '<div class="moa-shared-hero moa-register-hero">' + register[1] + '</div>'
    else:
        nav = re.search(r'<nav\b[^>]*aria-label="상단 메뉴"[^>]*>.*?</nav>', inner, re.S)
        if not nav:
            raise ValueError("Missing existing top navigation")
        inner = inner[:nav.start()] + menu + inner[nav.end():]
        inner, count = re.subn(r'<(?:section|div) class="(?:hero|moa-tool-hero)">',
                               lambda match: add_class(match[0], "moa-shared-hero"), inner)
        if count != 1:
            raise ValueError("Missing existing title area")
    page = page[:header.start()] + add_class(header[1], "moa-shared-head") + inner + header[3] + page[header.end():]
    if current == "/msds-register/":
        page, count = re.subn(r'<body\b[^>]*>', lambda match: add_class(match[0], "moa-register-page"), page, count=1)
        if count != 1:
            raise ValueError("Missing body")
    page = re.sub(r'<style id="moa-home-navigation-v1">.*?</style>\s*', "", page, flags=re.S)
    return page.replace("</head>", STYLE + "\n</head>", 1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("site", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    root = args.site.resolve()
    changes = []
    for filename, current in PAGES.items():
        path = root / filename
        original = path.read_bytes()
        try:
            result = updated(original.decode("utf-8"), current).encode("utf-8")
        except ValueError as error:
            parser.error(f"{filename}: {error}")
        if original != result:
            changes.append((path, original, result))
    print(f"To update: {len(changes)} pages.")
    if not args.apply or not changes:
        return
    backup = Path(tempfile.mkdtemp(prefix="msdsmoa-shared-nav-", dir=root.parent))
    with tempfile.TemporaryDirectory(prefix=".shared-nav-", dir=root) as stage:
        for path, original, result in changes:
            relative = path.relative_to(root)
            saved = backup / relative
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, saved)
            staged = Path(stage) / relative
            staged.parent.mkdir(parents=True, exist_ok=True)
            staged.write_bytes(result)
            shutil.copystat(path, staged)
            if os.geteuid() == 0:
                stat = path.stat()
                os.chown(staged, stat.st_uid, stat.st_gid)
        for path, original, _ in changes:
            if path.read_bytes() != original:
                parser.error(f"{path.name} changed during installation")
        for path, _, _ in changes:
            os.replace(Path(stage) / path.relative_to(root), path)
    print(f"APPLIED {len(changes)} pages. Backup: {backup}")


if __name__ == "__main__":
    main()
