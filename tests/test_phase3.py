"""Phase3 software fixtures only; research evidence is verified separately."""
import numpy as np
import pandas as pd
import pytest
import torch
from yelplens.phase3.statistics import seed_paired_interval
from yelplens.phase3.neutral import ordinal_probabilities,weighted_loss,fit_torch
from yelplens.phase3.reliability import confidence_scores,selective_summary

def test_repeated_seeds_do_not_shrink_cluster_intervals():
    y=np.array([0,1,2,0,1,2]);a=np.array([0,1,1,0,2,2]);b=np.array([0,2,2,1,1,2]);groups=np.array(['a','a','b','c','c','d'])
    once=seed_paired_interval(y,a,b,groups,reps=100);repeated=seed_paired_interval(y,np.stack([a,a,a]),np.stack([b,b,b]),groups,reps=100)
    assert np.allclose(once['macro_difference_ci95'],repeated['macro_difference_ci95'])
    assert once['restaurants']==repeated['restaurants']==4

def test_paired_identical_predictions_zero_difference():
    y=np.array([0,1,2,0]);pred=np.array([0,2,2,1]);result=seed_paired_interval(y,pred,pred,['a','b','b','c'],reps=40)
    assert result['mean_macro_f1_difference']==0 and result['macro_difference_ci95']==[0,0]

def test_unmatched_seed_shapes_rejected():
    with pytest.raises(ValueError):seed_paired_interval(np.array([0,1]),np.array([[0,1],[1,1]]),np.array([[0,1]]),['a','b'])

def test_ordinal_crossing_repair_is_valid_probability():
    observed=ordinal_probabilities([[.2,.8],[.9,.1]])
    assert np.all(observed>=0) and np.allclose(observed.sum(1),1)
    assert np.allclose(observed[0],[.5,0,.5])

def test_focal_loss_and_gradients_are_finite():
    logits=torch.tensor([[3.,0.,-1.],[.5,1.,0.]],requires_grad=True);labels=torch.tensor([0,1]);weights=torch.ones(3)
    ordinary=weighted_loss(logits,labels,'ordinary_mlp',weights);focal=weighted_loss(logits,labels,'focal_loss',weights)
    assert 0<float(focal)<float(ordinary);focal.backward();assert torch.isfinite(logits.grad).all()

def test_training_weights_affect_cross_entropy():
    logits=torch.tensor([[3.,0.,-1.],[3.,0.,-1.]],requires_grad=True);labels=torch.tensor([0,1]);unweighted=weighted_loss(logits,labels,'ordinary_mlp',torch.ones(3));weighted=weighted_loss(logits,labels,'weighted_cross_entropy',torch.tensor([1.,5.,1.]))
    assert weighted>unweighted

def test_head_training_respects_epoch_budget(monkeypatch):
    from yelplens.phase3 import neutral
    monkeypatch.setattr(neutral,'config',lambda:{'neutral':{'max_epochs':3,'early_stopping_patience':1}})
    rng=np.random.default_rng(21);X=rng.normal(size=(12,4)).astype(np.float32);y=np.tile([0,1,2],4);model,details=fit_torch(X,y,X[:6],y[:6],'balanced_batches',21)
    assert details['steps']<=3 and 1<=details['best_epoch']<=3 and details['parameters']>0

@pytest.mark.parametrize('method',['maximum_probability','entropy','margin'])
def test_confidence_score_direction(method):
    p=np.array([[.95,.03,.02],[.34,.33,.33]]);score=confidence_scores(p,np.zeros((2,2)),np.zeros((3,2)),method)
    assert score[0]>score[1]

def test_prototype_score_distance():
    p=np.array([[.9,.05,.05],[.9,.05,.05]]);score=confidence_scores(p,np.array([[0.,0.],[2.,2.]]),np.zeros((3,2)),'prototype_distance');assert score[0]>score[1]

def test_selective_summary_exposes_minority_rejection():
    y=np.array([0,2,0,2,1,1]);p=np.array([[.9,.05,.05],[.05,.05,.9],[.9,.05,.05],[.05,.05,.9],[.5,.3,.2],[.2,.3,.5]])
    summary=selective_summary(y,p,p.max(1),.8);assert summary['classwise'][1]['accepted']==0 and summary['classwise'][1]['error'] is None
    assert summary['coverage']==pytest.approx(4/6)

def test_empty_acceptance_has_no_invented_zero_error():
    p=np.array([[.4,.3,.3]]);result=selective_summary(np.array([0]),p,p.max(1),.99);assert result['accepted_n']==0 and result['selective_error'] is None

@pytest.mark.parametrize('pooling',['mean','cls'])
def test_final_block_ignores_masked_padding(pooling):
    from yelplens.embeddings import MiniLM
    from yelplens.phase3.adaptation import Block
    torch.set_num_threads(2);torch.manual_seed(21);model=Block(MiniLM().weights,pooling=pooling);x=torch.randn(2,5,384);mask=torch.tensor([[1,1,1,0,0],[1,1,1,1,0]],dtype=torch.bool);changed=x.clone();changed[~mask]+=100
    with torch.inference_mode():assert torch.max(abs(model.pooled(x,mask)-model.pooled(changed,mask)))<1e-5

def test_lora_zero_initialization_and_actual_update():
    from yelplens.embeddings import MiniLM
    from yelplens.phase3.adaptation import Block
    torch.set_num_threads(2);weights=MiniLM().weights;plain=Block(weights);adapted=Block(weights,'lora');x=torch.randn(2,4,384);mask=torch.ones(2,4,dtype=torch.bool)
    assert torch.allclose(plain.pooled(x,mask),adapted.pooled(x,mask),atol=1e-6)
    before=adapted.base['attention.self.query.weight'].clone();optimizer=torch.optim.AdamW(adapted.parameters(),lr=.001);optimizer.zero_grad();torch.nn.functional.cross_entropy(adapted(x,mask),torch.tensor([0,1])).backward();optimizer.step()
    assert torch.any(adapted.adapters['query_b']!=0) and torch.equal(before,adapted.base['attention.self.query.weight'])

def test_new_labels_require_selection_lock(tmp_path,monkeypatch):
    from yelplens.phase3 import cohort
    monkeypatch.setattr(cohort,'OUT',tmp_path)
    with pytest.raises(RuntimeError,match='not been frozen'):cohort.evaluation_labels()

def test_two_quarter_horizon_does_not_bridge_future_gap():
    from yelplens.phase3.business import horizon_panel
    panel=pd.DataFrame({'business_id':['fixture'],'origin':['2020Q1']});work=pd.DataFrame({'business_id':['fixture']*2,'origin':['2020Q2','2020Q4'],'stars':[1,5]});result=horizon_panel(panel,work,2)
    assert result.iloc[0].outcome_quarter=='2020Q3' and result.iloc[0].future_n==1 and result.iloc[0].outcome==1

def test_old_evidence_hash_change_is_detected(tmp_path,monkeypatch):
    from yelplens.phase3 import core
    from yelplens.common import write_json,filehash
    monkeypatch.setattr(core,'ROOT',tmp_path);monkeypatch.setattr(core,'OUT',tmp_path/'out');core.OUT.mkdir();source=tmp_path/'evidence.txt';source.write_text('software fixture');write_json(core.OUT/'prior_evidence_manifest.json',{'files':[{'path':'evidence.txt','sha256':filehash(source)}]});assert len(core.preserve())==1;source.write_text('changed')
    with pytest.raises(RuntimeError,match='Prior evidence changed'):core.preserve()
