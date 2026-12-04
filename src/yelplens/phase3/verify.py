"""Independent Phase3 arithmetic and timeline checks from saved row-level evidence."""
import numpy as np
import pandas as pd
from yelplens.common import ROOT,read_json,filehash
from yelplens.verification import independent_metrics
from yelplens.evaluation import validate_cohort,holm
from .core import OUT,save,preserve
from .cohort import FEATURES,LABELS

def independent_seed_intervals(frame,a_names,b_names,reps=1000):
    """Resample review indices by restaurant and count each seed using bincount."""
    a=frame[frame.model==a_names[0]].reset_index(drop=True);ids=a.review_id;y=a.label.to_numpy();groups=[g.index.to_numpy() for _,g in a.groupby('business_id',sort=True)];pa=[];pb=[]
    for names,dest in [(a_names,pa),(b_names,pb)]:
        for name in names:dest.append(frame[frame.model==name].set_index('review_id').loc[ids].prediction.to_numpy())
    def f1(actual,pred):
        cm=np.bincount(actual*3+pred,minlength=9).reshape(3,3);return np.array([2*cm[k,k]/(cm[k].sum()+cm[:,k].sum()) if cm[k].sum()+cm[:,k].sum() else 0. for k in range(3)])
    rng=np.random.default_rng(42);draws=[]
    for _ in range(reps):
        ix=np.concatenate([groups[k] for k in rng.integers(0,len(groups),len(groups))]);draws.append(np.mean([f1(y[ix],p[ix])-f1(y[ix],q[ix]) for p,q in zip(pa,pb)],axis=0))
    draws=np.asarray(draws);return np.quantile(draws.mean(1),[.025,.975]).tolist(),np.quantile(draws,[.025,.975],axis=0).T.tolist()

def independent_mae(frame,a,b):
    frame=frame[frame.outcome.notna()].copy();error=np.abs(frame[a]-frame.outcome)-np.abs(frame[b]-frame.outcome);groups=[]
    for business,g in frame.groupby('business_id',sort=True):
        values=error.loc[g.index];groups.append((values.sum(),len(values)))
    groups=np.asarray(groups);rng=np.random.default_rng(42);draws=[]
    for _ in range(1000):
        selected=groups[rng.integers(0,len(groups),len(groups))];draws.append(selected[:,0].sum()/selected[:,1].sum())
    return float(error.mean()),np.quantile(draws,[.025,.975]).tolist()

def run():
    unchanged=preserve();main=pd.read_parquet(ROOT/'data/processed/main.parquet');validate_cohort(main);p=pd.read_parquet(OUT/'neutral_retrospective_predictions.parquet');summary=read_json(OUT/'neutral_retrospective.json');selection=read_json(OUT/'neutral_selection.json');lock=read_json(OUT/'retrospective_selection_freeze.json');assert lock['selection_sha256']==filehash(OUT/'neutral_selection.json') and lock['reliability_rules_sha256']==filehash(OUT/'reliability_rules.json');checks=[]
    for row in summary['results']:
        group=row['group']=='unseen_restaurant';part=p[(p.model==row['model'])&(p.unseen==group)];assert part.review_id.is_unique;source=main[(main.split=='test')&(main.unseen==group)];joined=part.merge(source[['review_id','label','date','business_id']],on='review_id',suffixes=('','_source'),validate='one_to_one');assert len(joined)==len(source)
        for name in ['label','date','business_id']:assert (joined[name]==joined[name+'_source']).all()
        m=independent_metrics(part.label,part.prediction,part[['p0','p1','p2']].to_numpy());delta={name:abs(m[name]-row[name]) for name in ['macro_f1','accuracy','nll','brier']};assert max(delta.values())<1e-8;checks.append({'model':row['model'],'group':row['group'],'n':len(part),'absolute_differences':delta})
    intervals=[]
    for row in summary['comparisons']:
        group=row['group']=='unseen_restaurant';part=p[p.unseen==group];anames=[f'{selection["selected_method"]}_3000_{s}' for s in [21,42,123]];bnames=[f'{row["baseline"]}_3000_{s}' for s in [21,42,123]];macro,classes=independent_seed_intervals(part,anames,bnames);assert np.allclose(macro,row['macro_difference_ci95'],atol=1e-12) and np.allclose(classes,row['class_difference_ci95'],atol=1e-12);intervals.append({'group':row['group'],'baseline':row['baseline'],'macro_ci95':macro,'class_ci95':classes})
    save('retrospective_multiplicity',{'scope':'four exploratory subgroup/head comparisons; not new-cohort confirmatory tests','rows':[dict(row,holm_p=adjusted) for row,adjusted in zip(summary['comparisons'],holm([r['centered_bootstrap_p'] for r in summary['comparisons']]))]})
    features=pd.read_parquet(FEATURES);assert 'label' not in features and 'stars' not in features and features.review_id.is_unique and features.text_hash.is_unique and features.component.is_unique
    previous=pd.concat([main,pd.read_parquet(ROOT/'data/processed/pilot.parquet'),pd.read_parquet(ROOT/'data/processed/phase2_confirmation.parquet')],ignore_index=True)
    assert not set(features.review_id)&set(previous.review_id) and not set(features.business_id)&set(previous.business_id) and not set(features.text_hash)&set(previous.text_hash)
    membership=read_json(OUT/'confirmation_membership.json');assert filehash(FEATURES)==membership['features_sha256'] and filehash(LABELS)==membership['sealed_labels_sha256']
    # Deliberately do not deserialize sealed labels here.
    business_checks=[]
    if (OUT/'business_sensitivity.json').exists():
        business=read_json(OUT/'business_sensitivity.json');forecast=pd.read_parquet(OUT/'business_sensitivity_predictions.parquet');work=main.assign(q=pd.to_datetime(main.date).dt.to_period('Q').astype(str));counts=work.assign(neg=(work.stars<=2).astype(int)).groupby(['business_id','q']).agg(n=('stars','size'),neg=('neg','sum'))
        for r in forecast.itertuples():
            origin=pd.Period(r.origin,freq='Q');assert str(origin+r.horizon)==r.outcome_quarter and r.n>=r.support;n=0;neg=0
            for k in range(1,r.horizon+1):
                key=(r.business_id,str(origin+k))
                if key in counts.index:n+=int(counts.loc[key,'n']);neg+=int(counts.loc[key,'neg'])
            assert n==r.future_n
            if n:assert abs(neg/n-r.outcome)<1e-12
            else:assert pd.isna(r.outcome)
        for r in business['lineage']:assert r['latest_training_outcome']<=r['origin']
        for r in business['results']:
            part=forecast[(forecast.horizon==r['horizon'])&(forecast.support==r['support'])];valid=part[part.outcome.notna()];assert abs(np.mean(abs(valid[r['model']]-valid.outcome))-r['mae'])<1e-12
            selected=[]
            for _,g in part.groupby('origin'):selected.extend(g.sort_values(r['model'],ascending=False,kind='stable').head(10).index)
            alerts=part.loc[selected];assert len(alerts)==r['alerts'] and int(alerts.outcome.isna().sum())==r['unresolved_alerts']
        for r in business['comparisons']:
            part=forecast[(forecast.horizon==r['horizon'])&(forecast.support==r['support'])];effect,ci=independent_mae(part,r['model'],r['baseline']);assert abs(effect-r['mae_a_minus_b'])<1e-12 and np.allclose(ci,r['cluster_ci95'],atol=1e-12);business_checks.append({'horizon':r['horizon'],'support':r['support'],'model':r['model'],'ci95':ci})
    report={'status':'passed','prior_files_unchanged':len(unchanged),'prediction_metric_checks':checks,'independent_seed_aware_intervals':intervals,'independent_business_intervals':business_checks,'new_confirmation_features_verified':len(features),'new_confirmation_labels_deserialized':False,'limitations':'Near-duplicate screening is approximate and not an exhaustive semantic-duplicate guarantee. Labels remain sealed. Main-era evaluations are retrospective; no new confirmatory success declared.'};save('independent_verification',report);print('Independent Phase3 verification passed:',len(checks),'metric rows;',len(business_checks),'business intervals; new labels stay sealed',flush=True);return report

if __name__=='__main__':run()
