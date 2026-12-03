"""Loopback-only Flask/Plotly research app with truthful missing-artifact states.

Streamlit was unavailable in the offline wheel cache. This small local app keeps
the same research navigation without adding a network dependency.
"""
from __future__ import annotations
import json
from pathlib import Path
from flask import Flask,request,render_template_string,abort
from .common import ROOT,read_json

PAGES=[('overview','Research overview'),('provenance','Dataset and provenance'),('trends','Longitudinal review trends'),('sentiment','Sentiment model comparisons'),('topics','Topic evolution'),('drift','Semantic drift monitoring'),('calibration','Calibration and selective prediction'),('adaptation','Model-update experiment'),('concerns','Emerging concern detection'),('impact','Business outcome backtesting'),('failures','Failure analysis'),('limitations','Limitations and reproducibility')]

TEMPLATE='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>YelpLens · {{title}}</title><style>
*{box-sizing:border-box}p,footer,.status{overflow-wrap:anywhere}body{margin:0;background:#f5f7fa;color:#183346;font:16px system-ui}aside{position:fixed;width:245px;top:0;bottom:0;background:#102c3b;color:#fff;padding:24px 18px;overflow:auto}aside h1{font-size:25px;margin:0}aside p{font-size:12px;color:#b5cedc}a{color:#17678b}aside a{display:block;color:#d4e3eb;text-decoration:none;padding:9px;border-radius:6px;font-size:13px}aside a.active{background:#285468;color:#fff}main{margin-left:245px;padding:36px;max-width:1200px}h2{margin-top:0;font-size:28px}.card{padding:24px;background:white;border:1px solid #d9e2e8;border-radius:10px;margin-bottom:20px}.status{padding:16px;background:#fff4d8;border-left:4px solid #af7610;margin:18px 0}.muted{color:#587180;font-size:14px}form{display:flex;gap:12px;flex-wrap:wrap}label{font-size:12px;display:flex;flex-direction:column;gap:4px}input,select,button{padding:8px;border:1px solid #cad6df;border-radius:5px;background:white}button{background:#17678b;color:white}pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:600px;overflow:auto}table{border-collapse:collapse;width:100%;font-size:13px}td,th{text-align:left;padding:10px;border-bottom:1px solid #e3e9ed}footer{font-size:12px;color:#587180} @media(max-width:760px){aside{position:static;width:auto}aside nav{display:flex;flex-wrap:wrap}aside a{font-size:11px;padding:6px}main{margin-left:0;padding:18px}table{display:block;overflow-x:auto}}
</style></head><body><aside><h1>YelpLens</h1><p>LOCAL RESEARCH WORKSPACE<br>Temporal reliability · CPU only</p><nav>{%for key,label in pages%}<a class="{{'active' if key==page else ''}}" href="/?page={{key}}&stage={{stage}}">{{label}}</a>{%endfor%}</nav></aside><main><p class="muted">Subsequent research extension · unpublished</p><h2>{{title}}</h2><div class="card"><form><input type="hidden" name="page" value="{{page}}"><label>Evidence stage<select name="stage"><option {{'selected' if stage=='main' else ''}}>main</option><option {{'selected' if stage=='pilot' else ''}}>pilot</option></select></label>{% if filterable %}<label>Start<input type="date" name="start" value="{{start}}"></label><label>End<input type="date" name="end" value="{{end}}"></label><label>City<select name="city"><option value="">All cities</option>{%for c in cities%}<option {{'selected' if c==city else ''}}>{{c}}</option>{%endfor%}</select></label><label>Category<input name="category" value="{{category}}"></label><label>Sentiment<select name="sentiment"><option value="">All classes</option>{%for v in ['negative','neutral/mixed proxy','positive']%}<option value="{{loop.index0}}" {{'selected' if sentiment==loop.index0|string else ''}}>{{v}}</option>{%endfor%}</select></label>{%endif%}<button>Apply</button></form></div>
{%if status%}<div class="status">{{status}}</div>{%endif%}{{body|safe}}<footer>Research evidence only. Rating-derived labels are noisy proxies. Observational differences do not establish pandemic causality. Data and learned artifacts remain on this laptop.</footer></main></body></html>'''

EXTRA_FILTERS='''{%if page in ['sentiment','calibration','failures']%}<label>Model<select name="model"><option value="">All available</option>{%for v in ['word_logistic','contextual_logistic','word_svm','fusion_logistic']%}<option {{'selected' if request.args.get('model')==v else ''}}>{{v}}</option>{%endfor%}</select></label>{%endif%}{%if page=='topics'%}<label>Topic method<select name="topic_method">{%for v in ['nmf','lda','contextual_ctfidf']%}<option {{'selected' if request.args.get('topic_method','nmf')==v else ''}}>{{v}}</option>{%endfor%}</select></label><label>Topic (0–7)<input name="topic" type="number" min="0" max="7" value="{{request.args.get('topic','')}}"></label>{%endif%}{%if page in ['calibration','concerns']%}<label>Exploratory confidence cutoff<input name="confidence" type="number" step="0.05" min="0" max="1" value="{{request.args.get('confidence','0')}}"></label>{%endif%}<button>Apply</button>'''
TEMPLATE=TEMPLATE.replace('<button>Apply</button>',EXTRA_FILTERS)
TEMPLATE=TEMPLATE.replace('</style>','.card{overflow-x:auto;min-width:0;max-width:100%}.plotly-graph-div{max-width:100%} </style>')

def create_app():
    app=Flask(__name__)
    from .phase2.annotation import register
    register(app)
    @app.get('/health')
    def health():return {'status':'ok','binding':'loopback','research_complete':False}
    @app.get('/')
    def home():
        import html
        import re
        import datetime
        page=request.args.get('page','overview');stage=request.args.get('stage','main')
        if page not in dict(PAGES) or stage not in ('main','pilot'):abort(400)
        for key in ['start','end']:
            if request.args.get(key):
                try:datetime.date.fromisoformat(request.args[key])
                except ValueError:abort(400)
        if request.args.get('confidence'):
            try:
                if not 0<=float(request.args['confidence'])<=1:abort(400)
            except ValueError:abort(400)
        if request.args.get('model') and not re.fullmatch(r'[a-z][a-z0-9_]*',request.args['model']):abort(400)
        title=dict(PAGES)[page];root=ROOT/f'research/results/{stage}'; status='';body='';cities=[];filterable=page in ['trends','concerns','topics'];df=None
        if page.startswith('p2_'):
            from .phase2.views import view
            return render_template_string(TEMPLATE,title=title,page=page,pages=PAGES,stage=stage,status='',body=view(page,request.args),cities=[],filterable=False)
        source=ROOT/f'data/processed/{stage}.parquet'
        if filterable and source.exists():
            import pandas as pd
            df=pd.read_parquet(source,columns=['date','city','categories','label','stars','business_id'])
            cities=sorted(df.city.unique())
            start=request.args.get('start','');end=request.args.get('end','');city=request.args.get('city','');category=request.args.get('category','');sentiment=request.args.get('sentiment','')
            if start:df=df[df.date.str[:10]>=start]
            if end:df=df[df.date.str[:10]<=end]
            if city:df=df[df.city==city]
            if category:df=df[df.categories.map(lambda t:category in [s.strip() for s in t.split(',')])]
            if sentiment:
                if sentiment not in ('0','1','2'):abort(400)
                df=df[df.label==int(sentiment)]
            body+=f'<div class="card"><strong>{len(df):,} reviews · {df.business_id.nunique():,} restaurants</strong></div>'
            if len(df)<30:status='Fewer than 30 reviews: estimates are unstable; no business alert is supported.'
            elif page=='trends':
                import plotly.express as px
                monthly=df.assign(month=df.date.str[:7]).groupby('month').agg(reviews=('stars','size'),mean_stars=('stars','mean')).reset_index()
                body+='<div class="card">'+px.line(monthly,x='month',y='reviews',title='Review counts in filtered sampled cohort').to_html(full_html=False,include_plotlyjs=True)+'</div>'
                body+='<div class="card">'+px.line(monthly,x='month',y='mean_stars',title='Review-weighted average stars; descriptive').to_html(full_html=False,include_plotlyjs=False)+'</div>'
        if page=='overview':
            body+='<div class="card"><p>How do sentiment reliability, customer concerns, and business-level review outcomes change across time and restaurants?</p><p>This extension separates descriptive changes, predictive accuracy, calibration, and retrospective business signals.</p></div>'
            if not (root/'completed.json').exists():status='Research incomplete. No completed '+stage+' experiment is available. Historical notebook results are not substituted for new experiments.'
        elif page=='limitations':
            body+='<div class="card"><p>Raw text and learned artifacts stay local; findings dissemination remains subject to the applicable Yelp terms. Star labels are not human sentiment ground truth. Restaurant dependence, composition, seasonality and pretrained-data overlap limit interpretation.</p><p>Read the executed verification and sensitivity evidence before interpreting results. See docs/RESEARCH_LIMITATIONS.md and technical_handoff/FINAL_VALIDATION_REPORT.md.</p></div>'
        elif page=='provenance':
            f=ROOT/'data_manifest.json'
            if f.exists():body+='<div class="card"><pre>'+html.escape(json.dumps(read_json(f),indent=2))+'</pre></div>'
            else:status='Source inventory exists, but lawful source processing and a full data manifest are pending current-permission confirmation.'
        elif page=='sentiment' and (root/'sentiment.json').exists():
            import pandas as pd
            rows=read_json(root/'sentiment.json')['results'];table=pd.DataFrame([{k:r.get(k) for k in ['model','split','group','n','macro_f1','accuracy','nll','brier','ece']} for r in rows])
            model=request.args.get('model','')
            if model:table=table[table.model==model]
            body+='<div class="card">'+table.to_html(index=False,escape=True,float_format=lambda x:f'{x:.4f}')+'</div>'
        elif page not in ['trends','overview','limitations','provenance']:
            file={'sentiment':'sentiment','topics':'topics','drift':'drift','calibration':'sentiment','adaptation':'adaptation','concerns':'impact','impact':'impact','failures':'annotation_status'}[page]
            f=root/(file+'.json')
            if f.exists():body+='<div class="card"><pre>'+html.escape(json.dumps(read_json(f),indent=2))+'</pre></div>'
            else:status=f'Unavailable: {title.lower()} has no executed {stage} artifact. No demonstration metrics are shown.'
        if filterable and df is None:status='No executed '+stage+' cohort is available for filtering.'
        if page=='concerns':body+='<div class="card"><p>Concern labels require evidence and human review. No operational alert or business benefit is claimed. Minimum support is defined in the protocol.</p></div>'
        from .dashboard_views import evidence_view
        rich=evidence_view(page,stage,request.args)
        if rich is not None:
            body=rich;status=''
        return render_template_string(TEMPLATE,title=title,page=page,pages=PAGES,stage=stage,status=status,body=body,cities=cities,filterable=filterable,**{k:request.args.get(k,'') for k in ['start','end','city','category','sentiment']})
    return app

def serve():
    create_app().run(host='127.0.0.1',port=8501,debug=False)

from .phase2.views import PAGES as PHASE2_PAGES
PAGES.extend(PHASE2_PAGES)
