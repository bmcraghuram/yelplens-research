import numpy as np
import pytest
from yelplens.embeddings import MiniLM,WordPiece,checkpoint

def test_wordpiece_and_truncation():
    tok=WordPiece(checkpoint()/'vocab.txt',maximum=8)
    ids,flag=tok.encode('hello world');assert ids==[101,7592,2088,102] and not flag
    ids,flag=tok.encode('hello '*20);assert len(ids)==8 and flag

def test_encoder_reference_forward():
    """Independent torch TransformerEncoderLayer path checks checkpoint equations.

    This validates layer math, masking, pooling, and normalization. It does not
    establish numerical parity with the unavailable Hugging Face implementation.
    """
    import torch
    from torch import nn
    m=MiniLM();w=m.weights;ids=torch.tensor([[101,7592,2088,102],[101,7592,102,0]]);mask=ids!=0
    with torch.inference_mode():
        observed=m.forward(ids,mask)
        x=nn.functional.embedding(ids,w['embeddings.word_embeddings.weight'])+nn.functional.embedding(torch.arange(4),w['embeddings.position_embeddings.weight'])+w['embeddings.token_type_embeddings.weight'][0]
        x=nn.functional.layer_norm(x,(384,),w['embeddings.LayerNorm.weight'],w['embeddings.LayerNorm.bias'],1e-12)
        for i in range(6):
            layer=nn.TransformerEncoderLayer(384,12,1536,dropout=0,activation='gelu',batch_first=True,layer_norm_eps=1e-12).eval();p=f'encoder.layer.{i}.'
            state={'self_attn.in_proj_weight':torch.cat([w[p+'attention.self.'+k+'.weight'] for k in ['query','key','value']]),'self_attn.in_proj_bias':torch.cat([w[p+'attention.self.'+k+'.bias'] for k in ['query','key','value']])}
            for dest,source in [('self_attn.out_proj','attention.output.dense'),('linear1','intermediate.dense'),('linear2','output.dense'),('norm1','attention.output.LayerNorm'),('norm2','output.LayerNorm')]:
                for suffix in ['weight','bias']:state[dest+'.'+suffix]=w[p+source+'.'+suffix]
            layer.load_state_dict(state);x=layer(x,src_key_padding_mask=~mask)
        expected=nn.functional.normalize((x*mask[:,:,None]).sum(1)/mask.sum(1,keepdim=True),dim=1)
    assert torch.max(abs(observed-expected)).item()<1e-5
    assert np.allclose((observed.numpy()**2).sum(1),1)
