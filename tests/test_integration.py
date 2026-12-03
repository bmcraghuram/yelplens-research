"""Integration results are written only into pytest temporary directories."""
import numpy as np
import pandas as pd
import joblib
from yelplens import sentiment,topics,drift,adaptation,impact,analysis,verification

def test_full_fixture_pipeline(local_root,cohort):
    df,E=cohort;df.to_parquet(local_root/'data/processed/fixture.parquet',index=False)
    predictions,features,fitted=sentiment.run(df,'fixture',E)
    T=topics.run(df,'fixture',E)
    assert set(T)=={'lda','nmf','contextual_ctfidf'}
    assert all(x.shape==(len(df),8) for x in T.values())
    for name in fitted:
        restored=joblib.load(local_root/f'models/fixture/{name}.joblib')
        assert np.array_equal(restored['model'].predict(features[restored['feature']]),fitted[name][0].predict(features[restored['feature']]))
    drift.run(df,'fixture',E,T,predictions)
    adaptation.run(df,'fixture',E)
    impact.run(df,'fixture',predictions['word_logistic'][1],T['nmf'])
    analysis.run(df,'fixture');analysis.annotations(df,'fixture',predictions)
    assert len(verification.verify('fixture'))>0
    from yelplens.sensitivity import run as sensitivity
    from yelplens.uncertainty import run as uncertainty
    from yelplens.failure_analysis import run as failures
    from yelplens.statistics import run as statistics
    # Their ROOT globals use the same temporary root explicitly, never actual data.
    import yelplens.sensitivity as sm,yelplens.uncertainty as um,yelplens.failure_analysis as fm,yelplens.statistics as stm
    originals={module:module.ROOT for module in [sm,um,fm,stm]}
    try:
        for module in originals:module.ROOT=local_root
        sensitivity(df,'fixture',E,predictions);uncertainty(df,'fixture',E,predictions);failures(df,'fixture',predictions);statistics('fixture')
        from yelplens.drift_sensitivity import run as drift_controls
        from yelplens.topic_sensitivity import run as topic_bootstrap
        drift_controls(df,'fixture',E);topic_bootstrap(df,'fixture')
        assert verification.verify_intervals_and_impact('fixture')
    finally:
        for module,original in originals.items():module.ROOT=original

def test_rich_dashboard_fixture(local_root,cohort):
    import shutil
    from yelplens.dashboard import create_app
    from yelplens.dashboard_views import evidence_view
    import yelplens.dashboard_views as views
    original=views.ROOT;views.ROOT=local_root
    try:
        # No executed fixture is copied into the real research artifact directory.
        df,E=cohort;df.to_parquet(local_root/'data/processed/main.parquet',index=False)
        predictions,features,fitted=sentiment.run(df,'fixture',E);topics.run(df,'fixture',E)
        shutil.copytree(local_root/'research/results/fixture',local_root/'research/results/main')
        c=create_app().test_client()
        for page in ['sentiment','topics','calibration']:
            assert c.get('/?page='+page).status_code==200
        assert c.get('/?page=topics&city=UnknownCity').status_code==200
        assert c.get('/?page=calibration&confidence=invalid').status_code==400
        assert c.get('/?page=trends&start=invalid').status_code==400
        assert c.get('/?page=calibration&model=../secret').status_code==400
    finally:views.ROOT=original
