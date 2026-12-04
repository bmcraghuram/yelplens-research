"""Finish independent checks only after actual experimental artifacts exist."""
import os
import subprocess
import time
from yelplens.common import ROOT, read_json, write_json


def main():
    out = ROOT / 'research/results/phase3'
    required = ['final_assessment', 'advanced_temporal_topics', 'business_encoder_sensitivity']
    deadline = time.monotonic() + 7200
    while not all((out / (name + '.json')).exists() for name in required):
        if time.monotonic() > deadline:
            raise RuntimeError('Experiments incomplete; final validation not claimed')
        time.sleep(15)
    env = os.environ.copy()
    env.update(OMP_NUM_THREADS='2', MKL_NUM_THREADS='2', OPENBLAS_NUM_THREADS='2', HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
    original = ROOT / '.venv/Scripts/python.exe'
    compatible = ROOT / '.venv-phase3/Scripts/python.exe'
    commands = [
        [original, '-m', 'yelplens.phase3.final_verify'],
        [original, '-m', 'yelplens.phase3.final_sensitivity'],
        [original, '-m', 'yelplens.phase3.report'],
        [original, 'scripts/phase3_browser_validation.py'],
        [compatible, 'scripts/phase3_notebook.py'],
    ]
    steps = []
    with (ROOT / 'runs/phase3/final_validation.log').open('a', encoding='utf-8') as log:
        for command in commands:
            print('Validation command:', command, flush=True)
            result = subprocess.run([str(x) for x in command], cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
            steps.append({'command': [str(x) for x in command], 'returncode': result.returncode})
            write_json(ROOT / 'runs/phase3/final_validation_steps.json', {'steps': steps, 'status': 'running' if result.returncode == 0 else 'failed'})
            if result.returncode:
                raise RuntimeError('Final validation failed; inspect runs/phase3/final_validation.log')
    write_json(ROOT / 'runs/phase3/final_validation_steps.json', {'steps': steps, 'status': 'passed'})


if __name__ == '__main__':
    main()
