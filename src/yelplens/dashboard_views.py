"""Local artifact-driven charts; no demonstration research values."""
import html
import json
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from .common import ROOT,read_json,digest

def card(content):return '<div class="card">'+content+'</div>'
def chart(fig):
    fig.update_layout(template='plotly_white',font=dict(family='Arial'),margin=dict(l=30,r=20,t=50,b=35))
    return card(fig.to_html(full_html=False,include_plotlyjs=True,config={'displaylogo':False,'responsive':True}))
def table(df):return card(df.to_html(index=False,escape=True,float_format=lambda v:f'{v:.4f}'))
def note(text):return card('<p>'+html.escape(text)+'</p>')

def evidence_view(page,stage,arguments):
    """Return a rendered substantive view, or None for truthful unavailable handling."""
    root=ROOT/f'research/results/{stage}'
    if page=='sentiment' and (root/'sentiment.json').exists():
        data=read_json(root/'sentiment.json');rows=pd.DataFrame([{k:r.get(k) for k in ['model','split','group','n','macro_f1','accuracy','nll','brier','ece']} for r in data['results']])
        chosen=arguments.get('model','')
        if chosen:rows=rows[rows.model==chosen]
        test=rows[rows.split=='test'];result=chart(px.bar(test,x='model',y='macro_f1',color='group',barmode='group',title='Frozen-cohort final macro-F1; rating-derived proxies'))+table(rows)
        comparisons=pd.DataFrame([{k:r[k] for k in ['group','a','b','paired_difference','difference_ci95','holm_p']} for r in data['paired_comparisons']])
        return result+table(comparisons)+note('Paired differences use 1000 restaurant-cluster bootstrap replicates. Primary contextual-versus-word Logistic comparison was fixed before final performance. Model comparisons are observational and conditional on the cohort.')
    if page=='drift' and (root/'drift.json').exists():
        data=read_json(root/'drift.json');df=pd.DataFrame(data['timeline'])
        return chart(px.line(df,x='quarter',y=['rating_js','topic_js','centroid_cosine_distance'],markers=True,title='Quarterly distribution differences in a common representation'))+chart(px.line(df,x='quarter',y=['prediction_error','mean_confidence'],markers=True,title='Frozen-model error and confidence'))+table(df)+note(data['interpretation'])
    if page=='adaptation' and (root/'adaptation.json').exists():
        data=read_json(root/'adaptation.json');df=pd.DataFrame(data['results'])
        return chart(px.line(df,x='quarter',y='macro_f1',color='policy',markers=True,title='Rolling-origin classifier update experiment'))+chart(px.line(df,x='quarter',y='labels_acquired',color='policy',markers=True,title='Realized new-label costs'))+table(df[['policy','quarter','n','macro_f1','nll','ece','updates_so_far','labels_acquired','update_cpu_wall_seconds']])+note(data['budget_caveat'])
    if page in ('impact','concerns') and (root/'impact.json').exists():
        data=read_json(root/'impact.json')
        if not data['results']:return note('Executed backtest yielded insufficient business-quarter support. No impact metric or concern alert is available.')
        rows=pd.DataFrame(data['results'])
        result=chart(px.bar(rows,x='model',y='mae',title='Next-quarter sampled negative-review proportion: lower MAE is better'))+table(rows)+note('Retrospective forecasts within the sampled cohort; no revenue, operational improvement or pandemic causality is established.')
        if page=='concerns' and (root/'business_predictions.parquet').exists():
            panel=pd.read_parquet(root/'business_predictions.parquet');latest=panel.origin.max();cutoff=float(arguments.get('confidence','0') or 0);queue=panel[(panel.origin==latest)&(panel.confidence>=cutoff)].nlargest(10,'nlp_uncertainty').copy();queue['restaurant']=queue.business_id.map(lambda b:'restaurant-'+digest(b)[:8])
            result=note('Retrospective review-capacity queue: at most10 supported businesses from origin '+latest+'. Signals use only origin information; future outcomes are shown solely for backtest inspection.')+table(queue[['restaurant','origin','n','future_n','nlp_uncertainty','future_negative','confidence']])+result
        return result
    if page=='calibration' and (root/'sentiment.json').exists():
        data=read_json(root/'sentiment.json');fig=go.Figure();fig.add_trace(go.Scatter(x=[0,1],y=[0,1],mode='lines',name='Perfect calibration',line=dict(dash='dash',color='gray')))
        rows=[]
        for r in data['results']:
            if r['split']!='test' or r['group']!='temporal' or 'ece' not in r:continue
            if arguments.get('model') and arguments['model']!=r['model']:continue
            if r['model'] in ['word_logistic','contextual_logistic','word_svm']:
                bins=r['reliability_bins'];fig.add_trace(go.Scatter(x=[b['confidence'] for b in bins],y=[b['accuracy'] for b in bins],mode='lines+markers',name=r['model']))
            rows.append({'model':r['model'],'n':r['n'],'ece':r['ece'],'brier':r['brier'],'nll':r['nll'],'coverage':r.get('selective',{}).get('test_coverage'),'selective_error':r.get('selective',{}).get('test_error')})
        fig.update_layout(title='Final reliability diagram; calibration fitted in an earlier period',xaxis_title='Mean predicted confidence',yaxis_title='Observed proxy-label accuracy')
        result=chart(fig)+table(pd.DataFrame(rows))
        if (root/'uncertainty.json').exists():
            u=read_json(root/'uncertainty.json');urows=pd.DataFrame([{k:r[k] for k in ['model','confidence_method','group','test_n','test_coverage','test_selective_error','full_error','aurc']} for r in u['results']]);result+=table(urows)
            classrows=[]
            for record in u['results']:
                if record['model']==(arguments.get('model') or 'word_logistic') and record['confidence_method']=='maximum_probability' and record['group']=='temporal':
                    classrows=record['per_class'];break
            if classrows:
                result+=table(pd.DataFrame(classrows))+note('Class-conditional warning: overall abstention can lower total error while retaining confidently wrong three-star/mixed-proxy cases. Read per-class coverage and error; global ECE does not guarantee classwise reliability.')
        cutoff=float(arguments.get('confidence','0') or 0)
        selected_model=arguments.get('model') or 'word_logistic'
        path=root/f'predictions_{selected_model}.parquet'
        if cutoff>0 and path.exists():
            predictions=pd.read_parquet(path);part=predictions[(predictions.split=='test')&~predictions.unseen];accepted=part[['p0','p1','p2']].max(1)>=cutoff
            result+=note(f'Exploratory display cutoff {cutoff:.2f}: {int(accepted.sum())}/{len(part)} temporal test reviews accepted. This user-selected cutoff is not the preregistered threshold or a tuned scientific result.')
        return result+note('Coverage thresholds come from calibration data. A final risk–coverage curve evaluates rankings; it does not tune the deployed threshold. Error and coverage can differ sharply by class.')
    if page=='topics' and (root/'topics.json').exists():
        data=read_json(root/'topics.json');method=arguments.get('topic_method','nmf')
        allowed={r['method'] for r in data['results']}
        if method not in allowed:return note('Unknown topic method. Available: '+', '.join(sorted(allowed)))
        assignments=pd.read_parquet(root/f'topic_assignments_{method}.parquet')
        cohort=pd.read_parquet(ROOT/f'data/processed/{stage}.parquet',columns=['review_id','city','categories'])
        assignments=assignments.merge(cohort,on='review_id',validate='one_to_one')
        if arguments.get('city'):assignments=assignments[assignments.city==arguments['city']]
        if arguments.get('start'):assignments=assignments[assignments.date.str[:10]>=arguments['start']]
        if arguments.get('end'):assignments=assignments[assignments.date.str[:10]<=arguments['end']]
        if arguments.get('category'):assignments=assignments[assignments.categories.map(lambda s:arguments['category'] in [v.strip() for v in s.split(',')])]
        if arguments.get('sentiment') in ['0','1','2']:assignments=assignments[assignments.label==int(arguments['sentiment'])]
        if len(assignments)<30:return note(f'Only{len(assignments)} reviews satisfy the filters. Fewer than30 reviews: topic trends are suppressed.')
        assignments['month']=assignments.date.str[:7]
        selected=arguments.get('topic','')
        counts=assignments.groupby(['month','topic']).size().rename('count').reset_index();totals=counts.groupby('month')['count'].transform('sum');counts['prevalence']=counts['count']/totals
        if selected and selected.isdigit():counts=counts[counts.topic==int(selected)]
        summary=next(r for r in data['results'] if r['method']==method)
        labels=pd.DataFrame([{'topic':i,'reference_top_words':', '.join(words),'interpretation':'unvalidated top-word summary'} for i,words in enumerate(summary['top_words'])])
        return note('Method '+method+'. The reference was fitted only on training-period non-holdout restaurants. Topic IDs have shared semantics within this fixed space; word summaries are not human expert labels.')+chart(px.line(counts,x='month',y='prevalence',color=counts.topic.astype(str),title='Common-reference topic assignment prevalence'))+table(labels)+table(pd.DataFrame([{k:r[k] for k in ['method','umass_development_document_cooccurrence','topic_diversity_top10','assignment_coverage','outlier_rate']} for r in data['results']]))
    if page=='failures' and (root/'failure_analysis.json').exists():
        data=read_json(root/'failure_analysis.json');df=pd.DataFrame(data['heuristic_subgroups'])
        if arguments.get('model'):df=df[df.model==arguments['model']]
        return chart(px.bar(df[df.present],x='heuristic_flag',y='error_rate',color='model',barmode='group',title='Exploratory error associations; patterns are not annotated causes'))+table(df)+note(data['interpretation'])
    if page=='provenance' and (ROOT/'data_manifest.json').exists():
        m=read_json(ROOT/'data_manifest.json')
        if not m.get('stream',{}).get('complete'):return None
        cohort=read_json(root/'cohort.json') if (root/'cohort.json').exists() else None
        rows=[{'quantity':'Source review records','value':m['stream']['counts']['source_lines']},{'quantity':'Eligible AZ restaurant reviews before quality','value':m['stream']['counts']['eligible_az_before_quality']},{'quantity':'Quality-retained eligible reviews','value':m['stream']['counts']['quality_retained']},{'quantity':'AZ category-token restaurants','value':m['az_restaurants']}]
        if cohort:rows += [{'quantity':k,'value':cohort[k]} for k in ['retained','restaurants','cities','date_min','date_max']]
        result=table(pd.DataFrame(rows))+note('Source is identified by file hashes, not an assumed named release. Acquisition was confirmed by the owner in this session. Observed source dates: '+m['stream']['min_date']+' through '+m['stream']['max_date']+'. Raw text, reviewer pseudonyms, embeddings, predictions and learned artifacts remain local.')
        if cohort:result+=table(pd.DataFrame(cohort['splits']))
        return result
    return None
