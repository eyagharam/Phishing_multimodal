"""Fixed, inexpensive chronological comparison of three real modalities, two seeds."""
from pathlib import Path
import gc,json,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'))
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score
from threadpoolctl import threadpool_limits
from v2_audit_prepare import ACTIVE,OUT,PUB,norm,save,sha
from v2_metrics import metrics,policies

def main():
    threadpool_limits(2)
    status=json.loads((PUB/'temporal_v2_status.json').read_text(encoding='utf8'))
    metadata=pd.read_parquet(OUT/'audit_metadata.parquet');features=json.loads((ROOT/'models/preprocess.json').read_text(encoding='utf8'))['features']
    selections={c['calendar']:pd.read_parquet(OUT/f"temporal_calendar_{c['calendar']}.parquet") for c in status['calendars'] if c['status']=='POTENTIALLY_FEASIBLE'}
    if not selections:
        save(PUB/'temporal_light_execution.json',dict(status='NOT_FEASIBLE',models_trained=False,reason='No predeclared window retains both classes in every required role after verified-family purge'))
        save(OUT/'temporal_light_execution.json',json.loads((PUB/'temporal_light_execution.json').read_text(encoding='utf8')))
        print('TEMPORAL_NOT_FEASIBLE',flush=True);return
    wanted=set().union(*(set(g.scan_id) for g in selections.values()));texts={}
    for batch in pq.ParquetFile(ROOT/ACTIVE['canonical_cache']).iter_batches(batch_size=128,columns=['scan_id','html_text']):
        d=batch.to_pydict()
        texts.update({scan:str(text)[:12000] for scan,text in zip(d['scan_id'],d['html_text']) if scan in wanted})
    records=[]
    for calendar,selected in selections.items():
        data=metadata.drop(columns=['group_id','split']).merge(selected[['scan_id','group_id','split']],on='scan_id',validate='one_to_one')
        data['text']=data.scan_id.map(texts).fillna('')
        train=data.split.eq('train_encoder').to_numpy();val=data.split.eq('validation').to_numpy();cal=data.split.eq('calibration').to_numpy();future=data.split.eq('future_test').to_numpy()
        mask=np.c_[data.target_url.fillna('').ne(''),data.text.str.strip().ne(''),data[features].notna().any(axis=1)].astype(float)
        common=future&(mask.sum(axis=1)==3);assert data.loc[common,'label_id'].nunique()==2
        for seed in [42,43]:
            predictions=[];seconds=[]
            specs=[('URL',make_pipeline(TfidfVectorizer(analyzer='char',ngram_range=(3,5),max_features=12000,min_df=2,dtype=np.float32),LogisticRegression(C=.5,solver='liblinear',class_weight='balanced',max_iter=200,random_state=seed)),data.target_url.map(norm)),
                   ('HTML',make_pipeline(TfidfVectorizer(max_features=8000,min_df=2,dtype=np.float32),LogisticRegression(C=.5,solver='liblinear',class_weight='balanced',max_iter=200,random_state=seed)),data.text),
                   ('TECH',HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=15,l2_regularization=2,random_state=seed),data[features])]
            for j,(name,model,x) in enumerate(specs):
                available=mask[:,j].astype(bool);fit_rows=train&available
                start=time.perf_counter();model.fit(x.loc[fit_rows],data.loc[fit_rows,'label_id']);seconds.append(time.perf_counter()-start)
                p=model.predict_proba(x)[:,1];predictions.append(p)
                policy=policies(data.loc[cal,'label_id'],p[cal])
                for pname,threshold in policy['thresholds'].items():
                    if threshold is None:continue
                    records.append(dict(calendar=calendar,seed=seed,model=name,policy=pname,scope='three-modality-common-future',
                        coverage=float(common.sum()/future.sum()),training_seconds=seconds[-1],**metrics(data.loc[common,'label_id'],p[common],threshold)))
                del model;gc.collect()
            p=np.column_stack(predictions);late=(p*mask).sum(axis=1)/np.maximum(mask.sum(axis=1),1)
            policy=policies(data.loc[cal,'label_id'],late[cal])
            for pname,threshold in policy['thresholds'].items():
                if threshold is not None:records.append(dict(calendar=calendar,seed=seed,model='FUSION_URL_HTML_TECH',policy=pname,scope='three-modality-common-future',
                    coverage=float(common.sum()/future.sum()),training_seconds=sum(seconds),**metrics(data.loc[common,'label_id'],late[common],threshold)))
            print('TEMPORAL',calendar,seed,'completed, common future',int(common.sum()),flush=True)
            pd.DataFrame(records).to_csv(PUB/'temporal_three_modalities.csv',index=False)
    save(PUB/'temporal_light_execution.json',dict(status='PASS_EXECUTION_PARTIAL_RQ2',calendars=list(selections),seeds=[42,43],
        modalities=['URL','HTML','TECH'],screenshots=False,deep_fusion=False,test_chosen_by_scores=False,
        source_sha256=sha(Path(__file__)),weights_and_vocabularies_fit_on_historical_train_only=True,
        limitations=['Two overlapping short historical windows, not independent replications','Native created timestamps need producer clarification','No four-encoder neural temporal evaluation','Quasi-duplicate families not exhaustively audited']))
    save(OUT/'temporal_light_execution.json',json.loads((PUB/'temporal_light_execution.json').read_text(encoding='utf8')))
    with (PUB/'EXECUTION_PROGRESS.md').open('a',encoding='utf8') as f:f.write('\n| 10 — exécution temporelle légère | PARTIAL | 3 modalités réelles, 2 calendriers prédéfinis, 2 graines ; ne valide pas les quatre CNN ni M2 temporel |\n')

if __name__=='__main__':main()
