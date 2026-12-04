"""One strongest-development encoder sensitivity with frozen regression settings."""
import argparse
import numpy as np
import pandas as pd
from scipy.special import softmax
from yelplens.common import ROOT,read_json,filehash
from yelplens.phase2.business import forecast,losses
from yelplens.impact import paired_mae_interval
from .core import OUT,save
from .business import HISTORY,horizon_panel

def choose():
    candidates=[]
    for alias in ['minilm','e5','bge']:
        records=read_json(OUT/(alias+'_frozen_head_development.json'))['trials']
        for method in ['linear','svm','mlp','fusion']:
            rows=[r for r in records if r['training_n']==3000 and r['method']==method];candidates.append({'encoder':alias,'method':method,'mean_development_macro_f1':float(np.mean([r['development']['macro_f1'] for r in rows])),'models':[r['name'] for r in rows]})
    best=max(candidates,key=lambda r:r['mean_development_macro_f1']);save('business_encoder_selection',{'selected':best,'candidates':candidates,'selection':'2019 development only, before feature extraction/backtesting; no new confirmation outcomes','hyperparameters':'Reuse previously frozen Phase3 shrinkage20 and ridge settings; no new regression search'});return best

def run():
    from .benchmark import raw
    selected=read_json(OUT/'business_encoder_selection.json')['selected'];alias=selected['encoder'];method=selected['method'];source=pd.read_parquet(ROOT/'data/phase3_encoders/business_features.parquet');E=np.load(ROOT/'data/phase3_encoders'/(alias+'_business.npy'));records=read_json(OUT/(alias+'_frozen_head_development.json'))['trials'];records=[r for r in records if r['name'] in selected['models']]
    # Raw (not2020-calibrated) features are available for2020 forecast origins.
    p=np.mean([softmax(raw(r,E,source.text),axis=1) for r in records],axis=0);main=pd.read_parquet(ROOT/'data/processed/main.parquet');work=source.merge(main[['review_id','stars']],on='review_id',validate='one_to_one');work['origin']=pd.to_datetime(work.date).dt.to_period('Q').astype(str);work['encoder_negative']=p[:,0];work['encoder_entropy']=-np.sum(p*np.log(np.clip(p,1e-12,1)),axis=1)
    topics=None;topic_source='existing train-only NMF'
    topic_selection=read_json(OUT/'topic_encoder_selection.json')['selected']
    if topic_selection==alias:
        assignment=pd.read_parquet(ROOT/'data/processed/phase3_business_topic_labels.parquet');assert np.array_equal(assignment.review_id,work.review_id);labels=assignment.topic.to_numpy();counts=pd.Series(labels[work.date.str[:4]=='2019']).value_counts();top=[int(t) for t in counts.index if t>=0][:3];topic_source='training-reference full BERTopic'
        topics=np.column_stack([(labels==t).astype(float) for t in top]) if top else np.empty((len(labels),0))
    else:
        old=pd.read_parquet(ROOT/'research/results/main/topic_assignments_nmf.parquet').set_index('review_id').loc[work.review_id];matrix=old[[f'topic_{k}' for k in range(8)]].to_numpy();top=np.argsort(matrix[work.date.str[:4]=='2019'].mean(0))[-3:].tolist();topics=matrix[:,top]
    for i in range(topics.shape[1]):work[f'encoder_concern_{i}']=topics[:,i]*p[:,0]
    extra=['encoder_negative','encoder_entropy']+[f'encoder_concern_{i}' for i in range(topics.shape[1])];quarterly=work.groupby(['business_id','origin'])[extra].mean().reset_index();panel=pd.read_parquet(ROOT/'research/results/phase2/business_panel.parquet').merge(quarterly,on=['business_id','origin'],how='left',validate='one_to_one');panel['encoder_negative_s20']=(panel.n*panel.encoder_negative+20*panel.hist_negative)/(panel.n+20);sets={'encoder_sentiment':HISTORY+['encoder_negative_s20','encoder_entropy'],'encoder_topic_negative':HISTORY+[f'encoder_concern_{i}' for i in range(topics.shape[1])],'encoder_compact_nlp':HISTORY+['encoder_negative_s20','encoder_entropy']+[f'encoder_concern_{i}' for i in range(topics.shape[1])]};alphas=read_json(OUT/'business_sensitivity_selections.json');prior=pd.read_parquet(OUT/'business_sensitivity_predictions.parquet');results=[];contrasts=[];lineage=[];all_predictions=[]
    for horizon in [1,2]:
        data=horizon_panel(panel,work,horizon);setting=next(r for r in alphas if r['horizon']==horizon);origins=setting['evaluation_origins']
        for support in [3,5,10]:
            baseline=prior[(prior.horizon==horizon)&(prior.support==support)][['business_id','origin','strong_history']];base=data[(data.origin.isin(origins))&(data.n>=support)].merge(baseline,on=['business_id','origin'],how='inner',validate='one_to_one')
            for name,features in sets.items():
                original={'encoder_sentiment':'sentiment_s20','encoder_topic_negative':'topic_negative','encoder_compact_nlp':'compact_nlp'}[name];alpha=setting['choices'][original];out,lines,_=forecast(data,features,'ridge:'+str(alpha),origins,support);base=base.merge(out[['business_id','origin','forecast']].rename(columns={'forecast':name}),on=['business_id','origin'],validate='one_to_one');lineage.extend([{'horizon':horizon,'support':support,'group':name,**r} for r in lines])
            for name in ['strong_history']+list(sets):results.append({'horizon':horizon,'support':support,'model':name,**losses(base,name)})
            observed=base[base.outcome.notna()].rename(columns={'outcome':'future_negative'})
            for name in sets:contrasts.append({'horizon':horizon,'support':support,'model':name,'baseline':'strong_history',**paired_mae_interval(observed,name,'strong_history',1000)})
            base['horizon']=horizon;base['support']=support;all_predictions.append(base)
    pd.concat(all_predictions,ignore_index=True).to_parquet(OUT/'business_encoder_predictions.parquet',index=False);effect=next(r for r in contrasts if r['horizon']==1 and r['support']==5 and r['model']=='encoder_compact_nlp');baseline=next(r['mae'] for r in results if r['horizon']==1 and r['support']==5 and r['model']=='strong_history');relative=-effect['mae_a_minus_b']/baseline;save('business_encoder_sensitivity',{'status':'executed targeted strongest-development-encoder sensitivity','selected':selected,'topic_features':topic_source,'results':results,'comparisons':contrasts,'lineage':lineage,'primary_relative_MAE_reduction':relative,'primary_success':relative>=.05 and effect['cluster_ci95'][1]<0,'selection_sha256':filehash(OUT/'business_encoder_selection.json'),'interpretation':'Same main cohort and reused historical predictions; no new hyperparameter search. Raw pre-calibration features only. Future availability never selects issued alerts. New held-out sentiment labels are unused. This is retrospective exploratory predictive evidence, not deployed benefit.'});print('Strongest frozen encoder business sensitivity completed',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--choose',action='store_true');args=parser.parse_args();choose() if args.choose else run()
