"""Separate Phase3 paths, prospective freeze and prior-evidence preservation."""
import datetime as dt
from pathlib import Path
import yaml
from yelplens.common import ROOT,filehash,read_json,write_json,require_data_permission

OUT=ROOT/'research/results/phase3'

def config():return yaml.safe_load((ROOT/'configs/phase3.yaml').read_text())
def save(name,value):write_json(OUT/(name+'.json'),value)

def preserve():
    OUT.mkdir(parents=True,exist_ok=True);path=OUT/'prior_evidence_manifest.json'
    if path.exists():
        rows=read_json(path)['files'];bad=[r['path'] for r in rows if filehash(ROOT/r['path'])!=r['sha256']]
        if bad:raise RuntimeError('Prior evidence changed: '+str(bad))
        return rows
    paths=set()
    for sub in ['research/results/main','research/results/pilot','research/results/phase2','research/reports','research/figures','models/main','models/pilot','models/phase2','reference/original']:
        paths.update(p for p in (ROOT/sub).rglob('*') if p.is_file())
    paths.update(p for p in (ROOT/'src/yelplens').rglob('*.py') if 'phase3' not in p.parts)
    paths.update(p for p in (ROOT/'configs').glob('*') if p.is_file() and not p.name.startswith('phase3'))
    rows=[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':filehash(p)} for p in sorted(paths)]
    save('prior_evidence_manifest',{'parent_release':config()['parent_release'],'files':rows,'scope':'Original results, figures, reports, models, original notebooks, source modules and prior protocols; mutable runtime logs excluded'})
    return rows

def freeze():
    require_data_permission();preserve();path=OUT/'protocol_freeze.json';record={'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'protocol_sha256':filehash(ROOT/'configs/phase3.yaml'),'parent_release':config()['parent_release'],'main_cohort_sha256':filehash(ROOT/'data/processed/main.parquet'),'phase2_confirmation_sha256':filehash(ROOT/'data/processed/phase2_confirmation.parquet'),'phase3_evaluation_observed':False}
    if path.exists():
        old=read_json(path)
        for k in ['protocol_sha256','main_cohort_sha256','phase2_confirmation_sha256','parent_release']:
            if record[k]!=old[k]:raise RuntimeError('Frozen Phase3 inputs changed: '+k)
        return old
    save('protocol_freeze',record);return record
