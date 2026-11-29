"""Open the newly reserved URL test only with frozen models and thresholds."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib,gc,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT))
import pandas as pd
import numpy as np
import joblib
from threadpoolctl import threadpool_limits
from v2_metrics import metrics
from src.url_features import full_urls,parts
OUT=ROOT/'artifacts/v3/url_correction';PUB=ROOT/'reports/v3'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False,default=str),encoding='utf8')

def main():
    threadpool_limits(2)
    frozen=json.loads((OUT/'frozen.json').read_text(encoding='utf8'))
    assert frozen['new_manifest_sha256']==sha(OUT/'new_manifest.parquet')
    assert frozen['features_source_sha256']==sha(ROOT/'src/url_features.py')
    for name,expected in frozen['model_hashes'].items():assert sha(OUT/'candidates'/name/'model.joblib')==expected
    if (OUT/'evaluation.json').exists():print('ALREADY_EVALUATED_NO_RESELECTION');return
    marker=OUT/'test_opened.json'
    if marker.exists():
        assert json.loads(marker.read_text())['frozen_sha256']==sha(OUT/'frozen.json')
        print('RESUME_FIXED_CHECKPOINTS_AND_THRESHOLDS',flush=True)
    else:save(marker,dict(opened_utc=datetime.now(timezone.utc).isoformat(),frozen_sha256=sha(OUT/'frozen.json'),selected=frozen['selected'],selection_completed_before_opening=True))
    manifest=pd.read_parquet(OUT/'new_manifest.parquet');test=manifest.loc[manifest.split.eq('test_sealed')].copy()
    predictions={};rows=[]
    for name in frozen['model_hashes']:
        model=joblib.load(OUT/'candidates'/name/'model.joblib');start=time.perf_counter()
        p=model.predict_proba(test.target_url)[:,1];seconds=time.perf_counter()-start;predictions[name]=p
        for policy,threshold in frozen['policies'][name]['thresholds'].items():
            rows.append(dict(model=name,policy=policy,selected_on_validation=name==frozen['selected'],inference_seconds=seconds,**metrics(test.label_id,p,threshold)))
        del model;gc.collect()
    old=joblib.load(ROOT/'models/v2/url_selected.joblib');oldfreeze=json.loads((ROOT/'models/v2/frozen_v2.json').read_text(encoding='utf8'))
    oldname=oldfreeze['selected_standalone_url'];threshold=oldfreeze['external_url_policies'][oldname]['thresholds']['fpr05']
    predictions['URL_V2_REFERENCE']=old.predict_proba(full_urls(test.target_url))[:,1]
    rows.append(dict(model='URL_V2_REFERENCE',policy='fpr05_frozen_v2',selected_on_validation=False,**metrics(test.label_id,predictions['URL_V2_REFERENCE'],threshold)))
    pd.DataFrame(rows).to_csv(PUB/'new_test_metrics.csv',index=False)
    predictions=pd.DataFrame(dict(scan_id=test.scan_id,label_id=test.label_id,group=test.component,**predictions));predictions.to_parquet(OUT/'new_test_predictions.parquet',index=False)
    chosen=frozen['selected'];rng=np.random.default_rng(6262);groups,inverse=np.unique(test.component,return_inverse=True)
    intervals={chosen:[],'URL_V2_REFERENCE':[]};differences=[]
    for _ in range(500):
        counts=np.bincount(rng.integers(0,len(groups),len(groups)),minlength=len(groups));weight=counts[inverse]
        for name in intervals:
            cutoff=threshold if name=='URL_V2_REFERENCE' else frozen['policies'][name]['thresholds']['fpr05']
            row=metrics(test.label_id,predictions[name],cutoff,weight);intervals[name].append([row['AP'],row['recall'],row['FPR']])
        differences.append(intervals[chosen][-1][0]-intervals['URL_V2_REFERENCE'][-1][0])
    records=[]
    for name,values in intervals.items():
        for j,key in enumerate(['AP','recall','FPR']):
            low,high=np.quantile(np.array(values)[:,j],[.025,.975]);records.append(dict(model=name,metric=key,low=low,high=high,replicates=500))
    pd.DataFrame(records).to_csv(PUB/'group_bootstrap.csv',index=False)
    save(PUB/'paired_difference.json',dict(AP_selected_minus_v2_CI95=np.quantile(differences,[.025,.975]).tolist(),replicates=500,conditional_on_checkpoints=True))
    model=joblib.load(OUT/'candidates'/chosen/'model.joblib');cutoff=frozen['policies'][chosen]['thresholds']['fpr05']
    # Known cases are inspected only after the predeclared selection and independent test.
    probes=['https://www.facebook.com/','https://www.google.com/','https://www.wikipedia.org/','https://github.com/']
    p=model.predict_proba(probes)[:,1]
    pd.DataFrame([dict(url=u,model=chosen,score=float(score),threshold=cutoff,predicted_class=int(score>=cutoff),scope='known debugging case, not fresh test') for u,score in zip(probes,p)]).to_csv(PUB/'known_debug_cases.csv',index=False)
    test['root_url']=test.target_url.map(lambda u:parts(u).path in ('','/') and not parts(u).query)
    strata=[]
    for root,g in test.groupby('root_url'):
        idx=test.index.get_indexer(g.index)
        strata.append(dict(root_url=bool(root),**metrics(g.label_id,predictions[chosen].to_numpy()[idx],cutoff)))
    pd.DataFrame(strata).to_csv(PUB/'root_deep_error_strata.csv',index=False)
    error=test.copy();error['score']=predictions[chosen].to_numpy();error['prediction']=(error.score>=cutoff).astype(int)
    error['priority']=np.abs(error.score-cutoff);review=error.loc[error.prediction.ne(error.label_id)].sort_values('priority',ascending=False)
    review['review_status']='unreviewed';review['proposed_label']=None;review['independent_evidence']=None
    review.to_parquet(OUT/'manual_label_review_queue.parquet',index=False)
    save(OUT/'evaluation.json',dict(status='PASS_EXECUTION',scientific_status='PARTIAL',selected=chosen,test_n=len(test),groups=len(groups),
        source_sha256=sha(Path(__file__)),model_selected_using_new_test=False,labels_changed=False,review_rows=len(review)))
    print(pd.DataFrame(rows).loc[lambda d:(d.model.eq(chosen)&d.policy.eq('fpr05'))|d.model.eq('URL_V2_REFERENCE')].to_string(index=False),flush=True)
    print(pd.read_csv(PUB/'known_debug_cases.csv').to_string(index=False),flush=True)

if __name__=='__main__':main()
