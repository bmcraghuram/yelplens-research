"""Post-confirmation robustness checks without model or threshold reselection."""
import numpy as np
import pandas as pd
from yelplens.common import ROOT,read_json
from yelplens.evaluation import metrics,cluster_bootstrap
from yelplens.verification import independent_metrics
from .core import OUT,save,inputs

def run():
    main,_=inputs();source=pd.read_parquet(ROOT/'data/processed/phase2_confirmation.parquet');result=read_json(OUT/'adaptation_confirmation.json');a=pd.read_parquet(OUT/('confirmation_predictions_'+result['selected_before_confirmation']+'.parquet'));b=pd.read_parquet(OUT/('confirmation_predictions_'+result['matched_baseline']+'.parquet'));joined=source.merge(a[['review_id','prediction','p0','p1','p2']],on='review_id',validate='one_to_one').merge(b[['review_id','prediction']].rename(columns={'prediction':'baseline_prediction'}),on='review_id',validate='one_to_one')
    fit_users=set(main.loc[(main.split!='test')&~main.unseen,'user_hash']);all_users=set(main.user_hash);rows=[]
    groups=[('no_reviewer_overlap_with_model_fitting',~joined.user_hash.isin(fit_users)),('no_reviewer_overlap_with_any_phase1',~joined.user_hash.isin(all_users)),('short_reviews',joined.words<50),('medium_reviews',joined.words.between(50,150)),('long_reviews',joined.words>150),('explicit_rating',joined.explicit_rating),('no_explicit_rating',~joined.explicit_rating)]
    for label,mask in groups:
        part=joined[mask]
        if len(part)>=30 and part.business_id.nunique()>=10:
            rows.append({'subgroup':label,**cluster_bootstrap(part.label.to_numpy(),part.prediction.to_numpy(),part.baseline_prediction.to_numpy(),part.business_id.to_numpy(),1000)})
    quarter=pd.to_datetime(joined.date).dt.to_period('Q').astype(str);blocks=[g.index.to_numpy() for _,g in joined.groupby(quarter,sort=True)];rng=np.random.default_rng(42);values=[]
    for _ in range(1000):
        idx=np.concatenate([blocks[k] for k in rng.integers(0,len(blocks),len(blocks))]);p=joined.iloc[idx];values.append(independent_metrics(p.label,p.prediction)['macro_f1']-independent_metrics(p.label,p.baseline_prediction)['macro_f1'])
    class_rows=[]
    confidence=joined[['p0','p1','p2']].max(axis=1).to_numpy();order=np.argsort(-confidence,kind='stable')
    for coverage in [.5,.8,1.]:
        accepted=np.zeros(len(joined),bool);accepted[order[:int(np.ceil(len(joined)*coverage))]]=True
        for label in [0,1,2]:
            population=joined.label.to_numpy()==label;mask=accepted&population;class_rows.append({'requested_descriptive_coverage':coverage,'true_star_proxy_class':label,'class_reviews':int(population.sum()),'retained_reviews':int(mask.sum()),'class_coverage':float(mask.sum()/population.sum()),'retained_error':float((joined.loc[mask,'prediction']!=label).mean()) if mask.any() else None})
    save('confirmation_sensitivity',{'status':'post-confirmation exploratory sensitivity; no model reselection','reviewer_overlap_with_fitting_reviews':int(joined.user_hash.isin(fit_users).sum()),'reviewer_overlap_with_any_phase1':int(joined.user_hash.isin(all_users).sum()),'subgroup_comparisons':rows,'time_block_difference_ci95':np.quantile(values,[.025,.975]).tolist(),'time_blocks':len(blocks),'classwise_descriptive_risk':class_rows,'limitations':'Only four quarters; time-block interval is discrete and weakly identified. Subgroup intervals unadjusted exploratory. Descriptive rank-based coverage is not a threshold chosen for deployment. Same reviewer may visit multiple businesses, so restaurant disjointness does not imply reviewer disjointness.'})
    print('Reviewer, length, explicit-rating and four-quarter sensitivities executed',flush=True)

if __name__=='__main__':run()
