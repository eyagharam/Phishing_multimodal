"""Fresh URL-only correction after a pre-test audit found root-only benign coverage."""
from pathlib import Path
from collections import Counter
import gc,hashlib,json,shutil,sys,time
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'))
import numpy as np
import pandas as pd
import joblib
import torch
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score
from threadpoolctl import threadpool_limits
from v2_audit_prepare import OUT,PUB,save,sha,norm,lexical
from v2_train_baselines import load_data
from v2_neural import MaskedSequenceCNN,ArrayDataset,url_array,predict,fit

def fit_weighted_url(training,validation,weights):
    folder=OUT/'neural/U1';folder.mkdir(parents=True,exist_ok=True)
    torch.manual_seed(42);np.random.seed(42);model=MaskedSequenceCNN(257)
    if (folder/'complete.json').exists():
        info=json.loads((folder/'complete.json').read_text(encoding='utf8'))
        assert info['source_sha256']==sha(Path(__file__))
        model.load_state_dict(torch.load(folder/'best.pt',weights_only=True));return model,info
    optimizer=torch.optim.AdamW(model.parameters(),lr=.001,weight_decay=.01)
    loss_fn=torch.nn.BCEWithLogitsLoss(reduction='none')
    x=torch.tensor(url_array(training.target_url),dtype=torch.long);y=torch.tensor(training.label_id.to_numpy(),dtype=torch.float32);w=torch.tensor(weights,dtype=torch.float32)
    loader=torch.utils.data.DataLoader(torch.utils.data.TensorDataset(x,y,w),batch_size=128,shuffle=True,num_workers=0)
    validations={k:ArrayDataset(url_array(g.target_url),g.label_id,sequence=True) for k,g in validation.items()}
    start=time.perf_counter();history=[];best=-1.;stale=0;best_epoch=0
    for epoch in range(1,11):
        model.train();total=0.;count=0
        for values,labels,sample_weight in loader:
            optimizer.zero_grad(set_to_none=True);loss=(loss_fn(model(values),labels)*sample_weight).mean();loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),1.);optimizer.step();total+=float(loss.detach())*len(values);count+=len(values)
        aps={key:float(average_precision_score(g.label_id,predict(model,validations[key]))) for key,g in validation.items()}
        score=float(np.mean(list(aps.values())));history.append(dict(epoch=epoch,loss=total/count,selection_AP=score,**{'AP_'+k:v for k,v in aps.items()}))
        pd.DataFrame(history).to_csv(folder/'history.csv',index=False);print('U1_DEEP_WEIGHTED',epoch,aps,flush=True)
        if score>best+1e-5:best=score;best_epoch=epoch;stale=0;torch.save(model.state_dict(),folder/'best.pt')
        else:stale+=1
        if stale>=2:break
    model.load_state_dict(torch.load(folder/'best.pt',weights_only=True));model.eval()
    info=dict(status='TRAINED',model='U1',best_epoch=best_epoch,validation_selection_AP=best,
        training_seconds=time.perf_counter()-start,parameters=sum(p.numel() for p in model.parameters()),
        source_sha256=sha(Path(__file__)),architecture_source_sha256=sha(ROOT/'scripts/v2_neural.py'),checkpoint_sha256=sha(folder/'best.pt'),
        split_sha256=sha(OUT/'internal_manifest.parquet'),train_n=len(training),validation_n={k:len(g) for k,g in validation.items()},
        training_weights='inverse frequency of label x root/deep strata, mean one, train only',v1_weights_loaded=False,test_used=False,seed=42)
    save(folder/'complete.json',info);return model,info

def main():
    threadpool_limits(2);torch.set_num_threads(2)
    assert (OUT/'neural_stage.json').exists() and not (OUT/'final_test_opened.json').exists()
    frame,external,training,validation=load_data();phresh=pd.read_parquet(OUT/'phresh_manifest.parquet')
    training=pd.concat([training,phresh.loc[phresh.split.eq('train_encoder'),['scan_id','target_url','label_id']]],ignore_index=True)
    validation['phresh']=phresh.loc[phresh.split.eq('validation')].copy()
    def root(url):
        p=urlsplit('//'+norm(url));return p.path in ('','/') and not p.query
    roots=training.target_url.map(root).to_numpy();strata=list(zip(training.label_id,roots));counts=Counter(strata)
    weights=np.asarray([len(training)/(len(counts)*counts[key]) for key in strata],np.float32)
    save(PUB/'url_training_balancing.json',dict(rule='Equal total training weight for each label x root/deep stratum; no validation/test weighting',
        counts={str(key):int(value) for key,value in counts.items()},weight_min=float(weights.min()),weight_max=float(weights.max()),
        observations_removed=0,labels_changed=False))
    archive=OUT/'url_root_only_archive';archive.mkdir(exist_ok=True)
    for source,destination in [(OUT/'neural_stage.json',archive/'neural_stage.json'),(PUB/'neural_training.csv',archive/'neural_training.csv')]:
        if source.exists() and not destination.exists():shutil.copy2(source,destination)
    if not (archive/'neural_U1').exists():(OUT/'neural/U1').rename(archive/'neural_U1')
    for name in ['U1_embeddings.npy','U1_probabilities.npy','U1_external_validation.npy','U1_external_calibration.npy']:
        if (OUT/name).exists() and not (archive/name).exists():(OUT/name).rename(archive/name)
    table=pd.read_csv(PUB/'baseline_validation.csv')
    if not (archive/'baseline_validation.csv').exists():table.to_csv(archive/'baseline_validation.csv',index=False)
    keep=~(table.model.str.startswith('U1_')&table.candidate)
    rows=table.loc[keep].to_dict('records')
    names=['U1_char_tfidf_C0p5','U1_char_tfidf_C2p0','U1_lexical_hgb','negative_shuffled_train_labels_enriched']
    for name in names:
        folder=OUT/'baselines'/name
        if folder.exists() and not (archive/name).exists() and not name.startswith('negative_'):folder.rename(archive/name)
        folder.mkdir(parents=True,exist_ok=True)
        if name=='U1_lexical_hgb':
            model=HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=15,l2_regularization=2,random_state=42)
            transform=lambda g:np.asarray([lexical(u) for u in g.target_url],np.float32)
        else:
            c=2. if name.endswith('C2p0') else .5
            model=make_pipeline(TfidfVectorizer(analyzer='char',ngram_range=(3,5),max_features=12000,min_df=2,sublinear_tf=True,dtype=np.float32),
                LogisticRegression(C=c,class_weight=None,solver='liblinear',max_iter=300,random_state=42))
            transform=lambda g:g.target_url.map(norm)
        labels=training.label_id.to_numpy()
        if name.startswith('negative_'):labels=np.random.default_rng(42).permutation(labels)
        options={'sample_weight':weights} if name=='U1_lexical_hgb' else {'logisticregression__sample_weight':weights}
        if name.startswith('negative_'):
            # Recompute weights from shuffled labels, never retain weights encoding the original labels.
            shuffled_counts=Counter(zip(labels,roots))
            shuffled_weights=np.asarray([len(training)/(len(shuffled_counts)*shuffled_counts[key]) for key in zip(labels,roots)],np.float32)
            options={'logisticregression__sample_weight':shuffled_weights}
        start=time.perf_counter();model.fit(transform(training),labels,**options);seconds=time.perf_counter()-start;aps=[]
        for population,g in validation.items():
            p=model.predict_proba(transform(g))[:,1];ap=float(average_precision_score(g.label_id,p));aps.append(ap)
            rows.append(dict(model=name,population=population,n=len(g),AP=ap,prevalence=float(g.label_id.mean()),training_seconds=seconds,
                inference_seconds=None,candidate=not name.startswith('negative_')))
        joblib.dump(model,folder/'model.joblib',compress=3)
        save(folder/'complete.json',dict(status='TRAINED',model=name,seconds=seconds,validation_AP=aps,validation_selection_score=float(np.mean(aps)),
            candidate=not name.startswith('negative_'),deep_enriched=True,train_n=len(training),
            training_ids_sha256=hashlib.sha256('\n'.join(training.scan_id).encode()).hexdigest(),
            source_sha256=sha(Path(__file__)),checkpoint_sha256=sha(folder/'model.joblib'),test_used=False))
        print('URL_ENRICHED',name,aps,flush=True);del model;gc.collect()
    pd.DataFrame(rows).to_csv(PUB/'baseline_validation.csv',index=False)
    model,info=fit_weighted_url(training,validation,weights)
    gc.collect()
    order=json.loads((OUT/'encoded_row_order.json').read_text(encoding='utf8'));frame=frame.set_index('scan_id').loc[order].reset_index()
    data=ArrayDataset(url_array(frame.target_url),frame.label_id,sequence=True)
    embedding=predict(model,data,True);masks=np.load(OUT/'modality_masks.npy');embedding[masks[:,0]==0]=0
    np.save(OUT/'U1_embeddings.npy',embedding);np.save(OUT/'U1_probabilities.npy',predict(model,data))
    for role in ['validation','calibration']:
        g=external.loc[external.split.eq(role)];np.save(OUT/f'U1_external_{role}.npy',predict(model,ArrayDataset(url_array(g.target_url),g.label_id,sequence=True)))
        g=phresh.loc[phresh.split.eq(role)];np.save(OUT/f'U1_phresh_{role}.npy',predict(model,ArrayDataset(url_array(g.target_url),g.label_id,sequence=True)))
    stage=json.loads((OUT/'neural_stage.json').read_text(encoding='utf8'));stage['models']=[info if r['model']=='U1' else r for r in stage['models']]
    stage['url_deep_enrichment']=dict(source_sha256=sha(Path(__file__)),phresh_manifest_sha256=sha(OUT/'phresh_manifest.parquet'),root_only_encoder_archived=True)
    save(OUT/'neural_stage.json',stage);pd.DataFrame(stage['models']).to_csv(PUB/'neural_training.csv',index=False)
    save(OUT/'url_enrichment_stage.json',dict(status='PASS',train_n=len(training),phresh_train_n=int(phresh.split.eq('train_encoder').sum()),
        validation_populations=list(validation),source_sha256=sha(Path(__file__)),test_opened=False,
        other_encoders_changed=False,old_url_weights_archived=True))
    hold=OUT/'final_evaluation_hold.json'
    if hold.exists():hold.rename(OUT/'final_evaluation_hold_resolved.json')
    with (PUB/'EXECUTION_PROGRESS.md').open('a',encoding='utf8') as f:
        f.write('\n| 3 — correction URL enrichie avant test | PASS | Candidats réentraînés avec de vrais chemins bénins profonds ; 3 validations ; anciens poids URL archivés ; autres branches conservées |\n')
    print('URL_DEEP_ENRICHMENT_COMPLETE',flush=True)

if __name__=='__main__':main()
