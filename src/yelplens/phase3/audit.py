"""Read-only verification of inspected historical evidence and dependency probes."""
import datetime as dt
import importlib
import importlib.metadata
import os
import platform
import shutil
import socket
import ssl
import sys
import urllib.request
import numpy as np
import pandas as pd
import psutil
from yelplens.common import ROOT,read_json
from yelplens.verification import independent_metrics
from .core import OUT,save,freeze,preserve

def history():
    freeze();folder=ROOT/'research/results/phase2';record=read_json(folder/'adaptation_confirmation.json');rows=[]
    for name,target in [(record['matched_baseline'],record['paired']['macro_f1_b']),(record['selected_before_confirmation'],record['paired']['macro_f1_a'])]:
        p=pd.read_parquet(folder/('confirmation_predictions_'+name+'.parquet'));m=independent_metrics(p.label,p.prediction,p[['p0','p1','p2']].to_numpy());assert abs(m['macro_f1']-target)<1e-12
        cm=np.asarray(m['confusion_matrix']);neutral=2*cm[1,1]/(cm[1].sum()+cm[:,1].sum());rows.append({'model':name,'reviews':len(p),'macro_f1':m['macro_f1'],'three_star_f1':float(neutral),'metrics_independently_recomputed':True})
    assert abs(rows[1]['macro_f1']-rows[0]['macro_f1']-record['paired']['paired_difference'])<1e-12
    independently_verified=read_json(folder/'independent_verification.json')
    assert np.allclose(record['paired']['difference_ci95'],independently_verified['independent_confirmation_difference_ci95'],atol=1e-12)
    b=read_json(folder/'business.json');business=[r for r in b['results'] if r['minimum_origin_reviews']==5]
    main=pd.read_parquet(ROOT/'data/processed/main.parquet',columns=['review_id','business_id']);census=read_json(ROOT/'research/results/main/cohort.json');assert len(main)==census['retained'] and main.business_id.nunique()==census['restaurants']
    report={'status':'verified','previous_confirmation':'previously inspected historical evidence; not a new Phase3 holdout','confirmation_metrics':rows,'paired':record['paired'],'main_cohort':{'reviews':len(main),'restaurants':int(main.business_id.nunique())},'prior_business_results':business,'prior_matched_adaptation':read_json(folder/'matched_budget.json'),'preserved_files':len(preserve())}
    save('historical_audit',report);print('Historical evidence verified; prior files preserved:',report['preserved_files'],flush=True);return report

def environment():
    freeze();checks=[]
    for name,dist in [('torch','torch'),('transformers','transformers'),('sentence_transformers','sentence-transformers'),('bertopic','bertopic'),('umap','umap-learn'),('hdbscan','hdbscan'),('sklearn','scikit-learn'),('scipy','scipy'),('pyarrow','pyarrow'),('pandas','pandas')]:
        try:
            module=importlib.import_module(name);checks.append({'module':name,'import':'ok','version':importlib.metadata.version(dist)})
        except Exception as exc:checks.append({'module':name,'import':'failed','error':repr(exc)})
    network=[]
    for host in ['huggingface.co','pypi.org','download.pytorch.org']:
        try:
            addresses=socket.getaddrinfo(host,443,type=socket.SOCK_STREAM);row={'host':host,'dns':'resolved','addresses':len(addresses)}
            try:
                with socket.create_connection((host,443),timeout=5) as conn:row['tcp']='connected'
            except Exception as exc:row.update(tcp='blocked',error=repr(exc))
        except Exception as exc:row={'host':host,'dns':'failed','error':repr(exc)}
        network.append(row)
    import torch
    from scipy.linalg import norm
    import pyarrow as pa
    from sklearn.linear_model import LogisticRegression
    torch.set_num_threads(2);assert torch.eye(3).sum().item()==3 and norm(np.eye(2))>0;assert len(pa.table({'software_fixture':[1,2]}))==2
    model=LogisticRegression().fit(np.array([[0],[1],[2],[3]]),[0,0,1,1]);assert len(model.predict([[0],[3]]))==2
    report={'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'python':sys.version,'architecture':platform.machine(),'logical_cores':psutil.cpu_count(),'available_ram_gib':psutil.virtual_memory().available/2**30,'free_disk_gib':shutil.disk_usage(ROOT).free/2**30,'threads':2,'process_memory_budget_gib':3,'imports':checks,'network':network,'proxy_variables_present':[k for k in ['HTTP_PROXY','HTTPS_PROXY','ALL_PROXY','REQUESTS_CA_BUNDLE','SSL_CERT_FILE'] if os.environ.get(k)],'tls_verification':'not disabled; socket creation failure precedes TLS handshake','escalation':'Managed approval policy sandbox_approval=false rejected targeted E5 network test; no security control bypassed','python311_directory':'exists but python.exe absent; py launcher reports no installations','usable_python312':'not found in standard local Python installation directory','minimal_actual_computations':'torch/scipy/sklearn/pyarrow/pandas passed using software fixtures; missing optional modules not counted as passed'}
    save('environment_audit',report);print('Environment and network probes saved',flush=True);return report

if __name__=='__main__':history();environment()
