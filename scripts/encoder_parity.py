"""Compare production CPU encoder to original offline Transformers BERT code.

Run with PYTHONPATH=runs/parity_deps. Copied Transformers4.38.1 distribution
omits only the runtime VERSION check for unavailable regex. Slow BERT does not
import/use regex or fast tokenizers. No tokenizer/model source is modified.
"""
import numpy as np
import torch
from transformers import BertModel,BertConfig,BertTokenizer
from transformers.tokenization_utils_base import AddedToken
from yelplens.embeddings import MiniLM,checkpoint
from yelplens.common import ROOT,write_json,profile

def main():
    # Transformers4.38 fallback AddedToken is an unhashable dataclass without the
    # optional Rust tokenizers package. Supply only its required hash protocol.
    if AddedToken.__hash__ is None:
        AddedToken.__hash__=lambda self:hash(str(self))
    torch.set_num_threads(2);path=checkpoint();custom=MiniLM()
    reference=BertModel(BertConfig.from_json_file(str(path/'config.json'))).eval()
    state=torch.load(path/'pytorch_model.bin',map_location='cpu',weights_only=True)
    result=reference.load_state_dict(state,strict=False)
    assert not result.missing_keys
    assert result.unexpected_keys==['embeddings.position_ids']
    tokenizer=BertTokenizer(str(path/'vocab.txt'),do_lower_case=True)
    fixtures=['Hello world!','Café naïve résumé.','Not good, not bad; mixed.','hello[MASK]world','[CLS] test [SEP]','[UNK] [PAD] symbols','你好 世界','Emoji: 😊🍕','Tabs\tnewlines\nspaces.','Unicode\x00control\ufffd replacement','one '*350,'','Punctuation—dash…end','A software testing sentence.']
    custom_ids=[custom.tokenizer.encode(t)[0] for t in fixtures]
    official=[tokenizer.encode(t,truncation=True,max_length=256) for t in fixtures]
    mismatches=[i for i,(a,b) in enumerate(zip(custom_ids,official)) if a!=b]
    if mismatches:raise AssertionError('Tokenizer mismatches at fixture indices '+str(mismatches))
    with profile('upstream_encoder_parity'):
        E,_=custom.encode(fixtures)
        batch=tokenizer(fixtures,padding=True,truncation=True,max_length=256,return_tensors='pt')
        with torch.inference_mode():
            hidden=reference(**batch).last_hidden_state;mask=batch['attention_mask'][:,:,None]
            expected=torch.nn.functional.normalize((hidden*mask).sum(1)/mask.sum(1).clamp_min(1),dim=1).numpy()
    maximum=float(np.max(abs(E-expected)))
    assert maximum<1e-5,maximum
    write_json(ROOT/'runs/encoder_upstream_parity.json',{'status':'passed','fixtures':len(fixtures),'tokenizer_ids_identical':True,'maximum_embedding_absolute_difference':maximum,'tolerance':1e-5,'reference':'Transformers4.38.1 BertTokenizer/BertModel from cached wheel','harness_change':'skip unused regex distribution metadata/version check; supply __hash__ for fallback AddedToken dataclass because optional Rust package is absent; tokenization/model algorithms unchanged','scope':'software fixtures including special tokens, Unicode, padding and truncation; not sentiment evaluation'})
    print('Upstream encoder/tokenizer parity passed; maximum embedding difference:',maximum)

if __name__=='__main__':main()
