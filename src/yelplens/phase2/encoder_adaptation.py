"""CPU last-block and query/value LoRA adaptation with frozen-prefix caches."""
import time
import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.nn import functional as F
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.svm import LinearSVC
from scipy.special import softmax
import joblib
from yelplens.common import ROOT,digest,filehash,read_json,write_json,profile
from yelplens.embeddings import MiniLM,checkpoint,WordPiece
from yelplens.evaluation import metrics,cluster_bootstrap
from yelplens.sentiment import fit_temperature
from .core import OUT,config,inputs,save,frozen

class LastBlock(nn.Module):
    """Original pretrained sixth BERT block; train all weights or rank-r Q/V updates."""
    def __init__(self,weights,mode='frozen',rank=4):
        super().__init__();self.mode=mode;self.rank=rank
        self.base={k.removeprefix('encoder.layer.5.'):v.detach().clone() for k,v in weights.items() if k.startswith('encoder.layer.5.')}
        self.learned=nn.ParameterDict({k.replace('.','__'):nn.Parameter(v.clone()) for k,v in self.base.items()}) if mode=='partial' else nn.ParameterDict()
        self.adapters=nn.ParameterDict()
        if mode=='lora':
            for name in ['query','value']:
                self.adapters[name+'_a']=nn.Parameter(torch.randn(rank,384)*.02);self.adapters[name+'_b']=nn.Parameter(torch.zeros(384,rank))
        self.head=nn.Linear(384,3)
    def weight(self,k):return self.learned[k.replace('.','__')] if self.mode=='partial' else self.base[k]
    def linear(self,x,key):
        out=F.linear(x,self.weight(key+'.weight'),self.weight(key+'.bias'))
        name=key.removeprefix('attention.self.')
        if self.mode=='lora' and name in ['query','value']:out=out+F.linear(F.linear(x,self.adapters[name+'_a']),self.adapters[name+'_b'])/self.rank
        return out
    def norm(self,x,key):return F.layer_norm(x,(384,),self.weight(key+'.weight'),self.weight(key+'.bias'),1e-12)
    def pooled(self,x,mask):
        batch,length,_=x.shape;q,k,v=[self.linear(x,'attention.self.'+n).reshape(batch,length,12,32).transpose(1,2) for n in ['query','key','value']]
        scores=(q@k.transpose(-2,-1))/(32**.5);scores=scores.masked_fill(~mask[:,None,None,:],torch.finfo(scores.dtype).min)
        attention=(scores.softmax(-1)@v).transpose(1,2).reshape(batch,length,384)
        x=self.norm(x+self.linear(attention,'attention.output.dense'),'attention.output.LayerNorm')
        x=self.norm(x+self.linear(F.gelu(self.linear(x,'intermediate.dense')),'output.dense'),'output.LayerNorm')
        return F.normalize((x*mask[:,:,None]).sum(1)/mask.sum(1,keepdim=True).clamp_min(1),dim=1)
    def forward(self,x,mask):return self.head(self.pooled(x,mask))

def prefix_forward(model,ids,mask):
    w=model.weights
    linear=lambda x,k:F.linear(x,w[k+'.weight'],w[k+'.bias'])
    norm=lambda x,k:F.layer_norm(x,(384,),w[k+'.weight'],w[k+'.bias'],1e-12)
    x=F.embedding(ids,w['embeddings.word_embeddings.weight'])+F.embedding(torch.arange(ids.shape[1]),w['embeddings.position_embeddings.weight'])+w['embeddings.token_type_embeddings.weight'][0]
    x=norm(x,'embeddings.LayerNorm')
    for layer in range(5):
        p=f'encoder.layer.{layer}.';batch,length,_=x.shape;q,k,v=[linear(x,p+'attention.self.'+n).reshape(batch,length,12,32).transpose(1,2) for n in ['query','key','value']]
        score=(q@k.transpose(-2,-1))/(32**.5);score=score.masked_fill(~mask[:,None,None,:],torch.finfo(score.dtype).min)
        a=(score.softmax(-1)@v).transpose(1,2).reshape(batch,length,384)
        x=norm(x+linear(a,p+'attention.output.dense'),p+'attention.output.LayerNorm');x=norm(x+linear(F.gelu(linear(x,p+'intermediate.dense')),p+'output.dense'),p+'output.LayerNorm')
    return x

def hidden_cache(frame,name):
    torch.set_num_threads(2);length=config()['adaptation']['max_length'];model=MiniLM();tokenizer=WordPiece(checkpoint()/'vocab.txt',length)
    key=digest('|'.join(frame.review_id+'|'+frame.text_hash)+filehash(checkpoint()/'pytorch_model.bin')+str(length));folder=ROOT/'data/phase2_hidden'/key;folder.mkdir(parents=True,exist_ok=True)
    state_path=folder/'state.json';state=read_json(state_path) if state_path.exists() else {'completed':0,'key':key,'rows':len(frame)}
    mode='r+' if (folder/'hidden.npy').exists() else 'w+'
    hidden=np.lib.format.open_memmap(folder/'hidden.npy',mode=mode,dtype=np.float16,shape=(len(frame),length,384));mask=np.lib.format.open_memmap(folder/'mask.npy',mode=mode,dtype=bool,shape=(len(frame),length))
    order=np.argsort(frame.text.str.len().to_numpy(),kind='stable')
    with profile('phase2_prefix_'+name):
        for start in range(state['completed'],len(frame),16):
            rows=order[start:start+16];encoded=[tokenizer.encode(t)[0] for t in frame.iloc[rows].text];size=max(map(len,encoded));ids=torch.zeros((len(rows),size),dtype=torch.long);m=torch.zeros_like(ids,dtype=torch.bool)
            for i,t in enumerate(encoded):ids[i,:len(t)]=torch.tensor(t);m[i,:len(t)]=True
            with torch.inference_mode():h=prefix_forward(model,ids,m).numpy().astype(np.float16)
            hidden[rows]=0;mask[rows]=False;hidden[rows,:size]=h;mask[rows,:size]=m.numpy();hidden.flush();mask.flush();state['completed']=start+len(rows);write_json(state_path,state)
            if start%512<16:print(name,'cached prefix',state['completed'],'/',len(frame),flush=True)
    return hidden,mask,model.weights

def batches(hidden,mask,indices,batch=8):
    for start in range(0,len(indices),batch):
        ids=np.asarray(indices[start:start+batch]);m=np.asarray(mask[ids]);length=max(1,int(m.sum(1).max()))
        yield ids,torch.from_numpy(np.asarray(hidden[ids,:length],dtype=np.float32)),torch.from_numpy(m[:,:length].copy())

def infer(model,hidden,mask,indices,pooled=False):
    output=[];model.eval()
    with torch.inference_mode():
        for _,h,m in batches(hidden,mask,indices,16):output.append((model.pooled(h,m) if pooled else model(h,m)).numpy())
    return np.concatenate(output)

def development():
    frozen();path=OUT/'adaptation_selection.json'
    if path.exists():return read_json(path)
    df,_=inputs();p=config()['adaptation'];salt=lambda i:digest('phase2-adapt|'+df.iloc[i].review_id)
    train=sorted(np.flatnonzero((df.split=='train')&~df.unseen),key=salt)[:3000];dev=sorted(np.flatnonzero((df.split=='development')&~df.unseen),key=salt)[:p['dev_limit']];cal=sorted(np.flatnonzero((df.split=='calibration')&~df.unseen),key=salt)[:p['calibration_limit']]
    frame=df.iloc[train+dev+cal].reset_index(drop=True);frame.to_parquet(ROOT/'data/processed/phase2_adaptation.parquet',index=False)
    hidden,mask,weights=hidden_cache(frame,'development');y=frame.label.to_numpy();ti=np.arange(len(train));di=np.arange(len(train),len(train)+len(dev));ci=np.arange(len(train)+len(dev),len(frame));base=LastBlock(weights)
    E=infer(base,hidden,mask,np.arange(len(frame)),pooled=True);np.save(ROOT/'data/processed/phase2_adaptation_embeddings128.npy',E);dest=ROOT/'models/phase2/controlled';dest.mkdir(parents=True,exist_ok=True)
    previous=OUT/'adaptation_trials.json'
    if previous.exists() and not (OUT/'development_random_head_pilot.json').exists():save('development_random_head_pilot',read_json(previous))
    controlled=OUT/'adaptation_controlled_trials.json';trials=read_json(controlled) if controlled.exists() else []
    for n in p['nested_sizes']:
        for seed in config()['seeds']:
            for method in ['linear','svm','mlp','frozen_torch','partial','lora']:
                name=f'{method}_{n}_{seed}';t=time.perf_counter();losses=[];steps=0
                if any(r['name']==name for r in trials):continue
                with profile('phase2_adapt_'+name):
                    if method in ['linear','svm','mlp']:
                        model=LogisticRegression(C=1.,max_iter=300,random_state=seed) if method=='linear' else LinearSVC(C=1.,random_state=seed,max_iter=3000) if method=='svm' else MLPClassifier(hidden_layer_sizes=(64,),alpha=.01,max_iter=100,random_state=seed)
                        model.fit(E[:n],y[:n]);pred=model.predict(E[di]);score=metrics(y[di],pred)['macro_f1'];joblib.dump(model,dest/(name+'.joblib'));losses=getattr(model,'loss_curve_',[]);parameters=int(sum(a.size for a in getattr(model,'coefs_',[]))) if method=='mlp' else int(model.coef_.size+model.intercept_.size);best_epoch=None
                    else:
                        torch.manual_seed(seed);model=LastBlock(weights,'frozen' if method=='frozen_torch' else method,p['lora_rank'])
                        initialization=LogisticRegression(C=1.,max_iter=300,random_state=seed).fit(E[:n],y[:n])
                        with torch.no_grad():model.head.weight.copy_(torch.tensor(initialization.coef_,dtype=torch.float32));model.head.bias.copy_(torch.tensor(initialization.intercept_,dtype=torch.float32))
                        optimizer=torch.optim.AdamW(model.parameters(),lr=p['partial_learning_rate'] if method=='partial' else p['learning_rate']);best=metrics(y[di],initialization.predict(E[di]))['macro_f1'];stale=0;best_state={k:v.detach().clone() for k,v in model.state_dict().items()};best_epoch=0
                        losses.append({'epoch':0,'training_loss':None,'development_macro_f1':best,'steps':0})
                        rng=np.random.default_rng(seed)
                        for epoch in range(p['max_epochs']):
                            model.train();epoch_losses=[]
                            for ids,h,m in batches(hidden,mask,rng.permutation(n),p['batch']):
                                optimizer.zero_grad(set_to_none=True);loss=F.cross_entropy(model(h,m),torch.tensor(y[ids],dtype=torch.long));loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.);optimizer.step();steps+=1;epoch_losses.append(float(loss.detach()))
                            s=metrics(y[di],infer(model,hidden,mask,di).argmax(1))['macro_f1'];losses.append({'epoch':epoch+1,'training_loss':float(np.mean(epoch_losses)),'development_macro_f1':s,'steps':steps})
                            if s>best:best=s;best_epoch=epoch+1;best_state={k:v.detach().clone() for k,v in model.state_dict().items()};stale=0
                            else:stale+=1
                            if stale>=p['patience']:break
                        model.load_state_dict(best_state);score=best;parameters=sum(t.numel() for t in model.parameters());torch.save(model.state_dict(),dest/(name+'.pt'))
                    trials.append({'name':name,'method':method,'training_n':n,'seed':seed,'development_macro_f1':float(score),'trainable_parameters':parameters,'optimization_steps':steps,'best_epoch':best_epoch,'loss_curve':losses,'seconds':time.perf_counter()-t,'convergence':'bounded run; full convergence not claimed'})
                print('trial',name,'devF1',round(score,4),flush=True);save('adaptation_controlled_trials',trials)
    selected=max([r for r in trials if r['method'] in ['partial','lora']],key=lambda r:r['development_macro_f1'])
    record={'selected':selected,'trials':trials,'frame_membership_sha256':digest('|'.join(frame.review_id)),'train':len(train),'development':len(dev),'calibration':len(cal),'max_length':128,'confirmation_evaluated':False,'initialization':'all neural adaptations and matched frozen-Adam heads warm-start from the same nested Logistic head; epoch0 is eligible for early stopping. Development-only amendment, no confirmation outcomes observed.','selection_rule':'largest development macroF1 among partial/LoRA only; matched frozen baselines use same n/seed; no confirmation model replacement'}
    save('adaptation_selection',record);return record

def confirmation(frame):
    selection=read_json(OUT/'adaptation_selection.json');dest=ROOT/'models/phase2/controlled';devframe=pd.read_parquet(ROOT/'data/processed/phase2_adaptation.parquet');hidden,mask,weights=hidden_cache(frame,'confirmation');base=LastBlock(weights);E=infer(base,hidden,mask,np.arange(len(frame)),True)
    development_E=np.load(ROOT/'data/processed/phase2_adaptation_embeddings128.npy');cal_start=selection['train']+selection['development'];ci=np.arange(cal_start,len(devframe));y=frame.label.to_numpy();results=[];preds={}
    chosen=selection['selected'];names=[f'{m}_{chosen["training_n"]}_{chosen["seed"]}' for m in ['linear','svm','mlp','frozen_torch']]+[chosen['name']]
    for name in names:
        method='frozen_torch' if name.startswith('frozen_torch_') else name.split('_')[0];t=time.perf_counter()
        if method in ['linear','svm','mlp']:
            model=joblib.load(dest/(name+'.joblib'))
            if method=='svm':
                calibrator=LogisticRegression(max_iter=200).fit(model.decision_function(development_E[ci]),devframe.label.to_numpy()[ci]);prob=calibrator.predict_proba(model.decision_function(E))
            else:
                T=fit_temperature(np.log(np.clip(model.predict_proba(development_E[ci]),1e-12,1)),devframe.label.to_numpy()[ci]);prob=softmax(np.log(np.clip(model.predict_proba(E),1e-12,1))/T,axis=1)
        else:
            model=LastBlock(weights,'frozen' if method=='frozen_torch' else method);model.load_state_dict(torch.load(dest/(name+'.pt'),weights_only=True));dh,dm,_=hidden_cache(devframe,'development');T=fit_temperature(infer(model,dh,dm,ci),devframe.label.to_numpy()[ci]);prob=softmax(infer(model,hidden,mask,np.arange(len(frame)))/T,axis=1)
        pred=prob.argmax(1);preds[name]=pred;results.append({'model':name,'inference_seconds':time.perf_counter()-t,**metrics(y,pred,prob)})
        export=frame[['review_id','business_id','date','label']].copy();export['model']=name;export['prediction']=pred
        for k in range(3):export[f'p{k}']=prob[:,k]
        export.to_parquet(OUT/f'confirmation_predictions_{name}.parquet',index=False)
    baseline=names[0];paired=cluster_bootstrap(y,preds[chosen['name']],preds[baseline],frame.business_id.to_numpy(),1000)
    save('adaptation_confirmation',{'results':results,'selected_before_confirmation':chosen['name'],'matched_baseline':baseline,'paired':paired,'status':'same-era disjoint-business confirmation; no future-era generalization claim','primary_success':paired['paired_difference']>=.02 and paired['difference_ci95'][0]>0})
    return results
