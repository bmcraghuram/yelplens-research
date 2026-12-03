"""Calibration-period-only confidence policies with paired cluster uncertainty."""
import numpy as np
from .common import ROOT,write_json,protocol,profile

def accepted_interval(errors,accepted,groups,reps=1000):
    unique,ix=np.unique(groups,return_inverse=True);values=np.zeros((len(unique),3))
    np.add.at(values,(ix,np.zeros(len(ix),dtype=int)),errors*accepted)
    np.add.at(values,(ix,np.ones(len(ix),dtype=int)),accepted)
    np.add.at(values,(ix,np.full(len(ix),2)),1)
    rng=np.random.default_rng(42);draws=rng.integers(0,len(unique),size=(reps,len(unique)));sums=values[draws].sum(1)
    risks=sums[:,0]/np.maximum(sums[:,1],1);coverage=sums[:,1]/sums[:,2]
    return {'error_cluster_ci95':np.quantile(risks,[.025,.975]).tolist(),'coverage_cluster_ci95':np.quantile(coverage,[.025,.975]).tolist(),'restaurants':len(unique)}

def run(df,stage,E,predictions):
    p=protocol();train=((df.split=='train')&~df.unseen).to_numpy();cal=((df.split=='calibration')&~df.unseen).to_numpy();y=df.label.to_numpy()
    prototypes=np.stack([E[train&(y==k)].mean(0) for k in range(3)])
    records=[]
    with profile(stage+'_uncertainty'):
        for model in ['word_logistic','contextual_logistic','fusion_logistic']:
            if model not in predictions:continue
            pred,prob=predictions[model];ordered=np.sort(prob,axis=1)
            scores={'maximum_probability':prob.max(1),'negative_entropy':np.sum(prob*np.log(np.clip(prob,1e-12,1)),axis=1),'top_two_margin':ordered[:,-1]-ordered[:,-2],'prototype_proximity':-np.linalg.norm(E-prototypes[pred],axis=1)}
            for method,score in scores.items():
                threshold=float(np.quantile(score[cal],.2,method='higher'))
                for group,test in [('temporal',((df.split=='test')&~df.unseen).to_numpy()),('unseen',((df.split=='test')&df.unseen).to_numpy())]:
                    if test.sum()<10:continue
                    accepted=score[test]>=threshold;err=(pred[test]!=y[test]).astype(float);order=np.argsort(-score[test],kind='stable');risks=np.cumsum(err[order])/np.arange(1,test.sum()+1)
                    rec={'model':model,'confidence_method':method,'group':group,'test_n':int(test.sum()),'calibration_threshold':threshold,'test_coverage':float(accepted.mean()),'test_selective_error':float(err[accepted].mean()) if accepted.any() else None,'full_error':float(err.mean()),'aurc':float(risks.mean()),'error_at_exact_80pct_test_ranking':float(risks[max(0,int(.8*len(risks))-1)]),**accepted_interval(err,accepted,df.loc[test,'business_id'].to_numpy(),p['bootstrap_replicates'])}
                    rec['per_class']=[{'class':k,'n':int((y[test]==k).sum()),'accepted':int(((y[test]==k)&accepted).sum()),'coverage':float(accepted[y[test]==k].mean()) if (y[test]==k).any() else None,'error':float(err[(y[test]==k)&accepted].mean()) if ((y[test]==k)&accepted).any() else None} for k in range(3)]
                    for entry in rec['per_class']:
                        mask=y[test]==entry['class']
                        if mask.any():entry.update(accepted_interval(err[mask],accepted[mask],df.loc[test,'business_id'].to_numpy()[mask],p['bootstrap_replicates']))
                    targets=[];cal_order=np.argsort(-score[cal],kind='stable');cal_error=(pred[cal]!=y[cal])[cal_order];cal_risk=np.cumsum(cal_error)/np.arange(1,len(cal_error)+1)
                    for target_error in [.1,.2]:
                        qualifying=np.flatnonzero(cal_risk<=target_error)
                        if len(qualifying):
                            cutoff=float(score[cal][cal_order[qualifying[-1]]]);keep=score[test]>=cutoff
                            targets.append({'target_calibration_error':target_error,'calibration_selected_threshold':cutoff,'test_coverage':float(keep.mean()),'test_error':float(err[keep].mean()) if keep.any() else None})
                        else:targets.append({'target_calibration_error':target_error,'calibration_selected_threshold':None,'test_coverage':0.,'test_error':None})
                    rec['empirical_calibration_error_targets']=targets
                    records.append(rec)
    classwise=[]
    for model in ['word_logistic','contextual_logistic','fusion_logistic']:
        if model not in predictions:continue
        for group,test in [('temporal',((df.split=='test')&~df.unseen).to_numpy()),('unseen',((df.split=='test')&df.unseen).to_numpy())]:
            probs=predictions[model][1][test]
            for k in range(3):
                truth=(y[test]==k).astype(float);score=probs[:,k];ece=0.
                for lo,hi in zip(np.linspace(0,1,11)[:-1],np.linspace(0,1,11)[1:]):
                    inside=(score>=lo)&(score<hi if hi<1 else score<=hi)
                    if inside.any():ece+=inside.mean()*abs(truth[inside].mean()-score[inside].mean())
                classwise.append({'model':model,'group':group,'class':k,'n':len(truth),'positives':int(truth.sum()),'ovr_ece':float(ece),'ovr_brier':float(np.mean((score-truth)**2))})
    write_json(ROOT/f'research/results/{stage}/uncertainty.json',{'threshold_data':'dedicated calibration only, target80% coverage; error targets.1/.2 use empirical calibration risk, not a finite-sample guarantee; final ranking curve is evaluation only','prototype_data':'training-only rating-class means in frozen normalized embedding space','results':records,'classwise_calibration':classwise,'limitations':'Intervals cluster restaurants, not time shocks. No finite-sample risk guarantee or automatic preservation of calibration under shift is claimed. Zero-accepted bootstrap draws are assigned zero empirical error and should not be overinterpreted when coverage is tiny.'})
