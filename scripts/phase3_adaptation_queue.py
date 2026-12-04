"""Wait for the existing encoding queue, then run adaptations sequentially on CPU."""
import os
from pathlib import Path
import subprocess
import sys
import time
import psutil
from yelplens.common import ROOT,read_json

def main():
    deadline=time.monotonic()+3600;folder=ROOT/'research/results/phase3'
    # A replaced supervisor may leave a legitimate child finishing its checkpoint.
    # Wait for it rather than launching another writer for the same artifact set.
    while any('yelplens.phase3.adaptation' in (p.info['cmdline'] or []) for p in psutil.process_iter(['cmdline'])):
        if time.monotonic()>deadline:raise RuntimeError('Another adaptation worker did not finish')
        time.sleep(5)
    while True:
        ready=all((folder/(name+'_study_encoding.json')).exists() and read_json(folder/(name+'_study_encoding.json')).get('status')=='complete' for name in ['minilm','e5','bge'])
        if ready:break
        if time.monotonic()>deadline:raise RuntimeError('Encoding queue did not complete; no adaptations started')
        time.sleep(15)
    env=os.environ.copy();env.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
    for name in ['minilm','e5','bge']:
        log=ROOT/'runs/phase3'/(name+'_adaptation.log')
        with log.open('a',encoding='utf-8') as stream:
            result=subprocess.run([sys.executable,'-m','yelplens.phase3.adaptation',name],cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT)
        if result.returncode:raise RuntimeError(name+' adaptation failed; see '+str(log))
        with (ROOT/'runs/phase3'/(name+'_adaptation_predictions.log')).open('a',encoding='utf-8') as stream:
            result=subprocess.run([sys.executable,'-m','yelplens.phase3.predictions','adapted','--encoder',name],cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT)
        if result.returncode:raise RuntimeError(name+' adaptation prediction failed')
    print('All matched family adaptations completed or reused',flush=True)

if __name__=='__main__':main()
