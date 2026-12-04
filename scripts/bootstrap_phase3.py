"""Owner-run setup in normal PowerShell; preserves the existing .venv.

Use a genuine Python 3.11 or3.12 executable. No firewall, proxy, TLS,
execution-policy or Codex security settings are changed. No Yelp data is read.
"""
from __future__ import annotations
import argparse
import datetime as dt
import fnmatch
import hashlib
import importlib
import importlib.metadata
import json
import os
from pathlib import Path
import subprocess
import shutil
import sys
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
LOG=ROOT/'runs/phase3';LOG.mkdir(parents=True,exist_ok=True)

def save(name,obj):
    (LOG/name).write_text(json.dumps(obj,indent=2,default=str),encoding='utf-8')

def network_probe():
    rows=[]
    urls=['https://huggingface.co/intfloat/e5-small-v2/resolve/main/config.json','https://huggingface.co/BAAI/bge-small-en-v1.5/resolve/main/config.json','https://pypi.org/simple/hdbscan/','https://download.pytorch.org/whl/cpu/torch/']
    for url in urls:
        try:
            with urllib.request.urlopen(url,timeout=15) as response:
                response.read(256);rows.append({'url':url,'status':response.status,'result':'ok'})
        except Exception as exc:rows.append({'url':url,'result':'failed','error':repr(exc)})
    report={'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'python':sys.version,'checks':rows,'all_accessible':all(r['result']=='ok' for r in rows)}
    save('owner_network_probe.json',report);print(json.dumps(report,indent=2),flush=True);return report['all_accessible']

def check_dependencies_and_models():
    import numpy as np
    import torch
    torch.set_num_threads(2)
    if torch.version.cuda is not None:raise RuntimeError('Expected the official CPU-only torch build')
    modules=['torch','transformers','sentence_transformers','bertopic','umap','hdbscan','sklearn','scipy','pyarrow','pandas']
    distributions={'sentence_transformers':'sentence-transformers','sklearn':'scikit-learn','umap':'umap-learn'};versions={}
    for name in modules:
        importlib.import_module(name);versions[name]=importlib.metadata.version(distributions.get(name,name));print('Imported',name,versions[name],flush=True)
    from huggingface_hub import model_info,snapshot_download
    from sentence_transformers import SentenceTransformer
    from umap import UMAP
    from hdbscan import HDBSCAN
    from bertopic import BERTopic
    import yaml
    from sklearn.feature_extraction.text import CountVectorizer
    from scipy.linalg import norm
    import pandas as pd
    import pyarrow as pa
    assert torch.eye(3).sum().item()==3
    assert norm(np.eye(2))>0 and len(pa.Table.from_pandas(pd.DataFrame({'software_fixture':[1,2]})))==2
    snapshots=[]
    previous_path=LOG/'downloaded_models.json'
    previous=json.loads(previous_path.read_text(encoding='utf-8'))['models'] if previous_path.exists() else []
    patterns=['config.json','modules.json','sentence_bert_config.json','1_Pooling/*','tokenizer*','vocab.txt','special_tokens_map.json','model.safetensors','README.md','LICENSE*']
    pins=yaml.safe_load((ROOT/'configs/phase3_models.yaml').read_text(encoding='utf-8'))
    for identifier in ['intfloat/e5-small-v2','BAAI/bge-small-en-v1.5']:
        pin=next(r for r in pins.values() if r['identifier']==identifier)
        cached=next((r for r in previous if r['model']==identifier and r['revision']==pin['revision'] and r['license']=='mit' and (Path(r['path'])/'model.safetensors').exists()),None)
        if cached:
            print('Reusing already verified snapshot:',identifier,cached['revision'],flush=True);snapshots.append(cached);continue
        info=model_info(identifier,revision=pin['revision'],files_metadata=True);license_name=getattr(info.card_data,'license',None)
        if license_name!='mit':raise RuntimeError(f'License requires inspection for {identifier}: {license_name}')
        if not info.sha or len(info.sha)!=40:raise RuntimeError('No immutable model revision returned')
        print('Downloading/resuming',identifier,'revision',info.sha,flush=True)
        # local_dir downloads ordinary files and avoids Windows cache symlinks.
        # Seed it from verified completed cache blobs rather than downloading weights again.
        local=ROOT/'models/pretrained/local'/identifier.replace('/','--')/info.sha
        local.mkdir(parents=True,exist_ok=True)
        blobs=ROOT/'models/pretrained/hub'/('models--'+identifier.replace('/','--'))/'blobs'
        for sibling in info.siblings:
            if not any(fnmatch.fnmatch(sibling.rfilename,p) for p in patterns):continue
            lfs=getattr(sibling,'lfs',None);lfs_sha=lfs.get('sha256') if isinstance(lfs,dict) else getattr(lfs,'sha256',None);etag=lfs_sha or getattr(sibling,'blob_id',None)
            if not etag:continue
            source=blobs/etag;dest=local/sibling.rfilename
            if source.is_file() and not dest.exists():
                hasher=hashlib.sha256() if lfs_sha else hashlib.sha1(b'blob '+str(source.stat().st_size).encode()+b'\0')
                with source.open('rb') as stream:
                    for chunk in iter(lambda:stream.read(1024*1024),b''):hasher.update(chunk)
                if hasher.hexdigest()!=etag:continue
                dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest)
        path=snapshot_download(identifier,revision=info.sha,local_dir=local,allow_patterns=patterns,max_workers=2)
        if not (Path(path)/'model.safetensors').exists():raise RuntimeError(f'Expected safetensors weights are unavailable for {identifier}')
        encoder=SentenceTransformer(path,device='cpu');encoder.max_seq_length=128
        texts=['query: software initialization check','query: another software check'] if identifier.startswith('intfloat/') else ['software initialization check','another software check']
        vectors=encoder.encode(texts,batch_size=2,normalize_embeddings=True,show_progress_bar=False)
        assert vectors.shape==(2,384) and np.isfinite(vectors).all() and np.allclose(np.linalg.norm(vectors,axis=1),1,atol=1e-5)
        snapshots.append({'model':identifier,'revision':info.sha,'license':license_name,'path':path,'parameters':sum(p.numel() for p in encoder.parameters()),'software_fixture_embedding_shape':list(vectors.shape),'max_length_for_smoke':128})
        save('downloaded_models.json',{'models':snapshots,'scope':'model provenance and software smoke checks; no Yelp research outcomes inspected'})
        del encoder
    rng=np.random.default_rng(42);embeddings=np.vstack([rng.normal(-2,.1,(30,8)),rng.normal(2,.1,(30,8))])
    docs=['food flavor kitchen meal software fixture']*30+['service waiting staff software fixture']*30
    topic=BERTopic(embedding_model=None,umap_model=UMAP(n_neighbors=5,n_components=2,random_state=42,n_jobs=1),hdbscan_model=HDBSCAN(min_cluster_size=5,min_samples=2,prediction_data=True),vectorizer_model=CountVectorizer(stop_words='english'),verbose=False)
    labels,_=topic.fit_transform(docs,embeddings=embeddings);assert len(labels)==60
    save('dependency_smoke.json',{'status':'passed','versions':versions,'cpu_only_torch':True,'threads':2,'real_models_smoke':snapshots,'bertopic_fixture_documents':60,'scope':'synthetic software fixtures only; not research evidence or human annotations'})
    resolved=subprocess.run([sys.executable,'-m','pip','freeze'],capture_output=True,text=True,check=True)
    (ROOT/'requirements-phase3.lock').write_text(resolved.stdout,encoding='utf-8')
    print('Phase3 setup and smoke checks passed. Return to the research session.',flush=True)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--diagnose-only',action='store_true');parser.add_argument('--check-stage',action='store_true');args=parser.parse_args()
    if args.diagnose_only:
        network_probe();return
    if args.check_stage:
        check_dependencies_and_models();return
    if sys.version_info[:2] not in [(3,11),(3,12)]:raise RuntimeError('Run this script using a genuine Python3.11 or3.12 executable; the existing Python3.14 environment is preserved.')
    if not network_probe():raise RuntimeError('Official sources are inaccessible. Run from normal PowerShell; if it also fails there, ask your network administrator to allow these exact official hosts.')
    target=ROOT/'.venv-phase3';py=target/'Scripts/python.exe'
    if not py.exists():subprocess.run([sys.executable,'-m','venv',str(target)],check=True)
    result=subprocess.run([str(py),'-c','import sys;print(str(sys.version_info.major)+"."+str(sys.version_info.minor))'],capture_output=True,text=True,check=True)
    if result.stdout.strip()!=f'{sys.version_info.major}.{sys.version_info.minor}':raise RuntimeError('Existing .venv-phase3 uses another Python; retained without modification')
    env=os.environ.copy();env.pop('PYTHONPATH',None);env.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',TOKENIZERS_PARALLELISM='false',HF_HUB_DISABLE_TELEMETRY='1',HF_HUB_DISABLE_IMPLICIT_TOKEN='1')
    cache=ROOT/'.pip-cache-phase3'
    commands=[[str(py),'-m','pip','install','--cache-dir',str(cache),'torch==2.8.0','--index-url','https://download.pytorch.org/whl/cpu'],[str(py),'-m','pip','install','--cache-dir',str(cache),'--only-binary=:all:','-r',str(ROOT/'requirements-phase3.in')],[str(py),'-m','pip','install','--no-deps','--no-build-isolation','-e',str(ROOT)],[str(py),'-m','pip','check'],[str(py),str(Path(__file__).resolve()),'--check-stage']]
    for command in commands:
        print('Running:',subprocess.list2cmdline(command),flush=True)
        subprocess.run(command,cwd=ROOT,env=env,check=True)
    result=subprocess.run([str(py),'-m','pip','freeze'],capture_output=True,text=True,env=env,check=True)
    (ROOT/'requirements-phase3.lock').write_text(result.stdout,encoding='utf-8')

if __name__=='__main__':
    try:main()
    except Exception as error:
        save('bootstrap_failure.json',{'error':repr(error),'python':sys.version,'utc':dt.datetime.now(dt.timezone.utc).isoformat()});print('SETUP FAILED:',error,file=sys.stderr,flush=True);sys.exit(1)
