"""Rebuild V2 fusion, freeze choices, then open the independent URL test once."""
from pathlib import Path
from datetime import datetime,timezone
from itertools import combinations
import gc,hashlib,json,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import joblib
import torch
from scipy.optimize import minimize
from scipy.special import logit
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score,log_loss,brier_score_loss
from threadpoolctl import threadpool_limits
from v2_audit_prepare import ACTIVE,OUT,PUB,save,sha,norm,lexical
from v2_train_baselines import load_data
from v2_neural import DenseEncoder,MaskedSequenceCNN,ArrayDataset,url_array,predict,fit
from v2_metrics import metrics,policies

def baseline_predict(name,frame):
    model=joblib.load(OUT/'baselines'/name/'model.joblib')
    x=np.asarray([lexical(u) for u in frame.target_url],np.float32) if name=='U1_lexical_hgb' else frame.target_url.map(norm)
    p=model.predict_proba(x)[:,1];del model;return p

def main():
    threadpool_limits(2);torch.set_num_threads(2)
    assert json.loads((OUT/'neural_stage.json').read_text(encoding='utf8'))['status']=='PASS'
    assert not (OUT/'final_evaluation_hold.json').exists(),'Final evaluation held while external composition audit is being resolved'
    identity_checks=json.loads((PUB/'external_identity_checks.json').read_text(encoding='utf8'))
    assert identity_checks['status']=='PASS' and identity_checks['external_manifest_sha256']==sha(OUT/'external_manifest.parquet')
    assert not (OUT/'final_test_opened.json').exists(), 'Test already opened: inspect recorded results; do not silently reselect'
    frame,external,_,_=load_data();order=json.loads((OUT/'encoded_row_order.json').read_text(encoding='utf8'))
    frame=frame.set_index('scan_id').loc[order].reset_index();y=frame.label_id.to_numpy()
    masks=np.load(OUT/'modality_masks.npy');embeddings=np.concatenate([np.load(OUT/f'U{i}_embeddings.npy') for i in range(1,5)]+[masks],axis=1)
    probabilities=np.column_stack([np.load(OUT/f'U{i}_probabilities.npy') for i in range(1,5)])
    tr=np.flatnonzero(frame.split.eq('train_fusion'));va=np.flatnonzero(frame.split.eq('validation'));ca=np.flatnonzero(frame.split.eq('calibration'))
    scaler=StandardScaler().fit(embeddings[tr]);scaled=scaler.transform(embeddings).astype(np.float32)
    (OUT/'fusion').mkdir(exist_ok=True);joblib.dump(scaler,OUT/'fusion/scaler.joblib')
    m2,m2info=fit('M2',lambda:DenseEncoder(132),ArrayDataset(scaled,y,tr),dict(internal=ArrayDataset(scaled,y,va)))
    scores={f'U{i}':probabilities[:,i-1] for i in range(1,5)}
    scores['M1']=(probabilities*masks).sum(axis=1)/np.maximum(masks.sum(axis=1),1)
    scores['M2']=predict(m2,ArrayDataset(scaled,y));del m2;gc.collect()
    heads=[]
    for size in [2,3,4]:
        for choice in combinations(range(4),size):
            tag='_'.join(str(i+1) for i in choice);valid=masks[:,choice].sum(axis=1)>0
            scores['LATE_'+tag]=(probabilities[:,choice]*masks[:,choice]).sum(axis=1)/np.maximum(masks[:,choice].sum(axis=1),1)
            columns=[j for i in choice for j in range(i*32,(i+1)*32)]+[128+i for i in choice]
            data=embeddings[:,columns];head=make_pipeline(StandardScaler(),LogisticRegression(C=1.,class_weight='balanced',max_iter=300,random_state=42))
            start=time.perf_counter();head.fit(data[tr][valid[tr]],y[tr][valid[tr]])
            name='LINEAR_'+tag;scores[name]=head.predict_proba(data)[:,1];joblib.dump(head,OUT/'fusion'/f'{name}.joblib',compress=3)
            heads.append(dict(name=name,choice=choice,seconds=time.perf_counter()-start,columns=columns));del head
    def weighted(w):return (probabilities*masks*w).sum(axis=1)/np.maximum((masks*w).sum(axis=1),1e-8)
    objective=lambda w:log_loss(y[tr],np.clip(weighted(w)[tr],1e-7,1-1e-7))+.01*np.sum((w-.25)**2)
    optimized=minimize(objective,np.full(4,.25),method='SLSQP',bounds=[(.01,1)]*4,
                       constraints=[dict(type='eq',fun=lambda w:w.sum()-1)],options=dict(maxiter=150,ftol=1e-8))
    assert optimized.success
    scores['WEIGHTED_LATE']=weighted(optimized.x)
    save(OUT/'fusion/weighted.json',dict(weights=optimized.x.tolist(),fit_split='train_fusion',success=True))
    policy={name:policies(y[ca],p[ca]) for name,p in scores.items()}
    # Standalone URL candidate selection is distinct from the fixed CNN branch used in fusion.
    base=pd.read_csv(PUB/'baseline_validation.csv');candidates={}
    for name,g in base.loc[base.candidate&base.model.str.startswith('U1_')].groupby('model'):
        candidates[name]=float(g.AP.mean())
    u1_info=json.loads((OUT/'neural/U1/complete.json').read_text(encoding='utf8'))
    candidates['U1_CNN_V2']=u1_info['validation_selection_AP']
    minima={name:float(g.AP.min()) for name,g in base.loc[base.candidate&base.model.str.startswith('U1_')].groupby('model')}
    history=pd.read_csv(OUT/'neural/U1/history.csv');best_row=history.loc[history.epoch.eq(u1_info['best_epoch'])].iloc[0]
    minima['U1_CNN_V2']=min(float(best_row[k]) for k in history.columns if k.startswith('AP_'))
    selected=max(candidates,key=lambda n:(candidates[n],minima[n],n))
    ext_cal=external.loc[external.split.eq('calibration')].copy()
    cnn=MaskedSequenceCNN(257);cnn.load_state_dict(torch.load(OUT/'neural/U1/best.pt',weights_only=True));cnn.eval()
    ext_p={name:baseline_predict(name,ext_cal) for name in candidates if name!='U1_CNN_V2'}
    ext_p['U1_CNN_V2']=np.load(OUT/'U1_external_calibration.npy')
    phresh=pd.read_parquet(OUT/'phresh_manifest.parquet');phresh_cal=phresh.loc[phresh.split.eq('calibration')]
    phresh_cal_p={name:baseline_predict(name,phresh_cal) for name in candidates if name!='U1_CNN_V2'}
    phresh_cal_p['U1_CNN_V2']=np.load(OUT/'U1_phresh_calibration.npy')
    ext_policy={};calibration_details={}
    for name,p in ext_p.items():
        uci_policy=policies(ext_cal.label_id,p);deep_policy=policies(phresh_cal.label_id,phresh_cal_p[name])
        pooled=policies(np.r_[ext_cal.label_id,phresh_cal.label_id],np.r_[p,phresh_cal_p[name]])
        limits=[uci_policy['thresholds']['fpr05'],deep_policy['thresholds']['fpr05']]
        pooled['thresholds']['fpr05']=max(limits) if all(t is not None for t in limits) else None
        limits=[uci_policy['thresholds']['recall90'],deep_policy['thresholds']['recall90']]
        pooled['thresholds']['recall90']=min(limits) if all(t is not None for t in limits) else None
        threshold=pooled['thresholds']['fpr05']
        points=[metrics(ext_cal.label_id,p,threshold),metrics(phresh_cal.label_id,phresh_cal_p[name],threshold)] if threshold is not None else []
        pooled['joint_target_status']='PASS' if points and all(r['FPR']<=.05 and r['recall']>=.9 for r in points) else 'NON_ATTAINED'
        pooled['calibration_populations']=['UCI967','PhreshPhish'];ext_policy[name]=pooled
        calibration_details[name]=dict(UCI967=uci_policy,PhreshPhish=deep_policy,common_fpr05_points=points)
    save(PUB/'external_calibration_by_population.json',calibration_details)
    # A fixed group split of calibration allows a diagnostic Platt fit without reusing its labels for assessment.
    platt_data=pd.concat([ext_cal,phresh_cal],ignore_index=True);platt_scores=np.r_[ext_p[selected],phresh_cal_p[selected]]
    bucket=platt_data.registered_site.map(lambda s:int(hashlib.sha256(('platt|'+s).encode()).hexdigest()[:8],16)%2).to_numpy()
    fit_cal=bucket==0;hold_cal=~fit_cal
    platt=LogisticRegression(C=1.,max_iter=200).fit(logit(np.clip(platt_scores[fit_cal],1e-6,1-1e-6)).reshape(-1,1),platt_data.label_id.to_numpy()[fit_cal])
    calibrated=platt.predict_proba(logit(np.clip(platt_scores[hold_cal],1e-6,1-1e-6)).reshape(-1,1))[:,1]
    calibration_diagnostic=dict(candidate=selected,fit_n=int(fit_cal.sum()),assessment_n=int(hold_cal.sum()),
        Brier_raw=float(brier_score_loss(platt_data.label_id.to_numpy()[hold_cal],platt_scores[hold_cal])),
        Brier_platt=float(brier_score_loss(platt_data.label_id.to_numpy()[hold_cal],calibrated)),
        deployed=False,scope='Group-separated split of external calibration; diagnostic only')
    joblib.dump(platt,OUT/'fusion/platt_diagnostic.joblib');save(PUB/'probability_calibration.json',calibration_diagnostic)
    freeze=dict(status='FROZEN',frozen_utc=datetime.now(timezone.utc).isoformat(),experiment=ACTIVE['experiment_id'],source_sha256=sha(Path(__file__)),
        split_sha256=sha(OUT/'internal_manifest.parquet'),external_sha256=sha(OUT/'external_manifest.parquet'),
        phresh_manifest_sha256=sha(OUT/'phresh_manifest.parquet'),url_enrichment_source_sha256=sha(ROOT/'scripts/v2_train_url_enriched.py'),
        verified_near_pairs_sha256=sha(OUT/'verified_near_pairs.csv'),html_vocabulary_sha256=sha(OUT/'html_vocab.json'),
        technical_preprocess_sha256=sha(OUT/'technical_preprocess.json'),row_order_sha256=sha(OUT/'encoded_row_order.json'),
        normalization_code_sha256=sha(ROOT/'scripts/v2_audit_prepare.py'),
        selected_standalone_url=selected,selection_criterion='Mean of internal, UCI and Phresh validation AP; min AP tie-break',
        candidate_validation_scores=candidates,candidate_validation_minima=minima,main_models=28,additional_models=['WEIGHTED_LATE'],
        internal_policies=policy,external_url_policies=ext_policy,external_default_policy='fpr05',
        heads=heads,m2=m2info,model_hashes={p.relative_to(OUT).as_posix():sha(p) for sub in ['neural','baselines','fusion'] for p in (OUT/sub).rglob('*') if p.is_file()},
        final_test_used_for_selection=False,v1_reference_threshold=json.loads((ROOT/'models/frozen.json').read_text(encoding='utf8'))['policies']['U1']['primary'])
    save(OUT/'frozen_v2.json',freeze);save(PUB/'frozen_v2.json',freeze)
    # No test result was used above. Commit the frozen identity before opening test predictions.
    save(OUT/'final_test_opened.json',dict(opened_utc=datetime.now(timezone.utc).isoformat(),frozen_sha256=sha(OUT/'frozen_v2.json'),experiment=ACTIVE['experiment_id'],
        prospective=False,source='UCI967 and PhreshPhish domain-disjoint held-out URL corpora',second_open_allowed=False))
    final=external.loc[external.split.eq('external_test_sealed')].copy()
    ext_scores={name:baseline_predict(name,final) for name in candidates if name!='U1_CNN_V2'}
    ext_scores['U1_CNN_V2']=predict(cnn,ArrayDataset(url_array(final.target_url),final.label_id,sequence=True))
    # V1 reference uses its own unchanged preprocessing and checkpoint, never V2 encodings.
    from src.app_inference import InferenceEngine
    old=InferenceEngine();v1dataset=old.namespace['ModalDataset'](final,old.preprocessing,old.settings,'U1')
    ext_scores['U1_V1'],_=old.namespace['inference'](old._model('U1'),v1dataset,128)
    ext_policy['U1_V1']=dict(thresholds=dict(historical_primary=old.frozen['policies']['U1']['primary']),joint_target_status='NOT_RESELECTED')
    external_rows=[]
    for name,p in ext_scores.items():
        for pname,threshold in ext_policy[name]['thresholds'].items():
            if threshold is not None:external_rows.append(dict(dataset='UCI967',model=name,policy=pname,selected_on_validation=name==selected,
                **metrics(final.label_id,p,threshold)))
    pd.DataFrame({'scan_id':final.scan_id,'label_id':final.label_id,'group':final.registered_site,**ext_scores}).to_parquet(OUT/'external_final_predictions.parquet',index=False)
    deep_final=phresh.loc[phresh.split.eq('external_test_sealed')]
    deep_scores={name:baseline_predict(name,deep_final) for name in candidates if name!='U1_CNN_V2'}
    deep_scores['U1_CNN_V2']=predict(cnn,ArrayDataset(url_array(deep_final.target_url),deep_final.label_id,sequence=True))
    old_dataset=old.namespace['ModalDataset'](deep_final,old.preprocessing,old.settings,'U1')
    deep_scores['U1_V1'],_=old.namespace['inference'](old._model('U1'),old_dataset,128)
    for name,p in deep_scores.items():
        for pname,threshold in ext_policy[name]['thresholds'].items():
            if threshold is not None:external_rows.append(dict(dataset='PhreshPhish',model=name,policy=pname,selected_on_validation=name==selected,
                **metrics(deep_final.label_id,p,threshold)))
    pd.DataFrame(external_rows).to_csv(PUB/'external_final_metrics.csv',index=False)
    pd.DataFrame({'scan_id':deep_final.scan_id,'label_id':deep_final.label_id,'group':deep_final.registered_site,**deep_scores}).to_parquet(OUT/'phresh_final_predictions.parquet',index=False)
    common=(masks.sum(axis=1)==4)&frame.split.eq('test_historical_diagnostic').to_numpy()
    old_manifest=pd.read_parquet(ROOT/'data/splits/77162f55317be0844ec3/manifest.parquet')
    original_test=set(old_manifest.loc[old_manifest.split.eq('test'),'scan_id']);common&=frame.scan_id.isin(original_test).to_numpy()
    rows=[]
    for name,p in scores.items():
        for pname,threshold in policy[name]['thresholds'].items():
            if threshold is None:continue
            rows.append(dict(model=name,policy=pname,population='original_historical_test_common',coverage=float(common.sum()/len(original_test)),
                **metrics(y[common],p[common],threshold)))
    pd.DataFrame(rows).to_csv(PUB/'multimodal_historical_metrics.csv',index=False)
    # Coverage and abstentions are also reported outside the complete-case cohort.
    original_population=frame.scan_id.isin(original_test).to_numpy();available_rows=[]
    for name,p in scores.items():
        if name in ['U1','U2','U3','U4']:available=masks[:,int(name[1])-1].astype(bool)
        elif name.startswith(('LATE_','LINEAR_')):
            chosen=[int(value)-1 for value in name.split('_')[1:]];available=masks[:,chosen].sum(axis=1)>0
        else:available=masks.sum(axis=1)>0
        eligible=original_population&available;abstain=original_population&~available
        point=metrics(y[eligible],p[eligible],policy[name]['thresholds']['max_f1'])
        available_rows.append(dict(model=name,total_population=int(original_population.sum()),coverage=float(eligible.sum()/original_population.sum()),
            abstentions=int(abstain.sum()),abstained_phishing=int((abstain&(y==1)).sum()),
            global_phishing_detected_rate=point['TP']/int((original_population&(y==1)).sum()),**point))
    pd.DataFrame(available_rows).to_csv(PUB/'available_historical_metrics.csv',index=False)
    pd.DataFrame({'scan_id':frame.scan_id,'label_id':y,'split':frame.split,'group_id':frame.group_id,**scores}).to_parquet(OUT/'internal_v2_predictions.parquet',index=False)
    # V1 comparison is matched exactly to this original-test common population.
    old_chunks=pd.read_csv(ROOT/'artifacts/runs/full_experiment/grouped/77162f55317be0844ec3/predictions.csv',chunksize=50000)
    ledger=pd.concat([g.loc[g.split.eq('test')&g.scan_id.isin(set(frame.loc[common,'scan_id']))] for g in old_chunks])
    comparison=[]
    for name,g in ledger.groupby('model'):
        comparison.append(dict(version='V1',model=name,**metrics(g.label_id,g.probability,old.frozen['policies'][name]['primary'])))
    for row in rows:
        if row['model'] in ['U1','U2','U3','U4','M1','M2'] and row['policy']=='max_f1':comparison.append(dict(version='V2',**{k:v for k,v in row.items() if k not in ['policy','population','coverage']}))
    pd.DataFrame(comparison).to_csv(PUB/'v1_v2_matched.csv',index=False)
    # Conditional uncertainty: bootstrap entire independent groups, never individual correlated scans.
    indices=np.flatnonzero(common);groups=frame.loc[common,'group_id'].to_numpy();unique,inverse=np.unique(groups,return_inverse=True)
    rng=np.random.default_rng(2342);boot={name:[] for name in scores};differences=[]
    for _ in range(500):
        counts=np.bincount(rng.integers(0,len(unique),len(unique)),minlength=len(unique));weight=counts[inverse]
        for name,p in scores.items():
            th=policy[name]['thresholds']['max_f1'];r=metrics(y[common],p[common],th,weight)
            boot[name].append([r['AP'],r['recall'],r['FPR']])
        differences.append(boot['M2'][-1][0]-boot['M1'][-1][0])
    intervals=[]
    for name,values in boot.items():
        for j,key in enumerate(['AP','recall','FPR']):
            lo,hi=np.quantile(np.asarray(values)[:,j],[.025,.975]);intervals.append(dict(model=name,metric=key,low=lo,high=hi,replicates=500,scope='grouped, conditional on checkpoints'))
    pd.DataFrame(intervals).to_csv(PUB/'group_bootstrap_intervals.csv',index=False)
    save(PUB/'paired_fusion_difference.json',dict(AP_M2_minus_M1_CI95=np.quantile(differences,[.025,.975]).tolist(),replicates=500))
    probes=[]
    for url in ['https://www.facebook.com/','https://www.google.com/','https://www.wikipedia.org/','https://github.com/']:
        row=pd.DataFrame([dict(target_url=url)])
        p=float(predict(cnn,ArrayDataset(url_array([url]),[0],sequence=True))[0]) if selected=='U1_CNN_V2' else float(baseline_predict(selected,row)[0])
        threshold=ext_policy[selected]['thresholds']['fpr05'];probes.append(dict(url=url,model=selected,score=p,threshold=threshold,predicted_class=int(p>=threshold),scope='known debugging case; not final benchmark'))
    pd.DataFrame(probes).to_csv(PUB/'known_debug_cases.csv',index=False)
    save(OUT/'evaluation_stage.json',dict(status='PASS_EXECUTION',main_models=28,additional_models=1,external_url_test_n=len(final),phresh_url_test_n=len(deep_final),
        historical_common_n=int(common.sum()),selected_url=selected,external_multimodal='BLOCKED_DATA',
        global_scientific_validation='PARTIAL',seed_repetitions=1,bootstrap_repetitions=500))
    with (PUB/'EXECUTION_PROGRESS.md').open('a',encoding='utf8') as f:
        f.write('\n| 7/8/9 — fusion, gel et évaluation | PASS exécution / PARTIAL validation globale | 28 configurations + moyenne pondérée ; test externe URL ouvert après gel ; aucune capture externe fabriquée |\n')
    print('EVALUATION_COMPLETED',json.dumps(json.loads((OUT/'evaluation_stage.json').read_text())),flush=True)

if __name__=='__main__':main()
