"""Prepare a strict source-only release; never upload empirical evidence."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from yelplens.common import ROOT, filehash, read_json, write_json


def candidates():
    paths = set((ROOT / 'src/yelplens/phase3').glob('*.py'))
    paths.update((ROOT / 'scripts').glob('phase3_*.py'))
    paths.add(ROOT / 'scripts/bootstrap_phase3.py')
    paths.update((ROOT / 'configs').glob('phase3*.yaml'))
    paths.update((ROOT / 'tests').glob('test_phase3*.py'))
    paths.update((ROOT / 'docs').glob('*PHASE3*.md'))
    paths.update((ROOT / 'docs').glob('PHASE3*.md'))
    paths.update(ROOT / p for p in ['README.md', '.gitignore', 'requirements-phase3.in', 'requirements-phase3-runtime.lock'])
    return sorted(paths)


def scan():
    """Use a positive allowlist plus content scans, not a data-directory denylist."""
    rows, entries = [], []
    patterns = [r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----', r'\bAKIA[A-Z0-9]{16}\b', r'\bgh[pousr]_[A-Za-z0-9]{24,}\b', r'\bgithub_pat_[A-Za-z0-9_]{30,}\b', r'\bhf_[A-Za-z0-9]{25,}\b']
    for path in candidates():
        relative = path.relative_to(ROOT).as_posix()
        if not path.is_file() or path.stat().st_size > 300000:
            raise RuntimeError('Unexpected source artifact or size: ' + relative)
        if any(part in ['data', 'models', 'portfolio', 'runs', 'local', 'research'] for part in path.relative_to(ROOT).parts):
            raise RuntimeError('Restricted artifact entered source release: ' + relative)
        raw = path.read_bytes()
        content = raw.decode('utf-8-sig')
        if any(re.search(pattern, content) for pattern in patterns):
            raise RuntimeError('Potential credential in ' + relative)
        if path.name == 'requirements-phase3-runtime.lock' and ('-e ' in content or ' @ file:' in content):
            raise RuntimeError('Environment lock contains a machine-local package reference')
        # The connector uploads exact UTF-8 content; record the corresponding Git blob.
        encoded = content.encode('utf-8')
        blob = hashlib.sha1(b'blob ' + str(len(encoded)).encode() + b'\0' + encoded).hexdigest()
        rows.append({'path': relative, 'bytes': len(encoded), 'sha256': hashlib.sha256(encoded).hexdigest(), 'git_blob_sha': blob})
        entries.append({'path': relative, 'mode': '100644', 'type': 'blob', 'content': content})
    record = {'status': 'passed_source_allowlist_and_credential_scan', 'files': rows, 'distribution': 'Only source, software tests, prospective settings, environment reconstruction and methodology documentation. No new empirical output, weights, embeddings, predictions, review text, identifiers or raw/processed data.', 'limitations': 'Pattern matching is not a universal proof of absent secrets; every listed file also requires inspection. Earlier portfolio entries are retained for rights-scope review, not cleared by this scan.'}
    write_json(ROOT / 'technical_handoff/local/phase3/SOURCE_RELEASE_SCAN.json', record)
    return record, entries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export', action='store_true')
    parser.add_argument('--scan-only', action='store_true')
    args = parser.parse_args()
    if not args.scan_only:
        required = ['research/results/phase3/final_independent_verification.json', 'runs/phase3/browser_validation.json', 'runs/phase3/notebook_execution.json', 'runs/phase3/clean_install.json']
        for name in required:
            if read_json(ROOT / name).get('status') != 'passed':
                raise RuntimeError('Release gate not passed: ' + name)
    record, entries = scan()
    if args.export:
        sys.stdout.reconfigure(encoding='utf-8')
        print(json.dumps({'manifest': record, 'tree_elements': entries}, ensure_ascii=True))
    else:
        print('Reviewed source candidates:', len(entries), '; no empirical evidence included')


if __name__ == '__main__':
    main()
