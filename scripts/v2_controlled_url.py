"""Two fixed TF-IDF controls: equal training size and architecture, no test scoring."""
from pathlib import Path
import hashlib,json,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'))
import numpy as np
import pandas as pd
import joblib
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
from v2_audit_prepare import OUT,PUB,norm,save,sha

def main():
    threadpool_limits(2)
    metadata=pd.read_parquet(OUT/'audit_metadata.parquet',columns=['scan_id','target_url','label_id','split'])
    v2=pd.read_parquet(OUT/'internal_manifest.parquet')
    a=metadata.loc[metadata.split.eq('train_encoder')].copy()
    b=metadata.drop(columns='split').merge(v2,on=['scan_id','label_id'],validate='one_to_one');b=b.loc[b.split.eq('train_encoder')].copy()
    n=min(len(a),len(b));results=[]
    external=pd.read_parquet(OUT/'external_manifest.parquet');external=external.loc[external.split.eq('train_encoder')].copy()
    for g in [a,b,external]:
        g['budget_key']=g.scan_id.map(lambda s:hashlib.sha256(('controlled_size_42|'+s).encode()).hexdigest())
    a=a.sort_values('budget_key');b=b.sort_values('budget_key');external=external.sort_values('budget_key')
    mixed_small=pd.concat([b.head(n//2),external.head(n-n//2)],ignore_index=True)
    per_source=min(len(b),len(external));mixed_large=pd.concat([b.head(per_source),external.head(per_source)],ignore_index=True)
    arms=[('CONTROL_V1_SPLIT',a.head(n)),('CONTROL_V2_SPLIT',b.head(n)),
          ('CONTROL_V2_MIXED_MATCHED_N',mixed_small),('CONTROL_V2_MIXED_LARGE',mixed_large)]
    for name,g in arms:
        g['budget_key']=g.scan_id.map(lambda s:hashlib.sha256(('controlled_size_42|'+s).encode()).hexdigest())
        g=g.sort_values('budget_key')
        model=make_pipeline(TfidfVectorizer(analyzer='char',ngram_range=(3,5),max_features=12000,min_df=2,sublinear_tf=True,dtype=np.float32),
                            LogisticRegression(C=.5,class_weight='balanced',solver='liblinear',max_iter=300,random_state=42))
        start=time.perf_counter();model.fit(g.target_url.map(norm),g.label_id);elapsed=time.perf_counter()-start
        folder=OUT/'baselines'/name;folder.mkdir(parents=True,exist_ok=True);joblib.dump(model,folder/'model.joblib',compress=3)
        info=dict(model=name,n=len(g),phishing=int(g.label_id.sum()),training_seconds=elapsed,source_sha256=sha(Path(__file__)),
                  training_ids_sha256=hashlib.sha256('\n'.join(g.scan_id).encode()).hexdigest(),test_opened=False,
                  architecture='identical character TF-IDF 12k + LR C0.5',external_training='MIXED' in name,
                  historical_n=int((~g.scan_id.str.startswith('uci967_')).sum()),external_n=int(g.scan_id.str.startswith('uci967_').sum()))
        save(folder/'complete.json',info);results.append(info)
    save(PUB/'controlled_url_design.json',results)
    save(OUT/'controlled_url_design.json',results)
    print('CONTROLLED_URL_TRAINED',n,flush=True)

if __name__=='__main__':main()
