"""Retrospective period discovery, rejected alignment, composition controls and density baseline."""
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.feature_extraction.text import CountVectorizer,TfidfTransformer
from sklearn.decomposition import NMF,PCA
from sklearn.cluster import HDBSCAN
from sklearn.metrics.pairwise import cosine_similarity
from yelplens.common import ROOT,digest,profile
from .core import OUT,inputs,save,frozen

KEYWORDS={'food_quality':['delicious','tasteless','undercooked','flavor'],'pricing':['price','expensive','cheap','value'],'service':['service','rude','friendly'],'waiting':['wait','waiting','minutes'],'delivery':['delivery','delivered'],'takeout':['takeout','pickup'],'cleanliness':['clean','dirty','cleanliness'],'safety':['mask','covid','safe','safety'],'staffing':['staff','staffing','understaffed']}

def similarity(word_a,word_b,sem_a,sem_b):
    lexical=cosine_similarity(word_a,word_b);semantic=cosine_similarity(sem_a,sem_b);return .5*lexical+.5*semantic,lexical,semantic

def match(word_a,word_b,sem_a,sem_b,threshold):
    total,lex,sem=similarity(word_a,word_b,sem_a,sem_b);rows,cols=linear_sum_assignment(1-total)
    return [{'old':int(i),'new':int(j),'combined_similarity':float(total[i,j]),'word_cosine':float(lex[i,j]),'semantic_cosine':float(sem[i,j]),'margin_to_next':float(total[i,j]-np.sort(total[i])[-2]),'accepted':bool(total[i,j]>=threshold),'possible_split_targets':np.flatnonzero(total[i]>=threshold).tolist(),'possible_merge_sources':np.flatnonzero(total[:,j]>=threshold).tolist()} for i,j in zip(rows,cols)]

def cluster_interval(frame,values):
    groups,ix=np.unique(frame.business_id,return_inverse=True);sums=np.zeros((len(groups),values.shape[1]));counts=np.zeros(len(groups));np.add.at(sums,ix,values);np.add.at(counts,ix,1);rng=np.random.default_rng(42);draw=rng.integers(0,len(groups),size=(1000,len(groups)));estimate=sums[draw].sum(1)/counts[draw].sum(1)[:,None];return np.quantile(estimate,[.025,.975],axis=0).T.tolist()

def run():
    frozen();df,E=inputs();year=df.date.str[:4];vectorizer=CountVectorizer(max_features=6000,min_df=5,max_df=.9,stop_words='english');counts=vectorizer.fit_transform(df.text);tf=TfidfTransformer().fit(counts);X=tf.transform(counts);words=vectorizer.get_feature_names_out();models={};records=[]
    def fit(ids,seed):
        model=NMF(n_components=8,init='nndsvdar',max_iter=150,random_state=seed).fit(X[ids]);weights=model.transform(X[ids]);centers=weights.T@E[ids]/np.maximum(weights.sum(0)[:,None],1e-12);return model.components_,weights,centers
    with profile('phase2_period_topics'):
        reference=np.flatnonzero(year=='2018');order=sorted(reference,key=lambda i:digest('phase2-topic-cal|'+df.iloc[i].review_id));a,_,ac=fit(order[::2],21);b,_,bc=fit(order[1::2],42);cal=match(a,b,ac,bc,0);threshold=float(np.clip(np.quantile([r['combined_similarity'] for r in cal],.1)-.05,.35,.9))
        for period in ['2018','2019','2020','2021']:
            ids=np.flatnonzero(year==period);first=None;seed_results=[]
            for seed in [21,42,123]:
                W,A,C=fit(ids,seed)
                if first is None:first=(W,A,C);models[period]=(ids,W,A,C)
                else:seed_results.append({'seed':seed,'alignment':match(first[0],W,first[2],C,threshold)})
            boot=[];rng=np.random.default_rng(42)
            for replicate in range(5):
                chosen=rng.choice(ids,min(2000,len(ids)),replace=True);W,_,C=fit(chosen,42);matches=match(first[0],W,first[2],C,threshold);boot.append({'replicate':replicate,'n':len(chosen),'mean_similarity':float(np.mean([r['combined_similarity'] for r in matches])),'accepted_fraction':float(np.mean([r['accepted'] for r in matches]))})
            labels=first[1].argmax(1);export=df.iloc[ids][['review_id','business_id','date','label']].copy();export['period_topic']=labels;export.to_parquet(OUT/f'period_topics_{period}.parquet',index=False)
            records.append({'period':period,'n':len(ids),'top_words':[words[np.argsort(w)[-10:][::-1]].tolist() for w in first[0]],'prevalence':np.bincount(labels,minlength=8).tolist(),'within_topic_negative':[float((df.iloc[ids[labels==k]].label==0).mean()) if (labels==k).any() else None for k in range(8)],'seed_alignment':seed_results,'review_bootstrap_stability':boot})
        alignment=[]
        for old,new in [('2018','2019'),('2019','2020'),('2020','2021')]:
            _,wa,_,sa=models[old];_,wb,_,sb=models[new];matches=match(wa,wb,sa,sb,threshold);alignment.append({'old_period':old,'new_period':new,'matches':matches,'unmatched_old':[r['old'] for r in matches if not r['accepted']],'unmatched_new':[r['new'] for r in matches if not r['accepted']]})
        common=pd.read_parquet(ROOT/'research/results/main/topic_assignments_nmf.parquet')[[f'topic_{k}' for k in range(8)]].to_numpy();common=common/np.maximum(common.sum(1,keepdims=True),1e-12);persistent=set.intersection(*[set(df.loc[year==s,'business_id']) for s in ['2019','2020','2021']]);targetmix=df.loc[year=='2019','label'].value_counts(normalize=True);controls=[]
        for period in ['2019','2020','2021']:
            idx=np.flatnonzero(year==period);stable=np.array([i for i in idx if df.iloc[i].business_id in persistent]);adjusted=np.zeros(8)
            for label in range(3):
                subset=idx[df.iloc[idx].label.to_numpy()==label]
                if len(subset):adjusted+=targetmix.get(label,0)*common[subset].mean(0)
            controls.append({'period':period,'n':len(idx),'common_prevalence':common[idx].mean(0).tolist(),'restaurant_ci95':cluster_interval(df.iloc[idx],common[idx]),'persistent_n':len(stable),'persistent_prevalence':common[stable].mean(0).tolist(),'rating_standardized_to2019':adjusted.tolist()})
        keyword=[]
        for period in ['2019','2020','2021']:
            g=df[year==period]
            for name,terms in KEYWORDS.items():
                flag=g.text.str.contains(r'\b(?:'+'|'.join(terms)+r')\b',case=False,regex=True);keyword.append({'period':period,'concern_dictionary':name,'n':len(g),'mentions':int(flag.sum()),'review_fraction':float(flag.mean())})
        train=np.flatnonzero((df.split=='train')&~df.unseen);sample=np.array(sorted(train,key=lambda i:digest('phase2-density|'+df.iloc[i].review_id))[:3000]);z=PCA(n_components=10,random_state=42).fit_transform(E[sample]);density=HDBSCAN(min_cluster_size=30,min_samples=10).fit(z);labels=density.labels_
    save('temporal_topics',{'status':'executed_retrospective_exploration','threshold':threshold,'threshold_basis':'2018 split-half reference stability,10th percentile minus.05; fixed before2019–2021 topic inspection','period_models':records,'alignment':alignment,'composition_controls':controls,'persistent_restaurants':len(persistent),'keyword_baseline':keyword,'density_baseline':{'name':'PCA plus sklearn HDBSCAN; NOT full BERTopic','development_training_reviews':len(sample),'clusters':len(set(labels)-{-1}),'outlier_proportion':float((labels<0).mean()),'assignment_coverage':float((labels>=0).mean())},'limitations':'Alignment margins/seed and5 bootstrap fits quantify instability, not human semantic truth. Split/merge edges are candidate similarities, not verified semantic events. Combined period vocabulary is retrospective and never used for predictive confirmation. Period-specific bootstrap resamples reviews; primary prevalence intervals cluster restaurants. Full BERTopic separately blocked by missing native hdbscan wheel.'})
    print('Temporal topic alignment and composition sensitivities finished',flush=True)

if __name__=='__main__':run()
