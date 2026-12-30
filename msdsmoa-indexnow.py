#!/usr/bin/env python3
"""Track changes to public MSDS Moa pages and notify IndexNow after deployment."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import re
import secrets
from tempfile import NamedTemporaryFile
from urllib.parse import unquote, urlsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

HOST = 'msdsmoa.com'
BASE = f'https://{HOST}'
ENDPOINT = 'https://api.indexnow.org/indexnow'
BATCH_SIZE = 1000


def local_path(root, url):
    address = urlsplit(url)
    if (address.scheme != 'https' or address.netloc != HOST
            or address.query or address.fragment):
        return None
    path = unquote(address.path).lstrip('/')
    if not path or path.endswith('/'):
        path += 'index.html'
    result = root / path
    if '..' in Path(path).parts or not result.resolve().is_relative_to(root):
        raise ValueError(f'Unsafe sitemap path: {url}')
    return result


def snapshot(root):
    pending = [root / 'sitemap.xml']
    read = set()
    urls = set()
    while pending:
        sitemap = pending.pop()
        if sitemap in read:
            continue
        read.add(sitemap)
        tree = ET.parse(sitemap).getroot()
        kind = tree.tag.rsplit('}', 1)[-1]
        if kind not in {'sitemapindex', 'urlset'}:
            raise ValueError(f'Unrecognized sitemap: {sitemap}')
        node = 'sitemap' if kind == 'sitemapindex' else 'url'
        for field in tree.findall(f'{{*}}{node}/{{*}}loc'):
            url = (field.text or '').strip()
            path = local_path(root, url)
            if not path:
                continue
            if kind == 'sitemapindex':
                pending.append(path)
            elif path.suffix == '.html':
                urls.add(url)
    if not urls:
        raise ValueError('No HTML URLs found in sitemap.')
    digests = {}
    for url in sorted(urls):
        page = local_path(root, url)
        if not page.is_file():
            continue
        data = page.read_bytes()
        digests[url] = hashlib.sha256(data).hexdigest()
    if not digests:
        raise ValueError('No sitemap pages matched server files.')
    return digests


def save(path, data, mode=None):
    with NamedTemporaryFile(dir=path.parent, delete=False) as file:
        temp = Path(file.name)
        try:
            file.write(data)
            file.close()
            if mode is not None:
                temp.chmod(mode)
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)


def save_state(path, key, pages):
    save(path, json.dumps({'key': key, 'pages': pages}, sort_keys=True).encode())


def submit(key, urls):
    request = Request(ENDPOINT, method='POST',
                      headers={'Content-Type': 'application/json; charset=utf-8'},
                      data=json.dumps({'host': HOST, 'key': key,
                                       'keyLocation': f'{BASE}/{key}.txt',
                                       'urlList': urls}).encode())
    with urlopen(request, timeout=25) as response:
        if response.status not in {200, 202}:
            raise RuntimeError(f'Unexpected IndexNow status: {response.status}')
        return response.status


def run(root, store, command):
    state_path = store / 'state.json'
    if command == 'init':
        if state_path.exists():
            raise ValueError('IndexNow baseline already exists.')
        pages = snapshot(root)
        key = secrets.token_hex(16)
        save(root / f'{key}.txt', key.encode(), mode=0o644)
        save_state(state_path, key, pages)
        print(f'Baseline saved: {len(pages):,} URLs. No URLs submitted.')
        print(f'Key URL: {BASE}/{key}.txt')
        return
    state = json.loads(state_path.read_text(encoding='utf-8'))
    key, old = state['key'], state['pages']
    if not re.fullmatch(r'[a-f0-9]{32}', key):
        raise ValueError('Invalid IndexNow key in state.')
    current = snapshot(root)
    changed = sorted(url for url, digest in current.items() if old.get(url) != digest)
    removed = sorted(url for url in old.keys() - current.keys()
                     if not local_path(root, url).is_file())
    print(f'Added or updated: {len(changed):,}. Removed: {len(removed):,}.')
    if command == 'preview':
        for url in (changed + removed)[:20]:
            print(url)
        return
    with urlopen(f'{BASE}/{key}.txt', timeout=15) as response:
        if response.read(128).strip() != key.encode():
            raise ValueError('Public IndexNow key file does not match.')
    queued = changed + removed
    for start in range(0, len(queued), BATCH_SIZE):
        batch = queued[start:start + BATCH_SIZE]
        status = submit(key, batch)
        for url in batch:
            if url in current:
                old[url] = current[url]
            else:
                del old[url]
        save_state(state_path, key, old)
        print(f'IndexNow HTTP {status}: {len(batch):,} URLs received.')
    save_state(state_path, key, current)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['init', 'preview', 'notify'])
    parser.add_argument('--root', type=Path, default=Path('/var/www/msdsmoa'))
    parser.add_argument('--state-dir', type=Path, default=Path('/var/lib/msdsmoa-indexnow'))
    args = parser.parse_args()
    root, store = args.root.resolve(), args.state_dir.resolve()
    if store.is_relative_to(root):
        parser.error('The state directory must be outside the public site root.')
    if args.command == 'init':
        store.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        with (store / 'lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            run(root, store, args.command)
    except (OSError, ValueError, ET.ParseError, RuntimeError) as error:
        parser.exit(1, f'IndexNow: {error}\n')


if __name__ == '__main__':
    main()
