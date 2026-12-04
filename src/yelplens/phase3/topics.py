"""Actual BERTopic benchmark and bounded retrospective temporal discovery."""
import gc
import hashlib
import json
import time
import joblib
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import MiniBatchKMeans,HDBSCAN as SklearnHDBSCAN
from sklearn.decomposition import NMF,LatentDirichletAllocation,PCA
from sklearn.feature_extraction.text import CountVectorizer,TfidfTransformer
from sklearn.preprocessing import normalize
from sklearn.metrics.pairwise import cosine_similarity
from bertopic import BERTopic
from .topic_weighting import FixedVocabularyClassTfidf
from umap import UMAP
from hdbscan import HDBSCAN
from yelplens.common import ROOT,read_json,digest,filehash,profile
from yelplens.topics import umass
from .core import OUT,save

def topic_components(counts,labels):
    ids=sorted(set(labels)-{-1})
    if not ids:return np.zeros((0,counts.shape[1]))
    pooled=sparse.csr_matrix(np.vstack([np.asarray(counts[np.asarray(labels)==k].sum(0)).ravel() for k in ids]));total=np.asarray(pooled.sum(0)).ravel();average=float(np.asarray(pooled.sum(1)).mean());return normalize(pooled,norm='l1',axis=1).multiply(np.log1p(average/np.maximum(total,1))).toarray()

def centers(E,labels,topic_ids=None):
    ids=sorted(set(labels)-{-1}) if topic_ids is None else list(topic_ids)
    return np.stack([E[np.asarray(labels)==k].mean(0) if (np.asarray(labels)==k).any() else np.zeros(E.shape[1]) for k in ids]) if ids else np.zeros((0,E.shape[1]))

def alignment(a,b,threshold):
    if not len(a['components']) or not len(b['components']):return {'matches':[],'unmatched_old':list(range(len(a['components']))),'unmatched_new':list(range(len(b['components']))),'stability':0.}
    lexical=cosine_similarity(a['components'],b['components']);semantic=cosine_similarity(a['centers'],b['centers']);combined=(lexical+semantic)/2;rows,cols=linear_sum_assignment(1-combined);matches=[];accepted_a=set();accepted_b=set()
    for i,j in zip(rows,cols):
        ok=combined[i,j]>=threshold
        if ok:accepted_a.add(i);accepted_b.add(j)
        other=np.delete(combined[i],j);matches.append({'old':int(i),'new':int(j),'similarity':float(combined[i,j]),'word_similarity':float(lexical[i,j]),'semantic_similarity':float(semantic[i,j]),'margin':float(combined[i,j]-other.max()) if len(other) else None,'accepted':bool(ok),'split_candidates':np.flatnonzero(combined[i]>=threshold).tolist(),'merge_candidates':np.flatnonzero(combined[:,j]>=threshold).tolist()})
    return {'matches':matches,'unmatched_old':sorted(set(range(len(a['components'])))-accepted_a),'unmatched_new':sorted(set(range(len(b['components'])))-accepted_b),'stability':float(sum(r['similarity'] for r in matches if r['accepted'])/max(len(a['components']),len(b['components'])))}

def fit(method,docs,E,vectorizer,seed,parameters=None):
    identity = digest(json.dumps({'method': method, 'documents': digest('\n'.join(docs)), 'embedding_sha256': hashlib.sha256(np.ascontiguousarray(E).tobytes()).hexdigest(), 'vocabulary': {term: int(index) for term,index in vectorizer.vocabulary_.items()}, 'seed': seed, 'parameters': parameters, 'implementation': filehash(ROOT/'src/yelplens/phase3/topics.py'), 'weighting': filehash(ROOT/'src/yelplens/phase3/topic_weighting.py')}, sort_keys=True))
    cache = ROOT/'models/phase3/topic_fits'/(identity+'.joblib')
    if cache.exists():
        print('Reused completed topic fit:',method,'seed',seed,flush=True)
        return joblib.load(cache)
    print('Fitting actual topic method:',method,'seed',seed,'reviews',len(docs),flush=True)
    start=time.perf_counter();counts=vectorizer.transform(docs);tf=TfidfTransformer().fit(counts);X=tf.transform(counts)
    if method=='bertopic':
        params=parameters or {'neighbors':10,'min_cluster':20};model=BERTopic(embedding_model=None,umap_model=UMAP(n_neighbors=params['neighbors'],n_components=5,min_dist=.0,metric='cosine',random_state=seed,transform_seed=seed,n_jobs=1,low_memory=True),hdbscan_model=HDBSCAN(min_cluster_size=params['min_cluster'],min_samples=5,prediction_data=True,core_dist_n_jobs=1),vectorizer_model=CountVectorizer(vocabulary=vectorizer.vocabulary_),ctfidf_model=FixedVocabularyClassTfidf(),calculate_probabilities=False,verbose=False);labels,_=model.fit_transform(docs,embeddings=E);components=model.c_tf_idf_.toarray()[1:] if -1 in labels else model.c_tf_idf_.toarray()
    elif method=='lda':
        model=LatentDirichletAllocation(n_components=8,max_iter=5,learning_method='online',batch_size=256,random_state=seed,n_jobs=1).fit(counts);labels=model.transform(counts).argmax(1);components=model.components_
    elif method=='nmf':
        model=NMF(n_components=8,init='nndsvdar',max_iter=150,random_state=seed).fit(X);labels=model.transform(X).argmax(1);components=model.components_
    elif method=='kmeans_ctfidf':
        model=MiniBatchKMeans(n_clusters=8,random_state=seed,n_init=3,batch_size=256).fit(E);labels=model.labels_;components=topic_components(counts,labels)
    else:
        pca=PCA(n_components=10,random_state=seed).fit(E);cluster=SklearnHDBSCAN(min_cluster_size=30,min_samples=10).fit(pca.transform(E));labels=cluster.labels_;components=topic_components(counts,labels);model={'pca':pca,'cluster':cluster}
    labels=np.asarray(labels)
    if method in ['lda','nmf']:labels[np.asarray(counts.sum(1)).ravel()==0]=-1
    ids=range(len(components)) if method in ['lda','nmf','bertopic'] else sorted(set(labels)-{-1})
    result={'model':model,'components':np.asarray(components),'centers':centers(E,labels,ids),'labels':labels,'tfidf':tf,'method':method,'seconds':time.perf_counter()-start}
    if not np.isfinite(result['components']).all():raise RuntimeError('Topic vectors contain nonfinite values after weighting')
    cache.parent.mkdir(parents=True,exist_ok=True);joblib.dump(result,cache)
    print('Completed topic fit:',method,'seed',seed,'seconds',round(result['seconds'],2),flush=True)
    return result

def assign(result,docs,E,vectorizer):
    method=result['method'];model=result['model'];counts=vectorizer.transform(docs)
    if method=='bertopic':return np.asarray(model.transform(docs,embeddings=E)[0])
    if method in ['lda','nmf']:
        labels=model.transform(counts if method=='lda' else result['tfidf'].transform(counts)).argmax(1);labels[np.asarray(counts.sum(1)).ravel()==0]=-1;return labels
    if method=='kmeans_ctfidf':return model.predict(E)
    # sklearn HDBSCAN has no supported out-of-sample assignment; do not invent one.
    return None

def quality(result,dev_counts,dev_labels):
    components=result['components'];k=len(components);top=[np.argsort(row)[-10:][::-1] for row in components];redundancy=0.
    if k>1:
        sim=cosine_similarity(components);np.fill_diagonal(sim,0);redundancy=float(sim.max(1).mean())
    return {'topics':k,'coherence_umass_development':umass(components,dev_counts) if k else None,'diversity':len(set(np.array(top).ravel()))/(10*k) if k else 0.,'training_coverage':float((result['labels']>=0).mean()),'development_coverage':float((dev_labels>=0).mean()) if dev_labels is not None else None,'training_outlier_rate':float((result['labels']<0).mean()),'development_outlier_rate':float((dev_labels<0).mean()) if dev_labels is not None else None,'word_redundancy':redundancy,'seconds':result['seconds']}

def choose_encoder():
    values=[]
    for alias in ['minilm','e5','bge']:
        p=OUT/(alias+'_frozen_head_development.json')
        if not p.exists():raise RuntimeError('Frozen development benchmark pending: '+alias)
        records=read_json(p)['trials'];value=np.mean([r['development']['macro_f1'] for r in records if r['method']=='linear' and r['training_n']==3000]);values.append({'encoder':alias,'linear_mean_development_macro_f1':float(value)})
    chosen=max(values,key=lambda r:r['linear_mean_development_macro_f1'])['encoder'];save('topic_encoder_selection',{'selected':chosen,'development_only':values,'rule':'highest mean development Logistic macroF1 at3000; topic parameters still use development coherence/coverage/stability; no final outcomes'});return chosen

def bootstrap_indices(frame,rng):
    blocks=[g.index.to_numpy() for _,g in frame.groupby('business_id',sort=True)];idx=np.concatenate([blocks[k] for k in rng.integers(0,len(blocks),len(blocks))])
    if len(idx)>4500:raise RuntimeError('Restaurant bootstrap exceeded bounded4500-row fit budget')
    return idx

def run():
    if (OUT/'full_topic_benchmark.json').exists():return read_json(OUT/'full_topic_benchmark.json')
    alias=choose_encoder();frame=pd.read_parquet(ROOT/'data/phase3_encoders/study_features.parquet');E=np.load(ROOT/'data/phase3_encoders'/(alias+'_study.npy'));train=frame.iloc[:3000].reset_index(drop=True);dev=frame.iloc[3000:3450];vec=CountVectorizer(max_features=6000,min_df=3,max_df=.9,stop_words='english').fit(train.text);dev_counts=vec.transform(dev.text);records=[];candidates=[];models={};words=vec.get_feature_names_out();destination=ROOT/'models/phase3/topics';destination.mkdir(parents=True,exist_ok=True)
    with profile('phase3_full_topic_benchmark'):
        for neighbors in [10,30]:
            for minimum in [20,50]:
                params={'neighbors':neighbors,'min_cluster':minimum};fitted=[]
                for seed in [21,42,123]:
                    result=fit('bertopic',train.text.tolist(),E[:3000],vec,seed,params);prediction=assign(result,dev.text.tolist(),E[3000:3450],vec);stats=quality(result,dev_counts,prediction);fitted.append(result);records.append({'method':'bertopic','seed':seed,'parameters':params,**stats})
                stable=float(np.mean([alignment(fitted[0],v,.5)['stability'] for v in fitted[1:]]));coherence=[r['coherence_umass_development'] for r in records[-3:] if r['coherence_umass_development'] is not None];candidate={'parameters':params,'seed_stability':stable,'development_coverage':float(np.mean([r['development_coverage'] for r in records[-3:]])),'diversity':float(np.mean([r['diversity'] for r in records[-3:]])),'coherence':float(np.mean(coherence)) if coherence else None,'reference':fitted[0]};candidates.append(candidate)
                print('BERTopic development grid',params,'coverage',round(candidate['development_coverage'],3),'stability',round(stable,3),flush=True)
        eligible=[r for r in candidates if r['development_coverage']>=.5 and r['diversity']>=.5]
        selected=max(eligible or candidates,key=lambda r:(r['seed_stability'],r['coherence'] if r['coherence'] is not None else -np.inf,r['development_coverage']));params=selected['parameters'];models['bertopic']=selected['reference'];save('bertopic_parameter_selection',{'selected':{k:v for k,v in selected.items() if k!='reference'},'candidates':[{k:v for k,v in r.items() if k!='reference'} for r in candidates],'selection':'development coverage/diversity eligibility, then stability/coherence; no final cohort quality inspected'})
        for method in ['lda','nmf','kmeans_ctfidf','pca_sklearn_hdbscan']:
            fitted=[]
            for seed in [21,42,123]:
                result=fit(method,train.text.tolist(),E[:3000],vec,seed);pred=assign(result,dev.text.tolist(),E[3000:3450],vec);records.append({'method':method,'seed':seed,**quality(result,dev_counts,pred)});fitted.append(result)
            models[method]=fitted[0]
            for row in records:
                if row['method']==method:row['mean_seed_stability']=float(np.mean([alignment(fitted[0],v,.5)['stability'] for v in fitted[1:]]))
        bootstrap=[];rng=np.random.default_rng(42)
        for method,reference in models.items():
            for rep in range(5):
                ids=bootstrap_indices(train,rng);result=fit(method,train.iloc[ids].text.tolist(),E[ids],vec,21+rep,params if method=='bertopic' else None);bootstrap.append({'method':method,'replicate':rep,'reviews':len(ids),'restaurants':int(train.iloc[ids].business_id.nunique()),'stability':alignment(reference,result,.5)['stability'],'coverage':float((result['labels']>=0).mean())})
        for method,result in models.items():
            joblib.dump({'result':result,'vectorizer':vec,'embedding_encoder':alias,'parameters':params if method=='bertopic' else None},destination/(method+'.joblib'))
        np.savez_compressed(destination/'reference_assignments.npz',**{method:result['labels'] for method,result in models.items()})
        top_words={method:[words[np.argsort(row)[-10:][::-1]].tolist() for row in result['components']] for method,result in models.items()}
    record={'status':'actual BERTopic package executed','encoder':alias,'training_reviews':3000,'development_reviews':450,'results':records,'bertopic_selected_parameters':params,'selected_seed_stability':selected['seed_stability'],'bootstrap':bootstrap,'top_words':top_words,'prior_density_result':read_json(ROOT/'research/results/phase2/temporal_topics.json')['density_baseline'],'comparability':'All new methods fit the same3000 training reviews and shared train-only vocabulary. The historical outlier observation used a different bounded cohort and a different MiniLM sequence length; it remains historical, not an identical-data treatment contrast. PCA sklearn HDBSCAN lacks supported held-out assignment and is marked unavailable there.','interpretation':'Coherence/diversity/stability are proxies, not expert interpretability. Bootstrap fits resample restaurant blocks; five refits are a bounded sensitivity, not precise coverage intervals.'};save('full_topic_benchmark',record);print('Matched full BERTopic and simpler-topic benchmark completed',flush=True);return record

if __name__=='__main__':run()
