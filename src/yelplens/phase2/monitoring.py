"""Development-normalized drift comparisons, real-review diagnostics and budgeted updates."""
import time
import numpy as np
import pandas as pd
from scipy.spatial.distance import cosine
from scipy.special import softmax
from scipy.stats import spearmanr
from sklearn.kernel_approximation import RBFSampler
from sklearn.linear_model import LogisticRegression
from yelplens.common import ROOT,digest,profile
from yelplens.drift import js_divergence
from yelplens.evaluation import metrics,cluster_bootstrap,holm,calibration_error
from yelplens.sentiment import fit_temperature
from .core import OUT,inputs,config,save,frozen

def score_features(E,T,P,reference):
    confidence=P.max(1);hist=np.histogram(confidence,bins=np.linspace(0,1,6))[0]+.5;hist=hist/hist.sum();old=reference['confidence_hist']
    return np.array([float(cosine(E.mean(0),reference['centroid'])),js_divergence(T.mean(0),reference['topics']),float(np.mean(-np.sum(P*np.log(np.clip(P,1e-12,1)),axis=1))),float(np.sum((hist-old)*np.log(hist/old)))])

def detector_data(df,E):
    preds=pd.read_parquet(ROOT/'research/results/main/predictions_word_logistic.parquet');P=preds[['raw_p0','raw_p1','raw_p2']].to_numpy();T=pd.read_parquet(ROOT/'research/results/main/topic_assignments_nmf.parquet')[[f'topic_{k}' for k in range(8)]].to_numpy();T=T/np.maximum(T.sum(1,keepdims=True),1e-12)
    ref=(df.date.str[:4]=='2018').to_numpy()&~df.unseen.to_numpy();hist=np.histogram(P[ref].max(1),bins=np.linspace(0,1,6))[0]+.5;reference={'centroid':E[ref].mean(0),'topics':T[ref].mean(0),'confidence_hist':hist/hist.sum()}
    Z=RBFSampler(gamma=.5,n_components=64,random_state=42).fit_transform(E);rows=[]
    for month,g in df[~df.unseen].groupby(df.date.str[:7]):
        idx=g.index.to_numpy()
        if len(idx)<30:continue
        scores=score_features(E[idx],T[idx],P[idx],reference);err=P[idx].argmax(1)!=g.label.to_numpy();ece,_=calibration_error(g.label.to_numpy(),P[idx])
        rows.append({'month':month,'n':len(idx),'semantic':scores[0],'topic':scores[1],'uncertainty':scores[2],'psi':scores[3],'mmd':float(np.square(Z[idx].mean(0)-Z[ref].mean(0)).sum()),'error':float(err.mean()),'ece':ece})
    timeline=pd.DataFrame(rows);dev=timeline[timeline.month.str.startswith('2019')];components=['semantic','topic','uncertainty'];mu=dev[components].mean().to_numpy();sd=dev[components].std(ddof=0).to_numpy();sd=np.maximum(sd,1e-8);normalized=(timeline[components].to_numpy()-mu)/sd
    timeline['composite']=normalized.mean(1)
    for removed in range(3):timeline['without_'+components[removed]]=np.delete(normalized,removed,axis=1).mean(1)
    # Ordered Page-Hinkley upward cumulative deviation, fixed reference from development.
    baseline=float(dev.uncertainty.mean());state=0.;ordered=[]
    for row in timeline.itertuples():
        if row.month<'2019-01':ordered.append(0.);continue
        state=max(0.,state+row.uncertainty-baseline-.005);ordered.append(state)
    timeline['page_hinkley']=ordered;names=components+['mmd','psi','composite','without_semantic','without_topic','without_uncertainty','page_hinkley']
    thresholds={name:float(timeline.loc[timeline.month.str.startswith('2020'),name].quantile(.75)) for name in names}
    for name in names:timeline[name+'_alert']=timeline[name]>thresholds[name]
    timeline['future_error']=timeline.error.shift(-1)
    performance=[]
    for name in names:
        test=timeline[timeline.month.str.startswith('2021')];valid=test.future_error.notna();rho=spearmanr(test.loc[valid,name],test.loc[valid,'future_error']).statistic
        performance.append({'detector':name,'2021_alerts':int(test[name+'_alert'].sum()),'2021_windows':len(test),'association_with_next_month_error_spearman':float(rho) if np.isfinite(rho) else None,'interpretation':'Natural events have no ground-truth drift onset; alerts are not automatically false or true.'})
    timeline.to_parquet(OUT/'detector_timeline.parquet',index=False);save('detector_freeze',{'normalization_year':2019,'threshold_year':2020,'threshold_quantile':.75,'means':mu.tolist(),'std':sd.tolist(),'thresholds':thresholds,'components':components,'PageHinkley':'fixed-reference cumulative upward deviation, delta.005; not ADWIN','performance':performance})
    return timeline,thresholds,reference,mu,sd,T,P

def diagnostics(df,E,reference,mu,sd,T,P,thresholds):
    pool=np.flatnonzero((df.date.str[:4]=='2019')&~df.unseen);negative=pool[df.iloc[pool].label.to_numpy()==0];records=[]
    for size in [50,200]:
        for seed in [21,42,123]:
            rng=np.random.default_rng(seed);flags={name:[] for name in ['semantic','topic','uncertainty','composite','without_semantic','without_topic','without_uncertainty']}
            for step in range(20):
                # Resample actual restaurant blocks; enriched condition explicitly diagnostic.
                source=pool if step<10 else negative;businesses=np.unique(df.iloc[source].business_id);parts=[]
                while sum(map(len,parts))<size:
                    b=rng.choice(businesses);available=source[df.iloc[source].business_id.to_numpy()==b];parts.append(rng.choice(available,min(5,len(available)),replace=True))
                idx=np.concatenate(parts)[:size];raw=score_features(E[idx],T[idx],P[idx],reference);z=(raw[:3]-mu)/sd;scores={'semantic':raw[0],'topic':raw[1],'uncertainty':raw[2],'composite':z.mean(),'without_semantic':z[1:].mean(),'without_topic':z[[0,2]].mean(),'without_uncertainty':z[:2].mean()}
                for name,value in scores.items():flags[name].append(bool(value>thresholds[name]))
            for name,values in flags.items():
                delays=np.flatnonzero(values[10:]);records.append({'detector':name,'size':size,'seed':seed,'stable_false_alert_fraction':float(np.mean(values[:10])),'detected':bool(len(delays)),'delay_batches':int(delays[0]) if len(delays) else None})
    return records

def policies(df,E,timeline,thresholds):
    quarter=pd.to_datetime(df.date).dt.to_period('Q').astype(str);month=df.date.str[:7];y=df.label.to_numpy();train=((df.split=='train')&~df.unseen).to_numpy();cal=np.flatnonzero((df.split=='calibration')&~df.unseen);base=LogisticRegression(C=1.,max_iter=300,random_state=42).fit(E[train],y[train]);baseT=fit_temperature(np.log(np.clip(base.predict_proba(E[cal]),1e-12,1)),y[cal]);rows=[];predictions=[]
    for kind,cap in [('frozen',0)]+[(kind,cap) for kind in ['periodic','rolling','semantic','uncertainty_recalibrate','composite'] for cap in [1,2]]:
        model=base;temperature=baseT;acquired=[];updates=0;triggers=0;recalibrations=0;name=f'{kind}_budget{cap}'
        for j,q in enumerate(['2021Q1','2021Q2','2021Q3','2021Q4']):
            origin=pd.Period(q,freq='Q').start_time;previous_months=pd.period_range(origin.to_period('M')-3,origin.to_period('M')-1,freq='M').astype(str);past=timeline[timeline.month.isin(previous_months)]
            metric='uncertainty' if kind=='uncertainty_recalibrate' else kind
            trigger=j in [1,3] if kind in ['periodic','rolling'] else bool(j>0 and metric in thresholds and (past[metric]>thresholds[metric]).any())
            triggers+=int(trigger);updated=False;seconds=0.;latest_allowed=(origin.to_period('M')-2).strftime('%Y-%m');available=np.flatnonzero((month>=previous_months[0])&(month<=latest_allowed)&~df.unseen)
            if trigger and updates<cap:
                selected=sorted(available,key=lambda i:digest('phase2-labels|'+df.iloc[i].review_id))[:500];selected=sorted(set(selected)-set(acquired),key=lambda i:df.iloc[i].date)
                if len(selected)>=30 and len(np.unique(y[selected]))==3:
                    start=time.perf_counter();acquired.extend(selected);updates+=1;updated=True;recalibrations+=1
                    if kind=='uncertainty_recalibrate':temperature=fit_temperature(np.log(np.clip(model.predict_proba(E[selected]),1e-12,1)),y[selected])
                    else:
                        ncal=max(15,len(selected)//5);recal=np.array(selected[-ncal:]);head_new=np.setdiff1d(acquired,recal)
                        fitting=head_new if kind=='rolling' else np.concatenate([np.flatnonzero(train),head_new]);model=LogisticRegression(C=1.,max_iter=300,random_state=42).fit(E[fitting],y[fitting]);temperature=fit_temperature(np.log(np.clip(model.predict_proba(E[recal]),1e-12,1)),y[recal])
                    seconds=time.perf_counter()-start
            current=np.flatnonzero((quarter==q)&~df.unseen);prob=softmax(np.log(np.clip(model.predict_proba(E[current]),1e-12,1))/temperature,axis=1);pred=prob.argmax(1);calprob=softmax(np.log(np.clip(model.predict_proba(E[cal]),1e-12,1))/temperature,axis=1);cutoff=np.quantile(calprob.max(1),.2);accepted=prob.max(1)>=cutoff
            export=df.iloc[current][['review_id','business_id','date','label']].copy();export['policy']=name;export['prediction']=pred
            for k in range(3):export[f'p{k}']=prob[:,k]
            predictions.append(export);rows.append({'policy':name,'kind':kind,'maximum_updates':cap,'quarter':q,'trigger':trigger,'updated':updated,'updates':updates,'recalibrations':recalibrations,'trigger_count':triggers,'labels':len(acquired),'label_latest_allowed_month':latest_allowed,'latest_acquired_date':df.iloc[acquired].date.max() if acquired else None,'update_seconds':seconds,'coverage':float(accepted.mean()),'selective_error':float((pred[accepted]!=y[current][accepted]).mean()) if accepted.any() else None,**metrics(y[current],pred,prob)})
    allpred=pd.concat(predictions,ignore_index=True);allpred.to_parquet(OUT/'policy_predictions.parquet',index=False);overall=[];comparisons=[]
    for name,g in allpred.groupby('policy'):
        own=[r for r in rows if r['policy']==name];overall.append({'policy':name,'labels':own[-1]['labels'],'updates':own[-1]['updates'],'triggers':own[-1]['trigger_count'],'recalibrations':own[-1]['recalibrations'],'worst_quarter_f1':min(r['macro_f1'] for r in own),**metrics(g.label.to_numpy(),g.prediction.to_numpy(),g[['p0','p1','p2']].to_numpy())})
    for a in [r for r in overall if r['policy'].startswith(('semantic','composite','uncertainty'))]:
        controls=[r for r in overall if r['policy'].startswith(('periodic','frozen')) and r['labels']==a['labels'] and r['updates']==a['updates']]
        for b in controls[:1]:
            pair=allpred[allpred.policy==a['policy']].merge(allpred[allpred.policy==b['policy']][['review_id','prediction']],on='review_id',suffixes=('_a','_b'),validate='one_to_one');comparisons.append({'a':a['policy'],'b':b['policy'],'realized_labels':a['labels'],'realized_updates':a['updates'],**cluster_bootstrap(pair.label.to_numpy(),pair.prediction_a.to_numpy(),pair.prediction_b.to_numpy(),pair.business_id.to_numpy(),1000)})
    for row,p in zip(comparisons,holm([r['centered_bootstrap_p'] for r in comparisons])):row['holm_p']=p
    return rows,overall,comparisons

def run():
    frozen();df,E=inputs();t=time.perf_counter()
    with profile('phase2_detectors_policies'):
        timeline,thresholds,reference,mu,sd,T,P=detector_data(df,E);diagnostic=diagnostics(df,E,reference,mu,sd,T,P,thresholds);rows,overall,comparisons=policies(df,E,timeline,thresholds)
    save('monitoring',{'diagnostic':diagnostic,'policies':rows,'overall':overall,'matched_budget_comparisons':comparisons,'seconds':time.perf_counter()-t,'interpretation':'Exploratory2021 evaluation on previously inspected era. Detector weights/threshold normalization uses2019/2020 only. Diagnostic low-rating enrichment resamples actual reviews and is not a natural event. One completed month of simulated proxy-label delay; label cost is processed star-proxy examples, not fabricated human annotations. No covariate-to-concept-drift inference.'})
    print('Detector diagnostics and matched-budget policies executed',flush=True)

if __name__=='__main__':run()
