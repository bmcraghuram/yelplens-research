"""Rolling-origin inexpensive head updates with explicit matched label budgets."""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.special import softmax
from sklearn.linear_model import LogisticRegression
from .common import ROOT,protocol,write_json,digest,profile
from .sentiment import fit_temperature
from .evaluation import metrics,cluster_bootstrap,holm

def run(df,stage,embeddings):
    p=protocol(); train=((df.split=='train')&~df.unseen).to_numpy(); cal=((df.split=='calibration')&~df.unseen).to_numpy(); y=df.label.to_numpy()
    quarter=pd.to_datetime(df.date).dt.to_period('Q').astype(str).to_numpy()
    base=LogisticRegression(C=1.,max_iter=300,random_state=42).fit(embeddings[train],y[train])
    initial_temp=fit_temperature(np.log(np.clip(base.predict_proba(embeddings[cal]),1e-12,1)),y[cal])
    ref=embeddings[train].mean(0)
    drift_score=lambda idx:float(np.linalg.norm(embeddings[idx].mean(0)-ref))
    dev_scores=[drift_score((quarter==q)&~df.unseen.to_numpy()) for q in sorted(set(quarter[cal])) if ((quarter==q)&~df.unseen.to_numpy()).sum()>=30]
    threshold=float(np.quantile(dev_scores,.75)) if dev_scores else float('inf')
    timeline=sorted(set(quarter[(df.split=='test').to_numpy()]))
    records=[];prediction_rows=[]
    with profile(stage+'_adaptation'):
        for policy in ['frozen','periodic','drift_update','drift_recalibrate','drift_recent_only']:
            model=base; temp=initial_temp; acquired=[]; updates=0
            for j,q in enumerate(timeline):
                current=(quarter==q)&~df.unseen.to_numpy(); previous=sorted(set(quarter[quarter<q]))[-1]
                available=np.flatnonzero((quarter==previous)&~df.unseen.to_numpy())
                score=drift_score(available) if len(available) else 0.
                triggered=(policy=='periodic' and j in (1,3)) or (policy.startswith('drift') and j>0 and score>threshold)
                did_update=False; seconds=0.
                if triggered and updates<2:
                    ids=sorted(available,key=lambda i:digest('42|labels|'+df.iloc[i].review_id))[:p['update_label_budget']]
                    ids=sorted(ids,key=lambda i:(df.iloc[i].date,df.iloc[i].review_id))
                    # Labels are acquired only after observing the previous quarter's drift.
                    if len(ids)>=30 and len(np.unique(y[ids]))==3:
                        import time
                        start=time.perf_counter(); acquired.extend(ids); updates+=1; did_update=True
                        if policy=='drift_recalibrate':
                            temp=fit_temperature(np.log(np.clip(base.predict_proba(embeddings[ids]),1e-12,1)),y[ids])
                        else:
                            fit_ids=np.array(ids) if policy=='drift_recent_only' else np.concatenate([np.flatnonzero(train),np.array(acquired)])
                            # Split acquired labels chronologically for head fit vs recalibration.
                            head_ids=np.setdiff1d(fit_ids,np.array(ids)[-max(10,len(ids)//5):])
                            recal_ids=np.array(ids)[-max(10,len(ids)//5):]
                            model=LogisticRegression(C=1.,max_iter=300,random_state=42).fit(embeddings[head_ids],y[head_ids])
                            temp=fit_temperature(np.log(np.clip(model.predict_proba(embeddings[recal_ids]),1e-12,1)),y[recal_ids])
                        seconds=time.perf_counter()-start
                if not current.any():continue
                probs=softmax(np.log(np.clip(model.predict_proba(embeddings[current]),1e-12,1))/temp,axis=1)
                export=df.loc[current,['review_id','business_id','date','label']].copy();export['policy']=policy;export['quarter']=q;export['prediction']=probs.argmax(1)
                for k in range(3):export[f'p{k}']=probs[:,k]
                prediction_rows.append(export)
                records.append({'policy':policy,'quarter':q,'previous_quarter':previous,'decision_score':score,'development_threshold':threshold if np.isfinite(threshold) else None,'updated':did_update,'updates_so_far':updates,'labels_acquired':len(set(acquired)),'update_cpu_wall_seconds':seconds,**metrics(y[current],probs.argmax(1),probs)})
    all_predictions=pd.concat(prediction_rows,ignore_index=True);all_predictions.to_parquet(ROOT/f'research/results/{stage}/adaptation_predictions.parquet',index=False)
    overall=[];comparisons=[]
    for policy,g in all_predictions.groupby('policy'):
        overall.append({'policy':policy,'worst_quarter_macro_f1':min(r['macro_f1'] for r in records if r['policy']==policy),'labels_acquired':max(r['labels_acquired'] for r in records if r['policy']==policy),'update_count':max(r['updates_so_far'] for r in records if r['policy']==policy),**metrics(g.label.to_numpy(),g.prediction.to_numpy(),g[['p0','p1','p2']].to_numpy())})
        if policy!='frozen':
            paired=g.merge(all_predictions[all_predictions.policy=='frozen'][['review_id','prediction']],on='review_id',suffixes=('_policy','_frozen'),validate='one_to_one')
            comparisons.append({'policy':policy,'baseline':'frozen',**cluster_bootstrap(paired.label.to_numpy(),paired.prediction_policy.to_numpy(),paired.prediction_frozen.to_numpy(),paired.business_id.to_numpy(),p['bootstrap_replicates'])})
    for row,adjusted in zip(comparisons,holm([r['centered_bootstrap_p'] for r in comparisons])):row['holm_p']=adjusted
    write_json(ROOT/f'research/results/{stage}/adaptation.json',{'protocol':'maximum two updates, <=500 previous-quarter labels each; frozen encoder; fixed C=1; periodic quarter indices1/3; drift threshold from calibration-period quarters only','budget_caveat':'Policies share the same maximum label/update budget; use reported realized labels/updates to determine which comparisons are actually cost matched. Unequal-cost superiority is not established. Fixed initial/calibration labels are common to all policies.','results':records,'overall':overall,'paired_vs_frozen':comparisons,'not_executed':['seed sensitivity for update policies','additional realized-cost-matched schedule if realized budgets differ']})
    return records
