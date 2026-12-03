"""Recompute metrics directly from restricted saved predictions, independently."""
from __future__ import annotations
import math
import numpy as np
import pandas as pd
from .common import ROOT,read_json,write_json,fingerprint,filehash

def independent_metrics(labels,predictions,probabilities=None):
    """Plain counting/logarithms, no sklearn metric helpers."""
    cm=[[0]*3 for _ in range(3)]
    for actual,pred in zip(labels,predictions):cm[int(actual)][int(pred)]+=1
    f=[]
    for k in range(3):
        den=sum(cm[k])+sum(row[k] for row in cm)
        f.append(2*cm[k][k]/den if den else 0.)
    result={'macro_f1':sum(f)/3,'accuracy':sum(cm[k][k] for k in range(3))/len(labels),'confusion_matrix':cm}
    if probabilities is not None:
        probabilities=[[min(1.,max(1e-12,float(p))) for p in row] for row in probabilities]
        probabilities=[[p/sum(row) for p in row] for row in probabilities]
        result['nll']=-sum(math.log(max(1e-12,float(row[int(y)]))) for row,y in zip(probabilities,labels))/len(labels)
        result['brier']=sum(sum((float(row[k])-(k==int(y)))**2 for k in range(3)) for row,y in zip(probabilities,labels))/len(labels)
    return result

def verify(stage):
    root=ROOT/f'research/results/{stage}'; cohort=pd.read_parquet(ROOT/f'data/processed/{stage}.parquet'); summary=read_json(root/'sentiment.json'); checks=[]
    actual_fp=fingerprint(cohort)
    if actual_fp!=summary['cohort_fingerprint']:raise ValueError('Cohort fingerprint mismatch')
    for result in summary['results']:
        name=result['model']; df=pd.read_parquet(root/f'predictions_{name}.parquet')
        if set(df.review_id)!=set(cohort.review_id) or df.review_id.duplicated().any():raise ValueError('Prediction sample mismatch')
        merged=df.merge(cohort[['review_id','label','date','text_hash','business_id','split','unseen']],on='review_id',suffixes=('','_source'),validate='one_to_one')
        for col in ['label','date','text_hash','business_id','split','unseen']:
            if not merged[col].equals(merged[col+'_source']):raise ValueError(f'Prediction metadata differs: {col}')
        mask=(df.split==result['split']) & (df.unseen if result['group']=='unseen' else ~df.unseen)
        part=df[mask]; probs=part[['p0','p1','p2']].to_numpy() if 'p0' in part else None
        observed=independent_metrics(part.label.tolist(),part.prediction.tolist(),probs)
        if len(part)!=result['n']:raise ValueError('Prediction count mismatch')
        delta={k:abs(observed[k]-result[k]) for k in ['macro_f1','accuracy','nll','brier'] if k in observed}
        if max(delta.values())>1e-9 or observed['confusion_matrix']!=result['confusion_matrix']:raise ValueError('Independent metric discrepancy')
        checks.append({'model':name,'split':result['split'],'group':result['group'],'n':len(part),'absolute_metric_discrepancies':delta})
    for artifact,expected in summary['artifacts'].items():
        if filehash(ROOT/f'models/{stage}/{artifact}')!=expected:raise ValueError('Model artifact hash mismatch')
    write_json(root/'verification.json',{'status':'passed','cohort_fingerprint':actual_fp,'independent_metric_implementation':'plain Python counting and logarithms','checks':checks,'not_yet_independently_verified':['bootstrap interval calculations','topic assignments','drift intervals','business outcome metrics','dashboard numerical parity']})
    return checks

def verify_intervals_and_impact(stage):
    """Rebuild primary bootstrap intervals from review rows, plus future outcomes."""
    root=ROOT/f'research/results/{stage}';summary=read_json(root/'sentiment.json');checks=[]
    for contrast in summary['paired_comparisons']:
        if contrast['a']!='contextual_logistic' or contrast['b']!='word_logistic':continue
        a=pd.read_parquet(root/'predictions_contextual_logistic.parquet');b=pd.read_parquet(root/'predictions_word_logistic.parquet')
        a=a[(a.split=='test')&(a.unseen if contrast['group']=='unseen' else ~a.unseen)]
        rows=a[['review_id','business_id','label','prediction']].merge(b[['review_id','prediction']],on='review_id',suffixes=('_a','_b'),validate='one_to_one')
        groups=np.unique(rows.business_id);members=[np.flatnonzero(rows.business_id.to_numpy()==g) for g in groups]
        rng=np.random.default_rng(42);deltas=[]
        for _ in range(1000):
            draw=rng.integers(0,len(groups),size=len(groups));idx=np.concatenate([members[i] for i in draw]);y=rows.label.to_numpy()[idx];scores=[]
            for predcol in ['prediction_a','prediction_b']:
                pred=rows[predcol].to_numpy()[idx];cm=np.bincount(y*3+pred,minlength=9).reshape(3,3)
                score=0.
                for k in range(3):
                    denominator=int(cm[k,:].sum()+cm[:,k].sum());score+=2*int(cm[k,k])/denominator if denominator else 0.
                scores.append(score/3)
            deltas.append(scores[0]-scores[1])
        independent_ci=np.quantile(deltas,[.025,.975]);delta=float(np.max(abs(independent_ci-np.array(contrast['difference_ci95']))))
        if delta>1e-12:raise ValueError('Independent primary bootstrap interval discrepancy')
        checks.append({'type':'independent_review_level_cluster_bootstrap','group':contrast['group'],'replicates':1000,'maximum_interval_discrepancy':delta})
    business=root/'business_predictions.parquet';impact_path=root/'impact.json';cohort=pd.read_parquet(ROOT/f'data/processed/{stage}.parquet')
    if business.exists():
        forecasts=pd.read_parquet(business);reviews=cohort.assign(quarter=pd.to_datetime(cohort.date).dt.to_period('Q').astype(str))
        for row in forecasts.itertuples():
            future=reviews[(reviews.business_id==row.business_id)&(reviews.quarter==row.outcome_quarter)]
            observed=float((future.stars<=2).mean())
            if len(future)!=row.future_n or abs(observed-row.future_negative)>1e-12:raise ValueError('Business outcome horizon discrepancy')
            if pd.Period(row.origin,freq='Q')+1!=pd.Period(row.outcome_quarter,freq='Q'):raise ValueError('Business outcome is not adjacent calendar quarter')
        impact=read_json(impact_path)
        for result in impact['results']:
            diffs=[float(r[result['model']])-float(r['future_negative']) for r in forecasts.to_dict('records')]
            mae=sum(abs(x) for x in diffs)/len(diffs);rmse=math.sqrt(sum(x*x for x in diffs)/len(diffs))
            if max(abs(mae-result['mae']),abs(rmse-result['rmse']))>1e-12:raise ValueError('Independent business forecast metric discrepancy')
            checks.append({'type':'business_outcome_and_error_metrics','model':result['model'],'n':len(forecasts),'mae_discrepancy':abs(mae-result['mae']),'rmse_discrepancy':abs(rmse-result['rmse'])})
    write_json(root/'extended_verification.json',{'status':'passed','checks':checks,'remaining_limits':['Approximate near-duplicate recall is not guaranteed','Distribution-drift intervals are descriptive; no independent formal significance test claimed','Business MAE bootstrap not independently recomputed here']})
    return checks
