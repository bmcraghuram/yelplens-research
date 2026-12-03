"""Resume additional analyses from real saved cohort/embeddings/predictions."""
import sys
import numpy as np
import pandas as pd
from yelplens.common import ROOT,require_data_permission
from yelplens.analysis import run as eda,checkins,representativeness
from yelplens.statistics import run as statistics
from yelplens.failure_analysis import run as failure_analysis

def main():
    require_data_permission();stage=sys.argv[1]
    if stage not in ['pilot','main']:raise ValueError('Unknown stage')
    df=pd.read_parquet(ROOT/f'data/processed/{stage}.parquet');E=np.load(ROOT/f'data/processed/{stage}_embeddings.npy')
    predictions={}
    for path in (ROOT/f'research/results/{stage}').glob('predictions_*.parquet'):
        data=pd.read_parquet(path);predictions[path.stem.removeprefix('predictions_')]=(data.prediction.to_numpy(),data[['p0','p1','p2']].to_numpy() if 'p0' in data else None)
    eda(df,stage);checkins(df,stage);representativeness(df,stage);statistics(stage);failure_analysis(df,stage,predictions)
    from yelplens.drift_sensitivity import run as drift_controls
    from yelplens.topic_sensitivity import run as topic_bootstrap
    from yelplens.verification import verify_intervals_and_impact
    drift_controls(df,stage,E);topic_bootstrap(df,stage);verify_intervals_and_impact(stage)

if __name__=='__main__':main()
