"""Inventory original evidence and machine resources without modifying originals."""
from pathlib import Path
import hashlib
import json
import os
import platform
import shutil
import sys
import datetime

ROOT = Path(__file__).resolve().parents[1]

def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def main():
    import psutil
    for d in ['docs/local', 'reference/original', 'runs', 'data/processed', 'data/raw', 'models', 'research/results', 'research/figures', 'technical_handoff/local', 'configs', 'notebooks', 'tests', 'app']:
        (ROOT/d).mkdir(parents=True, exist_ok=True)
    p = ROOT/'Yelp JSON/CIS509_Team430_FinalProject (1).ipynb'
    n = json.loads(p.read_text(encoding='utf-8'))
    shutil.copy2(p, ROOT/'reference/original/original_untouched.ipynb')
    cells = []
    for i,c in enumerate(n['cells']):
        cells.append({'cell':i, 'type':c['cell_type'], 'source': ''.join(c.get('source',[])), 'outputs':c.get('outputs',[])})
        if c['cell_type']=='code':
            c['outputs']=[]
            c['execution_count']=None
        c.pop('attachments', None)
    # Keep the unchanged student attribution locally; omit personal names in Git copy.
    first=''.join(n['cells'][0].get('source',[]))
    if '## Executive Summary:' in first:
        n['cells'][0]['source']=['## Executive Summary:'+first.split('## Executive Summary:',1)[1]]
    (ROOT/'runs/original_all_cells_and_outputs.json').write_text(json.dumps(cells, ensure_ascii=False),encoding='utf-8')
    (ROOT/'reference/original/original_sanitized.ipynb').write_text(json.dumps(n,ensure_ascii=False,indent=1),encoding='utf-8')
    env = {'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'os':platform.platform(), 'architecture':platform.machine(), 'python':sys.version, 'executable':sys.executable, 'cpu_logical':os.cpu_count(), 'cpu_physical':psutil.cpu_count(logical=False), 'ram':psutil.virtual_memory()._asdict(), 'disk':shutil.disk_usage(ROOT)._asdict(), 'threads':2, 'sampled_process_memory_budget_bytes':3*1024**3, 'original_sha256':sha256(p), 'original_cells':len(cells)}
    (ROOT/'runs/environment.json').write_text(json.dumps(env,indent=2))
    inventory=[]
    for f in (ROOT/'Yelp JSON').rglob('*'):
        if f.is_file():
            inventory.append({'path':str(f.relative_to(ROOT)), 'bytes':f.stat().st_size})
    (ROOT/'runs/input_inventory.json').write_text(json.dumps(inventory,indent=2))
    print(json.dumps(env,indent=2))

if __name__=='__main__':
    main()
