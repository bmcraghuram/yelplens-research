"""Complete and independently verify analyses from cached real-data artifacts."""
import sys
import numpy as np
import pandas as pd
from yelplens.common import ROOT,read_json,write_json,require_data_permission,fingerprint

def main():
    stage=sys.argv[1];require_data_permission();root=ROOT/f'research/results/{stage}'
    if stage not in ['pilot','main'] or not (root/'completed.json').exists():raise RuntimeError('Initial real-data pipeline must finish first')
    df=pd.read_parquet(ROOT/f'data/processed/{stage}.parquet');E=np.load(ROOT/f'data/processed/{stage}_embeddings.npy');predictions={}
    for path in root.glob('predictions_*.parquet'):
        p=pd.read_parquet(path);predictions[path.stem.removeprefix('predictions_')]=(p.prediction.to_numpy(),p[['p0','p1','p2']].to_numpy() if 'p0' in p else None)
    from yelplens.sensitivity import run as sensitivity
    from yelplens.uncertainty import run as uncertainty
    if not (root/'sensitivity.json').exists():sensitivity(df,stage,E,predictions)
    uncertainty(df,stage,E,predictions)
    from yelplens.analysis import run as eda,checkins,representativeness
    from yelplens.statistics import run as statistics
    from yelplens.failure_analysis import run as failures
    from yelplens.drift_sensitivity import run as drift_controls
    from yelplens.topic_sensitivity import run as topic_bootstrap
    from yelplens.adaptation import run as adaptation
    from yelplens.impact import run as impact
    from yelplens.verification import verify,verify_intervals_and_impact,independent_metrics
    T=pd.read_parquet(root/'topic_assignments_nmf.parquet');topic_values=T[[f'topic_{k}' for k in range(8)]].to_numpy()
    impact(df,stage,predictions['word_logistic'][1],topic_values)
    eda(df,stage);checkins(df,stage);representativeness(df,stage);statistics(stage);failures(df,stage,predictions);drift_controls(df,stage,E);topic_bootstrap(df,stage);adaptation(df,stage,E)
    verify(stage);verify_intervals_and_impact(stage)
    adapting=pd.read_parquet(root/'adaptation_predictions.parquet');summary=read_json(root/'adaptation.json');checks=[]
    for r in summary['results']:
        part=adapting[(adapting.policy==r['policy'])&(adapting.quarter==r['quarter'])];m=independent_metrics(part.label.to_numpy(),part.prediction.to_numpy(),part[['p0','p1','p2']].to_numpy())
        discrepancies={k:abs(m[k]-r[k]) for k in ['macro_f1','accuracy','nll','brier']}
        if max(discrepancies.values())>1e-9:raise ValueError('Independent adaptation metric discrepancy')
        checks.append({'policy':r['policy'],'quarter':r['quarter'],'n':len(part),'discrepancies':discrepancies})
    write_json(root/'adaptation_verification.json',{'status':'passed','checks':checks})
    from yelplens.figures import generate as figures
    generated=figures(stage)
    write_json(root/'finalized.json',{'status':'executed_and_numerically_verified','fingerprint':fingerprint(df),'figures':generated,'human_annotations':0,'local_git_head_match':'blocked by sandbox metadata access'})
    from yelplens.reporting import generate
    generate()
    print('Finalized real-data analyses for',stage)

if __name__=='__main__':main()
