"""Chronological bounded model selection and calibration with saved predictions."""
from __future__ import annotations
import time
import numpy as np
import pandas as pd
import joblib
from scipy import sparse
from scipy.optimize import minimize_scalar
from scipy.special import softmax
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import MultinomialNB
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import f1_score, log_loss
from .common import ROOT, protocol, write_json, fingerprint, filehash, profile
from .evaluation import validate_cohort,metrics,selective,cluster_bootstrap,holm

def fit_temperature(logits,y):
    result=minimize_scalar(lambda t:log_loss(y,softmax(logits/np.exp(t),axis=1),labels=[0,1,2]),bounds=(-3,3),method='bounded')
    return float(np.exp(result.x))

def masks(df):
    return {s:((df.split==s)&~df.unseen).to_numpy() for s in ['train','development','calibration','test']}

def run(df,stage,embeddings=None):
    p=protocol(); validate_cohort(df); m=masks(df); y=df.label.to_numpy(); path=ROOT/f'research/results/{stage}'; path.mkdir(parents=True,exist_ok=True)
    artifacts=ROOT/f'models/{stage}'; artifacts.mkdir(parents=True,exist_ok=True)
    features={}; start=time.perf_counter()
    for name,opts in [('word',dict(ngram_range=(1,2),max_features=p['word_max_features'],min_df=2,sublinear_tf=True)),('char',dict(analyzer='char_wb',ngram_range=(3,5),max_features=p['char_max_features'],min_df=3,sublinear_tf=True))]:
        vectorizer=TfidfVectorizer(dtype=np.float32,**opts)
        vectorizer.fit(df.loc[m['train'],'text'])
        features[name]=vectorizer.transform(df.text)
        joblib.dump(vectorizer,artifacts/f'{name}_vectorizer.joblib')
    timings={'feature_extraction_seconds':time.perf_counter()-start}
    if embeddings is not None:
        features['contextual']=embeddings
        features['fusion']=sparse.hstack([features['word'],sparse.csr_matrix(embeddings)]).tocsr()
    candidates=[('word_logistic','word','lr'),('word_svm','word','svm'),('word_nb','word','nb'),('char_logistic','char','lr')]
    if embeddings is not None:
        candidates += [('contextual_logistic','contextual','lr'),('contextual_svm','contextual','svm'),('contextual_mlp','contextual','mlp'),('fusion_logistic','fusion','lr')]
    fitted={}; selection=[]
    # Freeze all model choices before reading final-test labels for metrics.
    for name,feat,kind in candidates:
        X=features[feat]; grid=[.5,2.] if kind in ('lr','svm','nb') else [1.]
        best=None; t=time.perf_counter()
        with profile(stage+'_'+name+'_selection'):
            for value in grid:
                if kind=='lr': model=LogisticRegression(C=value,max_iter=300,random_state=42)
                elif kind=='svm': model=LinearSVC(C=value,random_state=42,max_iter=3000)
                elif kind=='nb': model=MultinomialNB(alpha=value)
                else: model=MLPClassifier(hidden_layer_sizes=(64,),alpha=.01,max_iter=100,early_stopping=False,random_state=42)
                model.fit(X[m['train']],y[m['train']])
                score=f1_score(y[m['development']],model.predict(X[m['development']]),labels=[0,1,2],average='macro',zero_division=0)
                selection.append({'model':name,'parameter':value,'development_macro_f1':float(score)})
                if best is None or score>best[0]: best=(score,model,value)
        model=best[1]
        if not np.array_equal(model.classes_,[0,1,2]): raise ValueError('Training lacks a sentiment class')
        cal_logits=model.decision_function(X[m['calibration']]) if kind=='svm' else np.log(np.clip(model.predict_proba(X[m['calibration']]),1e-12,1))
        if kind=='svm':
            calibrator=LogisticRegression(C=1.,max_iter=200,random_state=42).fit(cal_logits,y[m['calibration']])
            calibration={'method':'multinomial logistic on held-out SVM margins','object':calibrator}
        else:
            calibration={'method':'temperature scaling of log-probabilities','temperature':fit_temperature(cal_logits,y[m['calibration']])}
        fitted[name]=(model,feat,kind,calibration)
        timings[name]={'selection_and_calibration_seconds':time.perf_counter()-t,'selected_parameter':best[2]}
        joblib.dump({'model':model,'calibration':calibration,'feature':feat,'fingerprint':fingerprint(df),'training_ids':df.loc[m['train'],'review_id'].tolist()},artifacts/f'{name}.joblib')
    write_json(path/'model_selection.json',{'frozen_choices':True,'cohort_fingerprint':fingerprint(df),'development_trials':selection,'timings':timings})
    majority=int(np.bincount(y[m['train']],minlength=3).argmax()); prior=np.bincount(y[m['train']],minlength=3)/m['train'].sum()
    predictions={}; results=[]
    def evaluate(name,pred,prob=None,raw=None,calprob=None):
        predictions[name]=(pred,prob)
        export=df[['review_id','business_id','user_hash','date','split','unseen','label','text_hash']].copy()
        export['prediction']=pred
        if prob is not None:
            for i in range(3): export[f'p{i}']=prob[:,i]
        if raw is not None:
            for i in range(3): export[f'raw_p{i}']=raw[:,i]
        export.to_parquet(path/f'predictions_{name}.parquet',index=False)
        for split,group,mask in [('development','temporal',m['development']),('test','temporal',m['test']),('test','unseen',((df.split=='test')&df.unseen).to_numpy())]:
            if not mask.any(): continue
            item={'model':name,'split':split,'group':group,**metrics(y[mask],pred[mask],prob[mask] if prob is not None else None)}
            if split=='test' and prob is not None and calprob is not None:
                item['selective']=selective(y[mask],prob[mask],calprob,p['confidence_threshold_coverage'])
                if raw is not None: item['uncalibrated']=metrics(y[mask],raw[mask].argmax(1),raw[mask])
            results.append(item)
    evaluate('majority',np.full(len(df),majority),np.tile(prior,(len(df),1)),calprob=np.tile(prior,(m['calibration'].sum(),1)))
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    t=time.perf_counter(); vader=SentimentIntensityAnalyzer(); compound=np.array([vader.polarity_scores(t)['compound'] for t in df.text]); vp=np.where(compound>=.05,2,np.where(compound<=-.05,0,1)); timings['vader']={'inference_seconds':time.perf_counter()-t}
    evaluate('vader',vp)
    for name,(model,feat,kind,calibration) in fitted.items():
        t=time.perf_counter(); X=features[feat]
        if kind=='svm':
            logits=model.decision_function(X); prob=calibration['object'].predict_proba(logits); raw=None
        else:
            raw=model.predict_proba(X); prob=softmax(np.log(np.clip(raw,1e-12,1))/calibration['temperature'],axis=1)
        # Preserve classifier decisions for calibrated SVM so calibration is evaluated separately.
        pred=prob.argmax(1)
        timings[name]['full_cohort_inference_seconds']=time.perf_counter()-t
        evaluate(name,pred,prob,raw,prob[m['calibration']])
    comparisons=[]
    for group,test in [('temporal',m['test']),('unseen',((df.split=='test')&df.unseen).to_numpy())]:
        for a,b in [('word_logistic','majority'),('contextual_logistic','word_logistic'),('fusion_logistic','word_logistic')]:
            if a not in predictions or not test.any(): continue
            comparisons.append({'group':group,'a':a,'b':b,**cluster_bootstrap(y[test],predictions[a][0][test],predictions[b][0][test],df.loc[test,'business_id'],p['bootstrap_replicates'])})
    for row,adj in zip(comparisons,holm([r['centered_bootstrap_p'] for r in comparisons])): row['holm_p']=adj
    write_json(path/'sentiment.json',{'stage':stage,'cohort_fingerprint':fingerprint(df),'labels':'0: stars1-2; 1: star3 mixed/neutral proxy; 2: stars4-5. Not expert labels.','results':results,'paired_comparisons':comparisons,'timings':timings,'artifacts':{f.name:filehash(f) for f in artifacts.glob('*.joblib')}})
    return predictions,features,fitted
