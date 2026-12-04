"""Matched-season/rating retrospective topics; final confirmation reviews excluded."""
import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from yelplens.common import ROOT,read_json,digest,profile
from .core import OUT,save
from .topics import fit,assign,alignment,bootstrap_indices

def prevalence_interval(frame,labels,topics):
    groups,ix=np.unique(frame.business_id,return_inverse=True);counts=np.zeros((len(groups),topics+1));denom=np.zeros(len(groups));category=np.where(labels<0,topics,labels);np.add.at(counts,(ix,category),1);np.add.at(denom,ix,1);rng=np.random.default_rng(42);draw=rng.integers(0,len(groups),size=(1000,len(groups)));values=counts[draw].sum(1)/denom[draw].sum(1)[:,None];return np.quantile(values,[.025,.975],axis=0).T.tolist()

def run():
    path=OUT/'advanced_temporal_topics.json'
    if path.exists():return read_json(path)
    selection=read_json(OUT/'topic_encoder_selection.json');alias=selection['selected'];params=read_json(OUT/'bertopic_parameter_selection.json')['selected']['parameters'];study=pd.read_parquet(ROOT/'data/phase3_encoders/study_features.parquet');E=np.load(ROOT/'data/phase3_encoders'/(alias+'_study.npy'));mask=study.segment!='sealed_new_restaurants';frame=study[mask].copy().reset_index(drop=True);E=E[mask];main=pd.read_parquet(ROOT/'data/processed/main.parquet');frame=frame.merge(main[['review_id','label','city']],on='review_id',validate='one_to_one');frame['year']=frame.date.str[:4];frame['quarter']=pd.to_datetime(frame.date).dt.quarter;years=['2018','2019','2020','2021'];eligible=frame[frame.year.isin(years)]
    targets={}
    for quarter in [1,2,3,4]:
        for label in [0,1,2]:targets[(quarter,label)]=min(int(((eligible.year==year)&(eligible.quarter==quarter)&(eligible.label==label)).sum()) for year in years)
    period_indices={}
    for year in years:
        ids=[]
        for (quarter,label),n in targets.items():
            pool=eligible[(eligible.year==year)&(eligible.quarter==quarter)&(eligible.label==label)];ordered=sorted(pool.index,key=lambda i:digest('phase3-period|'+frame.iloc[i].review_id));ids.extend(ordered[:n])
        period_indices[year]=np.array(sorted(ids))
    # Vocabulary for period discovery is explicitly retrospective; benchmark vocab remains train-only.
    combined=np.concatenate(list(period_indices.values()));vec=CountVectorizer(max_features=6000,min_df=3,max_df=.9,stop_words='english').fit(frame.iloc[combined].text);records=[];models={};rng=np.random.default_rng(42)
    with profile('phase3_temporal_topics'):
        # Fix rejection from training-only split halves, before period-specific discovery.
        reference=np.arange(3000);halves=[reference[::2],reference[1::2]];cal=[fit('bertopic',frame.iloc[i].text.tolist(),E[i],vec,seed,params) for i,seed in zip(halves,[21,42])];raw=alignment(cal[0],cal[1],0);scores=[r['similarity'] for r in raw['matches']];threshold=float(np.clip(np.quantile(scores,.1)-.05,.5,.9)) if scores else .7;save('temporal_alignment_freeze',{'threshold':threshold,'source':'training-only split-half centroid/word matching; vocabulary descriptive retrospective, not predictive','new_confirmation_used':False})
        for year in years:
            ids=period_indices[year];sub=frame.iloc[ids].reset_index(drop=True)
            for method in ['bertopic','nmf']:
                fitted=[fit(method,sub.text.tolist(),E[ids],vec,seed,params if method=='bertopic' else None) for seed in [21,42,123]];reference=fitted[0];models[(year,method)]=reference;stability=[alignment(reference,m,threshold)['stability'] for m in fitted[1:]];boot=[]
                for rep in range(5):
                    sampled=bootstrap_indices(sub,rng);result=fit(method,sub.iloc[sampled].text.tolist(),E[ids[sampled]],vec,21+rep,params if method=='bertopic' else None);boot.append(alignment(reference,result,threshold)['stability'])
                names=vec.get_feature_names_out();top=[names[np.argsort(row)[-10:][::-1]].tolist() for row in reference['components']];records.append({'year':year,'method':method,'reviews':len(ids),'restaurants':int(sub.business_id.nunique()),'topics':len(top),'top_words':top,'outlier_fraction':float((reference['labels']<0).mean()),'seed_stability':stability,'restaurant_bootstrap_stability':boot})
        links=[]
        for method in ['bertopic','nmf']:
            for old,new in zip(years,years[1:]):links.append({'method':method,'old':old,'new':new,**alignment(models[(old,method)],models[(new,method)],threshold)})
        reference=joblib.load(ROOT/'models/phase3/topics/bertopic.joblib');labels=assign(reference['result'],frame.text.tolist(),E,reference['vectorizer']);k=len(reference['result']['components']);persistent=set.intersection(*[set(frame.loc[frame.year==year,'business_id']) for year in years]);target_rating=frame.loc[frame.year=='2019','label'].value_counts(normalize=True);target_season=frame.loc[frame.year=='2019','quarter'].value_counts(normalize=True);prevalence=[];within=[]
        for year in years:
            ids=np.flatnonzero(frame.year==year);g=frame.iloc[ids];category=np.where(labels[ids]<0,k,labels[ids]);p=np.bincount(category,minlength=k+1)/len(ids);stable=ids[frame.iloc[ids].business_id.isin(persistent).to_numpy()];adjust_rating=np.zeros(k+1);adjust_season=np.zeros(k+1)
            for label in [0,1,2]:
                chosen=ids[frame.iloc[ids].label.to_numpy()==label]
                if len(chosen):adjust_rating+=target_rating.get(label,0)*np.bincount(np.where(labels[chosen]<0,k,labels[chosen]),minlength=k+1)/len(chosen)
            for quarter in [1,2,3,4]:
                chosen=ids[frame.iloc[ids].quarter.to_numpy()==quarter]
                if len(chosen):adjust_season+=target_season.get(quarter,0)*np.bincount(np.where(labels[chosen]<0,k,labels[chosen]),minlength=k+1)/len(chosen)
            prevalence.append({'year':year,'reviews':len(ids),'prevalence_including_outlier_last':p.tolist(),'restaurant_ci95':prevalence_interval(g,labels[ids],k),'persistent_reviews':len(stable),'persistent_prevalence':(np.bincount(np.where(labels[stable]<0,k,labels[stable]),minlength=k+1)/len(stable)).tolist() if len(stable) else None,'rating_standardized_to2019':adjust_rating.tolist(),'quarter_standardized_to2019':adjust_season.tolist()})
            for topic in range(k):
                chosen=ids[labels[ids]==topic]
                if len(chosen):within.append({'year':year,'topic':topic,'n':len(chosen),'negative_star_proxy_fraction':float((frame.iloc[chosen].label==0).mean()),'centroid':E[chosen].mean(0).tolist()})
    record={'status':'executed retrospective period discovery','encoder':alias,'period_models':records,'alignment':links,'rejection_threshold':threshold,'fixed_reference_prevalence':prevalence,'within_topic':within,'persistent_restaurants':len(persistent),'discovery_matching':'Identical joint quarter and three-class rating-proxy cell counts across years; same bounded sample size per year','matched_reviews_per_year':len(period_indices[years[0]]),'new_confirmation_reviews_used':False,'limitations':'Small matched period samples and five bootstrap refits yield coarse uncertainty. Conditioning on rating changes the descriptive population. Vocabulary is retrospectively shared; final confirmation excluded. Rejected matches or split/merge edges are not proof of real semantic emergence. No pandemic causality or expert interpretation is established.'};save('advanced_temporal_topics',record);print('Matched temporal BERTopic/NMF discovery and composition sensitivities executed',flush=True);return record

if __name__=='__main__':run()
