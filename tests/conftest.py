"""Synthetic fixtures are exclusively for software QA, never research evidence."""
from pathlib import Path
import shutil
import numpy as np
import pandas as pd
import pytest

@pytest.fixture
def local_root(tmp_path,monkeypatch):
    from yelplens import common,data,sentiment,topics,drift,adaptation,impact,analysis,verification,dashboard,embeddings,sensitivity,uncertainty,failure_analysis,statistics,drift_sensitivity,topic_sensitivity,dashboard_views
    source=common.ROOT
    for d in ['configs','runs','research/results/fixture','models/fixture','data/processed']:(tmp_path/d).mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source/'configs/research_protocol.yaml',tmp_path/'configs/research_protocol.yaml')
    for module in [common,data,sentiment,topics,drift,adaptation,impact,analysis,verification,dashboard,embeddings,sensitivity,uncertainty,failure_analysis,statistics,drift_sensitivity,topic_sensitivity,dashboard_views]:monkeypatch.setattr(module,'ROOT',tmp_path)
    return tmp_path

@pytest.fixture
def cohort():
    from yelplens.common import digest
    rows=[];rng=np.random.default_rng(42)
    # These literal sentences and random vectors are SOFTWARE FIXTURES only.
    for year,split in [(2018,'train'),(2019,'development'),(2020,'calibration'),(2021,'test')]:
        for j in range(60):
            label=(j//12+j)%3;star=[1,3,5][label]; text=['awful slow cold bad service never again','mixed average service good food but slow','excellent friendly amazing delicious food great'][label]+f' fixture number {year} {j}'
            rows.append({'review_id':f'fixture-{year}-{j}','business_id':f'b{j%12}','user_hash':f'u{j%17}','text':text,'stars':star,'date':f'{year}-{1+j%12:02d}-15 12:00:00','city':['CityA','CityB'][j%2],'categories':'Restaurants, Fixture','text_hash':digest(text),'sample_hash':digest(str(year)+str(j)),'split':split,'unseen':j%12==11,'duplicate_component':len(rows),'label':label,'words':len(text.split()),'explicit_rating':False,'ascii_letter_ratio':1.})
    df=pd.DataFrame(rows).sort_values('date').reset_index(drop=True)
    E=rng.normal(size=(len(df),16)).astype(np.float32);E[:,0]+=df.label.to_numpy()*2;E/=np.linalg.norm(E,axis=1,keepdims=True)
    return df,E
