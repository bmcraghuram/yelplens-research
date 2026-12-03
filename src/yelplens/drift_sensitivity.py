"""Season/size/composition controls and restaurant-level representation tests."""
import numpy as np
import pandas as pd
from sklearn.kernel_approximation import RBFSampler
from scipy.spatial.distance import cosine
from .common import ROOT,write_json,digest,profile
from .evaluation import holm
from .drift import linear_mmd2

def run(df,stage,E):
    quarters=pd.to_datetime(df.date).dt.to_period('Q').astype(str).to_numpy();Z=RBFSampler(gamma=.5,n_components=64,random_state=42).fit_transform(E)
    records=[];tests=[];available=sorted(set(quarters))
    with profile(stage+'_drift_season_composition'):
        for target in [q for q in available if q[:4] in ['2020','2021']]:
            reference='2019'+target[4:]
            if reference not in available:continue
            a=np.flatnonzero(quarters==reference);b=np.flatnonzero(quarters==target)
            shared=set(df.iloc[a].business_id)&set(df.iloc[b].business_id)
            controls={'matched_size':(a,b),'persistent_businesses':(np.array([i for i in a if df.iloc[i].business_id in shared]),np.array([i for i in b if df.iloc[i].business_id in shared]))}
            for control,(left,right) in controls.items():
                n=min(200,len(left),len(right))
                if n<20:continue
                select=lambda ids:np.array(sorted(ids,key=lambda i:digest('42|drift-control|'+df.iloc[i].review_id))[:n])
                l=select(left);r=select(right)
                records.append({'reference':reference,'target':target,'control':control,'n_each':n,'centroid_cosine':float(cosine(E[l].mean(0),E[r].mean(0))),'rff_mmd2':linear_mmd2(Z[l],Z[r])})
            # Separate class-composition control; these frequencies are not prevalence estimates.
            aa=[];bb=[]
            for label in range(3):
                left=a[df.iloc[a].label.to_numpy()==label];right=b[df.iloc[b].label.to_numpy()==label];n=min(60,len(left),len(right))
                aa.extend(sorted(left,key=lambda i:digest('42|rating-control|'+df.iloc[i].review_id))[:n]);bb.extend(sorted(right,key=lambda i:digest('42|rating-control|'+df.iloc[i].review_id))[:n])
            if min(len(aa),len(bb))>=30:records.append({'reference':reference,'target':target,'control':'matched_rating_class_sizes','n_each':len(aa),'centroid_cosine':float(cosine(E[aa].mean(0),E[bb].mean(0))),'rff_mmd2':linear_mmd2(Z[aa],Z[bb])})
            differences=[]
            for business in sorted(shared):
                left=a[df.iloc[a].business_id.to_numpy()==business];right=b[df.iloc[b].business_id.to_numpy()==business]
                if min(len(left),len(right))>=2:differences.append(Z[right].mean(0)-Z[left].mean(0))
            if len(differences)>=10:
                D=np.array(differences);observed=float(np.square(D.mean(0)).sum());rng=np.random.default_rng(42);signs=rng.choice([-1,1],size=(1000,len(D)));null=np.square(signs@D/len(D)).sum(1)
                tests.append({'reference':reference,'target':target,'restaurants':len(D),'statistic':observed,'paired_restaurant_signflip_p':float((1+(null>=observed).sum())/1001),'replicates':1000})
    for test,adjusted in zip(tests,holm([t['paired_restaurant_signflip_p'] for t in tests])):test['holm_p']=adjusted
    write_json(ROOT/f'research/results/{stage}/drift_sensitivity.json',{'controls':records,'restaurant_signflip_tests':tests,'assumptions':'Within-restaurant paired feature differences must be sign-exchangeable under the null, and restaurants sufficiently independent. Shared regional/time shocks can violate this; matched season does not establish causality or conditional concept drift. Random-feature map and sampling rules are fixed before final outcomes.','weighting':'Sign-flip statistic weights persistent supported restaurants equally. Main centroid/MMD comparisons weight reviews.','scope':'exploratory sensitivity; no pandemic effect identification'})
