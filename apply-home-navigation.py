import argparse
import html
import os
from pathlib import Path
import re
import shutil
import tempfile

STYLE = """<style id="moa-home-navigation-v1">
header > nav.moa-home-nav{position:relative;flex-wrap:nowrap}
.moa-home-nav .moa-desktop-nav{display:flex;align-items:center;gap:clamp(10px,2vw,26px)}
.moa-home-nav .moa-nav-link{display:flex;align-items:center;min-height:44px;color:#ecf9f5!important;text-decoration:none;font-size:14px;font-weight:700;white-space:nowrap}
.moa-home-nav .moa-nav-link:hover{text-decoration:underline;text-underline-offset:5px}
.moa-home-nav :is(a,summary):focus-visible{outline:2px solid #a7ebd4;outline-offset:3px}
.moa-home-nav .moa-mobile-nav{display:none}
@media(max-width:720px){
  header > nav.moa-home-nav{justify-content:flex-start}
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
</style>"""

ITEMS = (
    ("manufacturer-directory-link", "/manufacturers.html", "제조사별 자료실"),
    ("top-ghs-label-link", "/ghs-label.html", "GHS 경고표지"),
    ("top-msds-register-link", "/msds-register/", "MSDS 관리대장 만들기"),
)


def links(with_ids):
    return "".join(
        f'<a{f""" id="{element_id}" """ if with_ids else " "}class="moa-nav-link" href="{url}">{html.escape(label)}</a>'
        for element_id, url, label in ITEMS
    )


def updated(page):
    if 'id="moa-home-navigation-v1"' in page:
        return page
    pattern = re.compile(
        r'<nav aria-label="상단 메뉴">(<a class="brand"[^>]*>.*?</a>)'
        r'<div class="moa-header-tools">.*?</div></nav>', re.S
    )
    matches = list(pattern.finditer(page))
    if len(matches) != 1 or page.count('</head>') != 1:
        raise ValueError("홈 상단 메뉴의 구조를 확인해 주세요.")
    match = matches[0]
    menu = (
        '<nav class="moa-home-nav" aria-label="상단 메뉴">' + match[1]
        + '<div class="moa-desktop-nav">' + links(True) + '</div>'
        + '<details class="moa-mobile-nav"><summary aria-label="상단 메뉴">'
        + '<span class="moa-menu-icon" aria-hidden="true"></span></summary>'
        + '<div class="moa-menu-panel">' + links(False) + '</div></details></nav>'
    )
    page = page[:match.start()] + menu + page[match.end():]
    return page.replace('</head>', STYLE + '\n</head>', 1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("site", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    path = args.site.resolve() / "index.html"
    original = path.read_bytes()
    try:
        result = updated(original.decode("utf-8")).encode("utf-8")
    except ValueError as error:
        parser.error(str(error))
    if result == original:
        print("Already applied.")
        return
    if not args.apply:
        print("To update: index.html")
        return
    backup = Path(tempfile.mkdtemp(prefix="msdsmoa-home-nav-", dir=args.site.resolve().parent))
    shutil.copy2(path, backup / path.name)
    descriptor, filename = tempfile.mkstemp(prefix=".home-nav-", dir=path.parent)
    staged = Path(filename)
    try:
        with os.fdopen(descriptor, "wb") as file:
            file.write(result)
        shutil.copystat(path, staged)
        if os.geteuid() == 0:
            stat = path.stat()
            os.chown(staged, stat.st_uid, stat.st_gid)
        if path.read_bytes() != original:
            parser.error("홈 파일이 설치 중 변경됐습니다.")
        os.replace(staged, path)
    finally:
        staged.unlink(missing_ok=True)
    print(f"APPLIED index.html. Backup: {backup}")


if __name__ == "__main__":
    main()
