"""Matched last-block/LoRA CPU adaptation with reuse of original MiniLM trials."""
import argparse
import copy
import gc
import time
import numpy as np
import pandas as pd
import torch
from torch.nn import functional as F
from sklearn.linear_model import LogisticRegression
from yelplens.common import ROOT,read_json,filehash,digest,profile
from yelplens.embeddings import checkpoint,MiniLM
from yelplens.phase2.encoder_adaptation import LastBlock
from yelplens.evaluation import metrics
from .core import OUT,save
from .encoders import provenance

DEST=ROOT/'models/phase3/adaptation'

class Block(LastBlock):
    def __init__(self,weights,mode='frozen',pooling='mean'):
        super().__init__(weights,mode,4);self.pooling=pooling
    def pooled(self,x,mask):
        batch,length,_=x.shape;q,k,v=[self.linear(x,'attention.self.'+n).reshape(batch,length,12,32).transpose(1,2) for n in ['query','key','value']]
        scores=(q@k.transpose(-2,-1))/(32**.5);scores=scores.masked_fill(~mask[:,None,None,:],torch.finfo(scores.dtype).min);attention=(scores.softmax(-1)@v).transpose(1,2).reshape(batch,length,384);x=self.norm(x+self.linear(attention,'attention.output.dense'),'attention.output.LayerNorm');x=self.norm(x+self.linear(F.gelu(self.linear(x,'intermediate.dense')),'output.dense'),'output.LayerNorm')
        value=x[:,0] if self.pooling=='cls' else (x*mask[:,:,None]).sum(1)/mask.sum(1,keepdim=True).clamp_min(1)
        return F.normalize(value,dim=1)

def weights_for(alias):
    if alias=='minilm':return MiniLM().weights,'mean'
    from transformers import AutoModel
    model=AutoModel.from_pretrained(provenance(alias)['path'],local_files_only=True,trust_remote_code=False,attn_implementation='eager');config=model.config
    if (config.hidden_size,config.num_attention_heads,config.intermediate_size)!=(384,12,1536) or config.hidden_act!='gelu' or config.layer_norm_eps!=1e-12:raise RuntimeError('Encoder final-block architecture differs from validated BERT implementation')
    source=f'encoder.layer.{config.num_hidden_layers-1}.';weights={k.replace(source,'encoder.layer.5.'):v.detach().clone() for k,v in model.state_dict().items() if k.startswith(source)};pooling='cls' if alias=='bge' else 'mean'
    # Verify the custom trainable block against the official block on software inputs.
    fixture=torch.randn(2,5,384);mask=torch.tensor([[1,1,1,1,1],[1,1,1,0,0]],dtype=torch.bool);layer=model.encoder.layer[-1].eval();extended=(~mask[:,None,None,:]).float()*torch.finfo(torch.float32).min
    with torch.inference_mode():
        h=layer(fixture,attention_mask=extended)[0];expected=F.normalize(h[:,0] if pooling=='cls' else (h*mask[:,:,None]).sum(1)/mask.sum(1,keepdim=True),dim=1);observed=Block(weights,pooling=pooling).pooled(fixture,mask);difference=float(abs(expected-observed).max())
    if difference>1e-5:raise RuntimeError('Official/custom last-layer parity failed')
    save(alias+'_last_block_parity',{'status':'passed','maximum_absolute_difference':difference,'scope':'software fixture; official HuggingFace last block vs trainable implementation','pooling':pooling});del model;return weights,pooling

class Prefix:
    def __init__(self,alias):
        folder=ROOT/'data/phase3_encoders';self.h=np.load(folder/(alias+'_study_hidden.npy'),mmap_mode='r');self.mask=np.load(folder/(alias+'_study_mask.npy'),mmap_mode='r');done=np.load(folder/(alias+'_study_prefix_done.npy'),mmap_mode='r');assert done.all();self.legacy=None
        if alias=='minilm':
            frame=pd.read_parquet(ROOT/'data/processed/phase2_adaptation.parquet');key=digest('|'.join(frame.review_id+'|'+frame.text_hash)+filehash(checkpoint()/'pytorch_model.bin')+'128');old=ROOT/'data/phase2_hidden'/key
            self.legacy=(np.load(old/'hidden.npy',mmap_mode='r'),np.load(old/'mask.npy',mmap_mode='r'))
    def batch(self,ids):
        ids=np.asarray(ids);h=np.asarray(self.h[ids],dtype=np.float32);mask=np.asarray(self.mask[ids]).copy()
        if self.legacy is not None:
            old=ids<4050
            if old.any():h[old]=np.asarray(self.legacy[0][ids[old]],dtype=np.float32);mask[old]=self.legacy[1][ids[old]]
        length=max(1,int(mask.sum(1).max()));return torch.from_numpy(h[:,:length]),torch.from_numpy(mask[:,:length])

def infer(model,prefix,ids,pooled=False):
    model.eval();parts=[]
    with torch.inference_mode():
        for start in range(0,len(ids),16):
            h,m=prefix.batch(ids[start:start+16]);parts.append((model.pooled(h,m) if pooled else model(h,m)).numpy())
    return np.concatenate(parts)

def export_minilm_coefficients():
    """Run in the original environment; avoid cross-version sklearn unpickling."""
    import joblib
    DEST.mkdir(parents=True,exist_ok=True)
    for n in [1000,3000]:
        for seed in [21,42,123]:
            path=ROOT/'models/phase2/controlled'/f'linear_{n}_{seed}.joblib';model=joblib.load(path);np.savez(DEST/f'minilm_linear_{n}_{seed}.npz',coef=model.coef_,intercept=model.intercept_)
    print('Exported original coefficients without refitting or changing Phase2 models',flush=True)

def develop(alias):
    torch.set_num_threads(2);DEST.mkdir(parents=True,exist_ok=True);state=OUT/(alias+'_adaptation_development.json')
    if state.exists():return read_json(state)
    prefix=Prefix(alias);weights,pooling=weights_for(alias);base=Block(weights,pooling=pooling);frame=pd.read_parquet(ROOT/'data/phase3_encoders/study_features.parquet');E=infer(base,prefix,np.arange(len(frame)),True)
    if alias=='minilm':E[:4050]=np.load(ROOT/'data/processed/phase2_adaptation_embeddings128.npy')
    np.save(ROOT/'data/phase3_encoders'/(alias+'_adaptation_base.npy'),E);labels=pd.read_parquet(ROOT/'data/processed/phase2_adaptation.parquet').label.to_numpy();di=np.arange(3000,3450);trials=read_json(OUT/(alias+'_adaptation_trials.json')) if (OUT/(alias+'_adaptation_trials.json')).exists() else []
    for n in [1000,3000]:
        for seed in [21,42,123]:
            for method in ['frozen','head_only','partial','lora']:
                name=f'{alias}_{method}_{n}_{seed}'
                if any(r['name']==name for r in trials):continue
                start=time.perf_counter();torch.manual_seed(seed);model=Block(weights,'frozen' if method in ['frozen','head_only'] else method,pooling);curve=[];steps=0;old_runtime=None
                if alias=='minilm':
                    initialization=np.load(DEST/f'minilm_linear_{n}_{seed}.npz');coef=initialization['coef'];intercept=initialization['intercept']
                else:
                    initial_path=DEST/f'{alias}_initial_{n}_{seed}.npz'
                    if initial_path.exists():
                        initial=np.load(initial_path);coef=initial['coef'];intercept=initial['intercept']
                    else:
                        initial=LogisticRegression(C=1,max_iter=300,random_state=seed).fit(E[:n],labels[:n]);coef=initial.coef_;intercept=initial.intercept_;np.savez(initial_path,coef=coef,intercept=intercept)
                with torch.no_grad():model.head.weight.copy_(torch.tensor(coef,dtype=torch.float32));model.head.bias.copy_(torch.tensor(intercept,dtype=torch.float32))
                reuse=alias=='minilm' and method!='frozen'
                if reuse:
                    old_method='frozen_torch' if method=='head_only' else method;path=ROOT/'models/phase2/controlled'/f'{old_method}_{n}_{seed}.pt';model.load_state_dict(torch.load(path,weights_only=True));old=next(r for r in read_json(ROOT/'research/results/phase2/adaptation_controlled_trials.json') if r['name']==f'{old_method}_{n}_{seed}');curve=old['loss_curve'];steps=old['optimization_steps'];best_epoch=old['best_epoch'];old_runtime=old['seconds']
                elif method!='frozen':
                    lr=.00002 if method=='partial' else .0002;optimizer=torch.optim.AdamW(model.parameters(),lr=lr);initial_prediction=(E[di]@coef.T+intercept).argmax(1);best=metrics(labels[di],initial_prediction)['macro_f1'];best_state=copy.deepcopy(model.state_dict());best_epoch=0;stale=0;rng=np.random.default_rng(seed);curve=[{'epoch':0,'loss':None,'development_macro_f1':best}]
                    with profile('phase3_adaptation_'+name):
                        for epoch in range(3):
                            losses=[];model.train()
                            for offset in range(0,n,8):
                                if offset==0:order=rng.permutation(n)
                                ids=order[offset:offset+8];optimizer.zero_grad(set_to_none=True)
                                if method=='head_only':logits=model.head(torch.tensor(E[ids],dtype=torch.float32))
                                else:h,m=prefix.batch(ids);logits=model(h,m)
                                loss=F.cross_entropy(logits,torch.tensor(labels[ids],dtype=torch.long));loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.);optimizer.step();losses.append(float(loss.detach()));steps+=1
                            prediction=infer(model,prefix,di).argmax(1) if method!='head_only' else (E[di]@model.head.weight.detach().numpy().T+model.head.bias.detach().numpy()).argmax(1);score=metrics(labels[di],prediction)['macro_f1'];curve.append({'epoch':epoch+1,'loss':float(np.mean(losses)),'development_macro_f1':score,'steps':steps})
                            if score>best:best=score;best_state=copy.deepcopy(model.state_dict());best_epoch=epoch+1;stale=0
                            else:stale+=1
                            if stale>=1:break
                        model.load_state_dict(best_state)
                else:best_epoch=0
                prediction=infer(model,prefix,di).argmax(1);parameters=sum(p.numel() for p in model.parameters());torch.save(model.state_dict(),DEST/(name+'.pt'));record={'name':name,'encoder':alias,'method':method,'training_n':n,'seed':seed,'trainable_parameters':parameters,'optimization_steps':steps,'best_epoch':best_epoch,'loss_curve':curve,'development':metrics(labels[di],prediction),'seconds_this_phase':time.perf_counter()-start,'reused_phase2_trial':reuse,'original_training_seconds':old_runtime,'max_length':128,'prefix_dtype':'float16','head':'identical warm-started linear head','class_reweighting':False,'dropout':False,'convergence':'bounded run; full convergence not claimed'};trials.append(record);save(alias+'_adaptation_trials',trials);print(name,'dev macroF1',round(record['development']['macro_f1'],4),'reused',reuse,flush=True)
    result={'status':'development_complete','encoder':alias,'trials':trials,'new_confirmation_evaluated':False,'primary':'partial vs frozen linear at3000, paired seed mean;1000 is sample-size sensitivity','data_source_sha256':filehash(ROOT/'data/phase3_encoders/study_features.parquet'),'revision':provenance(alias)['revision']};save(alias+'_adaptation_development',result);return result

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('model',choices=['minilm','e5','bge']);parser.add_argument('--export-coefficients',action='store_true');args=parser.parse_args()
    if args.export_coefficients:export_minilm_coefficients()
    else:develop(args.model)
