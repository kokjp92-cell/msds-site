import argparse
from html import escape, unescape
import os
from pathlib import Path
import re
import shutil
import tempfile
from urllib.parse import urlsplit

PRODUCTS = {
    'b59d71c99ed0d578f76eef6c': '500-K-ISA 칼륨 전극용 이온 세기 조절액',
    'bda499b3a3ec46171b2907df': 'Y014 · 514-4 pH 4.01 표준액',
    'a13622c90d69898bd100151f': '514-7 pH 7.00 표준액',
    'f3b46610acb17eb901da839d': 'Y071L · 514-22 전도도 표준액',
    '7cce493a66842e0246fa8f0c': 'Y071H · 514-23 전도도 표준액',
}
HOME_MARK = 'moa-featured-horiba-v1'
RELATED_MARK = 'moa-related-horiba-v1'
SOURCE_MARK = 'moa-roth-source-v1'


def product_href(code):
    return f'/products/{code}.html'


def replace_one(text, pattern, transform):
    result, count = re.subn(pattern, transform, text, flags=re.S)
    if count != 1:
        raise ValueError(f'Expected one matching section, found {count}: {pattern}')
    return result


def update_home(text):
    if f'id="{HOME_MARK}"' in text:
        return text
    links = ''.join(
        f'<li><a class="moa-featured__link" href="{product_href(code)}">'
        f'<span class="moa-featured__name">{escape(name)}</span>'
        '<span class="moa-featured__kind">영문 PDF</span></a></li>'
        for code, name in list(PRODUCTS.items())[:3])
    group = (f'<div class="moa-featured__group" id="{HOME_MARK}">'
             '<h3>HORIBA 수질 분석 시약</h3><ul class="moa-featured__list">'
             + links + '</ul></div>')
    return replace_one(
        text, r'(<section class="moa-featured" aria-labelledby="moa-featured-home">.*?)(</div></section>)',
        lambda m: m[1] + group + m[2])


def update_related(text, current):
    if f'id="{RELATED_MARK}"' in text:
        return text
    links = ''.join(f'<li><a href="{product_href(code)}">{escape(name)}</a></li>'
                    for code, name in PRODUCTS.items() if code != current)
    section = (f'<section aria-labelledby="{RELATED_MARK}">'
               f'<h2 id="{RELATED_MARK}">관련 HORIBA 시약 MSDS</h2>'
               '<p>제품별 용도와 코드가 다릅니다. 용기 라벨과 일치하는 문서를 확인하세요.</p>'
               '<ul>' + links + '</ul><p><a href="/manufacturer-horiba.html">HORIBA 전체 자료실</a></p></section>')
    return replace_one(text, r'</main>', lambda m: section + m[0])


def update_roth(text):
    if f'id="{SOURCE_MARK}"' in text:
        return text
    note = (r'<p class="source-note">PDF가 열리지 않으면 <a href="([^"]+)" '
            r'target="_blank" rel="noopener noreferrer">공급사 자료 페이지</a>에서 제품코드로 SDS를 찾아보세요\.</p>')
    match = re.search(note, text)
    if not match:
        raise ValueError('Missing Carl Roth fallback link')
    target = unescape(match[1])
    parsed = urlsplit(target)
    if parsed.scheme != 'https' or parsed.hostname != 'www.carlroth.com' or '/p/' not in parsed.path:
        raise ValueError('Unexpected Carl Roth product page')
    button = (f'<a id="{SOURCE_MARK}" class="quality-action" href="{escape(target, quote=True)}" '
              'target="_blank" rel="noopener noreferrer">제조사 제품 페이지 ↗</a>')
    text = replace_one(text, note, lambda m:
                       '<p class="source-note">PDF 접속이 제한될 때는 제조사 제품 페이지에서 제품코드로 SDS를 확인하세요.</p>')
    return replace_one(text, r'<div class="msds-source-links">\s*<a\b[^>]*>.*?</a>',
                       lambda m: m[0] + button)



def atomic(path, data):
    info = path.stat()
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
        staged = Path(file.name)
        try:
            file.write(data)
            file.close()
            shutil.copystat(path, staged)
            if os.geteuid() == 0:
                os.chown(staged, info.st_uid, info.st_gid)
            staged.replace(path)
        finally:
            staged.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('site', type=Path)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    root = args.site.resolve()
    updates = {}

    def prepare(path, transform):
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            raise ValueError(f'Unexpected page path: {path}')
        old = path.read_bytes()
        new = transform(old.decode()).encode()
        if old != new:
            updates[path] = old, new

    horiba = (root/'manufacturer-horiba.html').read_text()
    for code in PRODUCTS:
        if f'href="{product_href(code)}"' not in horiba:
            raise ValueError(f'Product missing from HORIBA catalog: {code}')
        prepare(root / product_href(code).lstrip('/'), lambda text: update_related(text, code))
    roth = (root/'manufacturer-carl-roth.html').read_text()
    paths = sorted(set(re.findall(r'href="(/products/[a-f0-9]+\.html)"', roth)))
    if len(paths) != 6:
        raise ValueError(f'Expected six Carl Roth pages, found {len(paths)}')
    for path in paths:
        prepare(root/path.lstrip('/'), update_roth)
    prepare(root/'index.html', update_home)
    print(f'Checked home, {len(PRODUCTS)} HORIBA and {len(paths)} Carl Roth pages. To update: {len(updates)}.')
    if not args.apply or not updates:
        return
    backup = Path(tempfile.mkdtemp(prefix='msdsmoa-product-discovery-', dir=root.parent))
    done = []
    try:
        for path, (old,new) in updates.items():
            if path.read_bytes() != old:
                raise RuntimeError(f'Concurrent edit: {path}')
            saved = backup/path.relative_to(root)
            saved.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(path,saved)
            atomic(path,new)
            done.append((path,old))
    except BaseException:
        for path,old in reversed(done):
            atomic(path,old)
        raise
    print(f'APPLIED {len(done)} pages. Backup: {backup}')

if __name__ == '__main__':
    main()
