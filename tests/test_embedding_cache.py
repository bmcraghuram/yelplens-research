import numpy as np
import pandas as pd
from yelplens import embeddings
from yelplens.common import digest

def test_persistent_embedding_reuse(local_root,monkeypatch):
    calls=[]
    class EncoderFixture:
        def encode(self,texts):
            calls.append(list(texts));return np.ones((len(texts),384),dtype=np.float32),[False]*len(texts)
    checkpoint=local_root/'fixture_checkpoint';checkpoint.mkdir();(checkpoint/'pytorch_model.bin').write_bytes(b'SOFTWARE FIXTURE')
    monkeypatch.setattr(embeddings,'MiniLM',EncoderFixture);monkeypatch.setattr(embeddings,'checkpoint',lambda:checkpoint)
    df=pd.DataFrame({'text':['fixture one','fixture two'],'text_hash':[digest('fixture one'),digest('fixture two')]})
    (local_root/'research/results/fixture_again').mkdir()
    a=embeddings.embed(df,'fixture');b=embeddings.embed(df.iloc[::-1],'fixture_again')
    assert len(calls)==1 and np.array_equal(a,b[::-1])
