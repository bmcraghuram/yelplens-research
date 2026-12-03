"""Bounded cluster-bootstrap topic stability; fixed budget independent of results."""
import numpy as np
import pandas as pd
import joblib
from sklearn.decomposition import NMF
from .common import ROOT,write_json,digest,profile
from .topics import align

def run(df,stage):
    artifact=joblib.load(ROOT/f'models/{stage}/topics_nmf.joblib');train=((df.split=='train')&~df.unseen).to_numpy()
    indices=np.flatnonzero(train);X=artifact['tfidf'].transform(artifact['vectorizer'].transform(df.text));reference=artifact['components'];businesses=np.unique(df.loc[train,'business_id']);members=[indices[df.iloc[indices].business_id.to_numpy()==b] for b in businesses]
    rng=np.random.default_rng(42);records=[]
    with profile(stage+'_topic_cluster_bootstrap'):
        for rep in range(10):
            sampled=np.concatenate([members[i] for i in rng.integers(0,len(members),len(members))]);sampled=np.array(sorted(sampled,key=lambda i:digest(f'42|topic-bootstrap|{rep}|'+df.iloc[i].review_id))[:3000])
            model=NMF(n_components=8,init='nndsvdar',random_state=42,max_iter=150).fit(X[sampled]);matching=align(reference,model.components_)
            records.append({'replicate':rep,'reviews_used':len(sampled),'restaurant_draws':len(members),'alignment':matching,'mean_matched_cosine':float(np.mean([r['cosine'] for r in matching]))})
    write_json(ROOT/f'research/results/{stage}/topic_bootstrap.json',{'method':'NMF training-reference stability with restaurant cluster resampling and hash-capped3000 reviews/replicate','replicates':10,'budget_reason':'Repeated topic refitting is more expensive than metric resampling;10x3000 fixed prospectively for CPU-bounded exploratory stability. These are not1000-replicate inferential intervals.','results':records,'interpretation':'Top-word stability does not establish semantic correctness. No human expert validation or emerging/disappearing-topic ground truth exists.'})
