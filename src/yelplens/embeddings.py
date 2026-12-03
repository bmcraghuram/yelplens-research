"""Offline MiniLM BERT inference from an existing open checkpoint.

The minimal inference implementation avoids unavailable Rust tokenizers on Python
3.14. It implements uncased BERT WordPiece, six attention/FFN layers, masked mean
pooling and L2 normalization. Upstream numerical parity must be checked before
using these embeddings for confirmatory research conclusions.
"""
from __future__ import annotations
import json
import os
import re
from pathlib import Path
import unicodedata
import sqlite3
import numpy as np
from .common import ROOT, digest, filehash, write_json, read_json, protocol, profile

REVISION='44eb4044493a3c34bc6d7faae1a71ec76665ebc6'
MODEL_ID='sentence-transformers/all-MiniLM-L6-v2'

def checkpoint() -> Path:
    return Path(os.environ.get('YELPLENS_MODEL_PATH',Path.home()/f'.cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots/{REVISION}'))

class WordPiece:
    """Greedy uncased BERT tokenizer using the cached vocabulary."""
    def __init__(self, path: Path, maximum=256):
        self.vocab={w:i for i,w in enumerate(path.read_text(encoding='utf-8').splitlines())}
        self.maximum=maximum

    @staticmethod
    def basic(text: str) -> list[str]:
        cleaned=[]
        for c in text:
            code=ord(c); cat=unicodedata.category(c)
            if code in (0,0xfffd) or (cat in ('Cc','Cf') and c not in '\t\n\r'):
                continue
            if c.isspace():
                cleaned.append(' ')
            elif any(a<=code<=b for a,b in [(0x4e00,0x9fff),(0x3400,0x4dbf),(0x20000,0x2a6df),(0x2a700,0x2b73f),(0x2b740,0x2b81f),(0x2b820,0x2ceaf),(0xf900,0xfaff),(0x2f800,0x2fa1f)]):
                cleaned.extend([' ',c,' '])
            else:
                cleaned.append(c)
        result=[]
        for t in ''.join(cleaned).split():
            t=''.join(c for c in unicodedata.normalize('NFD',t.lower()) if unicodedata.category(c)!='Mn')
            word=[]
            for c in t:
                code=ord(c)
                punct=(33<=code<=47 or 58<=code<=64 or 91<=code<=96 or 123<=code<=126 or unicodedata.category(c).startswith('P'))
                if punct:
                    if word: result.append(''.join(word)); word=[]
                    result.append(c)
                else:
                    word.append(c)
            if word: result.append(''.join(word))
        return result

    def encode(self, text: str) -> tuple[list[int],bool]:
        result=[]
        special={'[CLS]','[SEP]','[UNK]','[PAD]','[MASK]'}
        basic=[]
        for segment in re.split(r'(\[CLS\]|\[SEP\]|\[UNK\]|\[PAD\]|\[MASK\])',text):
            basic.extend([segment] if segment in special else self.basic(segment))
        for word in basic:
            if word in {'[CLS]','[SEP]','[UNK]','[PAD]','[MASK]'}:
                result.append(self.vocab[word]); continue
            if len(word)>100:
                result.append(self.vocab['[UNK]']); continue
            start=0; pieces=[]
            while start<len(word):
                end=len(word); found=None
                while end>start:
                    sub=('##' if start else '')+word[start:end]
                    if sub in self.vocab:
                        found=self.vocab[sub]; break
                    end-=1
                if found is None:
                    pieces=[self.vocab['[UNK]']]; break
                pieces.append(found); start=end
            result.extend(pieces)
        trunc=len(result)>self.maximum-2
        return [self.vocab['[CLS]']]+result[:self.maximum-2]+[self.vocab['[SEP]']],trunc

class MiniLM:
    """Frozen CPU-only checkpoint with explicit BERT forward equations."""
    def __init__(self):
        import torch
        self.torch=torch; torch.set_num_threads(2)
        p=checkpoint(); self.config=json.loads((p/'config.json').read_text())
        self.weights=torch.load(p/'pytorch_model.bin',map_location='cpu',weights_only=True)
        self.tokenizer=WordPiece(p/'vocab.txt',protocol()['max_sequence_length'])
        required=['embeddings.word_embeddings.weight','encoder.layer.5.output.dense.weight']
        if not all(k in self.weights for k in required):
            raise ValueError('Unexpected checkpoint keys')

    def forward(self, ids, mask):
        torch=self.torch; F=torch.nn.functional; w=self.weights
        def linear(x,key):
            return F.linear(x,w[key+'.weight'],w[key+'.bias'])
        def norm(x,key):
            return F.layer_norm(x,(384,),w[key+'.weight'],w[key+'.bias'],self.config['layer_norm_eps'])
        x=F.embedding(ids,w['embeddings.word_embeddings.weight'])
        x=x+F.embedding(torch.arange(ids.shape[1]),w['embeddings.position_embeddings.weight'])
        x=x+F.embedding(torch.zeros_like(ids),w['embeddings.token_type_embeddings.weight'])
        x=norm(x,'embeddings.LayerNorm')
        batch,length,_=x.shape
        for layer in range(6):
            p=f'encoder.layer.{layer}.'
            q,k,v=[linear(x,p+'attention.self.'+name).reshape(batch,length,12,32).transpose(1,2) for name in ['query','key','value']]
            score=(q@k.transpose(-2,-1))/(32**.5)
            score=score.masked_fill(~mask[:,None,None,:],torch.finfo(score.dtype).min)
            attention=(score.softmax(-1)@v).transpose(1,2).reshape(batch,length,384)
            x=norm(x+linear(attention,p+'attention.output.dense'),p+'attention.output.LayerNorm')
            x=norm(x+linear(F.gelu(linear(x,p+'intermediate.dense')),p+'output.dense'),p+'output.LayerNorm')
        pooled=(x*mask[:,:,None]).sum(1)/mask.sum(1,keepdim=True).clamp_min(1)
        return F.normalize(pooled,p=2,dim=1)

    def encode(self,texts):
        torch=self.torch
        tok=[self.tokenizer.encode(t) for t in texts]
        ids=torch.zeros((len(tok),max(len(x[0]) for x in tok)),dtype=torch.long)
        mask=torch.zeros_like(ids,dtype=torch.bool)
        for i,(seq,_) in enumerate(tok):
            ids[i,:len(seq)]=torch.tensor(seq); mask[i,:len(seq)]=True
        with torch.inference_mode():
            return self.forward(ids,mask).numpy(),[x[1] for x in tok]

def embed(frame,stage):
    """Cache each batch by ordered text hashes, revision, weights, and preprocessing."""
    p=protocol(); model=MiniLM(); checkpoint_hash=filehash(checkpoint()/'pytorch_model.bin')
    parity_path=ROOT/'runs/encoder_upstream_parity.json'
    parity=read_json(parity_path) if parity_path.exists() else {'status':'not_verified'}
    config={'model':MODEL_ID,'revision':REVISION,'weights_sha256':checkpoint_hash,'max_length':p['max_sequence_length'],'pooling':'attention-masked mean; L2 normalized','implementation':'minimal_bert_v2_special_tokens','parity_status':parity['status'],'batch_size':p['embedding_batch_size']}
    cache=ROOT/'data/embeddings'; cache.mkdir(exist_ok=True)
    database=sqlite3.connect(cache/'vectors.sqlite')
    database.execute('CREATE TABLE IF NOT EXISTS vectors (key TEXT PRIMARY KEY, vector BLOB, truncated INTEGER)')
    prefix=digest(json.dumps(config,sort_keys=True))
    outputs=[]; truncated=[]
    # Group similarly sized inputs to reduce padding; restore exact cohort order.
    order=np.argsort(frame.text.str.len().to_numpy(),kind='stable')
    with profile(stage+'_embeddings'):
        for start in range(0,len(frame),p['embedding_batch_size']):
            rows=frame.iloc[order[start:start+p['embedding_batch_size']]]
            keys=[digest(prefix+'|'+h) for h in rows.text_hash]
            stored=[database.execute('SELECT vector,truncated FROM vectors WHERE key=?',(key,)).fetchone() for key in keys]
            missing=[i for i,v in enumerate(stored) if v is None]
            if missing:
                new,flags=model.encode(rows.iloc[missing].text.tolist())
                for j,i in enumerate(missing):
                    stored[i]=(new[j].astype(np.float32).tobytes(),int(flags[j]))
                    database.execute('INSERT OR REPLACE INTO vectors VALUES (?,?,?)',(keys[i],*stored[i]))
                database.commit()
            values=np.stack([np.frombuffer(v[0],dtype=np.float32) for v in stored]);flags=[v[1] for v in stored]
            outputs.append(values); truncated.extend(flags)
            if start%1000<16: print('Embedded',start+len(rows),'/',len(frame),flush=True)
    sorted_result=np.concatenate(outputs);result=np.empty_like(sorted_result);result[order]=sorted_result
    database.close()
    dest=ROOT/f'data/processed/{stage}_embeddings.npy'; np.save(dest,result)
    config.update(rows=len(frame),truncated_count=int(sum(truncated)),ordered_text_fingerprint=digest('|'.join(frame.text_hash)),artifact_sha256=filehash(dest),batching='character-length sorted to reduce padding; outputs restored to cohort order')
    write_json(ROOT/f'research/results/{stage}/embeddings.json',config)
    return result
