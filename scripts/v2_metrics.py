"""Threshold selection and evaluation with explicit provenance of the selection set."""
import numpy as np
from sklearn.metrics import average_precision_score,roc_auc_score,precision_recall_curve,roc_curve,brier_score_loss

def metrics(y,p,threshold,weight=None):
    y=np.asarray(y);p=np.asarray(p);w=np.ones(len(y)) if weight is None else np.asarray(weight)
    positive=p>=threshold
    tn=float(w[(y==0)&~positive].sum());fp=float(w[(y==0)&positive].sum())
    fn=float(w[(y==1)&~positive].sum());tp=float(w[(y==1)&positive].sum())
    safe=lambda a,b:a/b if b else 0.
    both=bool(w[y==0].sum() and w[y==1].sum())
    return dict(n=len(y),threshold=float(threshold),accuracy=safe(tp+tn,tn+fp+fn+tp),
        balanced_accuracy=(safe(tp,tp+fn)+safe(tn,tn+fp))/2 if both else None,
        precision=safe(tp,tp+fp),recall=safe(tp,tp+fn) if tp+fn else None,F1=safe(2*tp,2*tp+fp+fn),
        AP=float(average_precision_score(y,p,sample_weight=w)) if both else None,
        ROC_AUC=float(roc_auc_score(y,p,sample_weight=w)) if both else None,
        Brier=float(brier_score_loss(y,p,sample_weight=w)),FPR=safe(fp,fp+tn) if fp+tn else None,FNR=safe(fn,fn+tp) if fn+tp else None,
        TN=int(tn),FP=int(fp),FN=int(fn),TP=int(tp))

def policies(y,p):
    y=np.asarray(y);p=np.asarray(p)
    assert set(np.unique(y))=={0,1}
    precision,recall,thresholds=precision_recall_curve(y,p)
    f1=2*precision[:-1]*recall[:-1]/np.maximum(precision[:-1]+recall[:-1],1e-12)
    primary=float(thresholds[np.argmax(f1)])
    negative=np.sort(p[y==0]);candidates=np.r_[0.,np.nextafter(np.unique(negative).astype(float),np.inf)]
    candidates=candidates[candidates<=1]
    fpr=(len(negative)-np.searchsorted(negative,candidates,side='left'))/len(negative)
    eligible=candidates[fpr<=.05];fpr05=float(eligible[0]) if len(eligible) else None
    allowed=thresholds[recall[:-1]>=.9];recall90=float(allowed[-1]) if len(allowed) else None
    f,t,ts=roc_curve(y,p,drop_intermediate=False);valid=np.isfinite(ts)&(ts<=1)
    costs=f*sum(y==0)+(1-t)*sum(y==1);cost=float(ts[valid][np.argmin(costs[valid])])
    endpoint=metrics(y,p,1.);current=metrics(y,p,cost)
    if endpoint['FP']+endpoint['FN']<current['FP']+current['FN']:cost=1.
    result=dict(max_f1=primary,fpr05=fpr05,recall90=recall90,cost_equal=cost)
    point=metrics(y,p,fpr05) if fpr05 is not None else None
    return dict(thresholds=result,joint_target_status='PASS' if point and point['FPR']<=.05 and point['recall']>=.9 else 'NON_ATTAINED',
                selection_population='calibration_only',desired_fpr=.05,desired_recall=.9)
