"""Metrics, dependence-aware intervals, multiplicity, and leakage checks."""
from __future__ import annotations
import numpy as np
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, confusion_matrix,
    f1_score, precision_score, recall_score, log_loss, roc_auc_score)

def validate_cohort(df):
    if df.review_id.duplicated().any() or df.text_hash.duplicated().any():
        raise ValueError('Duplicate review identity or normalized text')
    order=['train','development','calibration','test']
    bounds=[]
    for s in order:
        part=df[(df.split==s)&~df.unseen]
        if len(part)==0:
            raise ValueError(f'Empty seen-business {s} split')
        bounds.append((part.date.min(),part.date.max()))
    if any(a[1]>=b[0] for a,b in zip(bounds,bounds[1:])):
        raise ValueError('Chronological leakage')
    if set(df.loc[df.unseen,'business_id']) & set(df.loc[~df.unseen,'business_id']):
        raise ValueError('Business-group contamination')
    if (df.groupby('duplicate_component').split.nunique()>1).any():
        raise ValueError('Screened near duplicate crosses chronological splits')
    return {'chronological':True,'group_disjoint':True,'review_unique':True,'normalized_text_unique':True,'screened_near_duplicate_cross_split':False}

def calibration_error(y,p,bins=10):
    p=np.asarray(p); y=np.asarray(y); confidence=p.max(1); correct=p.argmax(1)==y
    edges=np.linspace(0,1,bins+1); result=[]; ece=0.
    for i in range(bins):
        mask=(confidence>=edges[i]) & ((confidence<edges[i+1]) if i<bins-1 else confidence<=1)
        n=int(mask.sum())
        if n:
            acc=float(correct[mask].mean()); conf=float(confidence[mask].mean()); ece+=n/len(y)*abs(acc-conf)
            result.append({'bin':i,'n':n,'accuracy':acc,'confidence':conf})
    return float(ece),result

def metrics(y,pred,probs=None):
    y=np.asarray(y); pred=np.asarray(pred)
    d={'n':len(y),'macro_f1':float(f1_score(y,pred,labels=[0,1,2],average='macro',zero_division=0)),
       'accuracy':float(accuracy_score(y,pred)), 'balanced_accuracy':float(balanced_accuracy_score(y,pred)),
       'macro_precision':float(precision_score(y,pred,labels=[0,1,2],average='macro',zero_division=0)),
       'macro_recall':float(recall_score(y,pred,labels=[0,1,2],average='macro',zero_division=0)),
       'per_class_f1':f1_score(y,pred,labels=[0,1,2],average=None,zero_division=0).tolist(),
       'confusion_matrix':confusion_matrix(y,pred,labels=[0,1,2]).tolist()}
    if probs is not None:
        probs=np.clip(np.asarray(probs,dtype=np.float64),1e-12,1); probs/=probs.sum(1,keepdims=True)
        d.update(nll=float(log_loss(y,probs,labels=[0,1,2])),brier=float(np.mean(np.sum((probs-np.eye(3)[y])**2,axis=1))))
        d['ece'],d['reliability_bins']=calibration_error(y,probs)
        d['auroc_ovr_macro']=float(roc_auc_score(y,probs,multi_class='ovr',average='macro')) if len(np.unique(y))==3 else None
    return d

def cm_f1(cm):
    cm=np.asarray(cm,dtype=float)
    num=2*np.diagonal(cm,axis1=-2,axis2=-1)
    den=cm.sum(-1)+cm.sum(-2)
    return np.divide(num,den,out=np.zeros_like(num),where=den>0).mean(-1)

def cluster_bootstrap(y,a,b,groups,reps=1000,seed=42):
    """Paired restaurant-cluster bootstrap; repeated seeds are not replicates."""
    y=np.asarray(y); a=np.asarray(a); b=np.asarray(b); groups=np.asarray(groups)
    unique,idx=np.unique(groups,return_inverse=True)
    cms=[]
    for pred in [a,b]:
        block=np.zeros((len(unique),3,3),dtype=np.int64)
        np.add.at(block,(idx,y,pred),1); cms.append(block)
    rng=np.random.default_rng(seed)
    draws=rng.integers(0,len(unique),size=(reps,len(unique)))
    scores=[cm_f1(cm[draws].sum(1)) for cm in cms]
    differences=scores[0]-scores[1]
    estimate=float(cm_f1(cms[0].sum(0))-cm_f1(cms[1].sum(0)))
    # Centered two-sided bootstrap null test; uncertainty is conditional on the cohort.
    p=float((1+np.sum(np.abs(differences-estimate)>=abs(estimate)))/(reps+1))
    return {'clusters':len(unique),'replicates':reps,'seed':seed,'macro_f1_a':float(cm_f1(cms[0].sum(0))), 'macro_f1_b':float(cm_f1(cms[1].sum(0))),
            'a_ci95':np.quantile(scores[0],[.025,.975]).tolist(),'b_ci95':np.quantile(scores[1],[.025,.975]).tolist(),
            'paired_difference':estimate,'difference_ci95':np.quantile(differences,[.025,.975]).tolist(),'centered_bootstrap_p':p}

def holm(pvalues):
    p=np.asarray(pvalues); order=np.argsort(p); adjusted=np.zeros(len(p)); last=0.
    for k,i in enumerate(order):
        last=max(last,min(1.,(len(p)-k)*p[i])); adjusted[i]=last
    return adjusted.tolist()

def selective(y,probs,cal_probs,coverage=.8):
    y=np.asarray(y); probs=np.asarray(probs)
    confidence=probs.max(1); threshold=float(np.quantile(cal_probs.max(1),1-coverage,method='higher'))
    retained=confidence>=threshold; err=(probs.argmax(1)!=y).astype(float)
    order=np.argsort(-confidence,kind='stable'); risk=np.cumsum(err[order])/np.arange(1,len(y)+1)
    return {'calibration_threshold':threshold,'calibration_target_coverage':coverage,'test_coverage':float(retained.mean()),
            'test_error':float(err[retained].mean()) if retained.any() else None,'aurc':float(risk.mean()),
            'risk_coverage':[{'coverage':float((i+1)/len(y)),'risk':float(risk[i])} for i in np.unique(np.linspace(0,len(y)-1,min(100,len(y)),dtype=int))],
            'per_class':[{'class':k,'n':int((y==k).sum()),'retained':int(((y==k)&retained).sum()),'error':float(err[(y==k)&retained].mean()) if ((y==k)&retained).any() else None} for k in range(3)]}
