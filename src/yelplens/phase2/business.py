"""Timestamp-audited business backtesting with historical eligibility only."""
import time
import numpy as np
import pandas as pd
import joblib
from scipy.stats import spearmanr
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge,ElasticNet
from sklearn.ensemble import HistGradientBoostingRegressor
from yelplens.common import ROOT,profile
from yelplens.impact import paired_mae_interval
from .core import OUT,inputs,save,config,frozen

def make_panel(df,E):
    """All current-quarter features precede next-quarter outcomes; no future-support filter."""
    work=df.copy();work['quarter']=pd.to_datetime(work.date).dt.to_period('Q');work['negative']=(work.stars<=2).astype(int)
    raw=pd.read_parquet(ROOT/'research/results/main/predictions_word_logistic.parquet');ctx=pd.read_parquet(ROOT/'research/results/main/predictions_contextual_logistic.parquet');topics=pd.read_parquet(ROOT/'research/results/main/topic_assignments_nmf.parquet')
    assert np.array_equal(raw.review_id,df.review_id) and np.array_equal(ctx.review_id,df.review_id) and np.array_equal(topics.review_id,df.review_id)
    # Raw probabilities avoid using a2020-fitted calibrator before2020 ends.
    probabilities=raw[['raw_p0','raw_p1','raw_p2']].to_numpy();work['nlp_negative']=probabilities[:,0];work['ctx_negative']=ctx.raw_p0
    work['confidence']=probabilities.max(1);work['entropy']=-np.sum(probabilities*np.log(np.clip(probabilities,1e-12,1)),axis=1)
    for k in range(8):work[f'topic_{k}']=topics[f'topic_{k}'].to_numpy()
    rows=[]
    for business,g in work.groupby('business_id',sort=True):
        q=g.groupby('quarter');quarterly=q.agg(n=('stars','size'),neg_count=('negative','sum'),star_sum=('stars','sum'),nlp_negative=('nlp_negative','mean'),ctx_negative=('ctx_negative','mean'),confidence=('confidence','mean'),entropy=('entropy','mean'))
        for k in range(8):quarterly[f'topic_{k}']=q[f'topic_{k}'].mean()
        grid=pd.period_range(g.quarter.min(),pd.Period('2021Q4'),freq='Q');quarterly=quarterly.reindex(grid);quarterly[['n','neg_count','star_sum']]=quarterly[['n','neg_count','star_sum']].fillna(0)
        quarterly['hist_n']=quarterly.n.cumsum();quarterly['hist_negative']=quarterly.neg_count.cumsum()/quarterly.hist_n.clip(lower=1);quarterly['negative']=quarterly.neg_count/quarterly.n.replace(0,np.nan);quarterly['rating']=quarterly.star_sum/quarterly.n.replace(0,np.nan)
        quarterly['rolling_negative']=quarterly.neg_count.rolling(2,min_periods=1).sum()/quarterly.n.rolling(2,min_periods=1).sum().clip(lower=1);quarterly['seasonal_negative']=quarterly.negative.shift(3).fillna(quarterly.hist_negative)
        quarterly['volume_change']=(quarterly.n-quarterly.n.shift(1).fillna(0))/(quarterly.n.shift(1).fillna(0)+1)
        quarterly['future_n']=quarterly.n.shift(-1);quarterly['outcome']=quarterly.negative.shift(-1)
        centers={str(period):E[g.index[g.quarter==period]].mean(0) for period in g.quarter.unique()}
        for period,row in quarterly.iterrows():
            if period<pd.Period('2019Q1') or period>pd.Period('2021Q3'):continue
            previous=centers.get(str(period-1));current=centers.get(str(period));semantic=float(np.linalg.norm(current-previous)) if previous is not None and current is not None else 0.
            old=quarterly.loc[period-1,[f'topic_{k}' for k in range(8)]].to_numpy(float) if period-1 in quarterly.index else np.zeros(8)
            now=row[[f'topic_{k}' for k in range(8)]].to_numpy(float);difference=float(np.linalg.norm(np.nan_to_num(now)-np.nan_to_num(old)))
            record=row.to_dict();record.update(business_id=business,origin=str(period),outcome_quarter=str(period+1),city=g.city.iloc[0],categories=g.categories.iloc[0],semantic_drift=semantic,topic_drift=difference);rows.append(record)
    return pd.DataFrame(rows)

def candidate(key):
    if key.startswith('ridge'):model=Ridge(alpha=float(key.split(':')[1]))
    elif key.startswith('elastic'):model=ElasticNet(alpha=float(key.split(':')[1]),l1_ratio=.5,max_iter=2000,random_state=42)
    else:model=HistGradientBoostingRegressor(max_iter=60,max_depth=2,min_samples_leaf=10,learning_rate=.08,random_state=42)
    return make_pipeline(SimpleImputer(strategy='median',keep_empty_features=True),StandardScaler(),model)

def forecast(panel,features,key,origins,support):
    outputs=[];lineage=[];last_model=None
    for origin in origins:
        now=pd.Period(origin,freq='Q');training=panel[(pd.PeriodIndex(panel.outcome_quarter,freq='Q')<=now)&(panel.n>=support)&panel.outcome.notna()]
        testing=panel[(panel.origin==origin)&(panel.n>=support)].copy()
        if len(training)<30 or testing.empty:continue
        model=candidate(key);model.fit(training[features],training.outcome);testing['forecast']=np.clip(model.predict(testing[features]),0,1);outputs.append(testing);last_model=model
        lineage.append({'origin':origin,'training_rows':len(training),'latest_training_outcome':training.outcome_quarter.max(),'current_eligible_rows':len(testing),'future_observed_rows':int(testing.outcome.notna().sum()),'future_zero_or_missing':int(testing.outcome.isna().sum())})
    return (pd.concat(outputs,ignore_index=True) if outputs else pd.DataFrame()),lineage,last_model

def losses(frame,prediction,threshold=.4):
    observed=frame[frame.outcome.notna()].copy();diff=observed[prediction]-observed.outcome;chosen=[]
    # Capacity is assigned using information available at origin, including cases
    # whose future outcome will be unavailable. Never replace unresolved alerts.
    for _,g in frame.groupby('origin'):chosen.extend(g.nlargest(min(10,len(g)),prediction).index.tolist())
    resolved=[i for i in chosen if i in observed.index];unresolved=len(chosen)-len(resolved)
    alert=observed.outcome>=threshold;selected=observed.index.isin(resolved);fp=int((~alert&selected).sum());tp=int((alert&selected).sum());negatives=int((~alert).sum());rank=spearmanr(observed[prediction],observed.outcome).statistic if len(observed)>2 else np.nan
    return {'eligible_rows':len(frame),'evaluated_rows':len(observed),'future_outcome_coverage':len(observed)/max(1,len(frame)),'restaurants':int(observed.business_id.nunique()),'mae':float(np.abs(diff).mean()),'rmse':float(np.sqrt(np.square(diff).mean())),'ranking_spearman':float(rank) if np.isfinite(rank) else None,'alert_precision':tp/len(resolved) if resolved else None,'false_discovery_fraction':fp/len(resolved) if resolved else None,'false_positive_rate':fp/max(1,negatives),'alerts':len(chosen),'resolved_alerts':len(resolved),'unresolved_alerts':unresolved,'precision_lower_bound':tp/max(1,len(chosen)),'precision_upper_bound':(tp+unresolved)/max(1,len(chosen)),'lead_time':'next calendar quarter','alert_threshold':threshold,'alert_population':'top ten among historically eligible restaurants before observing future availability; precision/FPR conditional on resolved outcomes; bounds cover all issued alerts'}

def run():
    frozen();df,E=inputs();p=config()['business'];panel=make_panel(df,E);panel.to_parquet(OUT/'business_panel.parquet',index=False)
    history=['n','negative','rating','hist_negative','hist_n','rolling_negative','seasonal_negative','volume_change'];topic=[f'topic_{k}' for k in range(8)]
    sets={'history':history,'topics':history+topic,'contextual_sentiment':history+['ctx_negative'],'nlp_uncertainty':history+topic+['nlp_negative','ctx_negative','confidence','entropy'],'nlp_drift':history+topic+['nlp_negative','ctx_negative','confidence','entropy','semantic_drift','topic_drift']}
    grids=['ridge:1','ridge:10','ridge:100','elastic:0.001','elastic:0.01','histogram'];dev_origins=['2019Q4','2020Q1','2020Q2','2020Q3'];test_origins=['2020Q4','2021Q1','2021Q2','2021Q3'];selections={};trials=[];start=time.perf_counter()
    with profile('phase2_business_development'):
        for name,features in sets.items():
            choices=[]
            for key in grids:
                out,_,_=forecast(panel,features,key,dev_origins,5)
                if out.empty:continue
                value=losses(out,'forecast')['mae'];choices.append((value,key));trials.append({'feature_group':name,'learner':key,'development_mae':value})
            selections[name]=min(choices)[1]
    save('business_selection',{'selections':selections,'development_trials':trials,'development_outcome_year':2020,'test_outcome_year':2021,'selected_before_test_results':True})
    all_results=[];comparisons=[];sensitivities=[];saved=[];lineage=[];models=ROOT/'models/phase2';models.mkdir(exist_ok=True)
    with profile('phase2_business_evaluation'):
        for support in [3,5,10]:
            base=panel[panel.origin.isin(test_origins)&(panel.n>=support)].copy();base['historical_average']=base.hist_negative;base['rolling_average']=base.rolling_negative;base['seasonal_naive']=base.seasonal_negative
            for name,features in sets.items():
                out,lines,model=forecast(panel,features,selections[name],test_origins,support)
                base=base.merge(out[['business_id','origin','forecast']].rename(columns={'forecast':name}),on=['business_id','origin'],how='inner',validate='one_to_one');lineage.extend([{'group':name,'support':support,**r} for r in lines])
                if support==5:joblib.dump(model,models/f'business_{name}.joblib')
            names=['historical_average','rolling_average','seasonal_naive']+list(sets)
            for name in names:all_results.append({'model':name,'minimum_origin_reviews':support,**losses(base,name)})
            observed=base[base.outcome.notna()].rename(columns={'outcome':'future_negative'})
            for name in sets:
                for baseline in ['historical_average','history']:
                    if name==baseline:continue
                    ci=paired_mae_interval(observed,name,baseline,1000);comparisons.append({'model':name,'baseline':baseline,'minimum_origin_reviews':support,**ci})
            if support==5:
                saved.append(base)
                for threshold in [.3,.4,.5]:
                    for name in names:sensitivities.append({'analysis':'alert_threshold','model':name,**losses(base,name,threshold)})
                for future_support in [1,5,10]:
                    subset=base[base.future_n>=future_support]
                    for name in names:
                        if subset.outcome.notna().sum()>5:sensitivities.append({'analysis':'future_support','future_min':future_support,'model':name,**losses(subset,name)})
                for label,mask in [('small_history',base.hist_n<100),('larger_history',base.hist_n>=100),('Mexican',base.categories.str.split(', ').map(lambda x:'Mexican' in x)),('American (Traditional)',base.categories.str.contains('American \\(Traditional\\)',regex=True))]:
                    subset=base[mask]
                    if subset.outcome.notna().sum()>=15:
                        for name in names:sensitivities.append({'analysis':'subgroup','subgroup':label,'model':name,**losses(subset,name)})
    pd.concat(saved,ignore_index=True).to_parquet(OUT/'business_predictions.parquet',index=False)
    primary=next(c for c in comparisons if c['model']=='nlp_drift' and c['baseline']=='historical_average' and c['minimum_origin_reviews']==5);baseline=next(r for r in all_results if r['model']=='historical_average' and r['minimum_origin_reviews']==5)
    relative=-primary['mae_a_minus_b']/baseline['mae'];save('business',{'results':all_results,'paired_comparisons':comparisons,'sensitivities':sensitivities,'lineage':lineage,'seconds':time.perf_counter()-start,'relative_primary_MAE_reduction':relative,'primary_success':relative>=.05 and primary['cluster_ci95'][1]<0,'eligibility':'Current-quarter review support only; missing future outcomes explicitly counted and never set to zero','historical_average_definition':'cumulative review-weighted negative proportion over2015 through origin; stronger than Phase1 equal-quarter mean since2019','NLP_timestamps':'Raw uncalibrated pretrained-classifier outputs, train-only topics; no2020 calibration used for2020 development forecasts','interpretation':'Previously inspected era: exploratory backtest. No revenue or deployed benefit. Future-observed losses still condition on outcome availability.'})
    print('Phase2 business backtesting finished',flush=True)

if __name__=='__main__':run()
