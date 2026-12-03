"""Prespecified nested learning curves, seed variability and subgroup sensitivity."""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import f1_score
from .common import ROOT,protocol,write_json,digest,profile
from .evaluation import metrics

def run(df,stage,E,predictions):
    p=protocol();train=((df.split=='train')&~df.unseen).to_numpy();test=((df.split=='test')&~df.unseen).to_numpy();y=df.label.to_numpy()
    ordered=sorted(np.flatnonzero(train),key=lambda i:digest('42|nested|'+df.iloc[i].review_id))
    curves=[];seed_rows=[];subgroups=[]
    with profile(stage+'_sensitivity'):
        for n in sorted(set(min(v,len(ordered)) for v in [1000,3000,10000,len(ordered)])):
            ids=ordered[:n]
            vec=TfidfVectorizer(max_features=p['word_max_features'],ngram_range=(1,2),min_df=2,sublinear_tf=True,dtype=np.float32)
            X=vec.fit_transform(df.iloc[ids].text);Xt=vec.transform(df.loc[test,'text'])
            for name,A,B in [('word_logistic',X,Xt),('contextual_logistic',E[ids],E[test])]:
                model=LogisticRegression(C=1.,max_iter=300,random_state=42).fit(A,y[ids]);pred=model.predict(B)
                curves.append({'model':name,'n_training':n,'subset_fingerprint':digest('|'.join(df.iloc[ids].review_id)),'test_n':int(test.sum()),'macro_f1':float(f1_score(y[test],pred,labels=[0,1,2],average='macro',zero_division=0))})
        for seed in p['seeds']:
            for name,model in [('contextual_svm',LinearSVC(C=1.,max_iter=3000,random_state=seed)),('contextual_mlp',MLPClassifier(hidden_layer_sizes=(64,),max_iter=100,alpha=.01,early_stopping=False,random_state=seed))]:
                model.fit(E[train],y[train]);pred=model.predict(E[test]);seed_rows.append({'model':name,'seed':seed,'macro_f1':float(f1_score(y[test],pred,labels=[0,1,2],average='macro',zero_division=0))})
        training_users=set(df.loc[train,'user_hash']);persistent=set(df.loc[train,'business_id'])&set(df.loc[(df.split=='development')&~df.unseen,'business_id'])&set(df.loc[(df.split=='calibration')&~df.unseen,'business_id'])
        specs={'reviewer_not_in_training':~df.user_hash.isin(training_users).to_numpy(),'persistent_restaurant':df.business_id.isin(persistent).to_numpy(),'short_under30_words':(df.words<30).to_numpy(),'long_over150_words':(df.words>150).to_numpy(),'no_explicit_rating':~df.explicit_rating.to_numpy()}
        for city,n in df.loc[test,'city'].value_counts().items():
            if n>=30:specs['city_'+city]=(df.city==city).to_numpy()
        for group,mask in specs.items():
            use=test&mask
            if use.sum()<30:continue
            for name in ['word_logistic','contextual_logistic','fusion_logistic']:
                if name in predictions:subgroups.append({'subgroup':group,'model':name,**metrics(y[use],predictions[name][0][use],predictions[name][1][use])})
        rng=np.random.default_rng(42);indices=[np.flatnonzero(test&(y==k)) for k in range(3)];size=min(map(len,indices))
        balanced=np.concatenate([rng.choice(i,size,replace=False) for i in indices])
        for name in ['word_logistic','contextual_logistic']:
            if name in predictions and len(balanced):subgroups.append({'subgroup':'balanced_test_sensitivity_not_prevalence','model':name,**metrics(y[balanced],predictions[name][0][balanced],predictions[name][1][balanced])})
    write_json(ROOT/f'research/results/{stage}/sensitivity.json',{'learning_curves':curves,'seed_variation':seed_rows,'subgroups':subgroups,'interpretation':'Seeds describe model variability, not independent test samples. Balanced test subset is a controlled sensitivity and not population prevalence. Fixed C=1 for learning/seed controls; hyperparameters are not chosen from these test scores. Persistent business analysis is conditioned on survival/observation.','not_executed':['alternative temporal-boundary refitting','full category-specific inference','training class-weight sensitivity']})
