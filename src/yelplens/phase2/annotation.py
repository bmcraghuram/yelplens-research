"""Local blinded human annotation; no model-generated human labels."""
import datetime as dt
import json
import re
import secrets
import pandas as pd
from flask import request,abort,render_template_string,redirect
from yelplens.common import ROOT,digest,write_json,read_json
from .core import OUT,save

def prepare(n=180):
    folder=ROOT/'data/annotation_phase2';folder.mkdir(parents=True,exist_ok=True)
    if (folder/'blind.parquet').exists():return pd.read_parquet(folder/'blind.parquet')
    df=pd.read_parquet(ROOT/'data/processed/main.parquet');pred=pd.read_parquet(ROOT/'research/results/main/predictions_word_logistic.parquet');topics=pd.read_parquet(ROOT/'research/results/main/topic_assignments_nmf.parquet')
    assert (df.review_id==pred.review_id).all() and (df.review_id==topics.review_id).all()
    work=df.copy();work['confidence_band']=pd.cut(pred[['p0','p1','p2']].max(axis=1),[0,.6,.85,1.01],labels=False);work['prediction']=pred.prediction;work['topic']=topics[[f'topic_{k}' for k in range(8)]].to_numpy().argmax(1);work['year']=work.date.str[:4]
    work['order']=work.review_id.map(lambda x:digest('phase2-blinded-180|'+x))
    # Round-robin hashed queues spread coverage without selecting interesting errors by hand.
    queues=[g.sort_values('order').index.tolist() for _,g in work.groupby(['year','label','confidence_band','prediction','topic'],observed=True)]
    queues.sort(key=lambda ids:work.loc[ids[0],'order']);selected=[]
    while len(selected)<min(n,len(work)):
        for queue in queues:
            if queue:selected.append(queue.pop(0))
            if len(selected)>=min(n,len(work)):break
    sample=work.loc[selected].sort_values('order').reset_index(drop=True);sample['case']=sample.review_id.map(lambda x:digest('phase2-case|'+x)[:16]);sample.to_parquet(folder/'sampling_key.parquet',index=False)
    # Visible packet hides identity, dates, ratings, predictions and confidence.
    blind=sample[['case','text']].copy();blind.to_parquet(folder/'blind.parquet',index=False)
    save('annotation_status',{'selected_reviews':len(blind),'actual_human_annotations':0,'agreement':None,'status':'awaiting two independent human annotators','sampling':'deterministic hashed round-robin over year, star-proxy class, confidence band, prediction and NMF topic','blinding':'model outputs, ratings, dates and source identifiers hidden; do not show sampling key to annotators','not_expert_ground_truth':True})
    return blind

def validate_response(values):
    if values.get('sentiment') not in ['negative','mixed','positive','ambiguous']:raise ValueError('Invalid sentiment')
    if values.get('topic') not in ['food','value','service','waiting','delivery','takeout','cleanliness','safety','staffing','other','unclear']:raise ValueError('Invalid topic')
    return {k:values.get(k,'') for k in ['sentiment','topic','mixed','sarcasm','ambiguous','notes']}

def register(app):
    token=secrets.token_urlsafe(24)
    @app.route('/phase2/annotation',methods=['GET','POST'])
    def annotation():
        folder=ROOT/'data/annotation_phase2'
        if not (folder/'blind.parquet').exists():return 'Annotation packet unavailable. Run python -m yelplens.phase2.annotation first.',503
        annotator=request.values.get('annotator','A')
        if annotator not in ['A','B']:abort(400)
        packet=pd.read_parquet(folder/'blind.parquet');path=folder/f'annotator_{annotator}.jsonl';done={}
        if path.exists():
            for line in path.read_text(encoding='utf-8').splitlines():
                row=json.loads(line);done[row['case']]=row
        if request.method=='POST':
            if not secrets.compare_digest(request.form.get('token',''),token):abort(403)
            case=request.form.get('case','')
            if case not in set(packet.case) or case in done:abort(400)
            try:response=validate_response(request.form)
            except ValueError:abort(400)
            response.update(case=case,annotator=annotator,utc=dt.datetime.now(dt.timezone.utc).isoformat())
            with path.open('a',encoding='utf-8') as stream:stream.write(json.dumps(response,ensure_ascii=True)+'\n')
            return redirect('/phase2/annotation?annotator='+annotator)
        remaining=packet[~packet.case.isin(done)]
        if remaining.empty:return f'Annotator {annotator}: all {len(packet)} cases saved locally. Do not discuss labels until both annotators finish.'
        item=remaining.iloc[0]
        return render_template_string('''<!doctype html><meta name="viewport" content="width=device-width"><title>Blinded local annotation</title><main style="max-width:850px;margin:30px auto;font:18px system-ui"><h1>Independent annotator {{annotator}}</h1><p>{{completed}} / {{total}} complete. Judge text alone. Work independently; do not consult model predictions or the sampling key.</p><p style="white-space:pre-wrap">{{text}}</p><form method="post"><input type="hidden" name="token" value="{{token}}"><input type="hidden" name="annotator" value="{{annotator}}"><input type="hidden" name="case" value="{{case}}"><p>Text sentiment <select name="sentiment">{%for v in ['negative','mixed','positive','ambiguous']%}<option>{{v}}</option>{%endfor%}</select></p><p>Primary concern <select name="topic">{%for v in ['food','value','service','waiting','delivery','takeout','cleanliness','safety','staffing','other','unclear']%}<option>{{v}}</option>{%endfor%}</select></p>{%for v in ['mixed','sarcasm','ambiguous']%}<p>{{v}} <select name="{{v}}"><option>no</option><option>yes</option><option>uncertain</option></select></p>{%endfor%}<p>Notes <textarea name="notes" maxlength="2000"></textarea></p><button>Save locally and continue</button></form></main>''',annotator=annotator,completed=len(done),total=len(packet),text=item.text,case=item.case,token=token)

if __name__=='__main__':prepare()
