"""Run actual topic comparisons after frozen-head development is available."""
import os
import subprocess
import sys
import time
from yelplens.common import ROOT

def main():
    deadline=time.monotonic()+5400;out=ROOT/'research/results/phase3'
    while not all((out/(a+'_frozen_head_development.json')).exists() for a in ['minilm','e5','bge']):
        if time.monotonic()>deadline:raise RuntimeError('Encoder development comparisons incomplete; no topic model selected')
        time.sleep(15)
    # Serialize heavy topic fits after the adaptation queue to keep CPU use bounded.
    while not all((out/(a+'_adapted_predictions_ready.json')).exists() for a in ['minilm','e5','bge']):
        if time.monotonic()>deadline:raise RuntimeError('Adaptation queue incomplete; topic stage not started')
        time.sleep(15)
    env=os.environ.copy();env.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',NUMBA_NUM_THREADS='1',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
    with (ROOT/'runs/phase3/full_topics.log').open('a',encoding='utf-8') as log:result=subprocess.run([sys.executable,'-m','yelplens.phase3.topics'],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
    if result.returncode:raise RuntimeError('Full topic comparison failed; inspect actual log')
    with (ROOT/'runs/phase3/temporal_topics.log').open('a',encoding='utf-8') as log:result=subprocess.run([sys.executable,'-m','yelplens.phase3.temporal_topics'],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
    if result.returncode:raise RuntimeError('Temporal topic study failed; inspect actual log')

if __name__=='__main__':main()
