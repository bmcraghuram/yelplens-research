"""Assemble owner-authorized academic deliverables without source review records.

Original evidence is never modified. Publication copies retain real execution
outputs and numerical findings while removing source identifiers and local paths.
"""
import argparse
import base64
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import shutil
import sqlite3
import zipfile
import pandas as pd
from yelplens.common import ROOT,read_json,write_json,filehash

DEST=ROOT/'portfolio'
SOURCE_IDS=set()
ID_KEYS={'review_id','review_ids','user_id','user_ids','user_hash','user_hashes','business_id','business_ids','text','review_text','text_hash','confirmation_hash','sample_hash'}
ID_TOKEN=re.compile(r'(?<![A-Za-z0-9_-])[A-Za-z0-9_-]{22}(?![A-Za-z0-9_-])')
SECRETS={
    'private_key':re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
    'github_token':re.compile(r'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{35,})'),
    'aws_access_key':re.compile(r'(?:AKIA|ASIA)[A-Z0-9]{16}')}

def clean_text(text):
    text=text.replace(str(ROOT),'<PROJECT_ROOT>').replace(str(ROOT).replace('\\','/'),'<PROJECT_ROOT>')
    text=re.sub(r'C:[/\\]Users[/\\]RR[/\\]AppData[/\\]Local[/\\]Temp[/\\][^\s"<>]+','<TEMP_ROOT>',text)
    text=text.replace('C:\\Users\\RR','<USER_HOME>').replace('C:/Users/RR','<USER_HOME>')
    def token(match):
        value=match.group()
        return '[source identifier removed]' if value in SOURCE_IDS else value
    return ID_TOKEN.sub(token,text)

def clean_json(obj):
    if isinstance(obj,dict):return {k:clean_json(v) for k,v in obj.items() if k.lower() not in ID_KEYS}
    if isinstance(obj,list):return [clean_json(v) for v in obj]
    return clean_text(obj) if isinstance(obj,str) else obj

def clean_notebook(nb):
    nb=json.loads(json.dumps(nb))
    for cell in nb['cells']:
        cell['source']=[clean_text(s) for s in cell.get('source',[])] if isinstance(cell.get('source'),list) else clean_text(cell.get('source',''))
        for output in cell.get('outputs',[]):
            for key in ['text','traceback']:
                if key in output:output[key]=[clean_text(s) for s in output[key]] if isinstance(output[key],list) else clean_text(output[key])
            for mime,value in output.get('data',{}).items():
                if mime.startswith('text/') or mime=='application/json':
                    output['data'][mime]=[clean_text(s) for s in value] if isinstance(value,list) else clean_json(value)
    return nb

def scan():
    findings=[];count=0
    for p in DEST.rglob('*'):
        if not p.is_file() or p.suffix=='.zip':continue
        count+=1
        if p.suffix in ['.png','.pdf']:continue
        text=p.read_text(encoding='utf-8')
        if p.suffix=='.ipynb':
            nb=json.loads(text)
            # Scan textual notebook outputs, not PNG base64 binary encodings.
            pieces=[]
            for cell in nb['cells']:
                pieces.append(str(cell.get('source','')))
                for output in cell.get('outputs',[]):
                    pieces.append(str(output.get('text','')))
                    for mime,v in output.get('data',{}).items():
                        if mime.startswith('text/') or mime=='application/json':pieces.append(str(v))
            text='\n'.join(pieces)
        for rule,pattern in SECRETS.items():
            if pattern.search(text):findings.append({'path':str(p.relative_to(ROOT)),'rule':rule})
        if re.search(r'''["'](?:review_id|user_id|business_id)["']\s*:\s*["'][A-Za-z0-9_-]{22}["']''',text):findings.append({'path':str(p.relative_to(ROOT)),'rule':'source_record_identifier'})
        if any(match.group() in SOURCE_IDS for match in ID_TOKEN.finditer(text)):findings.append({'path':str(p.relative_to(ROOT)),'rule':'known_source_identifier'})
    result={'status':'passed' if not findings else 'failed','files_scanned':count,'findings':findings,'owner_permission':'Explicit owner statement: i am permitted; private academic deliverable upload requested. Permission is owner-attested, not independently verified by this tool.','scope':'Dedicated allowlist of reports, aggregate summaries, figures and evidence notebooks. PNG/PDF files originate from the executed plotting/manuscript pipeline; no source reviews or record-level tables are included.'}
    write_json(ROOT/'runs/portfolio_privacy_scan.json',result)
    if findings:raise ValueError('Publication content scan failed; see local scan report')
    return result

def prepare():
    source=ROOT/'data/processed/source.sqlite'
    if source.exists():
        with sqlite3.connect(f'file:{source.as_posix()}?mode=ro',uri=True) as conn:
            for review,business in conn.execute('SELECT review_id,business_id FROM reviews'):SOURCE_IDS.update([review,business])
    DEST.mkdir(exist_ok=True);published=[]
    def copy(p,target=None):
        rel=Path(target) if target else p.relative_to(ROOT);dest=DEST/rel;dest.parent.mkdir(parents=True,exist_ok=True)
        if p.suffix=='.json':write_json(dest,clean_json(read_json(p)))
        elif p.suffix=='.ipynb':write_json(dest,clean_notebook(read_json(p)))
        elif p.suffix in ['.md','.svg','.csv','.xml','.log']:dest.write_text(clean_text(p.read_text(encoding='utf-8',errors='replace')),encoding='utf-8')
        else:shutil.copyfile(p,dest)
        published.append({'source':str(p.relative_to(ROOT)),'path':str(dest.relative_to(ROOT)),'source_sha256':filehash(p),'publication_sha256':filehash(dest),'copy_changed':filehash(p)!=filehash(dest)})
    for p in sorted((ROOT/'docs').glob('*.md')):copy(p)
    for p in sorted((ROOT/'docs/local/phase2').glob('*.md')):copy(p,Path('docs/phase2')/p.name)
    for p in sorted((ROOT/'research/results').rglob('*.json')):copy(p)
    for p in sorted((ROOT/'research/figures').rglob('*')):
        if p.is_file() and p.suffix in ['.png','.svg','.pdf']:copy(p)
    for p in sorted((ROOT/'research/reports').rglob('*')):
        if p.is_file() and p.suffix in ['.md','.pdf']:copy(p)
    for p in sorted((ROOT/'notebooks').glob('*.ipynb')):copy(p)
    for p in sorted((ROOT/'technical_handoff').glob('*')):
        if p.is_file() and p.suffix in ['.md','.json']:copy(p)
    for p in sorted((ROOT/'technical_handoff/local').glob('*')):
        if p.is_file() and p.suffix in ['.md','.json'] and not p.name.endswith('ARTIFACT_MANIFEST.json'):copy(p,Path('technical_handoff/phase2')/p.name)
    for p in [ROOT/'data_manifest.json',ROOT/'reference/original/original_sanitized.ipynb']:
        if p.exists():copy(p)
    for name in ['phase2_pytest.xml','phase2_clean_tests.xml','phase2_browser.json','phase2_clean_install.json','phase2_clean_model_reconstruction.json','phase2_manuscript.json','phase2_notebook.json','environment.json']:
        p=ROOT/'runs'/name
        if p.exists():copy(p,Path('validation')/name)
    # Aggregate tables support inspectability without exporting review identities.
    p=ROOT/'research/results/phase2/detector_timeline.parquet'
    if p.exists():
        dest=DEST/'tables/phase2_drift_timeline.csv';dest.parent.mkdir(exist_ok=True);pd.read_parquet(p).to_csv(dest,index=False)
    write_json(DEST/'PUBLICATION_PROVENANCE.json',{'owner_statement':'i am permitted','recorded_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'purpose':'Owner-directed private academic research portfolio upload','permission_basis':'Owner-attested permission; no written Yelp approval independently inspected or fabricated','source_release':'fa80a80bb84a28fc5a10a1f4fa48d085604f2208','originals':'Original local evidence is preserved; publication copies remove source-record identifiers and local machine paths','public_release':'No public release or repository visibility change authorized','files':published})
    (DEST/'README.md').write_text('''# Executed YelpLens research portfolio

Owner-authorized private academic deliverables. Real experiments; AI-assisted development. This collection is not a publication, expert annotation study or complete execution of blocked models.

- [Phase 2 consolidated research report](docs/phase2/FINAL_CONSOLIDATED_RESEARCH_REPORT.md)
- [Final owner report and exact handoff](technical_handoff/phase2/PHASE2_FINAL_OWNER_REPORT.md)
- [Phase 2 manuscript PDF](research/reports/phase2/MANUSCRIPT_DRAFT.pdf)
- [Phase 1 manuscript PDF](research/reports/MANUSCRIPT_DRAFT.pdf)
- [Phase 2 executed notebook](notebooks/phase2_evidence_executed_LOCAL.ipynb)
- [Phase 1 executed notebook](notebooks/research_evidence_executed_LOCAL.ipynb)
- [Phase 1 empirical audit](docs/phase2/PHASE1_EMPIRICAL_AUDIT.md)
- [Actual aggregate experimental results](research/results/phase2/)
- [Executed figures](research/figures/phase2/)
- [Executed validation records](validation/)

The frozen main cohort contains29,992 reviews; same-era disjoint-business confirmation contains3,999. Partial last-block adaptation improves matched frozen-head macro-F1; uncertainty intervals and limitations are in the reports. Drift adaptation and NLP business-feature improvements are not established. Two additional encoders and full BERTopic remain blocked; actual human annotations remain pending.

Original local evidence is retained unchanged. These publication copies remove source identifiers and machine-specific paths. Some historical reports describe the earlier code-only release and local-only policy; the owner subsequently confirmed permission and requested this private academic deliverable release. That confirmation does not change the repository to public or claim independent verification of written Yelp approval.

This bundle contains reports, aggregate JSON/CSV results, PNG/SVG/PDF figures, manuscripts, genuinely executed notebooks and validation records. Source review text, original user/review identifiers, record-level datasets/predictions, serialized models, embedding caches, virtual environments and credentials are not part of this academic deliverable bundle. Their reconstruction is supported by the implementation and local fingerprints. The multi-gigabyte source JSON/archive and large caches are unsuitable for standard Git file uploads.
''',encoding='utf-8')
    result=scan()
    archive=DEST/'yelplens-academic-deliverables.zip'
    # Stream compression of publication copies; no source records or model caches.
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as bundle:
        for p in sorted(DEST.rglob('*')):
            if p.is_file() and p!=archive:bundle.write(p,p.relative_to(DEST).as_posix())
    entries=[]
    for p in sorted(DEST.rglob('*')):
        if p.is_file():
            raw=p.read_bytes();entries.append({'path':p.relative_to(ROOT).as_posix(),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),'encoding':'base64' if p.suffix in ['.png','.pdf','.zip'] else 'utf-8'})
    write_json(ROOT/'runs/portfolio_upload_manifest.json',{'files':entries,'total_bytes':sum(r['bytes'] for r in entries),'privacy_scan':result,'archive_bytes':archive.stat().st_size})
    print(json.dumps({'files':len(entries),'bytes':sum(r['bytes'] for r in entries),'archive_bytes':archive.stat().st_size,'scan':result['status']}))

if __name__=='__main__':prepare()
