"""Bounded, matched minority-proxy heads with train-only weighting and dev selection."""
import copy
import datetime as dt
import time
import joblib
import numpy as np
import pandas as pd
import torch
from scipy import sparse
from scipy.special import softmax
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from torch import nn
from torch.nn import functional as F
from yelplens.common import ROOT,read_json,filehash,digest,profile
from yelplens.evaluation import metrics
from yelplens.sentiment import fit_temperature
from .core import OUT,freeze,config,save

METHODS=['ordinary_logistic','weighted_logistic','ordinary_mlp','weighted_cross_entropy','focal_loss','balanced_batches','ordinal_logistic','lexical_contextual_fusion']
MODELS=ROOT/'models/phase3/neutral'

def extended_metrics(y,pred,prob=None):
    result=metrics(y,pred,prob);cm=np.asarray(result['confusion_matrix']);diagonal=cm.diagonal()
    result['per_class_precision']=np.divide(diagonal,cm.sum(0),out=np.zeros(3,float),where=cm.sum(0)>0).tolist()
    result['per_class_recall']=np.divide(diagonal,cm.sum(1),out=np.zeros(3,float),where=cm.sum(1)>0).tolist();return result

def ordinal_probabilities(q):
    """Project crossing cumulative probabilities before differencing."""
    q=np.clip(np.asarray(q,dtype=float),0,1).copy();cross=q[:,0]<q[:,1];q[cross]=q[cross].mean(1)[:,None]
    return np.column_stack([1-q[:,0],q[:,0]-q[:,1],q[:,1]])

def weighted_loss(logits,y,method,weights):
    if method=='weighted_cross_entropy':return F.cross_entropy(logits,y,weight=weights)
    loss=F.cross_entropy(logits,y,reduction='none')
    if method=='focal_loss':loss=loss*(1-logits.softmax(1).gather(1,y[:,None]).squeeze(1))**2
    return loss.mean()

class Head(nn.Module):
    def __init__(self,dim):super().__init__();self.layers=nn.Sequential(nn.Linear(dim,64),nn.ReLU(),nn.Linear(64,3))
    def forward(self,x):return self.layers(x)

def frame_and_embeddings():
    main=pd.read_parquet(ROOT/'data/processed/main.parquet');E=np.load(ROOT/'data/processed/main_embeddings.npy')
    selected=pd.read_parquet(ROOT/'data/processed/phase2_adaptation.parquet');lookup=pd.Series(np.arange(len(main)),index=main.review_id)
    ids=lookup.loc[selected.review_id].to_numpy();assert np.array_equal(main.iloc[ids].text_hash,selected.text_hash)
    return selected,E[ids]

def fit_torch(X,y,dev,dev_y,method,seed):
    torch.set_num_threads(2);torch.manual_seed(seed);model=Head(X.shape[1]);optimizer=torch.optim.AdamW(model.parameters(),lr=.002,weight_decay=.0001);rng=np.random.default_rng(seed);weights=torch.tensor(len(y)/(3*np.bincount(y,minlength=3)),dtype=torch.float32);sampling=(weights.numpy()[y]);sampling/=sampling.sum();x=torch.tensor(X,dtype=torch.float32);target=torch.tensor(y,dtype=torch.long);dv=torch.tensor(dev,dtype=torch.float32);best=-1.;state=None;stale=0;curve=[];steps=0;best_epoch=0
    for epoch in range(config()['neutral']['max_epochs']):
        ids=rng.choice(len(y),len(y),replace=True,p=sampling) if method=='balanced_batches' else rng.permutation(len(y));losses=[];model.train()
        for start in range(0,len(ids),128):
            batch=ids[start:start+128];optimizer.zero_grad(set_to_none=True);loss=weighted_loss(model(x[batch]),target[batch],method,weights);loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.);optimizer.step();losses.append(float(loss.detach()));steps+=1
        model.eval()
        with torch.inference_mode():pred=model(dv).argmax(1).numpy()
        score=metrics(dev_y,pred)['macro_f1'];curve.append({'epoch':epoch+1,'loss':float(np.mean(losses)),'development_macro_f1':score,'steps':steps})
        if score>best:best=score;state=copy.deepcopy(model.state_dict());best_epoch=epoch+1;stale=0
        else:stale+=1
        if stale>=config()['neutral']['early_stopping_patience']:break
    model.load_state_dict(state);return model,{'curve':curve,'steps':steps,'best_epoch':best_epoch,'parameters':sum(p.numel() for p in model.parameters()),'convergence':'bounded early-stopped head fit, not transformer convergence'}

def raw_probabilities(record,E,text=None):
    path=MODELS/(record['name']+('.pt' if record['method'] in ['ordinary_mlp','weighted_cross_entropy','focal_loss','balanced_batches'] else '.joblib'))
    if path.suffix=='.pt':
        model=Head(E.shape[1]);model.load_state_dict(torch.load(path,weights_only=True));model.eval()
        with torch.inference_mode():return model(torch.tensor(E,dtype=torch.float32)).softmax(1).numpy()
    obj=joblib.load(path)
    if record['method']=='ordinal_logistic':return ordinal_probabilities(np.column_stack([m.predict_proba(E)[:,1] for m in obj]))
    if record['method']=='lexical_contextual_fusion':
        X=sparse.hstack([obj['vectorizer'].transform(text),sparse.csr_matrix(E)]).tocsr();return obj['head'].predict_proba(X)
    return obj.predict_proba(E)

def develop():
    freeze();MODELS.mkdir(parents=True,exist_ok=True);path=OUT/'neutral_selection.json'
    if path.exists():return read_json(path)
    frame,E=frame_and_embeddings();y=frame.label.to_numpy();selection=read_json(ROOT/'research/results/phase2/adaptation_selection.json');ntrain=selection['train'];ndev=selection['development'];di=np.arange(ntrain,ntrain+ndev);ci=np.arange(ntrain+ndev,len(frame));trials=read_json(OUT/'neutral_trials.json') if (OUT/'neutral_trials.json').exists() else []
    for n in config()['models']['nested_training']:
        for seed in config()['seeds']:
            for method in METHODS:
                name=f'{method}_{n}_{seed}'
                if any(r['name']==name for r in trials):continue
                start=time.perf_counter();details={}
                with profile('phase3_neutral_'+name):
                    if method in ['ordinary_logistic','weighted_logistic']:
                        model=LogisticRegression(C=1,max_iter=300,class_weight='balanced' if method=='weighted_logistic' else None,random_state=seed).fit(E[:n],y[:n]);joblib.dump(model,MODELS/(name+'.joblib'))
                    elif method=='ordinal_logistic':
                        model=[LogisticRegression(C=1,max_iter=300,random_state=seed).fit(E[:n],y[:n]>=cutoff) for cutoff in [1,2]];joblib.dump(model,MODELS/(name+'.joblib'))
                    elif method=='lexical_contextual_fusion':
                        vectorizer=TfidfVectorizer(ngram_range=(1,2),max_features=10000,min_df=2,sublinear_tf=True,dtype=np.float32).fit(frame.iloc[:n].text);X=sparse.hstack([vectorizer.transform(frame.iloc[:n].text),sparse.csr_matrix(E[:n])]).tocsr();model=LogisticRegression(C=1,max_iter=300,random_state=seed).fit(X,y[:n]);joblib.dump({'vectorizer':vectorizer,'head':model},MODELS/(name+'.joblib'))
                    else:
                        model,details=fit_torch(E[:n],y[:n],E[di],y[di],method,seed);torch.save(model.state_dict(),MODELS/(name+'.pt'))
                    row={'name':name,'method':method,'training_n':n,'seed':seed,'max_length':256,'encoder':'cached MiniLM-L6','seconds':time.perf_counter()-start,**details};prob=raw_probabilities(row,E[di],frame.iloc[di].text)
                    row['development']=extended_metrics(y[di],prob.argmax(1),prob);trials.append(row);save('neutral_trials',trials)
                print(name,'dev macroF1',round(row['development']['macro_f1'],4),'class1',round(row['development']['per_class_f1'][1],4),flush=True)
    # Select by method means over all prespecified seeds, without test labels.
    means=[]
    for method in METHODS:
        rows=[r for r in trials if r['method']==method and r['training_n']==3000];means.append({'method':method,'macro_f1':float(np.mean([r['development']['macro_f1'] for r in rows])),'class_f1':np.mean([r['development']['per_class_f1'] for r in rows],axis=0).tolist()})
    baseline=next(r for r in means if r['method']=='ordinary_logistic');eligible=[r for r in means if r['macro_f1']>=baseline['macro_f1']-.01 and min(r['class_f1'][k]-baseline['class_f1'][k] for k in [0,2])>=-.02];chosen=max(eligible,key=lambda r:r['class_f1'][1]);models=[r for r in trials if r['method']==chosen['method'] and r['training_n']==3000];calibration=[]
    for record in [r for r in trials if r['training_n']==3000]:
        raw=raw_probabilities(record,E[ci],frame.iloc[ci].text);T=fit_temperature(np.log(np.clip(raw,1e-12,1)),y[ci]);p=softmax(np.log(np.clip(raw,1e-12,1))/T,axis=1);confidence=p.max(1);cut=float(np.quantile(confidence,.2,method='higher'));retained=confidence>=cut
        calibration.append({'name':record['name'],'temperature':T,'max_probability_cutoff':cut,'calibration_n':len(ci),'class1_coverage':float(retained[y[ci]==1].mean()),'selection_coverage_constraint_met':float(retained[y[ci]==1].mean())>=.5})
    result={'selected_method':chosen['method'],'selected_models':[r['name'] for r in models],'method_means':means,'calibration':calibration,'training_frame_sha256':filehash(ROOT/'data/processed/phase2_adaptation.parquet'),'embedding_sha256':filehash(ROOT/'data/processed/main_embeddings.npy'),'development_rows':len(di),'calibration_rows':len(ci),'selection':'highest mean development class1F1 among methods satisfying macro and other-class guardrails; seeds are averaged, not selected','scope':'frozen256 representations; separate from previous128 partial adaptation; natural validation/calibration class distributions retained','final_labels_inspected':False}
    save('neutral_selection',result);return result

if __name__=='__main__':develop()
