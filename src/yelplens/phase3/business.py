"""Targeted past-only NLP/shrinkage sensitivity; no complete historical rerun."""
import datetime as dt
import time
import numpy as np
import pandas as pd
from yelplens.common import ROOT,read_json,filehash,profile
from yelplens.phase2.business import forecast,losses
from yelplens.impact import paired_mae_interval
from .core import OUT,save,freeze
from .neutral import raw_probabilities

HISTORY=['n','negative','rating','hist_negative','hist_n','rolling_negative','seasonal_negative','volume_change']

def prepared_panel():
    main=pd.read_parquet(ROOT/'data/processed/main.parquet');E=np.load(ROOT/'data/processed/main_embeddings.npy');selected=read_json(OUT/'neutral_selection.json');trials=read_json(OUT/'neutral_trials.json');records=[r for r in trials if r['name'] in selected['selected_models']]
    # Temperatures fitted on2020 labels are intentionally not used for2020 forecasts.
    probabilities=np.mean([raw_probabilities(r,E,main.text) for r in records],axis=0)
    topics=pd.read_parquet(ROOT/'research/results/main/topic_assignments_nmf.parquet');assert np.array_equal(topics.review_id,main.review_id)
    weights=topics[[f'topic_{k}' for k in range(8)]].to_numpy();year=main.date.str[:4];top=np.argsort(weights[year=='2019'].mean(0))[-3:]
    work=main[['business_id','date','stars']].copy();work['origin']=pd.to_datetime(work.date).dt.to_period('Q').astype(str);work['new_negative']=probabilities[:,0];work['new_entropy']=-np.sum(probabilities*np.log(np.clip(probabilities,1e-12,1)),axis=1)
    for k in top:work[f'concern_negative_{k}']=weights[:,k]*probabilities[:,0]
    columns=['new_negative','new_entropy']+[f'concern_negative_{k}' for k in top];group=work.groupby(['business_id','origin'])[columns].mean().reset_index();panel=pd.read_parquet(ROOT/'research/results/phase2/business_panel.parquet').merge(group,on=['business_id','origin'],how='left',validate='one_to_one')
    for prior in [5,20]:panel[f'new_negative_s{prior}']=(panel.n*panel.new_negative+prior*panel.hist_negative)/(panel.n+prior)
    info={'sentiment_method':selected['selected_method'],'models':selected['selected_models'],'head_selection_year':2019,'raw_uncalibrated_features':True,'top_topic_ids_selected_from2019_prevalence':top.tolist(),'no2020_calibrator_in2020_features':True,'historical_panel_sha256':filehash(ROOT/'research/results/phase2/business_panel.parquet')}
    return panel,work,info

def horizon_panel(panel,work,horizon):
    if horizon==1:return panel.copy()
    counts=work.assign(negative=(work.stars<=2).astype(int)).groupby(['business_id','origin']).agg(count=('stars','size'),negative=('negative','sum'));result=panel.copy();targets=[];sizes=[];end=[]
    for row in result.itertuples():
        q=pd.Period(row.origin,freq='Q');total=0;negative=0
        for k in range(1,horizon+1):
            key=(row.business_id,str(q+k))
            if key in counts.index:total+=int(counts.loc[key,'count']);negative+=int(counts.loc[key,'negative'])
        targets.append(negative/total if total else np.nan);sizes.append(total);end.append(str(q+horizon))
    result['outcome']=targets;result['future_n']=sizes;result['outcome_quarter']=end
    return result[pd.PeriodIndex(result.outcome_quarter,freq='Q')<=pd.Period('2021Q4')].copy()

def run():
    freeze();start=time.perf_counter();panel,work,info=prepared_panel();panel.to_parquet(OUT/'business_sensitivity_panel.parquet',index=False);results=[];comparisons=[];lineage=[];saved=[];selections=[]
    sets={'history':HISTORY,'sentiment_s5':HISTORY+['new_negative_s5','new_entropy'],'sentiment_s20':HISTORY+['new_negative_s20','new_entropy'],'topic_negative':HISTORY+[f'concern_negative_{k}' for k in info['top_topic_ids_selected_from2019_prevalence']],'compact_nlp':HISTORY+['new_negative_s20','new_entropy']+[f'concern_negative_{k}' for k in info['top_topic_ids_selected_from2019_prevalence']]}
    with profile('phase3_business_sensitivity'):
        for horizon in [1,2]:
            cohort=horizon_panel(panel,work,horizon);dev=['2019Q4','2020Q1','2020Q2','2020Q3'] if horizon==1 else ['2019Q4','2020Q1','2020Q2'];test=['2020Q4','2021Q1','2021Q2','2021Q3'] if horizon==1 else ['2020Q4','2021Q1','2021Q2'];choices={};trials=[]
            for name,features in sets.items():
                for alpha in [10,100]:
                    out,_,_=forecast(cohort,features,'ridge:'+str(alpha),dev,5);value=losses(out,'forecast')['mae'];trials.append({'group':name,'alpha':alpha,'development_mae':value})
                choices[name]=min((r for r in trials if r['group']==name),key=lambda r:r['development_mae'])['alpha']
            selection={'horizon':horizon,'choices':choices,'development_trials':trials,'development_origins':dev,'evaluation_origins':test,'frozen_before_evaluation_utc':dt.datetime.now(dt.timezone.utc).isoformat()};selections.append(selection);save('business_sensitivity_selections',selections)
            for support in [3,5,10]:
                base=cohort[(cohort.origin.isin(test))&(cohort.n>=support)].copy();base['historical_average']=base.hist_negative
                if horizon==1 and support==5:
                    prior=pd.read_parquet(ROOT/'research/results/phase2/business_predictions.parquet');base=base.merge(prior[['business_id','origin','history']].rename(columns={'history':'strong_history'}),on=['business_id','origin'],how='inner',validate='one_to_one')
                else:
                    out,lines,_=forecast(cohort,HISTORY,'ridge:'+str(choices['history']),test,support);base=base.merge(out[['business_id','origin','forecast']].rename(columns={'forecast':'strong_history'}),on=['business_id','origin'],validate='one_to_one');lineage.extend([{'horizon':horizon,'support':support,'group':'strong_history',**r} for r in lines])
                for name in ['sentiment_s5','sentiment_s20','topic_negative','compact_nlp']:
                    out,lines,_=forecast(cohort,sets[name],'ridge:'+str(choices[name]),test,support);base=base.merge(out[['business_id','origin','forecast']].rename(columns={'forecast':name}),on=['business_id','origin'],validate='one_to_one');lineage.extend([{'horizon':horizon,'support':support,'group':name,**r} for r in lines])
                for name in ['historical_average','strong_history','sentiment_s5','sentiment_s20','topic_negative','compact_nlp']:results.append({'horizon':horizon,'support':support,'model':name,**losses(base,name)})
                observed=base[base.outcome.notna()].rename(columns={'outcome':'future_negative'})
                for name in ['sentiment_s5','sentiment_s20','topic_negative','compact_nlp']:
                    comparisons.append({'horizon':horizon,'support':support,'model':name,'baseline':'strong_history',**paired_mae_interval(observed,name,'strong_history',1000)})
                base['horizon']=horizon;base['support']=support;saved.append(base)
    pd.concat(saved,ignore_index=True).to_parquet(OUT/'business_sensitivity_predictions.parquet',index=False);original=read_json(ROOT/'research/results/phase2/business.json');base_old=next(r['mae'] for r in original['results'] if r['model']=='history' and r['minimum_origin_reviews']==5);base_new=next(r['mae'] for r in results if r['horizon']==1 and r['support']==5 and r['model']=='strong_history');assert abs(base_old-base_new)<1e-12
    primary=next(r for r in comparisons if r['horizon']==1 and r['support']==5 and r['model']=='compact_nlp');relative=-primary['mae_a_minus_b']/base_new
    primary_rows=next(g for g in saved if g.horizon.iloc[0]==1 and g.support.iloc[0]==5);observed=primary_rows[primary_rows.outcome.notna()];diagnostics={'median_future_reviews':float(observed.future_n.median()),'future_reviews_at_most3_fraction':float((observed.future_n<=3).mean()),'current_true_vs_predicted_negative_correlation':float(observed[['negative','new_negative']].corr().iloc[0,1]),'future_missing_rows':int(primary_rows.outcome.isna().sum()),'outcome_unweighted_restaurant_quarter_loss':True}
    record={'status':'executed bounded exploratory sensitivity','feature_provenance':info,'results':results,'comparisons':comparisons,'lineage':lineage,'diagnostics':diagnostics,'primary_relative_MAE_reduction':relative,'primary_success':relative>=.05 and primary['cluster_ci95'][1]<0,'seconds':time.perf_counter()-start,'interpretation':'No new confirmation sentiment labels used. Primary support5 one-quarter historical-model predictions are reused exactly. New features use only2018-trained,2019-selected raw head outputs; no2020 calibration leakage. Two-quarter forecasts start only after complete2020 tuning outcomes are available. Selection is development-only; exploratory intervals are unadjusted. No deployed or revenue benefit claimed.'};save('business_sensitivity',record);print('Targeted business sensitivity executed; prior baseline predictions preserved exactly',flush=True);return record

if __name__=='__main__':run()
