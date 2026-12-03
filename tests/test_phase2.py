"""Phase2 software fixtures and genuine cached-weight reconstruction checks."""
import json
import numpy as np
import pandas as pd
import pytest

def test_last_block_reconstructs_pretrained_encoder():
    import torch
    from yelplens.embeddings import MiniLM
    from yelplens.phase2.encoder_adaptation import LastBlock,prefix_forward
    torch.set_num_threads(2);base=MiniLM();ids=torch.tensor([[101,7592,2088,102],[101,7592,102,0]]);mask=ids!=0
    with torch.inference_mode():
        prefix=prefix_forward(base,ids,mask);block=LastBlock(base.weights)
        assert torch.max(abs(block.pooled(prefix,mask)-base.forward(ids,mask)))<1e-6
        # This is the actual cache precision used in controlled comparisons.
        assert torch.max(abs(block.pooled(prefix.half().float(),mask)-base.forward(ids,mask)))<1e-3

def test_lora_initialization_and_gradients():
    import torch
    from yelplens.embeddings import MiniLM
    from yelplens.phase2.encoder_adaptation import LastBlock
    torch.set_num_threads(2);weights=MiniLM().weights;frozen=LastBlock(weights);lora=LastBlock(weights,'lora',4)
    h=torch.randn(2,3,384);mask=torch.ones(2,3,dtype=torch.bool)
    assert torch.allclose(frozen.pooled(h,mask),lora.pooled(h,mask),atol=1e-6)
    assert sum(p.numel() for p in lora.parameters())==7299
    assert not any(p.requires_grad for p in lora.base.values())
    before=lora.base['attention.self.query.weight'].clone();lora(h,mask).sum().backward()
    assert lora.adapters['query_b'].grad is not None
    assert torch.equal(before,lora.base['attention.self.query.weight'])

@pytest.mark.parametrize('threshold,accepted',[(.9,True),(1.01,False)])
def test_alignment_matching_rejection(threshold,accepted):
    from yelplens.phase2.topics import match
    a=np.eye(3);b=a[[2,0,1]];result=match(a,b,a,b,threshold)
    assert [(r['old'],r['new']) for r in result]==[(0,1),(1,2),(2,0)]
    assert all(r['accepted']==accepted for r in result)

def test_independent_metrics_agree_on_fixture():
    from yelplens.phase2.verify import check_metrics
    from yelplens.evaluation import metrics
    y=np.array([0,1,2,0,1,2]);p=np.array([[.7,.2,.1],[.2,.6,.2],[.2,.2,.6],[.3,.4,.3],[.1,.7,.2],[.1,.1,.8]])
    f=pd.DataFrame({'label':y,'prediction':p.argmax(1),'p0':p[:,0],'p1':p[:,1],'p2':p[:,2]})
    assert max(check_metrics(f,metrics(y,p.argmax(1),p))['discrepancies'].values())<1e-10

def test_independent_cluster_interval_zero_for_identical_predictions():
    from yelplens.phase2.verify import independent_mae_ci
    f=pd.DataFrame({'business_id':['a','a','b','c'],'outcome':[.2,.1,.8,.5],'a':[.3,.1,.7,.4],'b':[.3,.1,.7,.4]})
    assert independent_mae_ci(f,'a','b')==(0.,[0.,0.])

def test_blinded_annotation_roundtrip(tmp_path,monkeypatch):
    from flask import Flask
    from yelplens.phase2 import annotation
    import re
    monkeypatch.setattr(annotation,'ROOT',tmp_path);folder=tmp_path/'data/annotation_phase2';folder.mkdir(parents=True)
    pd.DataFrame({'case':['software-fixture'],'text':['Software test sentence only.']}).to_parquet(folder/'blind.parquet',index=False)
    app=Flask(__name__);annotation.register(app);client=app.test_client();response=client.get('/phase2/annotation?annotator=A');body=response.get_data(as_text=True)
    assert response.status_code==200 and 'Software test sentence' in body
    assert 'name="prediction"' not in body and 'review_id' not in body and 'business_id' not in body
    token=re.search('name="token" value="([^"]+)"',body).group(1)
    assert client.post('/phase2/annotation',data={'case':'software-fixture','annotator':'A','sentiment':'positive','topic':'food'}).status_code==403
    response=client.post('/phase2/annotation',data={'token':token,'case':'software-fixture','annotator':'A','sentiment':'positive','topic':'food'})
    assert response.status_code==302 and (folder/'annotator_A.jsonl').exists()
    assert not (folder/'annotator_B.jsonl').exists()
    assert client.get('/phase2/annotation?annotator=B').status_code==200

def test_annotation_rejects_invalid_labels():
    from yelplens.phase2.annotation import validate_response
    with pytest.raises(ValueError):validate_response({'sentiment':'invented','topic':'food'})

def test_phase2_missing_evidence_is_truthful(tmp_path,monkeypatch):
    from yelplens.phase2 import views
    monkeypatch.setattr(views,'ROOT',tmp_path)
    for page,_ in views.PAGES:assert 'Unavailable' in views.view(page,{})

def test_business_outcome_calendar_and_historical_eligibility():
    # Empty calendar quarters must not be bridged into a purported next-quarter target.
    q=pd.DataFrame({'n':[5,0,4,3],'neg_count':[1,0,2,1]},index=pd.period_range('2020Q1',periods=4,freq='Q'))
    negative=q.neg_count/q.n.replace(0,np.nan);future=negative.shift(-1)
    assert np.isnan(future.iloc[0]) and future.iloc[1]==.5
    assert q.n.iloc[0]>=5  # Eligible at origin despite missing future outcome.

def test_alert_capacity_does_not_use_future_outcome_availability():
    from yelplens.phase2.business import losses
    frame=pd.DataFrame({'business_id':[f'fixture-{i}' for i in range(12)],'origin':['2021Q1']*12,'forecast':np.linspace(.99,.01,12),'outcome':[np.nan]+[.2]*11})
    result=losses(frame,'forecast')
    assert result['alerts']==10 and result['resolved_alerts']==9 and result['unresolved_alerts']==1
    assert result['precision_lower_bound']==0 and result['precision_upper_bound']==.1
