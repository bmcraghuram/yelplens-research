"""Resumable, disk-backed JSONL extraction and deterministic two-stage sampling."""
from __future__ import annotations
from collections import Counter
import datetime as dt
import json
from pathlib import Path
import re
import sqlite3
import unicodedata
from .common import ROOT, digest, filehash, write_json, protocol, require_data_permission, fingerprint, profile

def normalize(text: str) -> str:
    return re.sub(r'\s+',' ',unicodedata.normalize('NFKC',text).casefold()).strip()

def is_restaurant(row: dict) -> bool:
    return row.get('state')=='AZ' and 'Restaurants' in {x.strip() for x in (row.get('categories') or '').split(',')}

def split_date(date: str, p: dict | None=None) -> str:
    p=p or protocol(); s=p['splits']
    for key,value in [('train','train_end_exclusive'),('development','development_end_exclusive'),('calibration','calibration_end_exclusive'),('test','test_end_exclusive')]:
        if date[:10]<s[value]:
            return key
    return 'excluded'

def connect():
    p=ROOT/'data/processed/source.sqlite'; p.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(p)
    c.execute('PRAGMA cache_size=-32768')
    c.execute('CREATE TABLE IF NOT EXISTS reviews (review_id TEXT PRIMARY KEY, business_id TEXT, user_hash TEXT, text TEXT, stars INTEGER, date TEXT, city TEXT, categories TEXT, text_hash TEXT UNIQUE, sample_hash TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS checkpoints (id INTEGER PRIMARY KEY CHECK(id=1), payload TEXT)')
    return c

def prepare() -> dict:
    require_data_permission()
    p=protocol(); source=ROOT/'Yelp JSON/yelp_dataset'
    businesses={}; states=Counter(); schema={}; total_business=0
    with (source/'yelp_academic_dataset_business.json').open(encoding='utf-8') as f:
        for line in f:
            r=json.loads(line); total_business+=1; states[r.get('state')]+=1
            if is_restaurant(r):
                businesses[r['business_id']]={'city':r.get('city','Unknown'),'categories':r.get('categories','')}
    c=connect()
    stat=(source/'yelp_academic_dataset_review.json').stat()
    identity={'bytes':stat.st_size,'mtime_ns':stat.st_mtime_ns,'business_sha256':filehash(source/'yelp_academic_dataset_business.json')}
    saved=c.execute('SELECT payload FROM checkpoints WHERE id=1').fetchone()
    state=json.loads(saved[0]) if saved else {'offset':0,'counts':{},'monthly':{},'stars':{},'city':{},'min_date':None,'max_date':None,'identity':identity,'complete':False}
    if state['identity']!=identity:
        raise ValueError('Source identity changed; preserve existing cache and use a new workspace.')
    counts=Counter(state['counts']); monthly=Counter(state['monthly']); stars=Counter(state['stars']); cities=Counter(state['city'])
    if not state['complete']:
        with profile('full_source_stream'), (source/'yelp_academic_dataset_review.json').open('rb') as f:
            f.seek(state['offset'])
            while True:
                raw=f.readline()
                if not raw:
                    state['complete']=True
                    break
                counts['source_lines']+=1
                try:
                    r=json.loads(raw)
                except (ValueError, UnicodeError):
                    counts['invalid_json']+=1; continue
                if not schema:
                    schema={k:type(v).__name__ for k,v in r.items()}
                d=r.get('date')
                if isinstance(d,str):
                    state['min_date']=min(state['min_date'] or d,d); state['max_date']=max(state['max_date'] or d,d)
                if r.get('business_id') not in businesses:
                    counts['non_az_restaurant']+=1
                else:
                    counts['eligible_az_before_quality']+=1
                    try:
                        date=dt.datetime.strptime(r['date'],'%Y-%m-%d %H:%M:%S')
                    except (ValueError,KeyError,TypeError):
                        counts['invalid_date']+=1; continue
                    if r.get('stars') not in (1,2,3,4,5):
                        counts['invalid_stars']+=1; continue
                    if not isinstance(r.get('text'),str) or not normalize(r['text']):
                        counts['empty_text']+=1; continue
                    if not isinstance(r.get('review_id'),str) or not r['review_id']:
                        counts['invalid_id']+=1; continue
                    th=digest(normalize(r['text'])); b=businesses[r['business_id']]
                    try:
                        c.execute('INSERT INTO reviews VALUES (?,?,?,?,?,?,?,?,?,?)',(r['review_id'],r['business_id'],digest(str(r.get('user_id',''))),r['text'],int(r['stars']),r['date'],b['city'],b['categories'],th,digest('42|review|'+r['review_id'])))
                        counts['quality_retained']+=1; monthly[d[:7]]+=1; stars[str(int(r['stars']))]+=1; cities[b['city']]+=1
                    except sqlite3.IntegrityError:
                        key='duplicate_review_id' if c.execute('SELECT 1 FROM reviews WHERE review_id=?',(r['review_id'],)).fetchone() else 'duplicate_normalized_text'
                        counts[key]+=1
                if counts['source_lines']%100000==0:
                    state.update(offset=f.tell(),counts=dict(counts),monthly=dict(monthly),stars=dict(stars),city=dict(cities),schema=schema or state.get('schema',{}))
                    c.execute('INSERT OR REPLACE INTO checkpoints VALUES(1,?)',(json.dumps(state),)); c.commit()
                    print('Source records processed:',counts['source_lines'],flush=True)
            state.update(offset=f.tell(),counts=dict(counts),monthly=dict(monthly),stars=dict(stars),city=dict(cities),schema=schema or state.get('schema',{}))
            c.execute('INSERT OR REPLACE INTO checkpoints VALUES(1,?)',(json.dumps(state),)); c.commit()
    files=[]
    for name in ['business','review','checkin']:
        f=source/f'yelp_academic_dataset_{name}.json'
        if f.exists():
            files.append({'file':f.name,'bytes':f.stat().st_size,'sha256':filehash(f)})
    write_json(ROOT/'data_manifest.json',{'status':'local_only_pending_terms_review','source_url':'https://business.yelp.com/data/resources/open-dataset/','version':'unlabeled local snapshot; identified by file hashes, not presumed historical identity','acquisition_date':None,'inspection_date':dt.date.today().isoformat(),'files':files,'businesses_total':total_business,'az_restaurants':len(businesses),'state_business_counts':dict(states),'stream':state})
    write_json(ROOT/'research/results/attrition.json',state)
    c.close()
    return state

def near_duplicate_components(frame, threshold=.85):
    """Bounded MinHash candidate screening; candidate recall is not guaranteed."""
    import numpy as np
    parents=list(range(len(frame))); buckets={}; shingles=[]; pairs=0; matches=[]
    permutations=np.array([int(digest(str(k))[:16],16) for k in range(16)],dtype=np.uint64)
    def root(i):
        while parents[i]!=i:
            parents[i]=parents[parents[i]]; i=parents[i]
        return i
    for i,text in enumerate(frame.text):
        words=normalize(text).split(); s={digest(' '.join(words[j:j+3]))[:16] for j in range(max(1,len(words)-2))}
        shingles.append(s)
        if len(words)<6:
            continue
        values=np.fromiter((int(x,16) for x in s),dtype=np.uint64)
        sig=np.bitwise_xor(values[:,None],permutations).min(axis=0).tolist()
        candidates=set()
        for band in range(8):
            key=(band,tuple(sig[band*2:band*2+2])); candidates.update(buckets.get(key,[])[-100:]); buckets.setdefault(key,[]).append(i)
        for j in candidates:
            pairs+=1; other=shingles[j]; jac=len(s&other)/max(1,len(s|other))
            if jac>=threshold:
                parents[root(i)]=root(j); matches.append([i,j,float(jac)])
    return np.array([root(i) for i in range(len(frame))]),{'candidate_comparisons':pairs,'matches':matches,'threshold':threshold,'screening':'16 xor-MinHash signatures, 8 bands, last 100 candidates per band; approximate and incomplete'}

def sample(stage='main'):
    import pandas as pd
    require_data_permission(); p=protocol(); c=connect()
    businesses=[r[0] for r in c.execute('SELECT DISTINCT business_id FROM reviews')]
    selected=sorted(businesses,key=lambda b:digest('42|business|'+b))[:p['business_target']]
    marks=','.join('?' for _ in selected)
    query=f'SELECT * FROM reviews WHERE business_id IN ({marks}) AND date>=? AND date<?'
    end=p['pilot_splits']['test_end_exclusive'] if stage=='pilot' else p['end_exclusive']
    eligible=c.execute(f'SELECT COUNT(*) FROM ({query})',selected+[p['start'],end]).fetchone()[0]
    limit=p['pilot_target'] if stage=='pilot' else p['sample_target']
    # Pilot ends before the main final-test year to avoid revealing that holdout.
    df=pd.read_sql_query(query+' ORDER BY sample_hash LIMIT ?',c,params=selected+[p['start'],end,limit]); c.close()
    split_protocol={**p,'splits':p['pilot_splits']} if stage=='pilot' else p
    df['split']=df.date.map(lambda d:split_date(d,split_protocol))
    df['unseen']=df.business_id.map(lambda b:int(digest('42|group|'+b)[:16],16)%p['unseen_business_hash_modulus']==0)
    components,audit=near_duplicate_components(df)
    df['duplicate_component']=components
    # Remove later records linked by this screen to an earlier split, preserving temporal order.
    order={'train':0,'development':1,'calibration':2,'test':3}
    df['split_order']=df.split.map(order)
    earliest=df.groupby('duplicate_component').split_order.transform('min')
    keep=(df.split_order==earliest)
    audit['cross_split_removed']=int((~keep).sum())
    df=df.loc[keep].drop(columns='split_order').sort_values(['date','review_id']).reset_index(drop=True)
    df['label']=df.stars.map(lambda x:0 if x<=2 else 1 if x==3 else 2)
    df['words']=df.text.str.split().map(len)
    df['explicit_rating']=df.text.str.contains(r'\b[1-5]\s*(?:stars?|out of\s*5)\b',case=False,regex=True)
    df['ascii_letter_ratio']=df.text.map(lambda t:sum('a'<=x.lower()<='z' for x in t)/max(1,sum(x.isalpha() for x in t)))
    df.to_parquet(ROOT/f'data/processed/{stage}.parquet',index=False)
    report={'stage':stage,'requested':limit,'sampled_before_near_screen':min(limit,eligible),'retained':len(df),'restaurants':int(df.business_id.nunique()),'cities':int(df.city.nunique()),'date_min':df.date.min(),'date_max':df.date.max(),'conditional_review_inclusion_probability':min(1,limit/max(1,eligible)),'business_selection_probability':len(selected)/len(businesses),'selected_business_eligible_reviews':eligible,'businesses_selected':len(selected),'source_eligible_businesses':len(businesses),'fingerprint':fingerprint(df),'splits':df.groupby(['split','unseen']).size().rename('n').reset_index().to_dict('records'),'near_duplicates':audit,'low_ascii_ratio_count':int((df.ascii_letter_ratio<.8).sum()),'language_audit':'ASCII-letter heuristic only; not validated language identification','explicit_rating_count':int(df.explicit_rating.sum()),'rating_distribution':df.stars.value_counts().sort_index().to_dict(),'city_distribution':df.city.value_counts().to_dict()}
    write_json(ROOT/f'research/results/{stage}/cohort.json',report)
    print(json.dumps({k:v for k,v in report.items() if k not in ('near_duplicates','city_distribution')},indent=2))
    return df
