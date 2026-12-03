"""Install the final wheel into the independently created clean environment and test."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
from yelplens.common import ROOT,read_json,write_json,filehash

def main():
    old=read_json(ROOT/'runs/clean_install.json');destination=Path(old['temporary_root']).resolve();temporary=Path(tempfile.gettempdir()).resolve()
    if not destination.is_relative_to(temporary) or not destination.name.startswith('yelplens_clean_'):raise ValueError('Unexpected clean-validation directory')
    wheel=destination/'final_wheel';wheel.mkdir(exist_ok=False)
    shutil.copytree(ROOT/'tests',destination/'final_tests')
    py=destination/'env/Scripts/python.exe';env=os.environ.copy();env.update(PYTHONPATH='',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',PYTHONIOENCODING='utf-8')
    steps=[]
    with (ROOT/'runs/clean_final.log').open('w',encoding='utf-8') as log:
        def run(cmd,cwd=destination):
            p=subprocess.run([str(x) for x in cmd],cwd=cwd,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=300);steps.append({'command':[str(x) for x in cmd],'returncode':p.returncode})
            if p.returncode:raise RuntimeError('Final clean command failed; see clean_final.log')
        run([sys.executable,'-m','pip','wheel','--no-index','--no-deps','--no-build-isolation','--wheel-dir',wheel,ROOT],ROOT)
        run([py,'-m','pip','install','--no-index','--find-links',ROOT/'.wheelhouse','-r',ROOT/'requirements.lock'])
        package=next(wheel.glob('yelplens_research-*.whl'));run([py,'-m','pip','install','--no-index','--no-deps','--force-reinstall',package]);run([py,'-m','pip','check'])
        run([py,'-m','pytest','final_tests','-q','--basetemp',destination/'final_pytest_01','--junitxml',ROOT/'runs/clean_tests.xml'])
    old.update(final_package_status='passed',final_wheel_sha256=filehash(package),final_steps=steps,final_tests_xml='runs/clean_tests.xml',scope='Final non-editable wheel installed outside development checkout; full software suite, model reconstruction, package configuration and application exercised. Original source model cache shared read-only.')
    write_json(ROOT/'runs/clean_install.json',old);print('Final clean wheel and complete test suite passed.')

if __name__=='__main__':main()
