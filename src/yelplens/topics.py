"""Train-only common topic spaces, c-TF-IDF interpretation, stability, and alignment."""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import MiniBatchKMeans
from sklearn.decomposition import NMF,LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer,TfidfTransformer
from sklearn.preprocessing import normalize
from sklearn.metrics.pairwise import cosine_similarity
import joblib
from .common import ROOT,protocol,write_json,profile

def align(reference,current):
    similarity=cosine_similarity(reference,current)
    a,b=linear_sum_assignment(1-similarity)
    return [{'reference':int(i),'current':int(j),'cosine':float(similarity[i,j]),'margin_over_next':float(similarity[i,j]-np.sort(similarity[i])[-2]),'matched':bool(similarity[i,j]>=.3)} for i,j in zip(a,b)]

def umass(components,counts,topn=10):
    present=(counts>0).astype(np.int32); values=[]
    for topic in components:
        top=np.argsort(topic)[-topn:][::-1]; sub=present[:,top].toarray(); co=sub.T@sub; freq=np.diag(co)
        values.extend(np.log((co[i,j]+1)/max(1,freq[j])) for i in range(1,len(top)) for j in range(i))
    return float(np.mean(values))

def run(df,stage,embeddings=None):
    p=protocol(); train=((df.split=='train')&~df.unseen).to_numpy(); dev=((df.split=='development')&~df.unseen).to_numpy()
    vec=CountVectorizer(max_features=p['topic_max_features'],min_df=3,max_df=.9,stop_words='english')
    vec.fit(df.loc[train,'text']); counts=vec.transform(df.text); tf=TfidfTransformer().fit(counts[train]); X=tf.transform(counts)
    names=vec.get_feature_names_out(); outputs={}; results=[]; k=p['topic_count']
    for method in ['lda','nmf']+(['contextual_ctfidf'] if embeddings is not None else []):
        reference=None; stability=[]
        with profile(stage+'_'+method+'_topics'):
            for seed in p['seeds']:
                if method=='lda':
                    model=LatentDirichletAllocation(n_components=k,max_iter=5,learning_method='online',batch_size=256,random_state=seed,n_jobs=1)
                    model.fit(counts[train]); assignment=model.transform(counts); components=model.components_
                elif method=='nmf':
                    model=NMF(n_components=k,init='nndsvdar',max_iter=150,random_state=seed)
                    model.fit(X[train]); assignment=model.transform(X); components=model.components_
                else:
                    model=MiniBatchKMeans(n_clusters=k,random_state=seed,batch_size=256,n_init=3)
                    model.fit(embeddings[train]); labels=model.predict(embeddings)
                    assignment=np.eye(k)[labels]
                    pooled=sparse.csr_matrix(np.vstack([np.asarray(counts[train & (labels==i)].sum(0)).ravel() for i in range(k)]))
                    total=np.asarray(pooled.sum(0)).ravel(); avg=float(np.asarray(pooled.sum(1)).mean())
                    components=normalize(pooled,norm='l1',axis=1).multiply(np.log1p(avg/np.maximum(total,1))).toarray()
                if reference is None:
                    reference=components.copy(); outputs[method]=assignment
                    joblib.dump({'model':model,'vectorizer':vec,'tfidf':tf,'components':components},ROOT/f'models/{stage}/topics_{method}.joblib')
                    top=[names[np.argsort(row)[-10:][::-1]].tolist() for row in components]
                    summary={'method':method,'seed':seed,'top_words':top,'umass_development_document_cooccurrence':umass(components,counts[dev]),'topic_diversity_top10':len(set(sum(top,[])))/(10*k),'assignment_coverage':float((assignment.sum(1)>0).mean()),'outlier_rate':0.,'interpretation':'Top-word labels require local human validation; contextual method is KMeans plus c-TF-IDF, not BERTopic/UMAP/HDBSCAN.'}
                    if method=='lda': summary['development_perplexity']=float(model.perplexity(counts[dev]))
                    results.append(summary)
                else:
                    stability.append({'seed':seed,'alignment_to_seed21':align(reference,components)})
        results[-1]['seed_stability']=stability
        labels=outputs[method].argmax(1)
        out=df[['review_id','business_id','date','split','unseen','label']].copy(); out['topic']=labels
        for i in range(k):out[f'topic_{i}']=outputs[method][:,i]
        out.to_parquet(ROOT/f'research/results/{stage}/topic_assignments_{method}.parquet',index=False)
    write_json(ROOT/f'research/results/{stage}/topics.json',{'fit_population':'train seen businesses only','common_reference_space':True,'results':results,'not_executed':['period-specific discovery with unmatched topic uncertainty','topic bootstrap stability']})
    return outputs
