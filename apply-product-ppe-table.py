import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

parser = argparse.ArgumentParser()
parser.add_argument("site", type=Path)
parser.add_argument("--apply", action="store_true")
args = parser.parse_args()
root = args.site.resolve()
pages = sorted((root / "products").glob("*.html"))
if not pages:
    parser.error("No product detail pages found.")

scripts = ("msds-detail-unified-v2.js", "msds-archive-detail-layout-v1.js")
asset = re.compile(r'(\bsrc=["\']/(?:' + '|'.join(map(re.escape, scripts)) + r')(?=[?\x22\x27])[^"\']*)(["\'])')
section = re.compile(r'(<(details|section|div)\b[^>]*class=["\'][^"\']*\bppe-selection\b[^"\']*["\'][^>]*>)(.*?)(</\2>)', re.S)
listing = re.compile(r'<ul\s*>(.*?)</ul>', re.S)
item = re.compile(r'<li>\s*<strong>(.*?)</strong>\s*(?:—|–|-)\s*(.*?)</li>', re.S)
labels = ["손", "눈·얼굴", "호흡기", "신체·발"]
template = re.compile(r'(?m)(^  const templates = )(\{.*\})(;)$')
cache = "ppe-table=v1"
cell = 'border:1px solid #cedbd9;padding:.55em .7em;vertical-align:top;text-align:left'
head = cell + ';background:#eaf3f0'

def table_for(body):
    if re.search(r'<table\b', body, re.I):
        return body
    def convert(match):
        pairs = item.findall(match[1])
        if [key for key, _ in pairs] != labels or item.sub('', match[1]).strip():
            return match[0]
        rows = ''.join(f'<tr><th scope="row" style="{head};white-space:nowrap">{key}</th>'
                       f'<td style="{cell}">{check}</td></tr>' for key, check in pairs)
        return ('<table class="ppe-check-table" style="width:100%;border-collapse:collapse;margin:1em 0;overflow-wrap:anywhere">'
                f'<thead><tr><th scope="col" style="{head}">보호 부위</th>'
                f'<th scope="col" style="{head}">확인할 내용</th></tr></thead><tbody>{rows}</tbody></table>')
    return listing.sub(convert, body)

def cache_asset(match):
    path, quote = match.groups()
    if cache in path:
        return match[0]
    return path + ('&amp;' if '?' in path else '?') + cache + quote

def publish(path, data):
    fd, name = tempfile.mkstemp(dir=path.parent)
    staged = Path(name)
    try:
        with os.fdopen(fd, 'wb') as file:
            file.write(data)
        shutil.copystat(path, staged)
        if os.geteuid() == 0:
            old = path.stat()
            os.chown(staged, old.st_uid, old.st_gid)
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)

def transform_script(path, old):
    match = template.search(old)
    if not match:
        parser.error(f"Unrecognized shared product template: {path.name}")
    values = json.loads(match[2])
    block = values.get('ppe-selection')
    if not block:
        parser.error(f"Missing PPE template: {path.name}")
    updated = table_for(block)
    if '<table' not in updated:
        parser.error(f"Unrecognized PPE template content: {path.name}")
    if updated == block:
        return old
    values['ppe-selection'] = updated
    return old[:match.start(2)] + json.dumps(values, ensure_ascii=False, separators=(',', ':')) + old[match.end(2):]

def transform_page(old):
    updated = section.sub(lambda m: m[1] + table_for(m[3]) + m[4], old)
    # A static table takes precedence over the shared template and needs no cache change.
    if not any('<table' in m[3] for m in section.finditer(updated)):
        updated = asset.sub(cache_asset, updated)
    return updated

changes = []
for name in scripts:
    path = root / name
    if not path.is_file():
        parser.error(f"Missing shared detail script: {name}")
    old = path.read_bytes()
    new = transform_script(path, old.decode()).encode()
    if old != new:
        changes.append((path, hashlib.sha256(old).digest()))
static = shared = existing = 0
other = []
for path in pages:
    old = path.read_bytes()
    source = old.decode()
    new = transform_page(source)
    blocks = list(section.finditer(new))
    has_table = any('<table' in m[3] for m in blocks)
    if has_table:
        if 'ppe-check-table' in new and new != source:
            static += 1
        else:
            existing += 1
    elif asset.search(new) and not blocks:
        shared += 1
    elif blocks:
        other.append(path.name)
    if new != source:
        changes.append((path, hashlib.sha256(old).digest()))
print(f"Checked {len(pages):,} product pages. Static lists converted: {static:,}. Existing tables: {existing:,}. Shared layout: {shared:,}. Unrecognized PPE sections: {len(other):,}.")
if other:
    print("Review:", ", ".join(other[:20]))
print(f"Files to update: {len(changes):,}.")
if not args.apply or not changes:
    raise SystemExit(0)

backup = Path(tempfile.mkdtemp(prefix="msdsmoa-product-ppe-table-", dir=root.parent))
written = []
try:
    for path, digest in changes:
        old = path.read_bytes()
        if hashlib.sha256(old).digest() != digest:
            raise RuntimeError(f"Concurrent edit: {path.name}")
        new = (transform_script(path, old.decode()) if path.parent == root else transform_page(old.decode())).encode()
        saved = backup / path.relative_to(root)
        saved.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, saved)
        publish(path, new)
        written.append((path, saved))
except BaseException:
    for path, saved in reversed(written):
        publish(path, saved.read_bytes())
    raise
print(f"APPLIED {len(written):,} files. Backup: {backup}")
