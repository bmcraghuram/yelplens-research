"""Real-prediction uncertainty, time-block sensitivity and temporal comparisons."""
import numpy as np
import pandas as pd
from .common import ROOT,protocol,write_json,read_json,profile
from .evaluation import cluster_bootstrap,cm_f1

def change_interval(development,test,reps=1000):
    groups=np.unique(np.concatenate([development.business_id,test.business_id]));lookup={v:i for i,v in enumerate(groups)};tables=[]
    for frame in [development,test]:
        cm=np.zeros((len(groups),3,3),dtype=int)
        np.add.at(cm,(frame.business_id.map(lookup),frame.label,frame.prediction),1);tables.append(cm)
    rng=np.random.default_rng(42);draws=rng.integers(0,len(groups),size=(reps,len(groups)))
    deltas=cm_f1(tables[1][draws].sum(1))-cm_f1(tables[0][draws].sum(1))
    return {'test_minus_development_macro_f1':float(cm_f1(tables[1].sum(0))-cm_f1(tables[0].sum(0))),'cluster_ci95':np.quantile(deltas,[.025,.975]).tolist(),'restaurants_union':len(groups),'replicates':reps,'interpretation':'Paired restaurant multiplicities across distinct time-window review sets; not identical-review pairing.'}

def time_block_difference(df,a,b,reps=1000):
    months=sorted(df.date.str[:7].unique());lookup={v:i for i,v in enumerate(months)};tables=[]
    for name in [a,b]:
        cm=np.zeros((len(months),3,3),dtype=int)
        np.add.at(cm,(df.date.str[:7].map(lookup),df.label,df[name]),1);tables.append(cm)
    rng=np.random.default_rng(42);delta=[]
    for _ in range(reps):
        starts=rng.integers(0,len(months),size=int(np.ceil(len(months)/3)))
        ids=np.concatenate([(s+np.arange(3))%len(months) for s in starts])[:len(months)]
        delta.append(float(cm_f1(tables[0][ids].sum(0))-cm_f1(tables[1][ids].sum(0))))
    return {'circular_month_block_length':3,'observed_months':len(months),'replicates':reps,'difference_ci95':np.quantile(delta,[.025,.975]).tolist(),'caveat':'Few temporal blocks; circular endpoint assumption and no simultaneous restaurant clustering. Sensitivity, not a definitive test.'}

def run(stage):
    root=ROOT/f'research/results/{stage}';p=protocol();intervals=[];predictions={};changes=[]
    with profile(stage+'_statistical_intervals'):
        for path in sorted(root.glob('predictions_*.parquet')):
            model=path.stem.removeprefix('predictions_');df=pd.read_parquet(path);predictions[model]=df
            for group,mask in [('temporal',(df.split=='test')&~df.unseen),('unseen',(df.split=='test')&df.unseen)]:
                part=df[mask]
                if part.empty:continue
                estimate=cluster_bootstrap(part.label.to_numpy(),part.prediction.to_numpy(),part.prediction.to_numpy(),part.business_id.to_numpy(),p['bootstrap_replicates'])
                intervals.append({'model':model,'group':group,'n':len(part),'restaurants':int(part.business_id.nunique()),'macro_f1':estimate['macro_f1_a'],'cluster_ci95':estimate['a_ci95']})
            if model in ['word_logistic','contextual_logistic']:
                dev=df[(df.split=='development')&~df.unseen];test=df[(df.split=='test')&~df.unseen]
                changes.append({'model':model,**change_interval(dev,test,p['bootstrap_replicates'])})
        a=predictions['contextual_logistic'];b=predictions['word_logistic'];merged=a[(a.split=='test')&~a.unseen][['review_id','label','date','prediction']].merge(b[['review_id','prediction']],on='review_id',validate='one_to_one',suffixes=('_contextual','_word'))
        blocks=time_block_difference(merged,'prediction_contextual','prediction_word',p['bootstrap_replicates'])
    write_json(root/'statistical_intervals.json',{'per_model_intervals':intervals,'temporal_changes':changes,'primary_time_block_sensitivity':blocks,'interpretation':'Restaurant intervals condition on the sampled cohort and fixed fitted model. Two-stage population sampling uncertainty and regional shocks are not fully accounted for.'})

if __name__=='__main__':
    import sys
    run(sys.argv[1])
