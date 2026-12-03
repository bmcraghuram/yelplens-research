"""Small JSONL fixtures test the actual streaming and sampling implementation."""
import json
import pandas as pd
from yelplens import data
from yelplens.common import write_json,read_json

def test_stream_prepare_resume_and_sample(local_root):
    source=local_root/'Yelp JSON/yelp_dataset';source.mkdir(parents=True)
    write_json(local_root/'data/local_permission.json',{'owner_confirmed_current_permission':True,'basis':'SOFTWARE FIXTURE ONLY, not permission for actual Yelp data','confirmed_on':'2026-12-03'})
    businesses=[{'business_id':f'b{i}','state':'AZ' if i<3 else 'CA','categories':'Restaurants, Fixture','city':'FixtureCity'} for i in range(4)]
    (source/'yelp_academic_dataset_business.json').write_text('\n'.join(map(json.dumps,businesses)),encoding='utf-8')
    reviews=[{'review_id':f'r{i}','business_id':f'b{i%4}','user_id':'fixture-user','text':f'unique software test sentence token{i} year{2015+i%7}','stars':1+i%5,'date':f'{2015+i%7}-05-01 00:00:00'} for i in range(70)]
    reviews+=[reviews[0],{**reviews[0],'review_id':'text-copy'},{**reviews[0],'review_id':'invalid-stars','stars':0},{**reviews[0],'review_id':'bad-date','date':'not-a-date'},{**reviews[0],'review_id':'empty','text':'  '}]
    (source/'yelp_academic_dataset_review.json').write_text('\n'.join(map(json.dumps,reviews))+'\n',encoding='utf-8')
    state=data.prepare();again=data.prepare()
    assert state['counts']==again['counts']
    assert state['counts']['source_lines']==75
    assert state['counts']['eligible_az_before_quality']==58
    assert state['counts']['quality_retained']==53
    for key in ['duplicate_review_id','duplicate_normalized_text','invalid_date','invalid_stars','empty_text']:assert state['counts'][key]==1
    a=data.sample('main');b=data.sample('main')
    assert a.review_id.tolist()==b.review_id.tolist() and a.review_id.nunique()==len(a)
    assert a.business_id.nunique()==3
    assert read_json(local_root/'data_manifest.json')['stream']['complete'] is True
