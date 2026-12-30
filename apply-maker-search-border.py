import argparse
import os
from pathlib import Path
import shutil
import tempfile

MARK = 'maker-search-border-v1'
STYLE = """<style id="maker-search-border-v1">
#maker-finder-input {
  border: 1px solid #647e83;
  background: #fff;
}
#maker-finder-input:focus {
  border-color: #1a5559;
  outline: 2px solid #1a5559;
  outline-offset: 2px;
}
</style>
"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('site', type=Path)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    page = args.site.resolve() / 'manufacturers.html'
    original = page.read_bytes()
    text = original.decode('utf-8')
    if text.count('id="maker-finder-input"') != 1 or text.count('</head>') != 1:
        raise ValueError('Manufacturer search input or head did not match.')
    if f'id="{MARK}"' in text:
        print('Manufacturer search border already applied.')
        return
    if not args.apply:
        print('Preview: add border and focus style to the manufacturer search box.')
        return
    updated = text.replace('</head>', STYLE + '</head>', 1)
    with tempfile.NamedTemporaryFile(dir=page.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write(updated.encode('utf-8'))
            stream.close()
            shutil.copystat(page, temp)
            if os.geteuid() == 0:
                owner = page.stat()
                os.chown(temp, owner.st_uid, owner.st_gid)
            backup = Path(tempfile.mkdtemp(prefix='msdsmoa-maker-search-border-', dir=page.parent.parent))
            shutil.copy2(page, backup / page.name)
            if page.read_bytes() != original:
                raise RuntimeError('Manufacturer page changed during deployment.')
            temp.replace(page)
        finally:
            temp.unlink(missing_ok=True)
    print(f'APPLIED manufacturer search border. Backup: {backup}')

if __name__ == '__main__':
    main()
