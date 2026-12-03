"""Bounded representation and prevalence drift; no automatic concept-drift claim."""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.spatial.distance import jensenshannon,cosine
from sklearn.kernel_approximation import RBFSampler
from .common import ROOT,write_json,protocol,digest,profile

def js_divergence(a,b):
    a=np.asarray(a,dtype=float)+1e-10; b=np.asarray(b,dtype=float)+1e-10
    return float(jensenshannon(a/a.sum(),b/b.sum(),base=2)**2)

def linear_mmd2(x,y):
    """Biased squared MMD in a fixed finite feature map; O((n+m)d)."""
    return float(np.square(np.asarray(x).mean(0)-np.asarray(y).mean(0)).sum())

def cluster_mmd_interval(x,y,gx,gy,reps=1000,seed=42):
    """Resample restaurants with paired multiplicities when present in both windows."""
    groups=np.unique(np.concatenate([gx,gy])); lookup={g:i for i,g in enumerate(groups)}
    means=[]; ns=[]
    for values,g in [(x,gx),(y,gy)]:
        ix=np.array([lookup[a] for a in g]); sums=np.zeros((len(groups),values.shape[1])); n=np.zeros(len(groups))
        np.add.at(sums,ix,values); np.add.at(n,ix,1); means.append(sums); ns.append(n)
    rng=np.random.default_rng(seed); vals=[]
    for _ in range(reps):
        w=np.bincount(rng.integers(0,len(groups),len(groups)),minlength=len(groups))
        if min(w@ns[0],w@ns[1])==0: continue
        delta=w@means[0]/(w@ns[0])-w@means[1]/(w@ns[1]); vals.append(float(delta@delta))
    return np.quantile(vals,[.025,.975]).tolist()

def run(df,stage,embeddings,topics,predictions):
    p=protocol(); ref=((df.split=='development')&~df.unseen).to_numpy()
    if not ref.any(): raise ValueError('No drift reference')
    rff=RBFSampler(gamma=.5,n_components=64,random_state=42); z=rff.fit_transform(embeddings)
    quarters=pd.to_datetime(df.date).dt.to_period('Q').astype(str); timeline=[]
    method='contextual_ctfidf' if 'contextual_ctfidf' in topics else 'nmf'; labels=topics[method].argmax(1); k=topics[method].shape[1]
    fixed_model='contextual_logistic' if 'contextual_logistic' in predictions else 'word_logistic'
    with profile(stage+'_drift'):
        for period in sorted(quarters.unique()):
            mask=(quarters==period).to_numpy()
            if mask.sum()<30: continue
            n=min(500,mask.sum(),ref.sum()); ri=np.flatnonzero(ref); qi=np.flatnonzero(mask)
            # Hash order is independent of drift, rating, and model outcomes.
            ri=sorted(ri,key=lambda i:digest('42|mmd|'+df.iloc[i].review_id))[:n]; qi=sorted(qi,key=lambda i:digest('42|mmd|'+df.iloc[i].review_id))[:n]
            record={'quarter':period,'n':int(mask.sum()),'restaurants':int(df.loc[mask,'business_id'].nunique()),'matched_mmd_n_per_window':n,
                'rating_js':js_divergence(np.bincount(df.loc[ref,'label'],minlength=3),np.bincount(df.loc[mask,'label'],minlength=3)),
                'topic_js':js_divergence(np.bincount(labels[ref],minlength=k),np.bincount(labels[mask],minlength=k)),
                'centroid_cosine_distance':float(cosine(embeddings[ref].mean(0),embeddings[mask].mean(0))),
                'rff_mmd2':linear_mmd2(z[ri],z[qi]),'rff_mmd2_cluster_ci95':cluster_mmd_interval(z[ri],z[qi],df.iloc[ri].business_id.to_numpy(),df.iloc[qi].business_id.to_numpy(),p['bootstrap_replicates']),
                'mean_words':float(df.loc[mask,'words'].mean()),'prediction_error':float((predictions[fixed_model][0][mask]!=df.loc[mask,'label']).mean())}
            if predictions[fixed_model][1] is not None:record['mean_confidence']=float(predictions[fixed_model][1][mask].max(1).mean())
            timeline.append(record)
    write_json(ROOT/f'research/results/{stage}/drift.json',{'reference':'development/2019 seen businesses','method':'64-dimensional fixed RBF random Fourier features; gamma .5; seed42; deterministic <=500 per window; biased MMD squared','interpretation':'Distribution differences alone do not establish concept drift or pandemic causality. Intervals are descriptive, not null significance tests.','timeline':timeline,'not_executed':['time-block inference','matched-season sensitivity','composition-adjusted drift','formal drift null tests']})
    return timeline
