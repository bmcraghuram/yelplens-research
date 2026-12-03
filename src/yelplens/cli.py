"""Windows-friendly commands with explicit evidence and permission gates."""
from __future__ import annotations
import argparse
import os
import sys
from pathlib import Path

def main():
    os.environ.setdefault('OMP_NUM_THREADS','2'); os.environ.setdefault('MKL_NUM_THREADS','2'); os.environ.setdefault('OPENBLAS_NUM_THREADS','2')
    parser=argparse.ArgumentParser(description='YelpLens CPU research runner')
    parser.add_argument('command',choices=['environment','prepare','pilot','main','verify','report','dashboard','permission-status'])
    parser.add_argument('--stage',choices=['pilot','main'],default='main')
    args=parser.parse_args()
    from .common import ROOT,require_data_permission,write_json,read_json,protocol,filehash,profile,fingerprint
    if args.command=='environment':
        import runpy
        runpy.run_path(str(ROOT/'scripts/audit.py'),run_name='__main__'); return
    if args.command=='permission-status':
        require_data_permission(); print('Owner-confirmed current permission record present');return
    if args.command=='dashboard':
        from .dashboard import serve
        serve();return
    if args.command=='report':
        from .reporting import generate
        generate();return
    if args.command=='prepare':
        from .data import prepare
        prepare();return
    if args.command=='verify':
        from .verification import verify
        verify(args.stage);print('Prediction metrics verified');return
    require_data_permission()
    stage=args.command
    if stage=='main' and not (ROOT/'research/results/pilot/completed.json').exists():
        raise RuntimeError('Execute and inspect the real-data pilot before main execution.')
    import pandas as pd
    from threadpoolctl import threadpool_limits
    from .data import sample
    from .evaluation import validate_cohort
    p=protocol()
    if not (ROOT/'data_manifest.json').exists(): raise RuntimeError('Run prepare first; actual coverage must be audited before protocol freeze.')
    manifest=read_json(ROOT/'data_manifest.json')
    if not manifest['stream']['complete']:raise RuntimeError('Incomplete source scan')
    # Freeze exact config and source hashes before any model sees final-test performance.
    frozen={'protocol_sha256':filehash(ROOT/'configs/research_protocol.yaml'),'source_files':manifest['files'],'status':'frozen_before_first_real_model_run'}
    lock=ROOT/'runs/protocol_freeze.json'
    if lock.exists() and read_json(lock)!=frozen:raise RuntimeError('Frozen protocol/source changed; a documented independent amendment is required.')
    write_json(lock,frozen)
    with threadpool_limits(limits=2),profile(stage+'_complete'):
        df=sample(stage);validate_cohort(df)
        from .embeddings import embed
        from .sentiment import run as sentiment
        from .topics import run as topics
        from .drift import run as drift
        from .adaptation import run as adaptation
        from .impact import run as impact
        from .analysis import run as eda,annotations,checkins,representativeness
        from .verification import verify
        E=embed(df,stage);preds,features,models=sentiment(df,stage,E)
        T=topics(df,stage,E);drift(df,stage,E,T,preds);adaptation(df,stage,E)
        impact(df,stage,preds['word_logistic'][1],T['nmf']);eda(df,stage);annotations(df,stage,preds);verify(stage)
        checkins(df,stage);representativeness(df,stage)
        from .sensitivity import run as sensitivity
        sensitivity(df,stage,E,preds)
        from .uncertainty import run as uncertainty
        uncertainty(df,stage,E,preds)
        from .failure_analysis import run as failure_audit
        failure_audit(df,stage,preds)
        write_json(ROOT/f'research/results/{stage}/completed.json',{'status':'executed_core_pipeline_with_documented_scope_gaps','cohort_fingerprint':fingerprint(df),'not_full_acceptance':True})
    from .reporting import generate
    generate()

if __name__=='__main__':
    main()
