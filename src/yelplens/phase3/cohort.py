"""New same-era restaurant cohort with labels separated until selection freeze."""
import sqlite3
import numpy as np
import pandas as pd
from yelplens.common import ROOT,digest,filehash,read_json
from yelplens.data import near_duplicate_components
from .core import OUT,freeze,save,config

FEATURES=ROOT/'data/processed/phase3_confirmation_features.parquet'
LABELS=ROOT/'data/processed/phase3_confirmation_labels_SEALED.parquet'

def prepare():
    freeze()
    if FEATURES.exists():return pd.read_parquet(FEATURES)
    previous=[]
    for name in ['main','pilot','phase2_confirmation','phase2_adaptation']:
        p=ROOT/'data/processed'/(name+'.parquet')
        if p.exists():previous.append(pd.read_parquet(p))
    prior=pd.concat(previous,ignore_index=True).drop_duplicates('review_id');excluded=set(prior.business_id);params=config()['new_confirmation']
    source=ROOT/'data/processed/source.sqlite'
    with sqlite3.connect(f'file:{source.as_posix()}?mode=ro',uri=True) as conn:
        businesses=[r[0] for r in conn.execute('SELECT DISTINCT business_id FROM reviews')];excluded.update(sorted(businesses,key=lambda b:digest('42|business|'+b))[:600])
        marks=','.join('?' for _ in excluded);rows=pd.read_sql_query(f'SELECT * FROM reviews WHERE business_id NOT IN ({marks}) AND date>=? AND date<?',conn,params=sorted(excluded)+['2021-01-01','2022-01-01'])
    eligible=len(rows);rows=rows[~rows.text_hash.isin(prior.text_hash)].copy();rows['phase3_hash']=rows.review_id.map(lambda r:digest(params['salt']+'|'+r));rows=rows.sort_values('phase3_hash').head(params['target'])
    joined=pd.concat([prior[['text']],rows[['text']]],ignore_index=True);components,audit=near_duplicate_components(joined);old=set(components[:len(prior)]);mask=np.array([v not in old for v in components[len(prior):]])
    rows=rows.loc[mask].copy();rows['component']=components[len(prior):][mask];before=len(rows);rows=rows.drop_duplicates('component').sort_values(['date','review_id']).reset_index(drop=True)
    labels=pd.DataFrame({'review_id':rows.review_id,'label':np.where(rows.stars<=2,0,np.where(rows.stars==3,1,2))});features=rows.drop(columns=['stars']);features['words']=features.text.str.split().str.len();features['explicit_rating']=features.text.str.contains(r'\b[1-5]\s*stars?\b',case=False)
    features.to_parquet(FEATURES,index=False);labels.to_parquet(LABELS,index=False)
    assert not set(features.business_id)&set(prior.business_id) and not set(features.review_id)&set(prior.review_id)
    save('confirmation_membership',{'reviews':len(features),'restaurants':int(features.business_id.nunique()),'raw_city_labels':int(features.city.nunique()),'eligible_unused_restaurant_reviews':eligible,'target':params['target'],'minimum_target':params['minimum_target'],'sufficient_for_primary':len(features)>=params['minimum_target'],'date_min':features.date.min() if len(features) else None,'date_max':features.date.max() if len(features) else None,'membership_sha256':digest('|'.join(features.review_id)),'features_sha256':filehash(FEATURES),'sealed_labels_sha256':filehash(LABELS),'business_overlap':0,'review_overlap':0,'near_duplicate_prior_exclusions':int((~mask).sum()),'near_duplicate_within_exclusions':before-len(features),'prior_cohort_unique_reviews':len(prior),'excluded_restaurants':len(excluded),'labels_status':'separate sealed file; not used for tuning or model/threshold selection','interpretation':'New actual restaurant/review membership from previously studied2021 source era; not a future-era holdout. Insufficient size must be reported rather than expanding inspected restaurants.'})
    print('New cohort membership prepared without evaluating labels:',len(features),'reviews;',features.business_id.nunique(),'restaurants',flush=True);return features

def evaluation_labels():
    """Require model and threshold freeze before returning confirmation labels."""
    lock=OUT/'selection_freeze.json'
    if not lock.exists():raise RuntimeError('Phase3 model/threshold selection has not been frozen')
    manifest=read_json(OUT/'confirmation_membership.json')
    if filehash(FEATURES)!=manifest['features_sha256'] or filehash(LABELS)!=manifest['sealed_labels_sha256']:raise RuntimeError('Confirmation membership changed')
    record=read_json(lock)
    if record['confirmation_membership_sha256']!=manifest['membership_sha256']:raise RuntimeError('Selection lock refers to another confirmation cohort')
    for artifact in record.get('artifacts',[]):
        if filehash(ROOT/artifact['path'])!=artifact['sha256']:raise RuntimeError('A model, threshold or prediction changed after selection freeze: '+artifact['path'])
    return pd.read_parquet(LABELS)

if __name__=='__main__':prepare()
