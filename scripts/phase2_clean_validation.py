"""Reconstruct the Phase2 wheel in the independent isolated QA environment."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from yelplens.common import ROOT,read_json,write_json,filehash

def main():
    parent=Path(read_json(ROOT/'runs/clean_install.json')['temporary_root']);destination=Path(tempfile.mkdtemp(prefix='phase2_reconstruction_',dir=parent));wheel=destination/'wheel';wheel.mkdir();shutil.copytree(ROOT/'tests',destination/'phase2_tests');(destination/'configs').mkdir()
    # Use a copy of the current prospective configuration; never copy Yelp evidence.
    for p in (ROOT/'configs').glob('*.yaml'):shutil.copyfile(p,destination/'configs'/p.name)
    py=parent/'env/Scripts/python.exe';env=os.environ.copy();env.update(PYTHONPATH='',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2');steps=[]
    with (ROOT/'runs/phase2_clean_install.log').open('w',encoding='utf-8') as log:
        def run(command,cwd=destination):
            p=subprocess.run([str(x) for x in command],cwd=cwd,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=300);steps.append({'command':[str(x) for x in command],'returncode':p.returncode})
            if p.returncode:raise RuntimeError('Independent reconstruction failed; see log')
        run([sys.executable,'-m','pip','wheel','--no-index','--no-deps','--no-build-isolation','--wheel-dir',wheel,ROOT],ROOT)
        package=next(wheel.glob('yelplens_research-*.whl'));run([py,'-m','pip','install','--no-index','--no-deps','--force-reinstall',package]);run([py,'-m','pip','check'])
        run([py,'-m','pytest','phase2_tests','-q','--basetemp',destination/'phase2_pytest_01','--junitxml',ROOT/'runs/phase2_clean_tests.xml'])
        code=f"import os;os.environ['YELPLENS_ROOT']={str(ROOT)!r};import numpy as np,pandas as pd,torch;import yelplens;from yelplens.phase2.core import OUT;from yelplens.common import ROOT,read_json,write_json;from yelplens.phase2.encoder_adaptation import LastBlock,hidden_cache,infer;assert not str(yelplens.__file__).startswith(str(ROOT/'src'));a=read_json(OUT/'adaptation_confirmation.json');frame=pd.read_parquet(ROOT/'data/processed/phase2_confirmation.parquet');h,m,w=hidden_cache(frame,'clean_reconstruction');model=LastBlock(w,a['selected_before_confirmation'].split('_')[0]);model.load_state_dict(torch.load(ROOT/'models/phase2/controlled'/(a['selected_before_confirmation']+'.pt'),weights_only=True));idx=np.array([0,11,99]);pred=infer(model,h,m,idx).argmax(1);saved=pd.read_parquet(OUT/('confirmation_predictions_'+a['selected_before_confirmation']+'.parquet'));assert np.array_equal(pred,saved.iloc[idx].prediction.to_numpy());write_json(ROOT/'runs/phase2_clean_model_reconstruction.json',{{'status':'passed','actual_real_review_predictions_checked':len(idx),'scope':'noneditable independent installation reloaded saved partial adaptation checkpoint and reproduced actual argmax predictions; no test labels used for fitting'}})"
        run([py,'-c',code])
    write_json(ROOT/'runs/phase2_clean_install.json',{'status':'passed','steps':steps,'wheel_sha256':filehash(package),'scope':'Noneditable rebuilt Phase2 package installed outside development checkout into existing isolated Phase1 QA environment; full updated suite; cached model weights shared read-only. Not a new OS or cross-platform test.'})

if __name__=='__main__':main()
