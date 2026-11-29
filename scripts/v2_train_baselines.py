"""Executed light V2 baselines. Selection uses validation only; tests remain unopened."""
from pathlib import Path
import gc,hashlib,json,sys,time
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'))
import numpy as np
import pandas as pd
from scipy.sparse import vstack
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score
from threadpoolctl import threadpool_limits
from v2_audit_prepare import ACTIVE,OUT,PUB,norm,lexical,save,sha

def load_data():
    checks=json.loads((PUB/'encoding_and_split_checks.json').read_text(encoding='utf8'));assert checks['status']=='PASS'
    manifest=pd.read_parquet(OUT/'internal_manifest.parquet');assert sha(OUT/'internal_manifest.parquet')==checks['manifest_sha256']
    frame=pd.read_parquet(OUT/'audit_metadata.parquet').drop(columns=['split','group_id']).merge(manifest,on=['scan_id','label_id'],validate='one_to_one')
    external=pd.read_parquet(OUT/'external_manifest.parquet')
    external=external.loc[external.split.ne('excluded_overlap_or_debug')].copy()
    external['budget_key']=external.scan_id.map(lambda s:hashlib.sha256(('train_budget_42|'+s).encode()).hexdigest())
    training=pd.concat([frame.loc[frame.split.eq('train_encoder'),['scan_id','target_url','label_id']],
                        external.loc[external.split.eq('train_encoder')].sort_values('budget_key').head(32000)[['scan_id','target_url','label_id']]],ignore_index=True)
    validation=dict(internal=frame.loc[frame.split.eq('validation')].copy(),external=external.loc[external.split.eq('validation')].copy())
    return frame,external,training,validation

def main():
    threadpool_limits(2)
    frame,external,training,validation=load_data();rows=[]
    def validation_scores(model,name,transform):
        aps=[];records=[]
        for population,g in validation.items():
            start=time.perf_counter();p=model.predict_proba(transform(g))[:,1];seconds=time.perf_counter()-start
            ap=float(average_precision_score(g.label_id,p));aps.append(ap)
            records.append(dict(model=name,population=population,n=len(g),AP=ap,prevalence=float(g.label_id.mean()),inference_seconds=seconds))
            pd.DataFrame(dict(scan_id=g.scan_id,label_id=g.label_id,probability=p)).to_parquet(OUT/'baselines'/name/f'validation_{population}.parquet',index=False)
        return aps,records
    def fitted(name,model,x,y,transform,candidate=False):
        folder=OUT/'baselines'/name;folder.mkdir(parents=True,exist_ok=True)
        start=time.perf_counter();model.fit(x,y);seconds=time.perf_counter()-start
        aps,records=validation_scores(model,name,transform)
        joblib.dump(model,folder/'model.joblib',compress=3)
        info=dict(status='TRAINED',model=name,seconds=seconds,validation_AP=aps,
                  validation_selection_score=float(np.mean(aps)),candidate=candidate,
                  training_ids_sha256=hashlib.sha256('\n'.join(training.scan_id if name.startswith('U1') else []).encode()).hexdigest(),
                  source_sha256=sha(Path(__file__)),checkpoint_sha256=sha(folder/'model.joblib'),
                  test_used=False)
        save(folder/'complete.json',info);rows.extend([{**r,'training_seconds':seconds,'candidate':candidate} for r in records])
        print(name,'validation AP',aps,'seconds',round(seconds,2),flush=True)
        pd.DataFrame(rows).to_csv(PUB/'baseline_validation.csv',index=False)
        return info
    text=training.target_url.map(norm)
    for c in [.5,2.]:
        name='U1_char_tfidf_C'+str(c).replace('.','p')
        pipe=make_pipeline(TfidfVectorizer(analyzer='char',ngram_range=(3,5),max_features=12000,min_df=2,sublinear_tf=True,dtype=np.float32),
            LogisticRegression(C=c,class_weight='balanced',solver='liblinear',max_iter=300,random_state=42))
        fitted(name,pipe,text,training.label_id,lambda g:g.target_url.map(norm),True)
        del pipe;gc.collect()
    values=np.asarray([lexical(u) for u in training.target_url],np.float32)
    fitted('U1_lexical_hgb',HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=15,l2_regularization=2,random_state=42),
           values,training.label_id,lambda g:np.asarray([lexical(u) for u in g.target_url],np.float32),True)
    fitted('diagnostic_length_only',HistGradientBoostingClassifier(max_iter=60,max_leaf_nodes=7,random_state=42),values[:,:1],training.label_id,
           lambda g:np.asarray([lexical(u)[:1] for u in g.target_url],np.float32))
    for component in ['host','path','query']:
        def transform(g,part=component):
            def value(url):
                p=urlsplit('//'+norm(url));return {'host':p.netloc,'path':p.path,'query':p.query}[part] or '<empty>'
            return g.target_url.map(value)
        pipe=make_pipeline(TfidfVectorizer(analyzer='char',ngram_range=(3,5),max_features=8000,min_df=2,dtype=np.float32),
                           LogisticRegression(C=.5,class_weight='balanced',solver='liblinear',max_iter=200,random_state=42))
        fitted('diagnostic_'+component,pipe,transform(training),training.label_id,transform)
        del pipe;gc.collect()
    shuffled=np.random.default_rng(42).permutation(training.label_id.to_numpy())
    pipe=make_pipeline(TfidfVectorizer(analyzer='char',ngram_range=(3,5),max_features=12000,min_df=2,dtype=np.float32),
                       LogisticRegression(C=.5,class_weight='balanced',solver='liblinear',max_iter=200,random_state=42))
    fitted('negative_shuffled_train_labels',pipe,text,shuffled,lambda g:g.target_url.map(norm))
    del pipe,values;gc.collect()
    # U4 and quality diagnostics: no URL-derived or collection/source/date predictors.
    features=json.loads((ROOT/'models/preprocess.json').read_text(encoding='utf8'))['features']
    internal_training=frame.loc[frame.split.eq('train_encoder')]
    original_validation=validation;validation=dict(internal=original_validation['internal'])
    for name,masked,kind in [('U4_hgb_values',False,'hgb'),('U4_lr_values',False,'lr'),('diagnostic_technical_masks',True,'lr')]:
        def transform(g,mask=masked):
            x=g[features].to_numpy(np.float32);return np.isnan(x).astype(np.float32) if mask else x
        estimator=(HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=15,l2_regularization=2,random_state=42) if kind=='hgb' else
                   make_pipeline(SimpleImputer(strategy='median',keep_empty_features=True),StandardScaler(),LogisticRegression(C=.5,class_weight='balanced',max_iter=300)))
        fitted(name,estimator,transform(internal_training),internal_training.label_id,transform,not masked)
    def availability(g):
        return np.c_[g.html_state.eq('ok'),g.image_state.eq('ok'),g[features].notna().any(axis=1),g.uniform,g.http_status.fillna(-1)].astype(np.float32)
    fitted('diagnostic_capture_quality',HistGradientBoostingClassifier(max_iter=60,max_leaf_nodes=7,random_state=42),
           availability(internal_training),internal_training.label_id,availability)
    save(OUT/'baseline_stage.json',dict(status='PASS',models=len(set(r['model'] for r in rows)),test_opened=False,
        source_sha256=sha(Path(__file__)),split_sha256=sha(OUT/'internal_manifest.parquet'),
        external_manifest_sha256=sha(OUT/'external_manifest.parquet'),external_training_budget=32000))
    (PUB/'UNIMODAL_COMPARISON.md').write_text('# Comparaisons unimodales V2\n\nLes modèles classiques et les diagnostics ont été réellement entraînés. Voir `baseline_validation.csv`. '
        'Les candidats U1 sont sélectionnés par la moyenne des AP interne/externe sur validation. Les diagnostics hôte/chemin/query, longueur et qualité ne sont pas des candidats de sélection. '
        'Aucun score du test externe scellé ni du test historique ne figure dans ce fichier. Les nouvelles branches neuronales suivent séparément.\n',encoding='utf8',newline='\n')
    with (PUB/'EXECUTION_PROGRESS.md').open('a',encoding='utf8') as f:f.write('\n| 3/6 — baselines et diagnostics | PASS | TF-IDF, HGB lexical, hôte/chemin/query, contrôle négatif, U4 valeurs/masques et qualité ; validation seulement |\n')

if __name__=='__main__':main()
