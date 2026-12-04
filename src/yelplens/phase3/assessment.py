"""Freeze all choices, then score the small new-business exploratory replication."""
import datetime as dt
import numpy as np
import pandas as pd
from yelplens.common import ROOT,read_json,filehash
from yelplens.evaluation import holm
from .core import OUT,save,config,preserve
from .cohort import FEATURES,LABELS,evaluation_labels
from .neutral import extended_metrics
from .statistics import seed_paired_interval
from .reliability import selective_summary

def freeze_choices():
    path=OUT/'selection_freeze.json'
    if path.exists():return read_json(path)
    required=['neutral_selection','reliability_rules','neutral_confirmation_predictions_ready','bertopic_parameter_selection','topic_encoder_selection','business_encoder_selection','full_topic_benchmark','temporal_alignment_freeze']
    required+=[alias+suffix for alias in ['minilm','e5','bge'] for suffix in ['_frozen_head_development','_adaptation_development','_frozen_predictions_ready','_adapted_predictions_ready']]
    missing=[name for name in required if not (OUT/(name+'.json')).exists()]
    if missing:raise RuntimeError('Choices/predictions not ready; new labels remain sealed: '+str(missing))
    membership=read_json(OUT/'confirmation_membership.json');artifacts=[]
    for name in required:
        p=OUT/(name+'.json');artifacts.append({'path':str(p.relative_to(ROOT)),'sha256':filehash(p)})
    for p in sorted((ROOT/'models/phase3').rglob('*')):
        if p.is_file():artifacts.append({'path':str(p.relative_to(ROOT)),'sha256':filehash(p)})
    for p in OUT.glob('*operating_rules.json'):artifacts.append({'path':str(p.relative_to(ROOT)),'sha256':filehash(p)})
    for p in OUT.glob('*predictions.parquet'):
        if 'retrospective' not in p.name and 'business' not in p.name:artifacts.append({'path':str(p.relative_to(ROOT)),'sha256':filehash(p)})
    record={'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'confirmation_membership_sha256':membership['membership_sha256'],'protocol_sha256':filehash(ROOT/'configs/phase3.yaml'),'adaptation_details_sha256':filehash(ROOT/'configs/phase3_adaptation_details.yaml'),'artifacts':artifacts,'new_labels_read_before_freeze':False,'scope':'Small new-business replication below planned sample minimum, exploratory; inspected prior cohorts remain retrospective','primary_family':'Three family-specific partial-vs-frozen contrasts, one class1 contrast and one calibrated selective-risk contrast; Holm across available primary tests','model_selection':'development seed means only; all new-cohort probability files and calibration operating rules are frozen before labels'};save('selection_freeze',record);return record

def load_predictions():
    pieces=[]
    for alias in ['minilm','e5','bge']:
        for kind in ['frozen','adapted']:
            p=pd.read_parquet(OUT/(alias+'_'+kind+'_predictions.parquet'));p['encoder']=alias;p['experiment']=kind;pieces.append(p)
    for name,kind in [('neutral_confirmation_predictions','neutral256'),('classical_confirmation_predictions','legacy_reference')]:
        p=pd.read_parquet(OUT/(name+'.parquet'));p['encoder']='minilm' if kind=='neutral256' else 'lexical';p['experiment']=kind;pieces.append(p)
    result=pd.concat(pieces,ignore_index=True);assert not result[['review_id','model']].duplicated().any();return result

def selected_risk_interval(frame,names,rules):
    first=frame[frame.model==names[0]].reset_index(drop=True);ids=first.review_id;y=first.label.to_numpy();groups=[g.index.to_numpy() for _,g in first.groupby('business_id',sort=True)];errors=[];accepted=[]
    for name in names:
        p=frame[frame.model==name].set_index('review_id').loc[ids];rule=next(r for r in rules['rows'] if r['model']==name and r['method']==rules['selected_confidence_method']);errors.append((p.prediction.to_numpy()!=y).astype(float));accepted.append(p['confidence_'+rules['selected_confidence_method']].to_numpy()>=rule['cutoff'])
    def values(ix):
        reduction=[];coverage=[];class1=[]
        for error,keep in zip(errors,accepted):
            chosen=keep[ix];reduction.append(float(error[ix].mean()-error[ix][chosen].mean()) if chosen.any() else 0.);coverage.append(float(chosen.mean()));middle=y[ix]==1;class1.append(float(chosen[middle].mean()) if middle.any() else 0.)
        return np.mean(reduction),np.mean(coverage),min(class1)
    point=values(np.arange(len(y)));rng=np.random.default_rng(42);draws=[]
    for _ in range(1000):
        ix=np.concatenate([groups[k] for k in rng.integers(0,len(groups),len(groups))]);draws.append(values(ix))
    draws=np.asarray(draws);p=(int((abs(draws[:,0]-point[0])>=abs(point[0])).sum())+1)/1001
    return {'mean_full_minus_selective_error':float(point[0]),'error_reduction_ci95':np.quantile(draws[:,0],[.025,.975]).tolist(),'mean_coverage':float(point[1]),'minimum_class1_coverage_across_seeds':float(point[2]),'coverage_ci95':np.quantile(draws[:,1],[.025,.975]).tolist(),'centered_bootstrap_p':p,'restaurants':len(groups),'replicates':1000}

def run():
    if (OUT/'final_assessment.json').exists():return read_json(OUT/'final_assessment.json')
    freeze_choices();labels=evaluation_labels();save('confirmation_unsealed',{'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'selection_freeze_sha256':filehash(OUT/'selection_freeze.json'),'labels_sha256':filehash(LABELS),'status':'first new-cohort metric evaluation starts after immutable choices; cohort is below planned size'})
    new=pd.read_parquet(FEATURES).merge(labels,on='review_id',validate='one_to_one');new['unseen']=True;main=pd.read_parquet(ROOT/'data/processed/main.parquet');source=pd.concat([main[main.split=='test'][['review_id','business_id','date','label','unseen']],new[['review_id','business_id','date','label','unseen']]],ignore_index=True);predictions=load_predictions();merged=predictions.merge(source,on=['review_id','business_id','date'],how='left',validate='many_to_one');assert merged.label.notna().all();merged.label=merged.label.astype(int);rows=[]
    for model,frame in merged.groupby('model',sort=True):
        masks={'new_restaurants_exploratory':frame.segment=='sealed_new_restaurants','inspected_temporal':(frame.segment!='sealed_new_restaurants')&~frame.unseen,'inspected_unseen_restaurants':(frame.segment!='sealed_new_restaurants')&frame.unseen}
        for group,mask in masks.items():
            part=frame[mask]
            if part.empty:continue
            prob=part[['p0','p1','p2']].to_numpy();prob=prob if np.isfinite(prob).all() else None;training_n=part.training_n.iloc[0] if 'training_n' in part else None;seed=part.seed.iloc[0] if 'seed' in part else None;quarter=pd.to_datetime(part.date).dt.to_period('Q').astype(str);periods=[]
            for period,g in part.groupby(quarter):periods.append({'quarter':period,'n':len(g),'macro_f1':extended_metrics(g.label.to_numpy(),g.prediction.to_numpy())['macro_f1']})
            rows.append({'model':model,'encoder':part.encoder.iloc[0],'experiment':part.experiment.iloc[0],'group':group,'training_n':int(training_n) if pd.notna(training_n) else None,'seed':int(seed) if pd.notna(seed) else None,'restaurants':int(part.business_id.nunique()),'worst_quarter_macro_f1':min(r['macro_f1'] for r in periods),'quarter_results':periods,**extended_metrics(part.label.to_numpy(),part.prediction.to_numpy(),prob)})
    rule_map={}
    for p in OUT.glob('*operating_rules.json'):
        for r in read_json(p).get('rules',[]):rule_map[(r['model'],r['method'])]=r
    selective=[]
    for row in rows:
        if row['training_n']!=3000:continue
        frame=merged[merged.model==row['model']]
        mask=frame.segment=='sealed_new_restaurants' if row['group']=='new_restaurants_exploratory' else (frame.segment!='sealed_new_restaurants')&(frame.unseen==(row['group']=='inspected_unseen_restaurants'))
        part=frame[mask];prob=part[['p0','p1','p2']].to_numpy()
        for method in ['maximum_probability','entropy','margin','prototype_distance']:
            rule=rule_map.get((row['model'],method));column='confidence_'+method
            if rule is not None and column in part and np.isfinite(part[column]).all():selective.append({'model':row['model'],'encoder':row['encoder'],'experiment':row['experiment'],'group':row['group'],'method':method,'n':len(part),**selective_summary(part.label.to_numpy(),prob,part[column].to_numpy(),rule['cutoff'])})
    save('final_reliability',{'results':selective,'operating_thresholds':'Frozen calibration-set nominal80percent coverage; final labels never select thresholds','curves':'descriptive; error-target coverage summaries are not deployable test-selected cutoffs'})
    fresh=merged[merged.segment=='sealed_new_restaurants'].copy();ordered=new.review_id.tolist();y=new.label.to_numpy();groups=new.business_id.to_numpy()
    def interval(anames,bnames):
        a=np.stack([fresh[fresh.model==name].set_index('review_id').loc[ordered].prediction.to_numpy() for name in anames]);b=np.stack([fresh[fresh.model==name].set_index('review_id').loc[ordered].prediction.to_numpy() for name in bnames]);return seed_paired_interval(y,a,b,groups)
    primary=[];secondary=[]
    for alias in ['minilm','e5','bge']:
        a=[f'{alias}_partial_3000_{s}' for s in [21,42,123]];b=[f'{alias}_frozen_3000_{s}' for s in [21,42,123]];result=interval(a,b);primary.append({'question':'RQ1','encoder':alias,**result,'p_for_adjustment':result['centered_bootstrap_p']})
        for method in ['lora','head_only']:
            result=interval([f'{alias}_{method}_3000_{s}' for s in [21,42,123]],b);secondary.append({'analysis':'adaptation_ablation','encoder':alias,'method':method,**result})
    selection=read_json(OUT/'neutral_selection.json');chosen=selection['selected_models'];baseline=[f'ordinary_logistic_3000_{s}' for s in [21,42,123]];neutral=interval(chosen,baseline);primary.append({'question':'RQ2','method':selection['selected_method'],**neutral,'p_for_adjustment':neutral['class_centered_bootstrap_p'][1]});secondary.append({'analysis':'focal_or_selected_method_vs_same_architecture_MLP',**interval(chosen,[f'ordinary_mlp_3000_{s}' for s in [21,42,123]])})
    reliability=read_json(OUT/'reliability_rules.json')
    if reliability['selected_confidence_method'] is not None:
        risk=selected_risk_interval(fresh,chosen,reliability);primary.append({'question':'RQ4','confidence_method':reliability['selected_confidence_method'],**risk,'p_for_adjustment':risk['centered_bootstrap_p']})
    for row,adjusted in zip(primary,holm([r['p_for_adjustment'] for r in primary])):row['holm_p']=adjusted
    hypotheses=[]
    for row in primary:
        if row['question']=='RQ1':supported=row['mean_macro_f1_difference']>=.02 and row['macro_difference_ci95'][0]>0 and row['holm_p']<.05
        elif row['question']=='RQ2':supported=row['mean_class_f1_difference'][1]>=.03 and row['class_difference_ci95'][1][0]>0 and row['mean_macro_f1_difference']>=-.01 and min(row['mean_class_f1_difference'][k] for k in [0,2])>=-.02 and row['holm_p']<.05
        else:supported=row['mean_full_minus_selective_error']>=.02 and row['error_reduction_ci95'][0]>0 and row['mean_coverage']>=.8 and row['minimum_class1_coverage_across_seeds']>=.5 and row['holm_p']<.05
        hypotheses.append({'question':row['question'],'encoder':row.get('encoder'),'practical_criteria_met':bool(supported),'status':'exploratory support' if supported else 'unsupported_or_inconclusive','scope':'new restaurants in old2021 era, below planned sample minimum; not full confirmatory evidence'})
    family_count=sum(r['question']=='RQ1' and r['practical_criteria_met'] for r in hypotheses);hypotheses.append({'question':'RQ1_cross_family_generalization','families_meeting_criteria':family_count,'status':'exploratory support' if family_count>=2 else 'not established across two families'})
    topics=read_json(OUT/'bertopic_parameter_selection.json')['selected'];criteria=topics['development_coverage']>=.5 and topics['diversity']>=.5 and topics['seed_stability']>=.7;hypotheses.append({'question':'RQ3','proxy_criteria_met':bool(criteria),'status':'proxy criteria met; human interpretability unvalidated' if criteria else 'prespecified topic proxy criteria not all met','scope':'development-selected topic proxies; no expert human labels'})
    merged.to_parquet(OUT/'final_scored_predictions.parquet',index=False);record={'status':'executed exploratory new-business replication','new_reviews':len(new),'new_restaurants':int(new.business_id.nunique()),'planned_minimum_met':len(new)>=config()['new_confirmation']['minimum_target'],'results':rows,'primary_contrasts':primary,'secondary_contrasts':secondary,'hypotheses':hypotheses,'new_cohort_class_counts':new.label.value_counts().sort_index().to_dict(),'selection_freeze_sha256':filehash(OUT/'selection_freeze.json'),'prediction_sha256':filehash(OUT/'final_scored_predictions.parquet'),'interpretation':'All model and operating-rule artifacts were hashed before first new-label scoring. Repeated seed predictions are averaged inside restaurant bootstrap draws. Main/P2 historical results are not relabeled untouched. Primary p values are centered-bootstrap approximations with Holm correction; conditional intervals do not include selection uncertainty.'};save('final_assessment',record);print('Final new-business assessment completed without model reselection',flush=True);return record

if __name__=='__main__':run()
