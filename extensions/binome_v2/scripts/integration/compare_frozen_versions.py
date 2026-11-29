"""Diagnostic paired comparison on the intersection of frozen held-out populations."""
from pathlib import Path
import argparse,json,os,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd

def main():
    from src.v2.modeling import grouped_split,prepare,meta_matrix,metrics
    from src.v2.inference import V2Engine
    from sklearn.metrics import average_precision_score
    parser=argparse.ArgumentParser();parser.add_argument('--primary-root',required=True);args=parser.parse_args()
    primary=Path(args.primary_root);out=ROOT/'resultats_a_renvoyer/v2';work=ROOT/'data/processed/full_binome'
    os.environ['PHISHARK_V2_BUNDLE']=str(out/'models/phishark_v2_bundle.joblib')
    features=pd.read_parquet(work/'features.parquet');split=grouped_split(features,(.7,.15,.15),0)
    experiment=json.loads((primary/'reports/v2/active_experiment.json').read_text(encoding='utf8'));localroot=primary/experiment['root']
    local=pd.read_parquet(localroot/'internal_v2_predictions.parquet')
    local_test_role='test_historical_diagnostic'
    if local_test_role not in set(local.split):raise RuntimeError('Expected frozen local diagnostic test role is missing')
    development_ids=set(local.loc[local.split.ne(local_test_role),'scan_id'])
    development_groups=set(features.loc[features.scan_id.isin(development_ids),'group'])
    order=json.loads((localroot/'encoded_row_order.json').read_text(encoding='utf8'))
    masks=np.load(localroot/'modality_masks.npy');complete=set(np.asarray(order)[masks.astype(bool).all(axis=1)])
    local=local.loc[local.split.eq(local_test_role)&local.scan_id.isin(complete)].set_index('scan_id')
    frozen=json.loads((localroot/'frozen_v2.json').read_text(encoding='utf8'))
    candidates=(split=='test')&features.scan_id.isin(local.index)
    excluded_for_families=int((candidates&features.group.isin(development_groups)).sum())
    features=features.loc[candidates&~features.group.isin(development_groups)].reset_index(drop=True)
    wanted=set(features.scan_id);parts=[]
    for file in sorted((work/'clip').glob('clip_*.npz')):
        with np.load(file) as part:
            keep=np.array([s in wanted for s in part['ids']])
            if keep.any():parts.append({k:part[k][keep].copy() for k in ['ids','emb','brand','generic']})
    if not parts:raise RuntimeError('No shared image-available held-out population')
    clip={k:np.concatenate([p[k] for p in parts]) for k in parts[0]}
    clip['emb']=clip['emb'].astype(np.float32);clip['brand']=clip['brand'].astype(np.float32)
    frame,emb,_=prepare(features,clip)
    common=frame[['avail__url','avail__html','avail__tech','avail__clip']].gt(0).all(axis=1)&frame.doc.str.len().gt(0)
    frame=frame.loc[common].reset_index(drop=True);emb=emb[common]
    local=local.loc[frame.scan_id];y=frame.label.to_numpy()
    if not np.array_equal(y,local.label_id.to_numpy()):raise RuntimeError('Paired labels do not agree')
    if len(set(y))!=2:raise RuntimeError('Paired cohort requires both classes')
    engine=V2Engine(use_clip=False);b=engine.bundle;scores={}
    for name,key in [('URL','url'),('HTML','html'),('TECH','tech')]:
        scores[name]=b[key].predict_proba(frame[b['columns'][name]].to_numpy(np.float32))[:,1]
    scores['IMAGE']=b['image'].predict_proba(emb)[:,1]
    head,names=b['stack_notext'];scores['FUSION_STACK_NOTEXT']=head.predict_proba(meta_matrix(frame,np.arange(len(frame)),scores,names))[:,1]
    rows=[];published={}
    for name,values in scores.items():
        key='PARTNER_'+name;published[key]=values;rows.append(dict(version='PARTNER',model=name,**metrics(y,values,b['thresholds'][name])))
    for name in ['U1','U2','U3','U4','M1','M2']:
        key='LOCAL_'+name;values=local[name].to_numpy();published[key]=values
        rows.append(dict(version='LOCAL_NEURAL_V2',model=name,**metrics(y,values,frozen['internal_policies'][name]['thresholds']['max_f1'])))
    pd.DataFrame(rows).to_csv(out/'paired_versions_metrics.csv',index=False)
    # Partner groups contain the preserved local verified families; resample these larger units.
    groups=frame.group.to_numpy();unique=np.unique(groups);members=[np.flatnonzero(groups==g) for g in unique]
    rng=np.random.default_rng(42);diff={m:[] for m in ['LOCAL_M1','LOCAL_M2']};ref=published['PARTNER_FUSION_STACK_NOTEXT']
    for _ in range(500):
        indices=np.concatenate([members[i] for i in rng.integers(0,len(members),len(members))])
        if len(set(y[indices]))<2:continue
        ap=average_precision_score(y[indices],ref[indices])
        for m in diff:diff[m].append(ap-average_precision_score(y[indices],published[m][indices]))
    contrasts=[dict(reference='PARTNER_FUSION_STACK_NOTEXT',compared=m,AP_difference=average_precision_score(y,ref)-average_precision_score(y,published[m]),lower95=float(np.quantile(d,.025)),upper95=float(np.quantile(d,.975)),replicates=len(d),groups=len(unique)) for m,d in diff.items()]
    pd.DataFrame(contrasts).to_csv(out/'paired_versions_bootstrap.csv',index=False)
    proof=dict(status='PASS_PAIRED_DIAGNOSTIC',n=len(frame),phishing=int(y.sum()),groups=len(unique),thresholds_changed=False,training_performed=False,
        labels_agree=True,selection_from_paired_test=False,
        strict_groups_outside_local_development=True,excluded_paired_rows_for_stronger_family_overlap=excluded_for_families,
        local_test_role=local_test_role,
        limitations=['Intersection is a new conditional diagnostic population, not an external benchmark','Training size, representations, split policy and fold counts differ; this does not isolate architecture causally','V1 has documented historical family leakage and is retained separately, without a superiority claim','Intervals are conditional on fitted checkpoints, not repeated neural training'])
    (out/'paired_versions_provenance.json').write_text(json.dumps(proof,indent=2),encoding='utf8');print(json.dumps(proof))
if __name__=='__main__':main()
