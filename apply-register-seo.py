import argparse
import os
import re
from pathlib import Path
import shutil
import tempfile

DESCRIPTION = '<meta name="description" content="MSDS PDF를 여러 개 첨부해 제품명, 성분, CAS 번호와 법적 정보를 정리하세요. 원문 근거를 검토한 뒤 관리대장을 엑셀이나 CSV로 내려받을 수 있습니다.">'
CANONICAL = '<link rel="canonical" href="https://msdsmoa.com/msds-register/">'

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("register_dir", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    path = args.register_dir.resolve() / "index.html"
    original = path.read_bytes()
    page = original.decode("utf-8")
    if page.count("</head>") != 1 or 'id="export-csv"' not in page:
        parser.error("Could not locate the register page head.")
    head = page.split("</head>", 1)[0]
    additions = []
    if not re.search(r"""<meta\s[^>]*\bname=["']description["']""", head, re.I):
        additions.append(DESCRIPTION)
    if not re.search(r"""<link\s[^>]*\brel=["']canonical["']""", head, re.I):
        additions.append(CANONICAL)
    if not additions:
        print("Already applied.")
        return
    result = page.replace("</head>", "\n".join(additions) + "\n</head>", 1).encode("utf-8")
    if not args.apply:
        print("To update: index.html")
        return
    backup = Path(tempfile.mkdtemp(prefix="msdsmoa-register-seo-", dir=path.parent.parent.parent))
    shutil.copy2(path, backup / path.name)
    descriptor, filename = tempfile.mkstemp(prefix=".register-help-", dir=path.parent)
    staged = Path(filename)
    try:
        with os.fdopen(descriptor, "wb") as file:
            file.write(result)
        shutil.copystat(path, staged)
        if os.geteuid() == 0:
            stat = path.stat()
            os.chown(staged, stat.st_uid, stat.st_gid)
        if path.read_bytes() != original:
            parser.error("Register page changed during installation.")
        os.replace(staged, path)
    finally:
        staged.unlink(missing_ok=True)
    print(f"APPLIED index.html. Backup: {backup}")


if __name__ == "__main__":
    main()
