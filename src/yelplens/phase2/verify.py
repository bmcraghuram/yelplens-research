"""Independent Phase2 evidence checks; never changes Phase1 evidence."""
import numpy as np
import pandas as pd
from yelplens.common import ROOT,read_json,filehash
from yelplens.verification import independent_metrics
from .core import OUT,inputs,save,frozen

def check_metrics(frame,summary):
    observed=independent_metrics(frame.label.tolist(),frame.prediction.tolist(),frame[['p0','p1','p2']].to_numpy())
    delta={k:abs(observed[k]-summary[k]) for k in ['macro_f1','accuracy','nll','brier']}
    if max(delta.values())>1e-8:raise ValueError(f'Independent numerical discrepancy: {delta}')
    if len(frame)!=summary['n']:raise ValueError('Prediction count differs')
    return {'n':len(frame),'discrepancies':delta}

def independent_mae_ci(frame,a,b,reps=1000):
    """Rebuild restaurant weighted paired errors without the production helper."""
    rows=frame.dropna(subset=['outcome',a,b]);groups=sorted(rows.business_id.unique());blocks=[]
    for business in groups:
        g=rows[rows.business_id==business];delta=abs(g[a]-g.outcome)-abs(g[b]-g.outcome)
        blocks.append((float(delta.sum()),len(g)))
    blocks=np.asarray(blocks);rng=np.random.default_rng(42);values=[]
    for _ in range(reps):
        selected=blocks[rng.integers(0,len(blocks),len(blocks))];values.append(selected[:,0].sum()/selected[:,1].sum())
    return float(blocks[:,0].sum()/blocks[:,1].sum()),np.quantile(values,[.025,.975]).tolist()

def run():
    frozen();df,_=inputs();checks=[];preserved=read_json(OUT/'phase1_preservation.json')
    for r in preserved:
        if filehash(ROOT/r['path'])!=r['sha256']:raise ValueError('Phase1 artifact changed: '+r['path'])
    checks.append({'phase1_preserved_files':len(preserved)})
    confirmation=pd.read_parquet(ROOT/'data/processed/phase2_confirmation.parquet')
    assert confirmation.review_id.is_unique and confirmation.text_hash.is_unique
    assert not set(confirmation.business_id)&set(df.business_id)
    assert not set(confirmation.review_id)&set(df.review_id)
    assert not set(confirmation.text_hash)&set(df.text_hash)
    record=read_json(OUT/'adaptation_confirmation.json')
    for row in record['results']:
        p=pd.read_parquet(OUT/('confirmation_predictions_'+row['model']+'.parquet'))
        assert set(p.review_id)==set(confirmation.review_id)
        joined=p.merge(confirmation[['review_id','label','business_id','date']],on='review_id',suffixes=('','_source'),validate='one_to_one')
        for col in ['label','business_id','date']:assert (joined[col]==joined[col+'_source']).all()
        checks.append({'confirmation_model':row['model'],**check_metrics(p,row)})
    selection=read_json(OUT/'pre_confirmation_freeze.json')
    assert selection['selection_sha256']==filehash(OUT/'adaptation_selection.json')
    assert selection['amendment_sha256']==filehash(ROOT/'configs/phase2_development_amendment.yaml')
    policies=pd.read_parquet(OUT/'policy_predictions.parquet');monitor=read_json(OUT/'monitoring.json')
    for row in monitor['overall']:
        p=policies[policies.policy==row['policy']];assert p.review_id.is_unique
        checks.append({'policy':row['policy'],**check_metrics(p,row)})
    for row in monitor['policies']:
        if row['latest_acquired_date'] is not None:assert row['latest_acquired_date'][:7]<=row['label_latest_allowed_month']
        assert row['updates']<=row['maximum_updates']
    matched_path=OUT/'matched_budget.json'
    if matched_path.exists():
        matched=read_json(matched_path);p=pd.read_parquet(OUT/'matched_periodic_predictions.parquet')
        checks.append({'matched_periodic':True,**check_metrics(p,matched['periodic_metrics'])})
        assert matched['labels_each']==matched['composite_metrics']['labels']
        assert matched['updates_each']==matched['composite_metrics']['updates']
        for row in matched['periodic_timeline']:
            if row['latest_acquired_date'] is not None:assert row['latest_acquired_date'][:7]<=row['label_latest_allowed_month']
        pair=policies[policies.policy=='composite_budget1'].merge(p[['review_id','prediction']],on='review_id',suffixes=('_composite','_periodic'),validate='one_to_one').reset_index(drop=True)
        blocks=[g.index.to_numpy() for _,g in pair.groupby('business_id',sort=True)];rng=np.random.default_rng(42);differences=[]
        y=pair.label.to_numpy();pa=pair.prediction_composite.to_numpy();pb=pair.prediction_periodic.to_numpy()
        for _ in range(1000):
            ix=np.concatenate([blocks[k] for k in rng.integers(0,len(blocks),len(blocks))]);differences.append(independent_metrics(y[ix],pa[ix])['macro_f1']-independent_metrics(y[ix],pb[ix])['macro_f1'])
        assert np.allclose(np.quantile(differences,[.025,.975]),matched['paired_composite_minus_periodic']['difference_ci95'],atol=1e-12)
    business=pd.read_parquet(OUT/'business_predictions.parquet');work=df.assign(quarter=pd.to_datetime(df.date).dt.to_period('Q').astype(str));report=read_json(OUT/'business.json')
    for row in business.itertuples():
        origin=pd.Period(row.origin,freq='Q');assert str(origin+1)==row.outcome_quarter
        current=work[(work.business_id==row.business_id)&(work.quarter==row.origin)]
        future=work[(work.business_id==row.business_id)&(work.quarter==row.outcome_quarter)]
        history=work[(work.business_id==row.business_id)&(work.quarter<=row.origin)]
        assert len(current)>=5 and len(current)==row.n
        assert len(future)==row.future_n
        assert abs((history.stars<=2).mean()-row.historical_average)<1e-12
        if len(future):assert abs((future.stars<=2).mean()-row.outcome)<1e-12
        else:assert pd.isna(row.outcome)
    for row in report['lineage']:assert row['latest_training_outcome']<=row['origin']
    observed=business[business.outcome.notna()]
    for row in report['results']:
        if row['minimum_origin_reviews']!=5:continue
        error=observed[row['model']]-observed.outcome
        assert abs(abs(error).mean()-row['mae'])<1e-12
        assert abs(np.sqrt((error**2).mean())-row['rmse'])<1e-12
        selected=[]
        for _,g in business.groupby('origin'):selected.extend(g.sort_values(row['model'],ascending=False,kind='stable').index[:10].tolist())
        alerts=business.loc[selected];resolved=alerts[alerts.outcome.notna()];tp=int((resolved.outcome>=.4).sum())
        assert len(selected)==row['alerts'] and len(resolved)==row['resolved_alerts']
        assert len(alerts)-len(resolved)==row['unresolved_alerts']
        if len(resolved):assert abs(tp/len(resolved)-row['alert_precision'])<1e-12
        assert abs(tp/len(alerts)-row['precision_lower_bound'])<1e-12
    intervals=[]
    for row in report['paired_comparisons']:
        if row['minimum_origin_reviews']!=5:continue
        point,ci=independent_mae_ci(business,row['model'],row['baseline'])
        assert abs(point-row['mae_a_minus_b'])<1e-12
        assert np.allclose(ci,row['cluster_ci95'],atol=1e-12)
        intervals.append({'model':row['model'],'baseline':row['baseline'],'difference':point,'ci95':ci})
    # Independently rebuild the confirmation paired cluster-F1 interval from review rows.
    a=pd.read_parquet(OUT/('confirmation_predictions_'+record['selected_before_confirmation']+'.parquet'))
    b=pd.read_parquet(OUT/('confirmation_predictions_'+record['matched_baseline']+'.parquet'))
    joined=a.merge(b[['review_id','prediction']],on='review_id',suffixes=('_a','_b'));unique=sorted(joined.business_id.unique());blocks=[]
    for _,g in joined.groupby('business_id',sort=True):
        matrices=[]
        for col in ['prediction_a','prediction_b']:
            cm=np.zeros((3,3),int)
            for actual,pred in zip(g.label,g[col]):cm[actual,pred]+=1
            matrices.append(cm)
        blocks.append(matrices)
    blocks=np.asarray(blocks);rng=np.random.default_rng(42);differences=[]
    def f1(cm):
        return sum(2*cm[k,k]/(cm[k].sum()+cm[:,k].sum()) if cm[k].sum()+cm[:,k].sum() else 0 for k in range(3))/3
    for _ in range(1000):
        summed=blocks[rng.integers(0,len(unique),len(unique))].sum(0);differences.append(f1(summed[0])-f1(summed[1]))
    interval=np.quantile(differences,[.025,.975]).tolist()
    assert np.allclose(interval,record['paired']['difference_ci95'],atol=1e-12)
    result={'status':'passed','metric_checks':checks,'business_forecast_rows':len(business),'business_observed_rows':len(observed),'independent_business_intervals':intervals,'independent_confirmation_difference_ci95':interval,'phase1_files_unchanged':len(preserved),'implementation':'Plain Python confusion counting/logarithms; independently grouped cluster error sums and row-derived confusion matrices. No production metric helpers used.','limitations':'Does not establish semantic validity of topic labels or correctness of absent human annotations.'}
    save('independent_verification',result);print('Phase2 independent numerical and integrity verification passed',flush=True);return result

if __name__=='__main__':run()
