"""Paths, fingerprints, atomic artifacts, bounded resource logging."""
from __future__ import annotations
import contextlib
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import threading
import time
from typing import Any

ROOT = Path(os.environ.get('YELPLENS_ROOT', Path.cwd())).resolve()

def digest(value: str) -> str:
    return hashlib.sha256(value.encode('utf-8')).hexdigest()

def filehash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(4*1024**2), b''):
            h.update(b)
    return h.hexdigest()

def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix+'.tmp')
    temp.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False, default=str), encoding='utf-8')
    temp.replace(path)

def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding='utf-8'))

def protocol() -> dict:
    import yaml
    p = yaml.safe_load((ROOT/'configs/research_protocol.yaml').read_text())
    if p['sample_target']>30000 or p['threads']>2 or p['bootstrap_replicates']<1000:
        raise ValueError('Protocol requires documented amendment for expanded resources or reduced inference.')
    return p

def fingerprint(frame) -> str:
    return digest('\n'.join(frame.sort_values('review_id')[['review_id','text_hash','date','split','unseen']].astype(str).agg('|'.join,axis=1)))

@contextlib.contextmanager
def profile(name: str):
    """Sample RSS every 0.25 seconds; this is NOT an OS high-water memory measure."""
    import psutil
    start=time.perf_counter(); stop=threading.Event(); rss=[]
    proc=psutil.Process()
    def sample():
        while not stop.wait(.25):
            rss.append(proc.memory_info().rss)
    thread=threading.Thread(target=sample,daemon=True); thread.start()
    status='success'
    try:
        yield
    except BaseException:
        status='failed'
        raise
    finally:
        stop.set(); thread.join()
        path=ROOT/'runs/resources.jsonl'; path.parent.mkdir(exist_ok=True)
        with path.open('a',encoding='utf-8') as f:
            f.write(json.dumps({'name':name,'status':status,'seconds':time.perf_counter()-start,'sampled_max_rss_bytes':max(rss+[proc.memory_info().rss]),'sample_interval_seconds':.25,'utc':dt.datetime.now(dt.timezone.utc).isoformat()})+'\n')

def require_data_permission() -> None:
    """Fail closed when provenance evidence does not establish a current license."""
    path=ROOT/'data/local_permission.json'
    if not path.exists():
        raise PermissionError('Current Yelp permission is unverified. Record owner confirmation in data/local_permission.json; see docs/DATA_LICENSE.md.')
    p=read_json(path)
    if not p.get('owner_confirmed_current_permission') or not p.get('basis') or not p.get('confirmed_on'):
        raise PermissionError('Permission record lacks affirmative owner confirmation and basis/date.')
