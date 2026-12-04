"""Calibration-set operating rules and explicit classwise selective risk."""
import numpy as np
from scipy.special import softmax
from yelplens.common import read_json,filehash,ROOT
from .core import OUT,save
from .neutral import frame_and_embeddings,raw_probabilities

METHODS=['maximum_probability','entropy','margin','prototype_distance']

def confidence_scores(prob,E,prototypes,method):
    if method=='maximum_probability':return prob.max(1)
    if method=='entropy':return np.sum(prob*np.log(np.clip(prob,1e-12,1)),axis=1)
    if method=='margin':
        top=np.sort(prob,axis=1)[:,-2:];return top[:,1]-top[:,0]
    if method=='prototype_distance':return -np.linalg.norm(E-prototypes[prob.argmax(1)],axis=1)
    raise ValueError('Unknown confidence method')

def selective_summary(y,prob,score,cutoff):
    keep=score>=cutoff;error=prob.argmax(1)!=y;rows=[]
    for k in range(3):
        group=y==k;accepted=keep&group;rows.append({'class':k,'n':int(group.sum()),'accepted':int(accepted.sum()),'coverage':float(accepted.sum()/max(1,group.sum())),'error':float(error[accepted].mean()) if accepted.any() else None})
    order=np.argsort(-score,kind='stable');risk=np.cumsum(error[order])/np.arange(1,len(y)+1)
    targets={str(target):float((np.flatnonzero(risk<=target)[-1]+1)/len(y)) if (risk<=target).any() else 0. for target in [.05,.10]}
    return {'coverage':float(keep.mean()),'accepted_n':int(keep.sum()),'selective_error':float(error[keep].mean()) if keep.any() else None,'full_error':float(error.mean()),'aurc':float(risk.mean()),'classwise':rows,'coverage_at_risk_descriptive':targets,'fixed_risk_interpretation':'Posthoc curve summaries only, not operating thresholds selected on test labels','curve':[{'coverage':float((i+1)/len(y)),'risk':float(risk[i])} for i in np.unique(np.linspace(0,len(y)-1,100).astype(int))]}

def freeze_calibration_rules():
    path=OUT/'reliability_rules.json'
    if path.exists():return read_json(path)
    selection=read_json(OUT/'neutral_selection.json');trials=read_json(OUT/'neutral_trials.json');frame,E=frame_and_embeddings();ci=np.arange(3450,len(frame));y=frame.label.to_numpy();rows=[];prototype_dir=ROOT/'models/phase3/neutral'
    for r in [r for r in trials if r['training_n']==3000]:
        temperature=next(v['temperature'] for v in selection['calibration'] if v['name']==r['name']);raw=raw_probabilities(r,E[ci],frame.iloc[ci].text);p=softmax(np.log(np.clip(raw,1e-12,1))/temperature,axis=1);prototypes=np.stack([E[:3000][y[:3000]==k].mean(0) for k in range(3)]);np.save(prototype_dir/(r['name']+'_prototypes.npy'),prototypes)
        for method in METHODS:
            score=confidence_scores(p,E[ci],prototypes,method);cutoff=float(np.quantile(score,.2,method='higher'));summary=selective_summary(y[ci],p,score,cutoff);rows.append({'model':r['name'],'method':method,'cutoff':cutoff,'temperature':temperature,'minimum_class1_coverage_met':summary['classwise'][1]['coverage']>=.5,**summary})
    selected_names=selection['selected_models'];candidate=[]
    for method in METHODS:
        group=[r for r in rows if r['model'] in selected_names and r['method']==method];eligible=all(r['minimum_class1_coverage_met'] for r in group);candidate.append({'method':method,'mean_calibration_error':float(np.mean([r['selective_error'] for r in group])),'class1_guardrail_all_seeds':eligible})
    eligible=[r for r in candidate if r['class1_guardrail_all_seeds']];chosen=min(eligible,key=lambda r:r['mean_calibration_error'])['method'] if eligible else None
    record={'rows':rows,'selected_confidence_method':chosen,'calibration_method_comparisons':candidate,'selection_sha256':filehash(OUT/'neutral_selection.json'),'purpose':'thresholds fixed on calibration set at nominal80percent coverage; no confirmation outcomes used','recommended_operating_rule_available':chosen is not None,'calibration_rows':len(ci)};save('reliability_rules',record);return record

if __name__=='__main__':freeze_calibration_rules()
