"""Local Phase2 application views backed exclusively by executed evidence."""
import html
import json
import pandas as pd
import numpy as np
import plotly.express as px
from yelplens.common import ROOT,read_json

PAGES=[('p2_benchmark','Phase 2 encoder benchmark'),('p2_topics','Temporal topic alignment'),('p2_detectors','Drift detector comparison'),('p2_updates','Adaptive update timeline'),('p2_risk','Risk and coverage comparison'),('p2_business','Business early-warning backtest'),('p2_hypotheses','Research hypothesis status'),('p2_evidence','Phase 2 evidence and limitations')]

def table(rows,columns=None):
    df=pd.DataFrame(rows)
    if columns:df=df.reindex(columns=columns)
    return '<div class="card">'+df.to_html(index=False,escape=True,float_format=lambda v:f'{v:.6f}')+'</div>'

def chart(fig,first=True):return '<div class="card">'+fig.to_html(full_html=False,include_plotlyjs=True if first else False)+'</div>'

def hypothesis_rows():
    root=ROOT/'research/results/phase2';rows=[]
    if (root/'adaptation_confirmation.json').exists():
        a=read_json(root/'adaptation_confirmation.json');rows.append({'investigation':'A','endpoint':'adapted minus frozen confirmation macro-F1','effect':a['paired']['paired_difference'],'ci95':a['paired']['difference_ci95'],'status':'supported' if a['primary_success'] else 'unsupported at prespecified effect threshold','scope':'same-era disjoint businesses; conditional on development-selected seed/model'})
    if (root/'monitoring.json').exists():
        matched=read_json(root/'matched_budget.json') if (root/'matched_budget.json').exists() else None
        p=matched['paired_composite_minus_periodic'] if matched else {}
        success=matched and p['paired_difference']>=.01 and p['difference_ci95'][0]>0 and matched['composite_metrics']['worst_quarter_f1']>=min(r['macro_f1'] for r in matched['periodic_timeline'])
        rows.append({'investigation':'B','endpoint':'realized-cost matched composite minus periodic macro-F1','effect':p.get('paired_difference'),'ci95':p.get('difference_ci95'),'status':'exploratory support' if success else 'inconclusive; practical improvement not established','scope':'exploratory cost-matched sensitivity; previously inspected 2021 and few quarters'})
    if (root/'business.json').exists():
        c=read_json(root/'business.json');p=next(r for r in c['paired_comparisons'] if r['model']=='nlp_drift' and r['baseline']=='historical_average' and r['minimum_origin_reviews']==5);rows.append({'investigation':'C','endpoint':'NLP+drift minus historical-average MAE','effect':p['mae_a_minus_b'],'ci95':p['cluster_ci95'],'status':'supported' if c['primary_success'] else 'unsupported at prespecified practical and interval criteria','scope':'exploratory; future-observed restaurants, no revenue claim'})
    return rows

def view(page,args):
    root=ROOT/'research/results/phase2';intro='<div class="status">Phase 2: local restricted evidence. Main-era analyses are exploratory. Confirmation uses different restaurants in the same 2021 era. Labels are rating-derived proxies.</div>'
    options={'p2_benchmark':('method',['','linear','svm','mlp','frozen_torch','partial','lora']),'p2_topics':('year',['','2018','2019','2020','2021']),'p2_detectors':('detector',['semantic','topic','uncertainty','mmd','psi','composite','page_hinkley']),'p2_business':('support',['5','3','10'])}
    if page in options:
        key,values=options[page];intro+='<div class="card"><form><input type="hidden" name="page" value="'+page+'"><label>'+key+'<select name="'+key+'">'+''.join('<option value="'+v+'"'+(' selected' if args.get(key,values[0])==v else '')+'>'+html.escape(v or 'All')+'</option>' for v in values)+'</select></label><button>Apply research filter</button></form></div>'
    mapping={'p2_benchmark':'adaptation_confirmation','p2_topics':'temporal_topics','p2_detectors':'monitoring','p2_updates':'monitoring','p2_risk':'adaptation_confirmation','p2_business':'business','p2_hypotheses':'business','p2_evidence':'phase1_audit'}
    if not (root/(mapping[page]+'.json')).exists():return intro+'<p>Unavailable: this module has no executed evidence yet.</p>'
    if page=='p2_benchmark':
        result=read_json(root/'adaptation_confirmation.json');body=table(result['results'],['model','n','macro_f1','balanced_accuracy','per_class_f1','nll','brier','ece','inference_seconds'])
        trials=pd.DataFrame(read_json(root/'adaptation_controlled_trials.json'));method=args.get('method','')
        if method:trials=trials[trials.method==method]
        body+='<p>Development-only accuracy and head-training cost; shared encoder-prefix inference cost is additional.</p>'+chart(px.scatter(trials,x='seconds',y='development_macro_f1',color='method',symbol='training_n',hover_data=['seed','trainable_parameters'],log_x=True))+table(trials.to_dict('records'),['name','development_macro_f1','trainable_parameters','optimization_steps','best_epoch','seconds'])
        body+='<p>Additional encoder downloads are blocked by local socket access. Full BERTopic is blocked by a missing compatible HDBSCAN dependency. No substituted model is presented as executed.</p>'
    elif page=='p2_topics':
        data=read_json(root/'temporal_topics.json');rows=[]
        for pair in data['alignment']:
            for r in pair['matches']:rows.append({'old_period':pair['old_period'],'new_period':pair['new_period'],**r})
        body=table(rows,['old_period','new_period','old','new','combined_similarity','word_cosine','semantic_cosine','margin_to_next','accepted'])
        for period in data['period_models']:
            if args.get('year') and args['year']!=period['period']:continue
            body+=f'<h3>{html.escape(period["period"])}: {period["n"]} reviews</h3>'+table([{'topic':i,'words':', '.join(words),'prevalence':period['prevalence'][i],'negative_fraction':period['within_topic_negative'][i]} for i,words in enumerate(period['top_words'])])
        body+='<p>'+html.escape(data['limitations'])+'</p>'
    elif page=='p2_detectors':
        timeline=pd.read_parquet(root/'detector_timeline.parquet');names=['semantic','topic','uncertainty','mmd','psi','composite','page_hinkley'];chosen=args.get('detector','semantic');chosen=chosen if chosen in names else 'semantic'
        body=chart(px.line(timeline,x='month',y=chosen,hover_data=['n','error']))+table(read_json(root/'monitoring.json')['diagnostic'])+'<p>Diagnostic enrichment resamples real low-rating reviews; these are controlled perturbations, not natural events. Stable-window false alerts must be considered alongside detection delay.</p>'
    elif page=='p2_updates':
        data=read_json(root/'monitoring.json');body=table(data['overall'],['policy','n','macro_f1','worst_quarter_f1','ece','labels','updates','triggers','recalibrations'])+chart(px.line(pd.DataFrame(data['policies']),x='quarter',y='macro_f1',color='policy',markers=True))+table(data['matched_budget_comparisons'])
        if (root/'matched_budget.json').exists():
            matched=read_json(root/'matched_budget.json');body+='<h3>Realized-cost matched scheduled control</h3>'+table([{'labels_each':matched['labels_each'],'updates_each':matched['updates_each'],**matched['paired_composite_minus_periodic']}])+'<p>'+html.escape(matched['interpretation'])+'</p>'
    elif page=='p2_risk':
        data=read_json(root/'adaptation_confirmation.json');curves=[]
        for row in data['results']:
            p=pd.read_parquet(root/('confirmation_predictions_'+row['model']+'.parquet'));confidence=p[['p0','p1','p2']].max(axis=1).to_numpy();idx=np.argsort(-confidence,kind='stable');error=(p.prediction!=p.label).to_numpy()[idx];risk=np.cumsum(error)/np.arange(1,len(p)+1)
            for i in np.unique(np.linspace(0,len(p)-1,100).astype(int)):curves.append({'model':row['model'],'coverage':(i+1)/len(p),'error':risk[i]})
        body=chart(px.line(pd.DataFrame(curves),x='coverage',y='error',color='model'))+'<p>Descriptive confirmation risk curves do not select deployment thresholds. Lower global error may conceal poor mixed-sentiment performance.</p>'
    elif page=='p2_business':
        data=read_json(root/'business.json');support=args.get('support','5');support=int(support) if support in ['3','5','10'] else 5;rows=[r for r in data['results'] if r['minimum_origin_reviews']==support]
        body=table(rows,['model','eligible_rows','evaluated_rows','restaurants','future_outcome_coverage','mae','rmse','alert_precision','false_positive_rate','ranking_spearman','alerts','resolved_alerts','unresolved_alerts','precision_lower_bound','precision_upper_bound'])+chart(px.bar(pd.DataFrame(rows),x='model',y='mae'))+table([r for r in data['paired_comparisons'] if r['minimum_origin_reviews']==support])+'<p>Alerts rank the top ten historically eligible restaurants per quarter before future availability is known. Unresolved alerts are retained and are not replaced. Precision and false-positive rates condition on resolved outcomes; bounds show uncertainty for all issued alerts. This is a retrospective review-outcome benchmark, not evidence of revenue or cost savings.</p>'
    elif page=='p2_hypotheses':body=table(hypothesis_rows())
    else:
        body='<p><a href="/phase2/annotation?annotator=A">Blinded annotator A</a> · <a href="/phase2/annotation?annotator=B">Blinded annotator B</a></p>'
        for name in ['independent_verification','dependencies','annotation_status']:
            path=root/(name+'.json');body+='<h3>'+name.replace('_',' ')+'</h3><pre>'+html.escape(json.dumps(read_json(path),indent=2) if path.exists() else 'Not yet available')+'</pre>'
        body+='<p>Two additional encoders and full BERTopic remain blocked. Human annotation awaits actual independent participants. Topic interpretations are not expert ground truth. No causal pandemic effect is established. Development selection across seeds is disclosed; no confirmation-driven reselection is allowed.</p>'
    return intro+body
