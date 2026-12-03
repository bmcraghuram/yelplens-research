"""Publication-oriented local figures from executed results, in three formats."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .common import ROOT,read_json

def generate(stage='main'):
    result=ROOT/f'research/results/{stage}';dest=ROOT/f'research/figures/{stage}';dest.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.bbox':'tight'})
    outputs=[]
    def save(fig,name):
        for ext in ['png','svg','pdf']:fig.savefig(dest/f'{name}.{ext}',dpi=220)
        outputs.append(name);plt.close(fig)
    if (result/'sentiment.json').exists():
        data=read_json(result/'sentiment.json');stats=read_json(result/'statistical_intervals.json') if (result/'statistical_intervals.json').exists() else {};intervals={(r['model'],r['group']):r['cluster_ci95'] for r in stats.get('per_model_intervals',[])}
        fig,axes=plt.subplots(1,2,figsize=(12,4.5),sharey=True,layout='constrained')
        for ax,group in zip(axes,['temporal','unseen']):
            rows=[r for r in data['results'] if r['split']=='test' and r['group']==group];values=np.array([r['macro_f1'] for r in rows]);ci=np.array([intervals.get((r['model'],group),[r['macro_f1'],r['macro_f1']]) for r in rows]);ax.barh(np.arange(len(rows)),values,color='#236b8e');ax.errorbar(values,np.arange(len(rows)),xerr=np.maximum(0,np.stack([values-ci[:,0],ci[:,1]-values])),fmt='none',ecolor='#183346',capsize=2);ax.set_yticks(np.arange(len(rows)),[r['model'].replace('_',' ') for r in rows]);ax.set_xlim(0,1);ax.set_xlabel('Macro-F1; restaurant-cluster95% interval');ax.set_title(group+' protocol, n='+str(rows[0]['n']));ax.grid(axis='x',alpha=.2)
        fig.suptitle('2021 rating-derived sentiment proxies; frozen main cohort');save(fig,'sentiment_comparison')
        fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
        for name in ['word_logistic','contextual_logistic','word_svm']:
            row=next(r for r in data['results'] if r['split']=='test' and r['group']=='temporal' and r['model']==name);bins=row['reliability_bins'];axes[0].plot([b['confidence'] for b in bins],[b['accuracy'] for b in bins],'o-',label=name)
            pred=pd.read_parquet(result/f'predictions_{name}.parquet');pred=pred[(pred.split=='test')&~pred.unseen];probs=pred[['p0','p1','p2']].to_numpy();order=np.argsort(-probs.max(1),kind='stable');errors=(pred.prediction.to_numpy()!=pred.label.to_numpy())[order];risk=np.cumsum(errors)/np.arange(1,len(errors)+1);axes[1].plot(np.arange(1,len(errors)+1)/len(errors),risk,label=name)
        axes[0].plot([0,1],[0,1],':',color='gray');axes[0].set(xlabel='Mean predicted confidence',ylabel='Observed proxy accuracy',title='Temporal test reliability');axes[1].set(xlabel='Accepted coverage',ylabel='Selective error',title='Temporal test risk–coverage');axes[1].legend(fontsize=8);save(fig,'calibration_selective')
    if (result/'drift.json').exists():
        rows=pd.DataFrame(read_json(result/'drift.json')['timeline']);fig,axes=plt.subplots(2,1,figsize=(10,6),sharex=True,layout='constrained');x=np.arange(len(rows));axes[0].plot(x,rows.rating_js,label='Rating JS');axes[0].plot(x,rows.topic_js,label='Topic JS');axes[0].plot(x,rows.centroid_cosine_distance,label='Centroid cosine');axes[0].legend();axes[0].set_ylabel('Descriptive distribution distance');axes[1].plot(x,rows.rff_mmd2,label='RFF MMD squared');ci=np.array(rows.rff_mmd2_cluster_ci95.tolist());axes[1].fill_between(x,ci[:,0],ci[:,1],alpha=.2);axes[1].set_xticks(x[::2],rows.quarter.iloc[::2],rotation=45);axes[1].set_ylabel('MMD²; restaurant interval');fig.suptitle('Quarterly representation/prevalence drift; not pandemic causality');save(fig,'drift_timeline')
    if (result/'adaptation.json').exists():
        rows=pd.DataFrame(read_json(result/'adaptation.json')['results']);fig,ax=plt.subplots(figsize=(9,4),layout='constrained')
        for name,g in rows.groupby('policy'):ax.plot(g.quarter,g.macro_f1,'o-',label=name)
        ax.set(xlabel='Future evaluation quarter',ylabel='Macro-F1',title='Rolling-origin updates; inspect realized costs before comparison');ax.legend(fontsize=8);save(fig,'update_policies')
    if (result/'impact.json').exists():
        rows=read_json(result/'impact.json')['results']
        if rows:
            fig,ax=plt.subplots(figsize=(8,4),layout='constrained');ax.barh([r['model'] for r in rows],[r['mae'] for r in rows],color='#236b8e');ax.set(xlabel='MAE in next-quarter negative-review proportion',title='Business-outcome backtest; lower is better');save(fig,'business_backtest')
    topic=result/'topic_assignments_nmf.parquet'
    if topic.exists():
        df=pd.read_parquet(topic);df['month']=df.date.str[:7];counts=df.groupby(['month','topic']).size().unstack(fill_value=0);share=counts.div(counts.sum(1),axis=0);fig,ax=plt.subplots(figsize=(10,4),layout='constrained');share.index=pd.to_datetime(share.index);share.plot.area(ax=ax,colormap='tab20');ax.set(ylabel='Assignment proportion',xlabel='Review month',title='Fixed train-reference NMF topics; labels require human validation');ax.legend(title='Topic',ncol=4,fontsize=8);save(fig,'topic_evolution')
    return outputs
