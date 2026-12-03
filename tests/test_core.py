import json
import numpy as np
import pandas as pd
import pytest
from yelplens.data import is_restaurant,normalize,split_date,near_duplicate_components
from yelplens.common import digest,write_json,read_json,fingerprint,require_data_permission,protocol
from yelplens.evaluation import validate_cohort,metrics,cluster_bootstrap,holm,calibration_error
from yelplens.verification import independent_metrics
from yelplens.drift import js_divergence,linear_mmd2
from yelplens.impact import construct_panel

@pytest.mark.parametrize('row,expected',[
    ({'state':'AZ','categories':'Italian, Restaurants'},True),
    ({'state':'AZ','categories':'NotRestaurants, Food'},False),
    ({'state':'CA','categories':'Restaurants'},False),
    ({'state':'AZ','categories':None},False)])
def test_category_token(row,expected):assert is_restaurant(row)==expected

def test_normalization():assert normalize(' GREAT\nFood  ')==normalize('great food')

@pytest.mark.parametrize('date,split',[('2018-12-31 23:59:59','train'),('2019-01-01','development'),('2020-01-01','calibration'),('2021-01-01','test'),('2022-01-01','excluded')])
def test_date_boundaries(date,split):assert split_date(date)==split

def test_hash_sampling_deterministic():
    ids=[str(i) for i in range(100)]; a=sorted(ids,key=digest)[:30];b=sorted(reversed(ids),key=digest)[:30]
    assert a==b and a!=ids[:30] and len(set(a))==30

def test_valid_splits(cohort):assert validate_cohort(cohort[0])['group_disjoint']

def test_temporal_leakage(cohort):
    df=cohort[0].copy();df.loc[(df.split=='development')&~df.unseen,'date']='2018-01-01'
    with pytest.raises(ValueError,match='Chronological'):validate_cohort(df)

def test_group_leakage(cohort):
    df=cohort[0].copy();df.loc[df.unseen,'business_id']='b0'
    with pytest.raises(ValueError,match='Business'):validate_cohort(df)

def test_review_duplicate(cohort):
    df=cohort[0].copy();df.loc[1,'review_id']=df.loc[0,'review_id']
    with pytest.raises(ValueError,match='Duplicate'):validate_cohort(df)

def test_near_duplicates():
    df=pd.DataFrame({'text':['this is a sufficiently long test of identical words','this is a sufficiently long test of identical words','very different unrelated fixture altogether now today']})
    labels,audit=near_duplicate_components(df);assert labels[0]==labels[1] and labels[0]!=labels[2] and len(audit['matches'])==1

def test_metric_independent():
    y=np.array([0,1,2,0,1,2]);pred=np.array([0,0,2,1,1,2]);p=np.full((6,3),.1);p[np.arange(6),pred]=.8
    a=metrics(y,pred,p);b=independent_metrics(y,pred,p)
    for k in ['macro_f1','accuracy','nll','brier']:assert a[k]==pytest.approx(b[k],abs=1e-12)

def test_cluster_bootstrap_against_naive():
    from sklearn.metrics import f1_score
    y=np.array([0,1,2,0,1,2]);a=np.array([0,1,2,0,0,2]);b=np.array([1,1,2,0,1,2]);groups=np.repeat(['a','b','c'],2)
    result=cluster_bootstrap(y,a,b,groups,reps=1000)
    rng=np.random.default_rng(42);d=[]
    for _ in range(1000):
        chosen=rng.integers(0,3,3);idx=np.concatenate([np.where(groups==['a','b','c'][i])[0] for i in chosen]);d.append(f1_score(y[idx],a[idx],labels=[0,1,2],average='macro',zero_division=0)-f1_score(y[idx],b[idx],labels=[0,1,2],average='macro',zero_division=0))
    assert result['difference_ci95']==pytest.approx(np.quantile(d,[.025,.975]))

def test_multiplicity():assert holm([.01,.04,.03])==pytest.approx([.03,.06,.06])

def test_drift():
    assert js_divergence([1,1],[1,1])==pytest.approx(0)
    assert js_divergence([1,0],[0,1])==pytest.approx(1,abs=1e-7)
    assert linear_mmd2(np.zeros((5,2)),np.ones((5,2)))==2

def test_calibration():
    from yelplens.sentiment import fit_temperature
    from scipy.special import softmax
    y=np.array([0,1,2]*10);logits=np.eye(3)[y]*2;T=fit_temperature(logits,y)
    assert T>0 and np.isclose(softmax(logits/T,axis=1).sum(1),1).all()
    ece,bins=calibration_error(y,np.eye(3)[y]);assert ece==0 and sum(b['n'] for b in bins)==len(y)

def test_permission_gate(local_root):
    with pytest.raises(PermissionError):require_data_permission()
    write_json(local_root/'data/local_permission.json',{'owner_confirmed_current_permission':False,'basis':'software-test fixture','confirmed_on':'2026-12-03'})
    with pytest.raises(PermissionError):require_data_permission()

def test_atomic_artifact(local_root):
    path=local_root/'runs/test.json';write_json(path,{'ok':True});assert read_json(path)=={'ok':True} and not path.with_suffix('.json.tmp').exists()

def test_fingerprint_order(cohort):
    df=cohort[0];assert fingerprint(df)==fingerprint(df.iloc[::-1]);changed=df.copy();changed.loc[0,'split']='different';assert fingerprint(df)!=fingerprint(changed)

def test_impact_horizon():
    df=pd.DataFrame([{'business_id':'fixture','date':f'2020-{m:02d}-15','label':0 if m==4 else 2,'stars':1 if m==4 else 5} for m in [1,4,10] for _ in range(5)])
    p=np.tile([.2,.1,.7],(len(df),1));t=np.ones((len(df),2))*.5;panel=construct_panel(df,p,t,5)
    assert len(panel)==1 and str(panel.iloc[0].quarter)=='2020Q1' and panel.iloc[0].future_negative==1

def test_dashboard_missing_and_invalid(local_root):
    from yelplens.dashboard import create_app,PAGES
    c=create_app().test_client()
    for page,_ in PAGES:
        response=c.get('/?page='+page);assert response.status_code==200;assert b'demonstration metrics' not in response.data or b'No demonstration metrics' in response.data
    assert c.get('/?page=unknown').status_code==400
    assert c.get('/?stage=../../secret').status_code==400
    assert c.get('/health').json['research_complete'] is False
