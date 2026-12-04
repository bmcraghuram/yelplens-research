"""Save probabilities/operating rules before new confirmation labels are unsealed."""
import argparse
import time
import joblib
import numpy as np
import pandas as pd
import torch
from scipy.special import softmax
from yelplens.common import ROOT,read_json,filehash
from yelplens.sentiment import fit_temperature
from .core import OUT,save
from .reliability import METHODS,confidence_scores,selective_summary

def export_probabilities(row,source,ids,prob,E,train_E,train_y,cal_prob,cal_E,cal_y):
    prototypes=np.stack([train_E[train_y==k].mean(0) for k in range(3)]);out=source.iloc[ids][['review_id','business_id','date','segment']].copy();out['model']=row['name'];out['prediction']=prob.argmax(1);out['seed']=row.get('seed',42);out['training_n']=row.get('training_n',len(train_y))
    for k in range(3):out[f'p{k}']=prob[:,k]
    rules=[]
    for method in METHODS:
        cal_score=confidence_scores(cal_prob,cal_E,prototypes,method);cut=float(np.quantile(cal_score,.2,method='higher'));scores=confidence_scores(prob,E,prototypes,method);out['confidence_'+method]=scores;rules.append({'model':row['name'],'method':method,'cutoff':cut,'calibration':selective_summary(cal_y,cal_prob,cal_score,cut)})
    return out,rules

def frozen(alias):
    from .benchmark import probabilities
    state=OUT/(alias+'_frozen_predictions_ready.json')
    if state.exists():return read_json(state)
    data=ROOT/'data/phase3_encoders';source=pd.read_parquet(data/'study_features.parquet');E=np.load(data/(alias+'_study.npy'));parent=pd.read_parquet(ROOT/'data/processed/phase2_adaptation.parquet');y=parent.label.to_numpy();ci=np.arange(3450,4050);ids=np.flatnonzero(source.segment.isin(['previously_inspected_test','sealed_new_restaurants']));rows=read_json(OUT/(alias+'_frozen_head_development.json'))['trials'];exports=[];rules=[];timings=[]
    for row in rows:
        begin=time.perf_counter();p=probabilities(row,E[ids],source.iloc[ids].text);elapsed=time.perf_counter()-begin;cal=probabilities(row,E[ci],source.iloc[ci].text);out,operating=export_probabilities(row,source,ids,p,E[ids],E[:row['training_n']],y[:row['training_n']],cal,E[ci],y[ci]);exports.append(out);rules.extend(operating);timings.append({'model':row['name'],'head_inference_including_loading_seconds':elapsed,'evaluation_rows':len(ids),'encoder_inference_included':False})
    path=OUT/(alias+'_frozen_predictions.parquet');pd.concat(exports,ignore_index=True).to_parquet(path,index=False);save(alias+'_frozen_operating_rules',{'rules':rules,'timings':timings,'scope':'fixed2020 calibration rules; no new confirmation labels accessed'});result={'status':'ready','prediction_sha256':filehash(path),'rows':sum(len(x) for x in exports),'selection_sha256':filehash(OUT/(alias+'_frozen_head_development.json'))};save(alias+'_frozen_predictions_ready',result);print('Frozen probabilities ready without new labels:',alias,flush=True);return result

def adapted(alias):
    from .adaptation import Block,weights_for,Prefix,infer,DEST
    state=OUT/(alias+'_adapted_predictions_ready.json')
    if state.exists():return read_json(state)
    torch.set_num_threads(2);data=ROOT/'data/phase3_encoders';source=pd.read_parquet(data/'study_features.parquet');E=np.load(data/(alias+'_adaptation_base.npy'));parent=pd.read_parquet(ROOT/'data/processed/phase2_adaptation.parquet');y=parent.label.to_numpy();ci=np.arange(3450,4050);ids=np.flatnonzero(source.segment.isin(['previously_inspected_test','sealed_new_restaurants']));prefix=Prefix(alias);weights,pool=weights_for(alias);rows=read_json(OUT/(alias+'_adaptation_development.json'))['trials'];exports=[];rules=[];timings=[]
    for row in rows:
        model=Block(weights,'frozen' if row['method'] in ['frozen','head_only'] else row['method'],pool);model.load_state_dict(torch.load(DEST/(row['name']+'.pt'),weights_only=True));begin=time.perf_counter()
        print('Generating calibrated probabilities:',row['name'],flush=True)
        if row['method'] in ['frozen','head_only']:
            coef=model.head.weight.detach().numpy();bias=model.head.bias.detach().numpy();logits=E[ids]@coef.T+bias;cal_logits=E[ci]@coef.T+bias
        else:logits=infer(model,prefix,ids);cal_logits=infer(model,prefix,ci)
        elapsed=time.perf_counter()-begin;T=fit_temperature(cal_logits,y[ci]);prob=softmax(logits/T,axis=1);cal=softmax(cal_logits/T,axis=1);out,operating=export_probabilities(row,source,ids,prob,E[ids],E[:row['training_n']],y[:row['training_n']],cal,E[ci],y[ci]);exports.append(out);rules.extend(operating);timings.append({'model':row['name'],'final_block_and_calibration_logit_seconds':elapsed,'temperature':T,'evaluation_rows':len(ids),'prefix_inference_included':False,'prototype_space':'unadapted base encoder, shared across adaptation methods'})
        print('Completed probability generation:',row['name'],'seconds',round(elapsed,2),flush=True)
    path=OUT/(alias+'_adapted_predictions.parquet');pd.concat(exports,ignore_index=True).to_parquet(path,index=False);save(alias+'_adapted_operating_rules',{'rules':rules,'timings':timings,'scope':'fixed2020 calibration and unadapted-space prototypes; no new labels accessed'});result={'status':'ready','prediction_sha256':filehash(path),'rows':sum(len(x) for x in exports),'selection_sha256':filehash(OUT/(alias+'_adaptation_development.json'))};save(alias+'_adapted_predictions_ready',result);print('Adapted probabilities ready without new labels:',alias,flush=True);return result

def neutral_and_classical():
    from .neutral import raw_probabilities,frame_and_embeddings
    from .cohort import FEATURES
    state=OUT/'neutral_confirmation_predictions_ready.json'
    if state.exists():return read_json(state)
    new=pd.read_parquet(FEATURES);E=np.load(ROOT/'data/processed/phase3_embeddings.npy');new=new.assign(segment='sealed_new_restaurants');frame,dev_E=frame_and_embeddings();ci=np.arange(3450,4050);y=frame.label.to_numpy();rows=read_json(OUT/'neutral_trials.json');selection=read_json(OUT/'neutral_selection.json');exports=[];rules=[]
    for row in rows:
        p=raw_probabilities(row,E,new.text);cal=raw_probabilities(row,dev_E[ci],frame.iloc[ci].text);record=next((v for v in selection['calibration'] if v['name']==row['name']),None);T=record['temperature'] if record else 1.;p=softmax(np.log(np.clip(p,1e-12,1))/T,axis=1);cal=softmax(np.log(np.clip(cal,1e-12,1))/T,axis=1);out,operating=export_probabilities(row,new,np.arange(len(new)),p,E,dev_E[:row['training_n']],y[:row['training_n']],cal,dev_E[ci],y[ci]);exports.append(out);rules.extend(operating)
    path=OUT/'neutral_confirmation_predictions.parquet';pd.concat(exports,ignore_index=True).to_parquet(path,index=False);save('neutral_confirmation_operating_rules',{'rules':rules,'uncalibrated_learning_curve_models':[r['name'] for r in rows if r['training_n']==1000]});classical=[]
    for name,feature in [('word_logistic','word'),('word_svm','word'),('char_logistic','char')]:
        obj=joblib.load(ROOT/'models/main'/(name+'.joblib'));vec=joblib.load(ROOT/'models/main'/(feature+'_vectorizer.joblib'));X=vec.transform(new.text);calibration=obj['calibration']
        if 'object' in calibration:p=calibration['object'].predict_proba(obj['model'].decision_function(X))
        else:p=softmax(np.log(np.clip(obj['model'].predict_proba(X),1e-12,1))/calibration['temperature'],axis=1)
        out=new[['review_id','business_id','date','segment']].copy();out['model']='legacy_'+name;out['prediction']=p.argmax(1)
        for k in range(3):out[f'p{k}']=p[:,k]
        classical.append(out)
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    analyzer=SentimentIntensityAnalyzer();compound=new.text.map(lambda t:analyzer.polarity_scores(t)['compound']).to_numpy();out=new[['review_id','business_id','date','segment']].copy();out['model']='legacy_vader';out['prediction']=np.where(compound>=.05,2,np.where(compound<=-.05,0,1))
    for k in range(3):out[f'p{k}']=np.nan
    classical.append(out);pd.concat(classical,ignore_index=True).to_parquet(OUT/'classical_confirmation_predictions.parquet',index=False);result={'status':'ready','neutral_prediction_sha256':filehash(path),'classical_prediction_sha256':filehash(OUT/'classical_confirmation_predictions.parquet'),'new_labels_accessed':False,'classical_models':'original trained heads/vectorizers/calibration reused; no refitting','vader_probabilities':'unavailable; conventional compound-threshold predictions only'};save('neutral_confirmation_predictions_ready',result);print('Neutral/classical predictions ready with new labels still sealed',flush=True);return result

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['frozen','adapted','neutral']);parser.add_argument('--encoder',choices=['minilm','e5','bge']);args=parser.parse_args()
    if args.stage=='neutral':neutral_and_classical()
    elif args.stage=='frozen':frozen(args.encoder)
    else:adapted(args.encoder)
