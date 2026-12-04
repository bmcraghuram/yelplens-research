"""Score new labels only after every model/threshold/topic selection is frozen."""
import os
import subprocess
import sys
import time
from yelplens.common import ROOT

def main():
    out=ROOT/'research/results/phase3';names=['business_encoder_selection','full_topic_benchmark','temporal_alignment_freeze','neutral_confirmation_predictions_ready']+[a+s for a in ['minilm','e5','bge'] for s in ['_frozen_predictions_ready','_adapted_predictions_ready']];deadline=time.monotonic()+7200
    while not all((out/(name+'.json')).exists() for name in names):
        if time.monotonic()>deadline:raise RuntimeError('Required selections incomplete; new labels remain sealed')
        time.sleep(15)
    env=os.environ.copy();env.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2')
    with (ROOT/'runs/phase3/final_assessment.log').open('a',encoding='utf-8') as log:result=subprocess.run([sys.executable,'-m','yelplens.phase3.assessment'],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
    if result.returncode:raise RuntimeError('Final assessment failed; inspect actual log before reporting')

if __name__=='__main__':main()
