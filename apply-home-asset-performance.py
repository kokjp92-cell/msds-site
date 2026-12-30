import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import tempfile

FILES = ('document-actions-v56.js', 'msds-readability-v1.js', 'favicon.svg')
GTAG = re.compile(r'<script async src="(https://www\.googletagmanager\.com/gtag/js\?id=G-[A-Z0-9]+)"></script>')
MARK = 'moa-idle-analytics-v1'
LOADER = '''<script id="moa-idle-analytics-v1">
(() => {
  let started = false;
  const start = () => {
    if (started) return;
    started = true;
    const script = document.createElement('script');
    script.async = true;
    script.src = 'ANALYTICS_URL';
    document.head.appendChild(script);
  };
  const schedule = () => {
    if ('requestIdleCallback' in window) requestIdleCallback(start, {timeout: 1500});
    else setTimeout(start, 250);
  };
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', schedule, {once: true});
  } else {
    schedule();
  }
})();
</script>'''

def rewrite(source, files):
    for name, asset in files.items():
        stem, suffix = name.rsplit('.', 1)
        pattern = (r'((?:src|href)=")(?:\./|/)?(?:assets/' + re.escape(stem) +
                   r'-[0-9a-f]{16}\.' + suffix + '|' + re.escape(name) +
                   r'(?:\?[^"]*)?)(")')
        source, count = re.subn(pattern, lambda m: m[1] + '/' + asset + m[2], source)
        if not count:
            raise ValueError(f'Expected home reference not found: {name}')
    if MARK not in source:
        tags = list(GTAG.finditer(source))
        if len(tags) != 1 or "window.dataLayer = window.dataLayer || [];" not in source:
            raise ValueError('Unexpected home analytics setup.')
        tag = tags[0]
        source = source[:tag.start()] + LOADER.replace('ANALYTICS_URL', tag[1]) + source[tag.end():]
    elif GTAG.search(source):
        raise ValueError('Duplicate analytics loaders.')
    return source

def publish(path, data, template=None):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
        staged = Path(file.name)
        try:
            file.write(data)
            file.close()
            if template:
                shutil.copystat(template, staged)
                if os.geteuid() == 0:
                    metadata = template.stat()
                    os.chown(staged, metadata.st_uid, metadata.st_gid)
            else:
                staged.chmod(0o644)
            staged.replace(path)
        finally:
            staged.unlink(missing_ok=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('site', type=Path)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    root = args.site.resolve()
    if not (root/'assets').is_dir() or not (root/'assets').resolve().is_relative_to(root):
        raise ValueError('Expected the existing site assets directory.')
    home = root/'index.html'
    old = home.read_bytes()
    contents, names = {}, {}
    for name in FILES:
        raw = (root/name).read_bytes()
        stem, ext = name.rsplit('.',1)
        target = f'assets/{stem}-{hashlib.sha256(raw).hexdigest()[:16]}.{ext}'
        path = root/target
        if path.exists() and (path.is_symlink() or path.read_bytes()!=raw):
            raise ValueError(f'Conflicting existing asset: {target}')
        if not path.exists():
            contents[path] = raw
        names[name] = target
        print(f'Asset: /{target}')
    new = rewrite(old.decode('utf-8'), names).encode('utf-8')
    print(f'Home files to update: {int(new != old)}. New assets: {len(contents)}.')
    if not args.apply or not (new != old or contents):
        return
    backup = Path(tempfile.mkdtemp(prefix='msdsmoa-home-asset-performance-',dir=root.parent))
    shutil.copy2(home,backup/home.name)
    created = []
    try:
        for path, raw in contents.items():
            if path.exists():
                if path.is_symlink() or path.read_bytes() != raw:
                    raise RuntimeError(f'Asset changed during deployment: {path.name}')
                continue
            publish(path,raw)
            created.append(path)
        if home.read_bytes() != old:
            raise RuntimeError('Home changed during deployment.')
        if new != old:
            publish(home,new,home)
    except BaseException:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        raise
    print(f'APPLIED. Backup: {backup}')

if __name__ == '__main__':
    main()
