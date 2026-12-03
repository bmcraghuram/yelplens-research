"""Exploratory equal-realized-cost scheduled control, without changing drift thresholds."""
import time
import numpy as np
import pandas as pd
from scipy.special import softmax
from sklearn.linear_model import LogisticRegression
from yelplens.common import digest,read_json
from yelplens.sentiment import fit_temperature
from yelplens.evaluation import metrics,cluster_bootstrap
from .core import OUT,inputs,save

def run():
    df,E=inputs();original=read_json(OUT/'monitoring.json');composite=next(r for r in original['overall'] if r['policy']=='composite_budget1');budget=composite['labels'];limit=composite['updates'];y=df.label.to_numpy();train=np.flatnonzero((df.split=='train')&~df.unseen);cal=np.flatnonzero((df.split=='calibration')&~df.unseen);quarter=pd.to_datetime(df.date).dt.to_period('Q').astype(str);month=df.date.str[:7]
    model=LogisticRegression(C=1,max_iter=300,random_state=42).fit(E[train],y[train]);temperature=fit_temperature(np.log(np.clip(model.predict_proba(E[cal]),1e-12,1)),y[cal]);exports=[];timeline=[];acquired=[];updates=0;start=time.perf_counter()
    for j,q in enumerate(['2021Q1','2021Q2','2021Q3','2021Q4']):
        origin=pd.Period(q,freq='Q').start_time;latest=(origin.to_period('M')-2).strftime('%Y-%m');earliest=(origin.to_period('M')-3).strftime('%Y-%m');selected=[]
        if j in [1,3] and updates<limit and len(acquired)<budget:
            available=np.flatnonzero((month>=earliest)&(month<=latest)&~df.unseen);selected=sorted(available,key=lambda i:digest('phase2-labels|'+df.iloc[i].review_id))[:budget-len(acquired)];selected=sorted(set(selected)-set(acquired),key=lambda i:df.iloc[i].date)
            if len(selected)>=30 and len(np.unique(y[selected]))==3:
                acquired.extend(selected);updates+=1;ncal=max(15,len(selected)//5);recal=np.array(selected[-ncal:]);fit=np.concatenate([train,np.setdiff1d(acquired,recal)]);model=LogisticRegression(C=1,max_iter=300,random_state=42).fit(E[fit],y[fit]);temperature=fit_temperature(np.log(np.clip(model.predict_proba(E[recal]),1e-12,1)),y[recal])
        idx=np.flatnonzero((quarter==q)&~df.unseen);p=softmax(np.log(np.clip(model.predict_proba(E[idx]),1e-12,1))/temperature,axis=1);out=df.iloc[idx][['review_id','business_id','date','label']].copy();out['prediction']=p.argmax(1)
        for k in range(3):out[f'p{k}']=p[:,k]
        exports.append(out);timeline.append({'quarter':q,'labels':len(acquired),'updates':updates,'latest_acquired_date':df.iloc[acquired].date.max() if acquired else None,'label_latest_allowed_month':latest,**metrics(y[idx],p.argmax(1),p)})
    predictions=pd.concat(exports,ignore_index=True);predictions.to_parquet(OUT/'matched_periodic_predictions.parquet',index=False);current=pd.read_parquet(OUT/'policy_predictions.parquet');pair=current[current.policy=='composite_budget1'].merge(predictions[['review_id','prediction']],on='review_id',suffixes=('_composite','_periodic'),validate='one_to_one')
    assert len(acquired)==budget and updates==limit
    save('matched_budget',{'status':'executed exploratory sensitivity','labels_each':budget,'updates_each':updates,'periodic_metrics':metrics(predictions.label.to_numpy(),predictions.prediction.to_numpy(),predictions[['p0','p1','p2']].to_numpy()),'composite_metrics':composite,'paired_composite_minus_periodic':cluster_bootstrap(pair.label.to_numpy(),pair.prediction_composite.to_numpy(),pair.prediction_periodic.to_numpy(),pair.business_id.to_numpy(),1000),'periodic_timeline':timeline,'seconds':time.perf_counter()-start,'interpretation':'Retrospectively matches realized composite label/update costs; schedule remains fixed Q2/Q4 and earliest allowed update is used. Equal costs do not imply identical label dates or label composition. Thresholds are unchanged; no policy is selected on these outcomes. CI is exploratory and unadjusted.'})
    print('Realized-cost matched scheduled control executed',flush=True)

if __name__=='__main__':run()
