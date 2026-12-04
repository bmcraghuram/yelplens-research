"""Seed-aware paired restaurant bootstrap without independent-seed replication."""
import numpy as np

def f1_from_confusion(cm):
    cm=np.asarray(cm,dtype=float);diagonal=np.diagonal(cm,axis1=-2,axis2=-1);denominator=cm.sum(-1)+cm.sum(-2)
    return np.divide(2*diagonal,denominator,out=np.zeros_like(diagonal),where=denominator>0)

def seed_paired_interval(y,a,b,groups,reps=1000,seed=42):
    """Average paired F1 differences across fixed seeds within each cluster draw."""
    y=np.asarray(y);a=np.asarray(a);b=np.asarray(b)
    if a.ndim==1:a=a[None,:]
    if b.ndim==1:b=b[None,:]
    if a.shape!=b.shape or a.shape[1]!=len(y):raise ValueError('Unmatched seeded predictions')
    unique,ix=np.unique(groups,return_inverse=True);blocks=np.zeros((len(unique),2,a.shape[0],3,3),dtype=np.int64)
    for kind,pred in enumerate([a,b]):
        for s in range(a.shape[0]):np.add.at(blocks,(ix,kind,s,y,pred[s]),1)
    point=f1_from_confusion(blocks.sum(0));differences=(point[0]-point[1]).mean(0);rng=np.random.default_rng(seed);draws=[]
    for _ in range(reps):
        cm=blocks[rng.integers(0,len(unique),len(unique))].sum(0);f1=f1_from_confusion(cm);draws.append((f1[0]-f1[1]).mean(0))
    draws=np.asarray(draws);macro=draws.mean(1);effect=float(differences.mean());p=(int((abs(macro-effect)>=abs(effect)).sum())+1)/(reps+1)
    class_p=[(int((abs(draws[:,k]-differences[k])>=abs(differences[k])).sum())+1)/(reps+1) for k in range(3)]
    return {'restaurants':len(unique),'fixed_seeds':a.shape[0],'replicates':reps,'mean_macro_f1_difference':effect,'macro_difference_ci95':np.quantile(macro,[.025,.975]).tolist(),'mean_class_f1_difference':differences.tolist(),'class_difference_ci95':np.quantile(draws,[.025,.975],axis=0).T.tolist(),'seed_macro_differences':(point[0].mean(1)-point[1].mean(1)).tolist(),'centered_bootstrap_p':p,'class_centered_bootstrap_p':class_p,'interpretation':'Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews.'}
