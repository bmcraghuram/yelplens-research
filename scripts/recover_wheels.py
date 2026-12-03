"""Recover locally cached wheel downloads without network or system changes."""
from pathlib import Path
import zipfile
import shutil
import json

dest = Path('.wheelhouse')
dest.mkdir(exist_ok=True)
found = []
for p in (Path.home() / 'AppData/Local/pip/Cache').rglob('*'):
    if not p.is_file() or p.suffix not in ('.body', '.whl'):
        continue
    try:
        with zipfile.ZipFile(p) as z:
            names = z.namelist()
            meta = next(n for n in names if n.endswith('.dist-info/WHEEL'))
            base = meta.split('/')[0].removesuffix('.dist-info')
            tags = [v.split(': ', 1)[1] for v in z.read(meta).decode().splitlines() if v.startswith('Tag: ')]
            tag = next((t for t in tags if t.startswith('py3-')), tags[0])
            if not ('none-any' in tag or ('cp314' in tag and 'win_amd64' in tag) or ('abi3' in tag and 'win_amd64' in tag)):
                continue
            target = dest / f'{base}-{tag}.whl'
            if not target.exists():
                shutil.copyfile(p, target)
            found.append(target.name)
    except (zipfile.BadZipFile, StopIteration, OSError):
        pass
Path('runs').mkdir(exist_ok=True)
Path('runs/recovered_wheels.json').write_text(json.dumps(sorted(set(found)), indent=2))
print('\n'.join(sorted(set(found))))
