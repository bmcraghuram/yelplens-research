"""Local longitudinal aggregates, figures, overlap diagnostics, annotation template."""
from __future__ import annotations
import numpy as np
import pandas as pd
from .common import ROOT,protocol,write_json,digest

def run(df,stage):
    work=df.copy(); work['month']=work.date.str[:7]; work['negative']=(work.label==0).astype(float)
    monthly=work.groupby('month').agg(reviews=('review_id','size'),restaurants=('business_id','nunique'),mean_stars=('stars','mean'),negative_proportion=('negative','mean'),mean_words=('words','mean')).reset_index()
    business=work.groupby(['business_id','month']).agg(stars=('stars','mean'),negative=('negative','mean')).reset_index()
    bw=business.groupby('month').agg(business_weighted_stars=('stars','mean'),business_weighted_negative=('negative','mean')).reset_index()
    monthly=monthly.merge(bw,on='month'); monthly.to_csv(ROOT/f'research/results/{stage}/monthly.csv',index=False)
    intervals=[];rng=np.random.default_rng(42)
    for month,g in work.groupby('month'):
        aggregates=g.groupby('business_id').agg(n=('label','size'),stars=('stars','sum'),neg=('negative','sum'))
        draws=rng.integers(0,len(aggregates),size=(1000,len(aggregates)))
        arr=aggregates[['n','stars','neg']].to_numpy();sums=arr[draws].sum(1)
        intervals.append({'month':month,'rating_low':float(np.quantile(sums[:,1]/sums[:,0],.025)),'rating_high':float(np.quantile(sums[:,1]/sums[:,0],.975)),'negative_low':float(np.quantile(sums[:,2]/sums[:,0],.025)),'negative_high':float(np.quantile(sums[:,2]/sums[:,0],.975)),'bootstrap_restaurants':len(aggregates)})
    monthly=monthly.merge(pd.DataFrame(intervals),on='month');monthly.to_csv(ROOT/f'research/results/{stage}/monthly.csv',index=False)
    m={s:work[(work.split==s)&~work.unseen] for s in ['train','development','calibration','test']}
    overlaps={}
    for s in ['development','calibration','test']:
        overlaps[s]={'business_overlap_with_training':len(set(m[s].business_id)&set(m['train'].business_id)),'reviewer_overlap_with_training':len(set(m[s].user_hash)&set(m['train'].user_hash)),'n':len(m[s])}
    persistent=set.intersection(*(set(m[s].business_id) for s in m))
    write_json(ROOT/f'research/results/{stage}/eda.json',{'overlap':overlaps,'persistent_businesses':len(persistent),'survivorship_caveat':'Persistent businesses are conditioned on being observed in all periods.','monthly':monthly.to_dict('records'),'reviewer_concentration_top10_review_fraction':float(work.user_hash.value_counts().head(10).sum()/len(work)),'missingness':work.isna().sum().to_dict(),'historical_period_counts':{'before_2020_03_10':int((work.date<'2020-03-10').sum()),'2020_03_10_to_2021_07_03':int(((work.date>='2020-03-10')&(work.date<'2021-07-04')).sum()),'2021_07_04_onward':int((work.date>='2021-07-04').sum())}})
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,1,figsize=(10,6),sharex=True,layout='constrained')
    x=pd.to_datetime(monthly.month)
    axes[0].plot(x,monthly.reviews,color='#236b8e'); axes[0].set_ylabel('Sampled reviews')
    axes[1].plot(x,monthly.mean_stars,label='Review weighted'); axes[1].plot(x,monthly.business_weighted_stars,label='Business weighted'); axes[1].set_ylabel('Mean rating'); axes[1].legend()
    axes[1].fill_between(x,monthly.rating_low,monthly.rating_high,alpha=.15,label='Restaurant bootstrap95%')
    for ax in axes:ax.axvline(pd.Timestamp('2020-03-11'),color='grey',linestyle=':');ax.grid(alpha=.2)
    fig.suptitle('Descriptive Yelp cohort trends; observational, no causal attribution')
    dest=ROOT/f'research/figures/{stage}'; dest.mkdir(parents=True,exist_ok=True)
    for ext in ['png','svg','pdf']:fig.savefig(dest/f'longitudinal.{ext}',dpi=180)
    plt.close(fig)

def checkins(df,stage):
    """Stream optional local check-ins with fixed and observed monthly denominators."""
    from collections import Counter,defaultdict
    import json
    source=ROOT/'Yelp JSON/yelp_dataset/yelp_academic_dataset_checkin.json'
    if not source.exists():
        write_json(ROOT/f'research/results/{stage}/checkins.json',{'status':'optional_source_absent'});return
    businesses=set(df.business_id);counts=Counter();active=defaultdict(set);invalid=0
    start=df.date.min()[:7];end=df.date.max()[:7]
    with source.open(encoding='utf-8') as f:
        for line in f:
            r=json.loads(line)
            if r['business_id'] not in businesses:continue
            for value in (r.get('date') or '').split(', '):
                try:date=pd.Timestamp(value)
                except ValueError:invalid+=1;continue
                month=str(date)[:7]
                if start<=month<=end:
                    counts[month]+=1;active[month].add(r['business_id'])
    timeline=[{'month':str(month),'checkins':counts[str(month)],'fixed_cohort_restaurants':len(businesses),'restaurants_with_checkins':len(active[str(month)]),'per_fixed_restaurant':counts[str(month)]/len(businesses),'per_observed_restaurant':counts[str(month)]/len(active[str(month)]) if active[str(month)] else None} for month in pd.period_range(start,end,freq='M')]
    write_json(ROOT/f'research/results/{stage}/checkins.json',{'status':'executed','invalid_dates':invalid,'timeline':timeline,'interpretation':'Yelp platform check-ins, not all visits or customer foot traffic; fixed cohort selected retrospectively; edge-month observation windows may be partial.'})

def representativeness(df,stage):
    """Compare natural cohort distributions against complete quality-retained source."""
    from .data import connect
    from .drift import js_divergence
    c=connect();p=protocol();start=p['start'];end=p['pilot_splits']['test_end_exclusive'] if stage=='pilot' else p['end_exclusive']
    output=[]
    for field,sql_expr in [('city','city'),('stars','stars'),('year','substr(date,1,4)')]:
        source=pd.read_sql_query(f'SELECT {sql_expr} AS category, COUNT(*) AS n FROM reviews WHERE date>=? AND date<? GROUP BY {sql_expr}',c,params=[start,end]).set_index('category').n
        sampled=(df.date.str[:4] if field=='year' else df[field]).value_counts()
        categories=source.index.union(sampled.index);a=source.reindex(categories,fill_value=0);b=sampled.reindex(categories,fill_value=0)
        output.append({'dimension':field,'source_n':int(a.sum()),'sample_n':int(b.sum()),'js_divergence':js_divergence(a,b),'total_variation_distance':float(np.abs(a/a.sum()-b/b.sum()).sum()/2),'categories':[{'category':str(k),'source_n':int(a[k]),'sample_n':int(b[k]),'source_proportion':float(a[k]/a.sum()),'sample_proportion':float(b[k]/b.sum())} for k in categories]})
    c.close();write_json(ROOT/f'research/results/{stage}/representativeness.json',{'comparisons':output,'interpretation':'Comparison to all quality-retained AZ restaurant reviews in the same time window; two-stage sampling and omitted rare cities limit population inference. No class balancing was applied.'})

def annotations(df,stage,predictions):
    pred=predictions['word_logistic'][0]; work=df[df.split=='test'].copy(); work['prediction']=pred[work.index]; work['error']=work.prediction!=work.label
    chosen=[]
    for _,g in work.groupby(['label','error']):
        chosen.append(g.iloc[sorted(range(len(g)),key=lambda i:digest('42|annotation|'+g.iloc[i].review_id))[:25]])
    sample=pd.concat(chosen).sort_values('review_id') if chosen else work.iloc[:0]
    sample=sample[['review_id','text','label','prediction','error']]
    for field in ['annotator_id','sentiment','topic_relevance','ambiguity','mixed_sentiment','error_type','notes']:sample[field]=''
    sample.to_csv(ROOT/f'data/processed/{stage}_annotation_template_LOCAL_ONLY.csv',index=False)
    write_json(ROOT/f'research/results/{stage}/annotation_status.json',{'selected':len(sample),'strategy':'up to25 hash-selected cases per rating-derived class x word-logistic error stratum','human_annotations':0,'agreement':None,'taxonomy':['sarcasm','negation','mixed sentiment','rating-text disagreement','long review','short ambiguous','multiple concerns','unfamiliar vocabulary','temporal context','context truncation'],'warning':'Two annotators must receive separate blank copies; agreement only after genuine independent annotation.'})
