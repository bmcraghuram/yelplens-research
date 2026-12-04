"""Reconstruct an isolated Python 3.12 installation from existing local wheels."""
from __future__ import annotations
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile
from itertools import chain
from yelplens.common import ROOT, write_json, filehash


def recover():
    """Recover only interpreter-compatible wheels from pip's normal cache."""
    from packaging.tags import sys_tags
    compatible = {str(tag) for tag in sys_tags()}
    destination = ROOT / '.wheelhouse-phase3'
    destination.mkdir(exist_ok=True)
    paths = []
    caches = [ROOT / '.pip-cache-phase3', Path.home() / 'AppData/Local/pip/Cache']
    for source in chain.from_iterable(cache.rglob('*') for cache in caches if cache.exists()):
        if not source.is_file() or source.suffix not in ['.body', '.whl']:
            continue
        try:
            with zipfile.ZipFile(source) as archive:
                metadata = next(n for n in archive.namelist() if n.endswith('.dist-info/WHEEL'))
                base = metadata.split('/')[0].removesuffix('.dist-info')
                tags = [s[5:] for s in archive.read(metadata).decode().splitlines() if s.startswith('Tag: ')]
                tag = next((t for t in tags if t in compatible), None)
                if tag is None:
                    continue
                target = destination / (base + '-' + tag + '.whl')
                if not target.exists():
                    shutil.copyfile(source, target)
                paths.append(target.name)
        except (zipfile.BadZipFile, StopIteration, OSError):
            continue
    write_json(ROOT / 'runs/phase3/recovered_wheels.json', {'wheels': sorted(set(paths))})
    return destination


def main():
    if sys.version_info[:2] != (3, 12):
        raise RuntimeError('Use .venv-phase3/Scripts/python.exe for this reconstruction')
    wheelhouse = recover()
    raw = (ROOT / 'requirements-phase3.lock').read_text(encoding='utf-8-sig')
    lines = [line for line in raw.splitlines() if line.strip() and not line.startswith(('#', '-e ')) and ' @ file:' not in line]
    lock = ROOT / 'requirements-phase3-runtime.lock'
    lock.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    destination = Path(tempfile.mkdtemp(prefix='yelplens_phase3_clean_'))
    envroot = ROOT / '.cleanenv-phase3'
    env = os.environ.copy()
    env.update(PYTHONPATH='', OMP_NUM_THREADS='2', MKL_NUM_THREADS='2', OPENBLAS_NUM_THREADS='2', HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
    steps = []
    logpath = ROOT / 'runs/phase3/clean_install.log'
    with logpath.open('a', encoding='utf-8') as log:
        def run(command, cwd=destination):
            result = subprocess.run([str(x) for x in command], cwd=cwd, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=1800)
            steps.append({'command': [str(x) for x in command], 'returncode': result.returncode})
            if result.returncode:
                raise RuntimeError('Clean reconstruction failed; inspect ' + str(logpath))
        try:
            if not (envroot / 'Scripts/python.exe').exists():
                run([sys.executable, '-m', 'venv', envroot])
            python = envroot / 'Scripts/python.exe'
            run([python, '-m', 'pip', 'install', '--no-index', '--find-links', wheelhouse, '-r', lock])
            wheel = destination / 'wheel'
            wheel.mkdir(exist_ok=True)
            run([sys.executable, '-m', 'pip', 'wheel', '--no-index', '--no-deps', '--no-build-isolation', '--wheel-dir', wheel, ROOT], ROOT)
            package = next(wheel.glob('yelplens_research-*.whl'))
            run([python, '-m', 'pip', 'install', '--no-index', '--no-deps', '--force-reinstall', package])
            run([python, '-m', 'pip', 'check'])
            shutil.copytree(ROOT / 'tests', destination / 'tests', dirs_exist_ok=True)
            shutil.copytree(ROOT / 'configs', destination / 'configs', dirs_exist_ok=True)
            (destination / 'scripts').mkdir(exist_ok=True)
            for name in ['prepare_private_portfolio.py', 'prepare_phase3_portfolio.py', 'export_phase3_publication.py']:
                source = ROOT / 'scripts' / name
                if source.exists():
                    shutil.copyfile(source, destination / 'scripts' / name)
            run([python, '-m', 'pytest', 'tests', '-q', '--basetemp', destination / 'pytest_work', '--junitxml', ROOT / 'runs/phase3/clean_tests.xml'])
            code = "import yelplens,torch,numpy as np;from pathlib import Path;from yelplens.phase3.adaptation import Block;assert 'site-packages' in yelplens.__file__;x=torch.ones(1,2);assert float(x.sum())==2;print(yelplens.__file__)"
            run([python, '-c', code])
            write_json(ROOT / 'runs/phase3/clean_install.json', {'status': 'passed', 'steps': steps, 'wheel_sha256': filehash(package), 'temporary_root': str(destination), 'scope': 'New Python 3.12 environment, noneditable installation outside checkout, offline wheel reuse; not cross-platform testing'})
        except Exception as exc:
            write_json(ROOT / 'runs/phase3/clean_install.json', {'status': 'failed_or_blocked', 'steps': steps, 'error': str(exc), 'temporary_root': str(destination)})
            raise


if __name__ == '__main__':
    main()
