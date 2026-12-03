"""Next-quarter outcome backtesting with information available at origin only."""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error,mean_squared_error
from .common import ROOT,protocol,write_json,profile

def construct_panel(df,probabilities,topic_assignments,min_reviews=5):
    work=df.copy(); work['quarter']=pd.to_datetime(work.date).dt.to_period('Q'); work['negative']=(work.label==0).astype(float)
    work['confidence']=probabilities.max(1); work['pred_negative']=probabilities[:,0]; work['uncertain']=(work.confidence<.8).astype(float)
    for i in range(topic_assignments.shape[1]): work[f'topic_{i}']=topic_assignments[:,i]
    # 2019 onward: NLP features are out of sample relative to frozen <=2018 heads.
    work=work[work.quarter>=pd.Period('2019Q1')]
    group=work.groupby(['business_id','quarter'])
    panel=group.agg(n=('label','size'),negative=('negative','mean'),rating=('stars','mean'),pred_negative=('pred_negative','mean'),uncertain=('uncertain','mean'),confidence=('confidence','mean'))
    for i in range(topic_assignments.shape[1]): panel[f'topic_{i}']=group[f'topic_{i}'].mean()
    panel=panel.reset_index().sort_values(['business_id','quarter'])
    g=panel.groupby('business_id'); panel['past_negative']=g.negative.transform(lambda s:s.expanding().mean())
    adjacent=(panel.quarter==g.quarter.shift(1)+1)
    panel['recent_negative']=np.where(adjacent,(panel.negative+g.negative.shift(1))/2,panel.negative)
    panel['negative_change']=g.negative.diff().where(adjacent,0).fillna(0); panel['confidence_change']=g.confidence.diff().where(adjacent,0).fillna(0)
    outcomes=panel[['business_id','quarter','negative','n']].copy(); outcomes['quarter']=outcomes.quarter-1
    outcomes=outcomes.rename(columns={'negative':'future_negative','n':'future_n'})
    panel=panel.merge(outcomes,on=['business_id','quarter'],how='inner',validate='one_to_one')
    return panel[(panel.n>=min_reviews)&(panel.future_n>=min_reviews)].copy()

def paired_mae_interval(rows,a,b,reps=1000):
    # Each restaurant is resampled as one unit, preserving its repeated quarters.
    diff=np.abs(rows[a]-rows.future_negative)-np.abs(rows[b]-rows.future_negative)
    block=pd.DataFrame({'business':rows.business_id,'d':diff}).groupby('business').d.agg(['sum','count'])
    if len(block)<2:return None
    rng=np.random.default_rng(42); sims=[]
    for _ in range(reps):
        sample=block.iloc[rng.integers(0,len(block),len(block))]; sims.append(float(sample['sum'].sum()/sample['count'].sum()))
    return {'mae_a_minus_b':float(diff.mean()),'cluster_ci95':np.quantile(sims,[.025,.975]).tolist(),'restaurants':len(block),'replicates':reps}

def run(df,stage,probs,topics):
    p=protocol(); panel=construct_panel(df,probs,topics,p['impact_min_reviews']); panel['origin']=panel.quarter.astype(str)
    panel['outcome_quarter']=(panel.quarter+1).astype(str)
    sets={'history':['negative','rating','n','past_negative','recent_negative'],
          'nlp':['negative','rating','n','past_negative','recent_negative','pred_negative']+[c for c in panel if c.startswith('topic_')],
          'nlp_uncertainty':['negative','rating','n','past_negative','recent_negative','pred_negative','uncertain','confidence','confidence_change','negative_change']+[c for c in panel if c.startswith('topic_')]}
    rows=[]; results=[]
    with profile(stage+'_business_backtest'):
        # Predict outcomes in 2021; both feature quarter and label horizon must be observable at origin.
        for origin in sorted(panel.loc[panel.quarter>=pd.Period('2020Q4'),'quarter'].unique()):
            training=panel[panel.quarter+1<=origin]; testing=panel[panel.quarter==origin].copy()
            if len(training)<30 or len(testing)<5:continue
            testing['historical_average']=testing.past_negative; testing['rolling_average']=testing.recent_negative
            for name,features in sets.items():
                model=make_pipeline(StandardScaler(),Ridge(alpha=10.))
                model.fit(training[features],training.future_negative)
                testing[name]=np.clip(model.predict(testing[features]),0,1)
            rows.append(testing)
    if rows:
        out=pd.concat(rows,ignore_index=True)
        for name in ['historical_average','rolling_average']+list(sets):
            truth=out.future_negative; pred=out[name]; alert=truth>=.4
            chosen=[]
            for _,quarter in out.groupby('origin'):
                chosen.extend(quarter.nlargest(min(10,len(quarter)),name).index.tolist())
            results.append({'model':name,'n_business_quarters':len(out),'restaurants':int(out.business_id.nunique()),'mae':float(mean_absolute_error(truth,pred)),'rmse':float(mean_squared_error(truth,pred)**.5),'precision_capacity10_per_quarter':float(alert.loc[chosen].mean()),'false_alert_proportion_capacity10':float((~alert.loc[chosen]).mean()),'lead_time':'one calendar quarter'})
        comparisons={'nlp_minus_history':paired_mae_interval(out,'nlp','history',p['bootstrap_replicates']),'nlp_uncertainty_minus_history':paired_mae_interval(out,'nlp_uncertainty','history',p['bootstrap_replicates'])}
        out.assign(quarter=out.quarter.astype(str)).to_parquet(ROOT/f'research/results/{stage}/business_predictions.parquet',index=False)
    else: comparisons={}
    write_json(ROOT/f'research/results/{stage}/impact.json',{'status':'executed' if results else 'insufficient_support','outcome':'subsequent quarter negative-rating proportion in the sampled review cohort, not all Yelp customers','minimum_current_and_future_reviews':p['impact_min_reviews'],'results':results,'comparisons':comparisons,'available_panel_rows':len(panel),'limitations':['sparse businesses excluded','natural cohort outcome subject to sampling error','no revenue or deployed business benefit measured','confidence .8 is protocol-fixed; alerts are exploratory','regularization fixed a priori; no complex learner search']})
    return results
