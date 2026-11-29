"""Word TF-IDF HTML baseline on actual cached visible text, train-only fitting."""
from pathlib import Path
import json,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'))
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import joblib
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from threadpoolctl import threadpool_limits
from v2_audit_prepare import ACTIVE,OUT,PUB,save,sha

def main():
    threadpool_limits(2)
    frame=pd.read_parquet(OUT/'internal_manifest.parquet');roles=frame.set_index('scan_id').split.to_dict();text={}
    for batch in pq.ParquetFile(ROOT/ACTIVE['canonical_cache']).iter_batches(batch_size=128,columns=['scan_id','html_text']):
        d=batch.to_pydict()
        text.update({scan:str(value)[:12000] for scan,value in zip(d['scan_id'],d['html_text']) if roles.get(scan) in ['train_encoder','validation']})
    frame=frame.loc[frame.split.isin(['train_encoder','validation'])].copy();frame['text']=frame.scan_id.map(text).fillna('')
    train=frame.split.eq('train_encoder')&frame.text.str.strip().ne('');validation=frame.split.eq('validation')&frame.text.str.strip().ne('')
    model=make_pipeline(TfidfVectorizer(max_features=12000,ngram_range=(1,2),min_df=2,sublinear_tf=True,dtype=np.float32),
                        LogisticRegression(C=.5,class_weight='balanced',solver='liblinear',max_iter=300,random_state=42))
    start=time.perf_counter();model.fit(frame.loc[train,'text'],frame.loc[train,'label_id']);seconds=time.perf_counter()-start
    p=model.predict_proba(frame.loc[validation,'text'])[:,1]
    folder=OUT/'baselines/U2_word_tfidf';folder.mkdir(parents=True,exist_ok=True);joblib.dump(model,folder/'model.joblib',compress=3)
    info=dict(status='TRAINED',validation_AP=float(average_precision_score(frame.loc[validation,'label_id'],p)),
        training_seconds=seconds,train_n=int(train.sum()),validation_n=int(validation.sum()),max_characters=12000,
        source_sha256=sha(Path(__file__)),checkpoint_sha256=sha(folder/'model.joblib'),test_used=False)
    save(folder/'complete.json',info);save(PUB/'html_baseline.json',info)
    print(json.dumps(info),flush=True)
    with (PUB/'EXECUTION_PROGRESS.md').open('a',encoding='utf8') as f:f.write('\n| 4 — baseline HTML TF-IDF | PASS | Texte réel, vocabulaire train seul, pages d’erreur non réétiquetées |\n')

if __name__=='__main__':main()
