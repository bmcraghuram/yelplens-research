"""Consume completed encoding stages; fit inexpensive heads in the original env."""
import os
import subprocess
import sys
import time
from yelplens.common import ROOT,read_json

def main():
    env=os.environ.copy();env.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2')
    for alias in ['e5','bge','minilm']:
        path=ROOT/'research/results/phase3'/(alias+'_study_encoding.json');deadline=time.monotonic()+3600
        while not (path.exists() and read_json(path).get('status')=='complete'):
            if time.monotonic()>deadline:raise RuntimeError('Required encoder stage failed or timed out: '+alias)
            time.sleep(15)
        with (ROOT/'runs/phase3'/(alias+'_benchmark.log')).open('a',encoding='utf-8') as log:
            result=subprocess.run([sys.executable,'-m','yelplens.phase3.benchmark',alias],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
        if result.returncode:raise RuntimeError('Frozen head benchmark failed: '+alias)
        with (ROOT/'runs/phase3'/(alias+'_frozen_predictions.log')).open('a',encoding='utf-8') as log:
            result=subprocess.run([sys.executable,'-m','yelplens.phase3.predictions','frozen','--encoder',alias],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
        if result.returncode:raise RuntimeError('Frozen probabilities failed: '+alias)
    print('All matched frozen head benchmarks completed',flush=True)

if __name__=='__main__':main()
