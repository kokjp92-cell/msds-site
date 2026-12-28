import argparse
import os
from pathlib import Path
import shutil
import tempfile

ICON = "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA2NCA2NCI+PHJlY3Qgd2lkdGg9IjY0IiBoZWlnaHQ9IjY0IiByeD0iMTQiIGZpbGw9IiMxMDJjMzUiLz48cGF0aCBkPSJNMjAgMTBoMTRsMTIgMTJ2MjRhNSA1IDAgMCAxLTUgNUgyMGE1IDUgMCAwIDEtNS01VjE1YTUgNSAwIDAgMSA1LTVaIiBmaWxsPSIjZmZmIi8+PHBhdGggZD0iTTM0IDEwdjEyaDEyWiIgZmlsbD0iI2E5ZWRjZiIvPjxwYXRoIGQ9Ik0yMyAyN2gxME0yMyAzM2g2IiBzdHJva2U9IiMxMDJjMzUiIHN0cm9rZS13aWR0aD0iMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIi8+PGNpcmNsZSBjeD0iMzkiIGN5PSI0MCIgcj0iMTAiIGZpbGw9IiMxMDJjMzUiIHN0cm9rZT0iI2E5ZWRjZiIgc3Ryb2tlLXdpZHRoPSI0Ii8+PHBhdGggZD0ibTQ3IDQ4IDggOCIgc3Ryb2tlPSIjYTllZGNmIiBzdHJva2Utd2lkdGg9IjYiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIvPjwvc3ZnPg=="
OLD = '<img src="/favicon.svg" alt="" width="28" height="28">'
NEW = f'<img src="{ICON}" alt="" width="28" height="28">'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("site", type=Path)
    args = parser.parse_args()
    path = args.site.resolve() / "ghs-label.html"
    original = path.read_bytes()
    if NEW.encode() in original and OLD.encode() not in original:
        print("Already applied.")
        return
    if b'moa-shared-navigation-v2' not in original or original.count(OLD.encode()) != 1:
        parser.error("Expected the shared GHS navigation logo.")
    backup = Path(tempfile.mkdtemp(prefix="msdsmoa-ghs-logo-", dir=path.parent.parent))
    shutil.copy2(path, backup / path.name)
    descriptor, filename = tempfile.mkstemp(prefix=".ghs-logo-", dir=path.parent)
    staged = Path(filename)
    try:
        with os.fdopen(descriptor, "wb") as file:
            file.write(original.replace(OLD.encode(), NEW.encode(), 1))
        shutil.copystat(path, staged)
        if os.geteuid() == 0:
            stat = path.stat()
            os.chown(staged, stat.st_uid, stat.st_gid)
        if path.read_bytes() != original:
            parser.error("GHS page changed during installation.")
        os.replace(staged, path)
    finally:
        staged.unlink(missing_ok=True)
    print(f"APPLIED GHS logo. Backup: {backup}")


if __name__ == "__main__":
    main()
