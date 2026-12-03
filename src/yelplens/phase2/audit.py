"""Read-only numerical re-audit; Phase1 files are never overwritten."""
import json
import numpy as np
import pandas as pd
from yelplens.common import ROOT,read_json,filehash,digest
from yelplens.verification import independent_metrics
from yelplens.phase2.core import OUT,save,inputs

def run():
    OUT.mkdir(parents=True,exist_ok=True);snapshot=[]
    for folder in ['research/results/main','research/results/pilot','models/main','models/pilot','research/reports']:
        snapshot.extend({'path':str(f.relative_to(ROOT)),'sha256':filehash(f),'bytes':f.stat().st_size} for f in (ROOT/folder).rglob('*') if f.is_file())
    save('phase1_preservation',snapshot);df,E=inputs();summary=read_json(ROOT/'research/results/main/sentiment.json');checks=[]
    for r in summary['results']:
        p=pd.read_parquet(ROOT/f"research/results/main/predictions_{r['model']}.parquet");part=p[(p.split==r['split'])&(p.unseen if r['group']=='unseen' else ~p.unseen)]
        probs=part[['p0','p1','p2']].to_numpy() if 'p0' in part else None;observed=independent_metrics(part.label.tolist(),part.prediction.tolist(),probs)
        delta={k:abs(r[k]-observed[k]) for k in ['macro_f1','accuracy','nll','brier'] if k in observed}
        assert max(delta.values())<1e-9;assert set(p.review_id)==set(df.review_id)
        checks.append({'model':r['model'],'split':r['split'],'group':r['group'],'n':len(part),'maximum_discrepancy':max(delta.values())})
    business=pd.read_parquet(ROOT/'research/results/main/business_predictions.parquet');impact=read_json(ROOT/'research/results/main/impact.json');quarters=pd.to_datetime(df.date).dt.to_period('Q').astype(str)
    for r in business.itertuples():
        future=df[(df.business_id==r.business_id)&(quarters==r.outcome_quarter)];assert len(future)==r.future_n;assert abs((future.stars<=2).mean()-r.future_negative)<1e-12
    for r in impact['results']:assert abs(np.abs(business[r['model']]-business.future_negative).mean()-r['mae'])<1e-12
    adapt=read_json(ROOT/'research/results/main/adaptation.json');topics=read_json(ROOT/'research/results/main/topics.json');unc=read_json(ROOT/'research/results/main/uncertainty.json')
    save('phase1_audit',{'status':'independently_recomputed','metric_checks':checks,'source':read_json(ROOT/'data_manifest.json'),'cohort':read_json(ROOT/'research/results/main/cohort.json'),'best_learned_temporal':max((r for r in summary['results'] if r['split']=='test' and r['group']=='temporal'),key=lambda r:r['macro_f1']),'weakest_overall':'majority; weakest learned word naive Bayes','business_recomputed_rows':len(business),'adaptation_costs':[{'policy':r['policy'],'updates':r['update_count'],'labels':r['labels_acquired']} for r in adapt['overall']],'topic_quality':[{'method':r['method'],'diversity':r['topic_diversity_top10'],'coherence':r['umass_development_document_cooccurrence']} for r in topics['results']],'class_failure':[r for r in unc['results'] if r['model']=='word_logistic' and r['group']=='temporal' and r['confidence_method']=='maximum_probability'],'weaknesses':['Phase1 final data already inspected: exploratory reuse only','Forecast baseline historical mean weights observed quarters equally, not reviews','Business evaluation conditions on future support','Forecast NLP calibrator uses2020 labels: only forecasts after2020 are deployable','SVM calibration can change decisions','Metric bootstrap percentile intervals and centered bootstrap p values are not exact inversions','Some MLP/NMF fits reached fixed iteration caps','Existing annotation template reveals model predictions: new blinded study required','Existing newer-head window ablation inactive because drift never triggered','No additional encoders cached; dependency/access must be demonstrated']})
    print('Phase1 read-only numerical audit passed',len(checks),'metric rows',flush=True)

if __name__=='__main__':run()
