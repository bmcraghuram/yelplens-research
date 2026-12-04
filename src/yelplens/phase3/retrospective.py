"""Evaluate frozen choices on previously inspected main-era data, explicitly exploratory."""
import datetime as dt
import numpy as np
import pandas as pd
from scipy.special import softmax
from yelplens.common import ROOT,read_json,filehash
from .core import OUT,save
from .neutral import raw_probabilities,extended_metrics
from .statistics import seed_paired_interval
from .reliability import freeze_calibration_rules,confidence_scores,selective_summary

def run():
    selection=read_json(OUT/'neutral_selection.json');trials=read_json(OUT/'neutral_trials.json');rules=freeze_calibration_rules();save('retrospective_selection_freeze',{'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'selection_sha256':filehash(OUT/'neutral_selection.json'),'reliability_rules_sha256':filehash(OUT/'reliability_rules.json'),'scope':'choices frozen before retrospective evaluation; historical main2021 was inspected in prior phases and is not confirmatory'})
    main=pd.read_parquet(ROOT/'data/processed/main.parquet');E=np.load(ROOT/'data/processed/main_embeddings.npy');test=np.flatnonzero(main.split=='test');frame=main.iloc[test].reset_index(drop=True);X=E[test];y=frame.label.to_numpy();rows=[];exports=[];confidences=[]
    for r in trials:
        raw=raw_probabilities(r,X,frame.text);cal=next((v for v in selection['calibration'] if v['name']==r['name']),None);T=cal['temperature'] if cal else 1.;p=softmax(np.log(np.clip(raw,1e-12,1))/T,axis=1);pred=p.argmax(1)
        for unseen in [False,True]:
            mask=frame.unseen.to_numpy()==unseen;rows.append({'model':r['name'],'method':r['method'],'training_n':r['training_n'],'seed':r['seed'],'group':'unseen_restaurant' if unseen else 'temporal_seen_restaurant','calibrated':cal is not None,**extended_metrics(y[mask],pred[mask],p[mask])})
        export=frame[['review_id','business_id','date','label','unseen']].copy();export['model']=r['name'];export['prediction']=pred
        for k in range(3):export[f'p{k}']=p[:,k]
        exports.append(export)
        if r['training_n']==3000:
            prototypes=np.load(ROOT/'models/phase3/neutral'/(r['name']+'_prototypes.npy'))
            for rule in [v for v in rules['rows'] if v['model']==r['name']]:
                score=confidence_scores(p,X,prototypes,rule['method'])
                for unseen in [False,True]:
                    mask=frame.unseen.to_numpy()==unseen;confidences.append({'model':r['name'],'method':rule['method'],'group':'unseen_restaurant' if unseen else 'temporal_seen_restaurant',**selective_summary(y[mask],p[mask],score[mask],rule['cutoff'])})
    predictions=pd.concat(exports,ignore_index=True);predictions.to_parquet(OUT/'neutral_retrospective_predictions.parquet',index=False);comparisons=[]
    for unseen in [False,True]:
        part=frame[frame.unseen==unseen];first=predictions[(predictions.model==selection['selected_models'][0])&(predictions.unseen==unseen)].set_index('review_id').loc[part.review_id]
        for baseline in ['ordinary_logistic','ordinary_mlp']:
            a=[];b=[]
            for seed in [21,42,123]:
                for destination,name in [(a,f'{selection["selected_method"]}_3000_{seed}'),(b,f'{baseline}_3000_{seed}')]:destination.append(predictions[(predictions.model==name)&(predictions.unseen==unseen)].set_index('review_id').loc[part.review_id].prediction.to_numpy())
            comparisons.append({'group':'unseen_restaurant' if unseen else 'temporal_seen_restaurant','selected_method':selection['selected_method'],'baseline':baseline,**seed_paired_interval(part.label.to_numpy(),np.array(a),np.array(b),part.business_id.to_numpy())})
    record={'status':'executed retrospective exploratory evaluation','results':rows,'comparisons':comparisons,'reliability':confidences,'new_confirmation_labels_unsealed':False,'new_cohort_gate':'No new-cohort labels used. Waiting for complete cross-encoder availability/development before whole-study confirmation lock.','interpretation':'All main2021 data were inspected in prior phases. Results do not provide new confirmatory evidence. 1,000-review models are uncalibrated learning-curve rows; primary3,000-review models use dedicated2020 calibration.'};save('neutral_retrospective',record);print('Frozen minority heads evaluated on inspected main-era data; new cohort remains sealed',flush=True);return record

if __name__=='__main__':run()
