"""Matched frozen128 encoder heads; learned preprocessing sees training only."""
import argparse
import time
import joblib
import numpy as np
import pandas as pd
import torch
from scipy import sparse
from scipy.special import softmax
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.feature_extraction.text import TfidfVectorizer
from yelplens.common import ROOT,read_json,filehash,profile
from yelplens.sentiment import fit_temperature
from .core import OUT,save
from .neutral import Head,fit_torch,extended_metrics

DEST=ROOT/'models/phase3/benchmark'

def raw(row,E,text=None):
    if row['method']=='mlp':
        head=Head(384);head.load_state_dict(torch.load(DEST/(row['name']+'.pt'),weights_only=True));head.eval()
        with torch.inference_mode():return head(torch.tensor(E,dtype=torch.float32)).numpy()
    obj=joblib.load(DEST/(row['name']+'.joblib'));X=sparse.hstack([obj['vectorizer'].transform(text),sparse.csr_matrix(E)]).tocsr() if row['method']=='fusion' else E;model=obj['model']
    return model.decision_function(X) if row['method']=='svm' else np.log(np.clip(model.predict_proba(X),1e-12,1))

def probabilities(row,E,text=None):
    logits=raw(row,E,text)
    if row['method']=='svm':return joblib.load(DEST/(row['name']+'_platt.joblib')).predict_proba(logits)
    return softmax(logits/row['temperature'],axis=1)

def develop(alias):
    path=OUT/(alias+'_frozen_head_development.json')
    if path.exists():return read_json(path)
    state=read_json(OUT/(alias+'_study_encoding.json'));source=ROOT/'data/phase3_encoders';E=np.load(source/(alias+'_study.npy'));assert filehash(source/(alias+'_study.npy'))==state['artifact_sha256'];frame=pd.read_parquet(source/'study_features.parquet');labels=pd.read_parquet(ROOT/'data/processed/phase2_adaptation.parquet').label.to_numpy();di=np.arange(3000,3450);ci=np.arange(3450,4050);DEST.mkdir(parents=True,exist_ok=True);trials=read_json(OUT/(alias+'_frozen_head_trials.json')) if (OUT/(alias+'_frozen_head_trials.json')).exists() else []
    for n in [1000,3000]:
        for seed in [21,42,123]:
            for method in ['linear','svm','mlp','fusion']:
                name=f'{alias}_{method}_{n}_{seed}'
                if any(r['name']==name for r in trials):continue
                start=time.perf_counter();details={};row={'name':name,'encoder':alias,'method':method,'training_n':n,'seed':seed,'max_length':128,'feature_dtype':'float32 upstream embedding','revision':state['revision']}
                with profile('phase3_frozen_'+name):
                    if method=='mlp':
                        model,details=fit_torch(E[:n],labels[:n],E[di],labels[di],'ordinary_mlp',seed);torch.save(model.state_dict(),DEST/(name+'.pt'))
                    else:
                        obj={};X=E[:n]
                        if method=='fusion':
                            vectorizer=TfidfVectorizer(ngram_range=(1,2),max_features=10000,min_df=2,sublinear_tf=True,dtype=np.float32).fit(frame.iloc[:n].text);X=sparse.hstack([vectorizer.transform(frame.iloc[:n].text),sparse.csr_matrix(X)]).tocsr();obj['vectorizer']=vectorizer
                        model=LinearSVC(C=1,max_iter=3000,random_state=seed) if method=='svm' else LogisticRegression(C=1,max_iter=300,random_state=seed);model.fit(X,labels[:n]);obj['model']=model;joblib.dump(obj,DEST/(name+'.joblib'));details['parameters']=int(model.coef_.size+model.intercept_.size)
                    logits=raw(row,E[di],frame.iloc[di].text);p=softmax(logits,axis=1);development=extended_metrics(labels[di],p.argmax(1),p);cal_logits=raw(row,E[ci],frame.iloc[ci].text)
                    if method=='svm':
                        calibrator=LogisticRegression(C=1,max_iter=300,random_state=42).fit(cal_logits,labels[ci]);joblib.dump(calibrator,DEST/(name+'_platt.joblib'));temperature=None
                    else:temperature=fit_temperature(cal_logits,labels[ci])
                    prototypes=np.stack([E[:n][labels[:n]==k].mean(0) for k in range(3)]);np.save(DEST/(name+'_prototypes.npy'),prototypes);row.update(development=development,temperature=temperature,calibration='Platt multiclass Logistic on2020 only' if method=='svm' else 'temperature on2020 only',seconds=time.perf_counter()-start,**details);trials.append(row);save(alias+'_frozen_head_trials',trials)
                print(name,'dev macroF1',round(development['macro_f1'],4),flush=True)
    means=[{'method':method,'mean_development_macro_f1':float(np.mean([r['development']['macro_f1'] for r in trials if r['training_n']==3000 and r['method']==method]))} for method in ['linear','svm','mlp','fusion']];selected=max(means,key=lambda r:r['mean_development_macro_f1'])['method'];record={'encoder':alias,'status':'development_complete','trials':trials,'selected_head_by_seed_mean':selected,'method_means':means,'new_confirmation_evaluated':False,'inference_cost':'Head training time is separate from encoder initialization/inference; see encoder metadata','selection_chronology':'development scores use uncalibrated decisions, never a future2020 calibrator on2019 selection'};save(alias+'_frozen_head_development',record);return record

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('encoder',choices=['minilm','e5','bge']);args=parser.parse_args();develop(args.encoder)
