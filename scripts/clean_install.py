"""Attempt wheel reconstruction in a new temporary checkout and isolated venv."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from yelplens.common import ROOT,write_json

def main():
    destination=Path(tempfile.mkdtemp(prefix='yelplens_clean_'))
    log=ROOT/'runs/clean_install.log';steps=[];start=time.perf_counter()
    try:
        with log.open('w',encoding='utf-8') as stream:
            def run(command,cwd=destination):
                result=subprocess.run([str(x) for x in command],cwd=cwd,stdout=stream,stderr=subprocess.STDOUT,timeout=600)
                steps.append({'command':[str(x) for x in command],'returncode':result.returncode})
                if result.returncode:raise RuntimeError('Clean reconstruction command failed; see log')
            wheel=destination/'wheel';wheel.mkdir()
            run([sys.executable,'-m','pip','wheel','--no-index','--no-deps','--no-build-isolation','--wheel-dir',wheel,ROOT],cwd=ROOT)
            run([sys.executable,'-m','venv',destination/'env'])
            py=destination/'env/Scripts/python.exe'
            run([py,'-m','pip','install','--no-index','--find-links',ROOT/'.wheelhouse','-r',ROOT/'requirements.lock'])
            package=next(wheel.glob('yelplens_research-*.whl'))
            run([py,'-m','pip','install','--no-index','--no-deps',package])
            shutil.copytree(ROOT/'configs',destination/'configs')
            # Reconstruct a saved trained SOFTWARE FIXTURE model, never a Yelp model.
            fixture_candidates=list((ROOT/'runs').glob('pytest_session_*/test_full_fixture_pipeline*/models/fixture/word_logistic.joblib'))
            if fixture_candidates:
                shutil.copyfile(fixture_candidates[-1],destination/'fixture_head.joblib')
            run([py,'-m','pip','check'])
            code="from yelplens.common import protocol; from yelplens.dashboard import create_app; import joblib; assert protocol()['threads']==2; assert create_app().test_client().get('/health').status_code==200; m=joblib.load('fixture_head.joblib'); assert list(m['model'].classes_)==[0,1,2]; print('Installed package, config, application, and fixture model reconstruction passed')"
            run([py,'-c',code])
        report={'status':'passed','temporary_root':str(destination),'seconds':time.perf_counter()-start,'steps':steps,'scope':'new venv and wheel outside development checkout; installed package/config/dashboard and fixture model deserialization; real Yelp model reconstruction blocked'}
    except Exception as exc:
        report={'status':'blocked_or_failed','temporary_root':str(destination),'seconds':time.perf_counter()-start,'steps':steps,'error':str(exc)}
    # Retain isolated installation for independent inspection; never delete unrelated temp files.
    write_json(ROOT/'runs/clean_install.json',report);print(json.dumps(report,indent=2))

if __name__=='__main__':main()
