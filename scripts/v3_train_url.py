"""Fit six light candidates on authorized development only, freeze before new test."""
from pathlib import Path
import sys,json,hashlib,time,gc
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import joblib
from sklearn.pipeline import make_pipeline,FeatureUnion
from sklearn.preprocessing import FunctionTransformer,StandardScaler
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from threadpoolctl import threadpool_limits
from v2_train_baselines import load_data
from v2_audit_prepare import OUT as V2OUT
from v2_metrics import metrics,policies
from src.url_features import canonical_urls,full_urls,host_urls,path_urls,lexical_urls
OUT=ROOT/'artifacts/v3/url_correction';PUB=ROOT/'reports/v3'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False,default=str),encoding='utf8')

def candidate(name):
    balanced='balanced' if name.endswith('balanced') else None
    if name.startswith(('whole_','nowww_')):
        transform=canonical_urls if name.startswith('nowww') else full_urls
        return make_pipeline(FunctionTransformer(transform),TfidfVectorizer(analyzer='char',ngram_range=(3,5),max_features=16000,min_df=2,sublinear_tf=True,dtype=np.float32),
            LogisticRegression(C=1.,class_weight=balanced,solver='liblinear',max_iter=300,random_state=62))
    host_vector=TfidfVectorizer(analyzer='char',ngram_range=(2,5),max_features=7000,min_df=2,sublinear_tf=True,dtype=np.float32) if name=='split_char_balanced' else TfidfVectorizer(analyzer='word',token_pattern=r'(?u)\b\w+\b',max_features=7000,min_df=2,dtype=np.float32)
    features=FeatureUnion([('host',make_pipeline(FunctionTransformer(host_urls),host_vector)),
        ('path',make_pipeline(FunctionTransformer(path_urls),TfidfVectorizer(analyzer='char',ngram_range=(3,5),max_features=7000,min_df=2,sublinear_tf=True,dtype=np.float32))),
        ('lexical',make_pipeline(FunctionTransformer(lexical_urls),StandardScaler()))])
    return make_pipeline(features,LogisticRegression(C=1.,class_weight='balanced',solver='liblinear',max_iter=300,random_state=62))

def main():
    threadpool_limits(2);assert not (OUT/'test_opened.json').exists()
    if (OUT/'frozen.json').exists():raise RuntimeError('Already frozen: evaluate the recorded models without refitting')
    frame,external,training,validation=load_data();oldphresh=pd.read_parquet(V2OUT/'phresh_manifest.parquet');new=pd.read_parquet(OUT/'new_manifest.parquet')
    columns=['scan_id','target_url','label_id']
    training=pd.concat([training[columns],oldphresh.loc[oldphresh.split.eq('train_encoder'),columns],new.loc[new.split.eq('train_encoder'),columns]],ignore_index=True)
    validation['phresh_v2']=oldphresh.loc[oldphresh.split.eq('validation')]
    validation['phresh_new']=new.loc[new.split.eq('validation')]
    calibrations={'UCI':external.loc[external.split.eq('calibration')],
                  'PhreshV2':oldphresh.loc[oldphresh.split.eq('calibration')],
                  'PhreshNew':new.loc[new.split.eq('calibration')]}
    (OUT/'candidates').mkdir(exist_ok=True)
    names=['whole_balanced','whole_natural','nowww_balanced','nowww_natural','split_char_balanced','split_word_balanced'];scores={};records=[]
    for name in names:
        folder=OUT/'candidates'/name;folder.mkdir(exist_ok=True)
        model=candidate(name);start=time.perf_counter();model.fit(training.target_url,training.label_id);seconds=time.perf_counter()-start
        aps=[]
        for population,g in validation.items():
            start=time.perf_counter();p=model.predict_proba(g.target_url)[:,1];elapsed=time.perf_counter()-start
            ap=float(average_precision_score(g.label_id,p));aps.append(ap)
            records.append(dict(model=name,population=population,n=len(g),AP=ap,training_seconds=seconds,inference_seconds=elapsed))
        scores[name]=dict(mean_AP=float(np.mean(aps)),min_AP=float(min(aps)))
        joblib.dump(model,folder/'model.joblib',compress=3)
        save(folder/'complete.json',dict(train_n=len(training),training_seconds=seconds,validation=scores[name],
             source_sha256=sha(Path(__file__)),features_source_sha256=sha(ROOT/'src/url_features.py'),
             training_ids_sha256=hashlib.sha256('\n'.join(training.scan_id).encode()).hexdigest(),test_used=False))
        for population,g in calibrations.items():
            p=model.predict_proba(g.target_url)[:,1]
            np.save(folder/f'calibration_{population}.npy',p)
        pd.DataFrame(records).to_csv(PUB/'candidate_validation.csv',index=False)
        print('CANDIDATE',name,scores[name],flush=True);del model;gc.collect()
    selected=max(names,key=lambda n:(scores[n]['mean_AP'],scores[n]['min_AP'],n));policy={};calrows=[]
    for name in names:
        points={population:policies(g.label_id,np.load(OUT/'candidates'/name/f'calibration_{population}.npy')) for population,g in calibrations.items()}
        threshold=max(p['thresholds']['fpr05'] for p in points.values())
        pooled=policies(np.concatenate([g.label_id for g in calibrations.values()]),np.concatenate([np.load(OUT/'candidates'/name/f'calibration_{population}.npy') for population in calibrations]))
        pooled['thresholds']['fpr05']=threshold
        pooled['thresholds']['recall90']=min(p['thresholds']['recall90'] for p in points.values())
        joint=True
        for population,g in calibrations.items():
            point=metrics(g.label_id,np.load(OUT/'candidates'/name/f'calibration_{population}.npy'),threshold)
            joint &= point['FPR']<=.05 and point['recall']>=.9
            calrows.append(dict(model=name,population=population,**point))
        pooled['joint_target_status']='PASS' if joint else 'NON_ATTAINED';policy[name]=pooled
    pd.DataFrame(calrows).to_csv(PUB/'calibration_operating_points.csv',index=False)
    from datetime import datetime,timezone
    frozen=dict(status='FROZEN',frozen_utc=datetime.now(timezone.utc).isoformat(),selected=selected,
        criterion='Mean AP over four validation populations; minimum AP tie-break',candidate_scores=scores,policies=policy,
        default_policy='fpr05',test_used_for_selection=False,new_manifest_sha256=sha(OUT/'new_manifest.parquet'),
        protocol_sha256=sha(PUB/'PROTOCOL.md'),train_n=len(training),source_sha256=sha(Path(__file__)),features_source_sha256=sha(ROOT/'src/url_features.py'),
        model_hashes={name:sha(OUT/'candidates'/name/'model.joblib') for name in names})
    save(OUT/'frozen.json',frozen);save(PUB/'frozen.json',frozen)
    print('FROZEN',selected,flush=True)

if __name__=='__main__':main()
