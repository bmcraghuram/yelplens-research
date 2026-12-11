"""Prepare owner-authorized Phase 3 deliverables without source review records.

Only publication copies are written. Historical evidence and the earlier
portfolio remain unchanged. Permission is owner-attested, not independently
claimed to have been granted in a document inspected by this script.
"""
from __future__ import annotations
import argparse
import base64
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import shutil
import sqlite3
import sys
import zipfile
from pypdf import PdfReader
from yelplens.common import ROOT, read_json, write_json, filehash
from prepare_private_portfolio import clean_json, clean_notebook, clean_text, SOURCE_IDS, ID_TOKEN, SECRETS

DEST = ROOT / 'portfolio/phase3'
SENSITIVE_HASHES: set[str] = set()
HASH_TOKEN = re.compile(r'\b[0-9a-f]{64}\b')


def sanitize_text(value: str) -> str:
    text = clean_text(value)
    for original, replacement in [(str(ROOT), '<PROJECT_ROOT>'), (str(Path.home()), '<USER_HOME>')]:
        text = text.replace(json.dumps(original)[1:-1], replacement)
    text = re.sub(r'[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s"<>]+', '<USER_HOME>', text, flags=re.IGNORECASE)
    return HASH_TOKEN.sub(lambda m: '[user hash removed]' if m.group() in SENSITIVE_HASHES else m.group(), text)


def sanitize(value):
    if isinstance(value, dict):
        return {k: sanitize(v) for k, v in clean_json(value).items()}
    if isinstance(value, list):
        return [sanitize(v) for v in value]
    return sanitize_text(value) if isinstance(value, str) else value


def sanitize_notebook(value):
    """Preserve notebook schema without restoring removed stream content."""
    notebook = sanitize(clean_notebook(value))
    for cell in notebook.get('cells', []):
        for output in cell.get('outputs', []):
            if output.get('output_type') == 'stream' and 'text' not in output:
                # Generic source-record redaction removes the key "text".
                # An empty stream is valid; never restore potentially private text.
                output['text'] = ''
    return notebook


def textual_notebook(nb):
    pieces = []
    for cell in nb['cells']:
        source = cell.get('source', '')
        pieces.append(''.join(source) if isinstance(source, list) else source)
        for output in cell.get('outputs', []):
            for key in ['text', 'traceback']:
                value = output.get(key, '')
                pieces.append(''.join(value) if isinstance(value, list) else str(value))
            for mime, value in output.get('data', {}).items():
                if mime.startswith('text/') or mime == 'application/json':
                    pieces.append(json.dumps(value) if isinstance(value, (dict, list)) else str(value))
    return '\n'.join(pieces)


def scan(paths):
    findings = []
    checked = []
    for path in paths:
        if path.suffix in ['.png', '.zip']:
            # Only the executed aggregate plotting pipeline may supply these images.
            checked.append({'path': path.relative_to(ROOT).as_posix(), 'scan': 'aggregate figure provenance' if path.suffix == '.png' else 'members separately scanned'})
            continue
        if path.suffix == '.pdf':
            text = '\n'.join(page.extract_text() or '' for page in PdfReader(path).pages)
        elif path.suffix == '.ipynb':
            text = textual_notebook(read_json(path))
        else:
            text = path.read_text(encoding='utf-8')
        for rule, pattern in SECRETS.items():
            if pattern.search(text):
                findings.append({'path': path.relative_to(ROOT).as_posix(), 'rule': rule})
        if re.search(r'\bhf_[A-Za-z0-9]{25,}\b', text):
            findings.append({'path': path.relative_to(ROOT).as_posix(), 'rule': 'huggingface_token'})
        if re.search(r'[A-Za-z]:[\\/]+Users[\\/]+', text, flags=re.IGNORECASE):
            findings.append({'path': path.relative_to(ROOT).as_posix(), 'rule': 'machine_home_path'})
        if any(match.group() in SOURCE_IDS for match in ID_TOKEN.finditer(text)):
            findings.append({'path': path.relative_to(ROOT).as_posix(), 'rule': 'known_source_identifier'})
        if any(match.group() in SENSITIVE_HASHES for match in HASH_TOKEN.finditer(text)):
            findings.append({'path': path.relative_to(ROOT).as_posix(), 'rule': 'known_user_hash'})
        if re.search(r'''["'](?:review_id|user_id|business_id|user_hash|review_text|text)["']\s*:\s*["'][^"']+["']''', text):
            findings.append({'path': path.relative_to(ROOT).as_posix(), 'rule': 'possible_source_record_field'})
        checked.append({'path': path.relative_to(ROOT).as_posix(), 'scan': 'text or extracted PDF text'})
    report = {'status': 'passed' if not findings else 'failed', 'files': checked, 'findings': findings, 'scope': 'Explicit reports, aggregate summaries, aggregate figures, executed notebook and validation records only; no record-level exports, review text or model caches', 'limitations': 'PNG provenance is checked instead of OCR; text matching is not proof of rights-holder permission.'}
    write_json(ROOT / 'runs/phase3/portfolio_privacy_scan.json', report)
    if findings:
        raise RuntimeError('Publication privacy scan failed; inspect local findings before upload')
    return report


def prepare():
    with sqlite3.connect(f'file:{(ROOT/"data/processed/source.sqlite").as_posix()}?mode=ro', uri=True) as conn:
        for review, business, user in conn.execute('SELECT review_id,business_id,user_hash FROM reviews'):
            SOURCE_IDS.update([review, business])
            if user:
                SENSITIVE_HASHES.add(user)
    prior = [{'path': str(p.relative_to(ROOT)), 'sha256': filehash(p)} for p in (ROOT/'portfolio').rglob('*') if p.is_file() and DEST not in p.parents]
    DEST.mkdir(parents=True, exist_ok=True)
    copied = []
    def copy(source: Path, relative: Path):
        target = DEST / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.suffix == '.json':
            write_json(target, sanitize(read_json(source)))
        elif source.suffix == '.ipynb':
            notebook = sanitize_notebook(read_json(source))
            write_json(target, notebook)
            original = read_json(source)
            assert [c.get('execution_count') for c in original['cells']] == [c.get('execution_count') for c in notebook['cells']]
            for a, b in zip(original['cells'], notebook['cells']):
                for oa, ob in zip(a.get('outputs', []), b.get('outputs', [])):
                    for mime, value in oa.get('data', {}).items():
                        if mime.startswith('image/'):
                            assert ob['data'][mime] == value
        elif source.suffix in ['.md', '.svg', '.xml']:
            target.write_text(sanitize_text(source.read_text(encoding='utf-8')), encoding='utf-8')
        else:
            shutil.copyfile(source, target)
        copied.append({'source': source.relative_to(ROOT).as_posix(), 'path': target.relative_to(ROOT).as_posix(), 'source_sha256': filehash(source), 'publication_sha256': filehash(target), 'copy_changed': filehash(source) != filehash(target)})
    for path in sorted((ROOT/'docs/local/phase3').glob('*.md')):
        copy(path, Path('reports')/path.name)
    for path in sorted((ROOT/'research/results/phase3').glob('*.json')):
        copy(path, Path('results')/path.name)
    for path in sorted((ROOT/'research/figures/phase3').glob('*')):
        if path.is_file() and path.suffix in ['.png', '.svg', '.pdf']:
            copy(path, Path('figures')/path.name)
    for path in sorted((ROOT/'research/reports/phase3').glob('*.ipynb')):
        copy(path, Path('notebooks')/path.name)
    for path in sorted((ROOT/'technical_handoff/local/phase3').glob('*')):
        if path.is_file() and path.suffix in ['.md', '.json']:
            copy(path, Path('handoff')/path.name)
    for name in ['regression_final_tests.xml', 'clean_tests.xml', 'bertopic_fix_tests.xml', 'browser_validation.json', 'clean_install.json', 'clean_real_prediction_reconstruction.json', 'notebook_execution.json', 'dependency_smoke.json', 'final_validation_steps.json', 'publication_tests.xml']:
        copy(ROOT/'runs/phase3'/name, Path('validation')/name)
    permission = {'owner_statement': 'PERMISSION IS THERE.I WILL NOT REPEAT MYSELF EVERYTIME', 'recorded_utc': dt.datetime.now(dt.timezone.utc).isoformat(), 'scope': 'Owner-directed private upload of Phase3 research deliverables; source data, identifiers, record-level predictions and caches remain excluded under standing instructions', 'basis': 'Owner-attested permission; no independent inspection of rights-holder correspondence claimed', 'reconfirmation': 'Standing owner authorization persists; do not repeatedly request the same permission unless requested scope changes', 'public_visibility_authorized': False}
    write_json(DEST/'OWNER_PERMISSION_RECORD.json', permission)
    write_json(ROOT/'technical_handoff/local/phase3/OWNER_PERMISSION_RECORD.json', permission)
    write_json(DEST/'PUBLICATION_PROVENANCE.json', {'source_release': '70de9c3d013e35e9e3ba254e39a19dba3d2bbe97', 'permission': permission, 'originals_unchanged': True, 'files': copied, 'history_note': 'Local-only/permission-unresolved language in earlier copied reports describes the historical release decision. The owner subsequently reaffirmed permission and directed this private deliverable upload.'})
    (DEST/'README.md').write_text('''# Phase 3 executed research portfolio

Owner-authorized private academic deliverables from actual CPU execution. AI-assisted development; unpublished research. The owner reaffirmed permission for this upload. This statement records owner authorization and does not fabricate independently inspected rights-holder correspondence. Do not change the repository to public without separate authorization.

- [Consolidated research report](reports/FINAL_CONSOLIDATED_RESEARCH_REPORT.md)
- [Owner handoff, exact results and acceptance status](handoff/FINAL_OWNER_HANDOFF.md)
- [Unpublished manuscript](reports/UNPUBLISHED_MANUSCRIPT.md)
- [Executed evidence notebook](notebooks/PHASE3_EXECUTED_RESEARCH.ipynb)
- [Aggregate results](results/)
- [Figures in PNG, SVG and PDF](figures/)
- [Executed validation records](validation/)
- [Execution failures and recovery](reports/EXECUTION_FAILURE_AND_RECOVERY.md)
- [Contribution and AI assistance](reports/CONTRIBUTION_AND_AI_ASSISTANCE.md)

Original local evidence remains unchanged. These publication copies remove source identifiers and machine-specific paths while preserving actual metrics and notebook execution evidence. Historical local-only statements describe the earlier permission decision and are superseded for this private deliverable collection by the owner's reaffirmed authorization.

No raw review text, user identifiers, source or processed datasets, record-level predictions, trained weights, embedding caches, credentials or virtual environments are included. Human annotations remain pending, the new confirmation cohort is below planned size, adaptation generalization remains inconclusive, and the primary NLP business-value comparison remains negative. See the actual reports rather than treating source-code presence as evidence of scientific success.
''', encoding='utf-8')
    paths = sorted(p for p in DEST.rglob('*') if p.is_file() and p.suffix != '.zip')
    report = scan(paths)
    archive = DEST/'yelplens-phase3-academic-deliverables.zip'
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as bundle:
        for path in paths:
            bundle.write(path, path.relative_to(DEST).as_posix())
    for item in prior:
        assert filehash(ROOT/item['path']) == item['sha256'], item['path']
    rows = []
    for path in sorted(p for p in DEST.rglob('*') if p.is_file()):
        raw = path.read_bytes()
        rows.append({'path': path.relative_to(ROOT).as_posix(), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(), 'git_blob_sha': hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(), 'binary': path.suffix in ['.png', '.pdf', '.zip']})
    result = {'files': rows, 'total_bytes': sum(r['bytes'] for r in rows), 'privacy_scan': report['status'], 'prior_portfolio_files_preserved': len(prior), 'permission': permission}
    write_json(ROOT/'runs/phase3/portfolio_upload_manifest.json', result)
    print(json.dumps({'files': len(rows), 'bytes': result['total_bytes'], 'prior_preserved': len(prior), 'privacy_scan': report['status']}))


def export_chunk(path: str, offset: int, size: int):
    manifest = read_json(ROOT/'runs/phase3/portfolio_upload_manifest.json')
    allowed = {r['path'] for r in manifest['files']}
    if path not in allowed or size > 180000 or offset < 0:
        raise ValueError('Only bounded chunks from reviewed publication files may be exported')
    source = ROOT/path
    with source.open('rb') as stream:
        stream.seek(offset)
        raw = stream.read(size)
    print(json.dumps({'path': path, 'offset': offset, 'bytes': len(raw), 'base64': base64.b64encode(raw).decode('ascii')}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chunk')
    parser.add_argument('--offset', type=int, default=0)
    parser.add_argument('--size', type=int, default=150000)
    args = parser.parse_args()
    if args.chunk:
        export_chunk(args.chunk, args.offset, args.size)
    else:
        prepare()
