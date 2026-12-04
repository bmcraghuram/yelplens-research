"""One additional representation sensitivity, reusing cached rows and frozen alpha choices."""
import os
import subprocess
import sys
import time
from yelplens.common import ROOT,read_json

def main():
    out=ROOT/'research/results/phase3';deadline=time.monotonic()+5400
    while not (out/'full_topic_benchmark.json').exists():
        if time.monotonic()>deadline:raise RuntimeError('Topic benchmark incomplete; no stronger-representation business features started')
        time.sleep(15)
    original=ROOT/'.venv/Scripts/python.exe';compatible=ROOT/'.venv-phase3/Scripts/python.exe';env=os.environ.copy();env.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
    with (ROOT/'runs/phase3/business_encoder.log').open('a',encoding='utf-8') as log:
        def run(command):
            p=subprocess.run([str(c) for c in command],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
            if p.returncode:raise RuntimeError('Targeted business encoder stage failed; inspect log')
        run([original,'-m','yelplens.phase3.business_encoder','--choose']);selected=read_json(out/'business_encoder_selection.json')['selected'];alias=selected['encoder'];run([compatible,'-m','yelplens.phase3.encoders',alias,'business'])
        if read_json(out/'topic_encoder_selection.json')['selected']==alias:
            code="import joblib,numpy as np,pandas as pd;from yelplens.common import ROOT;from yelplens.phase3.topics import assign;from yelplens.phase3.core import OUT;o=joblib.load(ROOT/'models/phase3/topics/bertopic.joblib');f=pd.read_parquet(ROOT/'data/phase3_encoders/business_features.parquet');e=np.load(ROOT/'data/phase3_encoders/"+alias+"_business.npy');labels=assign(o['result'],f.text.tolist(),e,o['vectorizer']);f[['review_id']].assign(topic=labels).to_parquet(ROOT/'data/processed/phase3_business_topic_labels.parquet',index=False)"
            run([compatible,'-c',code])
        run([original,'-m','yelplens.phase3.business_encoder'])

if __name__=='__main__':main()
