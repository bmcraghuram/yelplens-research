"""Isolated Phase2 paths, inputs, dependency probes and frozen configuration."""
import datetime as dt
from pathlib import Path
import yaml
import pandas as pd
import numpy as np
from yelplens.common import ROOT,read_json,write_json,filehash,digest,require_data_permission

OUT=ROOT/'research/results/phase2'
def config():return yaml.safe_load((ROOT/'configs/phase2.yaml').read_text())
def inputs():return pd.read_parquet(ROOT/'data/processed/main.parquet'),np.load(ROOT/'data/processed/main_embeddings.npy')
def save(name,obj):write_json(OUT/(name+'.json'),obj)
def frozen():
    require_data_permission();OUT.mkdir(parents=True,exist_ok=True)
    record={'protocol_sha256':filehash(ROOT/'configs/phase2.yaml'),'phase1_fingerprint':read_json(ROOT/'research/results/main/cohort.json')['fingerprint'],'cached_embeddings_sha256':filehash(ROOT/'data/processed/main_embeddings.npy'),'parent_release':config()['parent_release'],'frozen_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'confirmation_outcomes_inspected':False}
    path=OUT/'protocol_freeze.json'
    if path.exists():
        existing=read_json(path)
        if any(existing[k]!=record[k] for k in ['protocol_sha256','phase1_fingerprint','cached_embeddings_sha256','parent_release']):raise RuntimeError('Phase2 frozen inputs changed')
        return existing
    save('protocol_freeze',record);return record

def dependencies():
    import requests,subprocess,sys,importlib.util
    reports=[]
    for model in ['intfloat/e5-small-v2','BAAI/bge-small-en-v1.5','nomic-ai/nomic-embed-text-v1.5','nomic-ai/modernbert-embed-base']:
        url=f'https://huggingface.co/{model}/resolve/main/config.json'
        try:
            r=requests.get(url,timeout=8);r.raise_for_status();reports.append({'model':model,'config_access':'success','configuration':r.json(),'weights_available':False})
        except Exception as e:reports.append({'model':model,'config_access':'blocked','error':str(e),'weights_available':False})
    command=[sys.executable,'-m','pip','install','--no-index','--find-links',str(ROOT/'.wheelhouse'),'bertopic']
    result=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=60)
    (OUT/'bertopic_install_attempt.log').write_text(result.stdout,encoding='utf-8')
    save('dependencies',{'encoders':reports,'bertopic_install_returncode':result.returncode,'bertopic_importable':bool(importlib.util.find_spec('bertopic')),'only_cached_encoder':'sentence-transformers/all-MiniLM-L6-v2','no_paid_api_or_network_bypass':True})

def confirmation():
    """Freeze membership without calculating predictive confirmation performance."""
    import sqlite3
    from yelplens.data import normalize,near_duplicate_components
    frozen();path=ROOT/'data/processed/phase2_confirmation.parquet'
    if path.exists():return pd.read_parquet(path)
    main,_=inputs();pilot=pd.read_parquet(ROOT/'data/processed/pilot.parquet');c=sqlite3.connect(ROOT/'data/processed/source.sqlite')
    businesses=[r[0] for r in c.execute('SELECT DISTINCT business_id FROM reviews')]
    original_selected=set(sorted(businesses,key=lambda b:digest('42|business|'+b))[:600]);original_selected|=set(main.business_id)|set(pilot.business_id)
    marks=','.join('?' for _ in original_selected)
    rows=pd.read_sql_query(f'SELECT * FROM reviews WHERE business_id NOT IN ({marks}) AND date>=? AND date<?',c,params=list(original_selected)+['2021-01-01','2022-01-01']);c.close()
    rows=rows[~rows.text_hash.isin(set(main.text_hash)|set(pilot.text_hash))].copy()
    rows['confirmation_hash']=rows.review_id.map(lambda x:digest(config()['confirmation']['salt']+x));rows=rows.nsmallest(4000,'confirmation_hash') if False else rows.sort_values('confirmation_hash').head(4000)
    combined=pd.concat([main[['text']],rows[['text']]],ignore_index=True);groups,audit=near_duplicate_components(combined);old=set(groups[:len(main)]);keep=np.array([g not in old for g in groups[len(main):]])
    removed=int((~keep).sum());rows=rows.loc[keep].sort_values(['date','review_id']).reset_index(drop=True);rows['label']=np.where(rows.stars<=2,0,np.where(rows.stars==3,1,2));rows['split']='confirmation';rows['unseen']=True;rows['words']=rows.text.str.split().map(len);rows['explicit_rating']=rows.text.str.contains(r'\b[1-5]\s*stars?\b',case=False)
    rows.to_parquet(path,index=False)
    save('confirmation_manifest',{'reviews':len(rows),'businesses':int(rows.business_id.nunique()),'date_min':rows.date.min(),'date_max':rows.date.max(),'removed_near_duplicates':removed,'business_overlap_with_phase1':len(set(rows.business_id)&original_selected),'review_overlap':len(set(rows.review_id)&set(main.review_id)),'membership_sha256':digest('|'.join(rows.review_id)),'design':'new disjoint businesses/reviews in previously studied2021 era; no unseen-future-period claim','outcomes_inspected':False})
    return rows
