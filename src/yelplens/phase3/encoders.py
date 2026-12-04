"""Offline CPU encoder worker with per-text caches and resumable cohorts."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import sqlite3
import time
import numpy as np
import pandas as pd
from yelplens.common import ROOT,read_json,write_json,filehash,digest,profile
from .core import OUT,freeze,save
from .cohort import FEATURES

ALIASES={'minilm':'sentence-transformers/all-MiniLM-L6-v2','e5':'intfloat/e5-small-v2','bge':'BAAI/bge-small-en-v1.5'}

def prepare_frames():
    freeze();parent=pd.read_parquet(ROOT/'data/processed/phase2_adaptation.parquet');main=pd.read_parquet(ROOT/'data/processed/main.parquet');test=main[main.split=='test'];new=pd.read_parquet(FEATURES)
    columns=['review_id','text','text_hash','business_id','date'];training=parent[columns].copy();training['segment']=['train']*3000+['development']*450+['calibration']*600
    test=test[columns].copy();test['segment']='previously_inspected_test';new=new[columns].copy();new['segment']='sealed_new_restaurants'
    study=pd.concat([training,test,new],ignore_index=True);assert study.review_id.is_unique
    pilot=training.iloc[list(range(1000))+list(range(3000,3450))].copy().reset_index(drop=True)
    folder=ROOT/'data/phase3_encoders';folder.mkdir(parents=True,exist_ok=True)
    business=main.loc[main.date.str[:4].isin(['2019','2020','2021']),columns].copy();business['segment']='historical_business_features';business=business.reset_index(drop=True)
    for name,frame in [('pilot',pilot),('study',study),('business',business)]:
        path=folder/(name+'_features.parquet')
        if path.exists():
            existing=pd.read_parquet(path);assert list(existing.columns)==list(frame.columns) and existing.eq(frame).all().all()
        else:frame.to_parquet(path,index=False)
    save('encoder_cohorts',{'pilot_rows':len(pilot),'pilot_training_rows':1000,'pilot_development_rows':450,'study_rows':len(study),'study_segments':study.segment.value_counts().to_dict(),'labels_in_feature_files':False,'main_training_scope':'controlled3000 subset; full14819 encoding not executed without pilot justification','fingerprints':{name:filehash(folder/(name+'_features.parquet')) for name in ['pilot','study']}})
    return folder

def provenance(alias):
    if alias=='minilm':
        from yelplens.embeddings import checkpoint,REVISION
        return {'model':ALIASES[alias],'revision':REVISION,'path':str(checkpoint()),'license':'apache-2.0'}
    path=ROOT/'runs/phase3/downloaded_models.json'
    if not path.exists():raise FileNotFoundError('No successfully downloaded model provenance record')
    record=next((r for r in read_json(path)['models'] if r['model']==ALIASES[alias]),None)
    if record is None:raise FileNotFoundError('Model has no verified downloaded snapshot: '+alias)
    return record

def encode(alias,cohort):
    import torch
    from sentence_transformers import SentenceTransformer
    os.environ['HF_HUB_OFFLINE']='1';os.environ['TRANSFORMERS_OFFLINE']='1';os.environ['TOKENIZERS_PARALLELISM']='false';torch.set_num_threads(2)
    folder=prepare_frames();source=folder/(cohort+'_features.parquet');frame=pd.read_parquet(source);meta=provenance(alias);prefix='query: ' if alias=='e5' else '';configuration={'model':meta['model'],'revision':meta['revision'],'max_length':128,'prefix':prefix,'normalization':'L2','pooling':'CLS' if alias=='bge' else 'attention-masked mean','dtype':'float32','source_sha256':filehash(source)};identity=digest(json.dumps({k:v for k,v in configuration.items() if k!='source_sha256'},sort_keys=True));database=sqlite3.connect(folder/'vectors.sqlite');database.execute('CREATE TABLE IF NOT EXISTS vectors (key TEXT PRIMARY KEY,value BLOB)')
    dest=folder/(alias+'_'+cohort+'.npy');state=OUT/(alias+'_'+cohort+'_encoding.json')
    if state.exists() and read_json(state).get('status')=='complete':
        existing=read_json(state)
        if any(existing[k]!=v for k,v in configuration.items()) or existing['artifact_sha256']!=filehash(dest):raise RuntimeError('Cached embedding artifact differs from frozen inputs')
        print('Retained complete cached',alias,cohort,flush=True);database.close();return existing
    begin=time.perf_counter();model=SentenceTransformer(meta['path'],device='cpu',local_files_only=True,trust_remote_code=False);model.max_seq_length=128
    pooling=[m for m in model.modules() if m.__class__.__name__=='Pooling']
    if len(pooling)!=1 or bool(pooling[0].pooling_mode_cls_token)!=(alias=='bge') or bool(pooling[0].pooling_mode_mean_tokens)!=(alias!='bge'):raise RuntimeError('Observed model pooling differs from required encoder instructions')
    initialization=time.perf_counter()-begin;parameters=sum(p.numel() for p in model.parameters());result=np.lib.format.open_memmap(dest,mode='r+' if dest.exists() else 'w+',dtype=np.float32,shape=(len(frame),384));order=np.argsort(frame.text.str.len().to_numpy(),kind='stable');inference=0.;cached=0;computed=0
    model.eval();capture={};handle=None;hidden=None;mask_cache=None;done=None
    if cohort=='study':
        hidden_path=folder/(alias+'_study_hidden.npy');mask_path=folder/(alias+'_study_mask.npy');done_path=folder/(alias+'_study_prefix_done.npy')
        hidden=np.lib.format.open_memmap(hidden_path,mode='r+' if hidden_path.exists() else 'w+',dtype=np.float16,shape=(len(frame),128,384));mask_cache=np.lib.format.open_memmap(mask_path,mode='r+' if mask_path.exists() else 'w+',dtype=bool,shape=(len(frame),128));done=np.lib.format.open_memmap(done_path,mode='r+' if done_path.exists() else 'w+',dtype=bool,shape=(len(frame),))
        def capture_prefix(layer,args):capture['value']=args[0].detach().cpu().numpy().astype(np.float16)
        handle=model[0].auto_model.encoder.layer[-1].register_forward_pre_hook(capture_prefix)
    # Verify the direct forward path used to capture prefix states against encode.
    fixture=[prefix+'software computation check',prefix+'a second software-only input']
    with torch.inference_mode():
        expected=model.encode(fixture,normalize_embeddings=True,show_progress_bar=False);observed=torch.nn.functional.normalize(model(model.tokenize(fixture))['sentence_embedding'],dim=1).numpy()
    parity=float(np.max(abs(expected-observed)))
    if parity>1e-5:raise RuntimeError('Encoder forward/encode parity failed')
    with profile('phase3_encoder_'+alias+'_'+cohort):
        for start in range(0,len(frame),16):
            ids=order[start:start+16];part=frame.iloc[ids];keys=[digest(identity+'|'+h) for h in part.text_hash];stored=[database.execute('SELECT value FROM vectors WHERE key=?',(key,)).fetchone() for key in keys];missing=[i for i,v in enumerate(stored) if v is None];cached+=len(stored)-len(missing)
            needs_prefix=done is not None and not np.asarray(done[ids]).all()
            if missing or needs_prefix:
                texts=[prefix+t for t in part.text];tick=time.perf_counter();tokens=model.tokenize(texts)
                with torch.inference_mode():vectors=torch.nn.functional.normalize(model(tokens)['sentence_embedding'],dim=1).numpy()
                inference+=time.perf_counter()-tick;computed+=len(texts)
                for i in missing:
                    vector=np.asarray(vectors[i],dtype=np.float32);assert np.isfinite(vector).all() and abs(np.linalg.norm(vector)-1)<1e-4;stored[i]=(vector.tobytes(),);database.execute('INSERT OR REPLACE INTO vectors VALUES (?,?)',(keys[i],stored[i][0]))
                database.commit()
                if done is not None:
                    length=capture['value'].shape[1];hidden[ids]=0;mask_cache[ids]=False;hidden[ids,:length]=capture['value'];mask_cache[ids,:length]=tokens['attention_mask'].numpy().astype(bool);hidden.flush();mask_cache.flush();done[ids]=True;done.flush()
            result[ids]=np.stack([np.frombuffer(v[0],dtype=np.float32) for v in stored]);result.flush()
            if start%512<16:print(alias,cohort,'encoded',start+len(ids),'/',len(frame),'cache hits',cached,flush=True)
        metadata={'status':'complete',**configuration,'parameters':parameters,'rows':len(frame),'computed_rows':computed,'vector_cache_hits':cached,'reused_rows':cached,'encoder_inference_seconds_this_run':inference,'initialization_seconds':initialization,'total_seconds':time.perf_counter()-begin,'artifact_sha256':filehash(dest),'embedding_cache_identity':identity,'threads':2,'forward_encode_parity_max_absolute_difference':parity,'prefix_states_available':done is not None,'prefix_cache_reason':'Study caches additionally capture frozen-prefix hidden states for controlled last-block adaptation; a vector-cache hit may require one prefix computation.','scope':'model inference and frozen feature extraction only; no new confirmation labels read'};write_json(state,metadata)
    if handle is not None:handle.remove()
    database.close();print('Completed',alias,cohort,'inference seconds',round(inference,2),flush=True);return metadata

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('model',choices=ALIASES);parser.add_argument('cohort',choices=['pilot','study','business']);args=parser.parse_args();encode(args.model,args.cohort)
