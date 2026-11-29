"""Post-freeze diagnostics, matched controls, quality strata and measured inference cost."""
from pathlib import Path
import gc,json,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'))
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import joblib
import torch
from threadpoolctl import threadpool_limits
from v2_audit_prepare import ACTIVE,OUT,PUB,norm,save
from v2_neural import MaskedSequenceCNN,CompactImageCNN,DenseEncoder,url_array
from v2_metrics import metrics

def main():
    threadpool_limits(2);torch.set_num_threads(2)
    assert (OUT/'evaluation_stage.json').exists() and (OUT/'frozen_v2.json').exists()
    frame=pd.read_parquet(OUT/'audit_metadata.parquet');manifest=pd.read_parquet(OUT/'internal_manifest.parquet')
    frame=frame.drop(columns=['split','group_id']).merge(manifest,on=['scan_id','label_id'],validate='one_to_one')
    order=json.loads((OUT/'encoded_row_order.json').read_text(encoding='utf8'));frame=frame.set_index('scan_id').loc[order].reset_index()
    prediction=pd.read_parquet(OUT/'internal_v2_predictions.parquet').set_index('scan_id').loc[order].reset_index()
    original=pd.read_parquet(ROOT/'data/splits/77162f55317be0844ec3/manifest.parquet');old_test=set(original.loc[original.split.eq('test'),'scan_id'])
    selected=frame.scan_id.isin(old_test).to_numpy();freeze=json.loads((OUT/'frozen_v2.json').read_text(encoding='utf8'))
    features=json.loads((ROOT/'models/preprocess.json').read_text(encoding='utf8'))['features']
    # Descriptive error breakdowns do not select features or thresholds.
    frame['period']=pd.to_datetime(frame.scan_created_at,format='mixed',utc=True).dt.strftime('%Y-%m')
    frame['http_group']=np.where(frame.http_status.eq(404),'404',np.where(frame.http_status.isna(),'unavailable',np.where(frame.http_status.between(200,299),'2xx','other_status')))
    frame['technical_missing_count']=frame[features].isna().sum(axis=1)
    strata=[]
    for name in ['U1','U2','U3','U4','M1','M2']:
        threshold=freeze['internal_policies'][name]['thresholds']['max_f1']
        for field in ['provider','period','source_name','http_group','html_state','html_truncated','image_state','uniform','technical_missing_count']:
            for value,g in frame.loc[selected].groupby(field,dropna=False):
                idx=g.index.to_numpy();strata.append(dict(model=name,stratum=field,value=str(value),**metrics(g.label_id,prediction.iloc[idx][name],threshold)))
    pd.DataFrame(strata).to_csv(PUB/'historical_error_strata.csv',index=False)
    # Contrasting controlled arms: identical model family and default 0.5 threshold.
    controls=json.loads((PUB/'controlled_url_design.json').read_text(encoding='utf8'));control_rows=[]
    for control in controls:
        model=joblib.load(OUT/'baselines'/control['model']/'model.joblib')
        p=model.predict_proba(frame.loc[selected,'target_url'].map(norm))[:,1]
        control_rows.append(dict(model=control['model'],training_n=control['n'],historical_training_n=control['historical_n'],external_training_n=control['external_n'],
                                 **metrics(frame.loc[selected,'label_id'],p,.5)))
        del model;gc.collect()
    pd.DataFrame(control_rows).to_csv(PUB/'controlled_url_diagnostic_metrics.csv',index=False)
    # HTML and U4 classical alternatives are evaluated on the same original held-out population.
    wanted=set(frame.loc[selected,'scan_id']);texts={}
    for batch in pq.ParquetFile(ROOT/ACTIVE['canonical_cache']).iter_batches(batch_size=128,columns=['scan_id','html_text']):
        d=batch.to_pydict();texts.update({s:str(t)[:12000] for s,t in zip(d['scan_id'],d['html_text']) if s in wanted})
    alternatives=[]
    for name in ['U4_hgb_values','U4_lr_values','diagnostic_technical_masks','U2_word_tfidf']:
        model=joblib.load(OUT/'baselines'/name/'model.joblib')
        if name=='U2_word_tfidf':x=frame.loc[selected,'scan_id'].map(texts).fillna('')
        else:
            x=frame.loc[selected,features].to_numpy(np.float32)
            if name=='diagnostic_technical_masks':x=np.isnan(x).astype(np.float32)
        p=model.predict_proba(x)[:,1]
        alternatives.append(dict(model=name,scope='diagnostic fixed threshold 0.5; not used for selection',**metrics(frame.loc[selected,'label_id'],p,.5)))
        del model;gc.collect()
    values_p=np.load(OUT/'U4_values_mlp_probabilities.npy')
    alternatives.append(dict(model='U4_values_mlp',scope='diagnostic fixed threshold 0.5; not used for selection',**metrics(frame.loc[selected,'label_id'],values_p[selected],.5)))
    semantic_p=np.load(OUT/'U4_semantic_values_mlp_probabilities.npy')
    alternatives.append(dict(model='U4_semantic_values_mlp',scope='diagnostic fixed threshold 0.5; not used for selection',**metrics(frame.loc[selected,'label_id'],semantic_p[selected],.5)))
    pd.DataFrame(alternatives).to_csv(PUB/'unimodal_alternative_diagnostics.csv',index=False)
    external=pd.concat([pd.read_parquet(OUT/'external_final_predictions.parquet').assign(dataset='UCI967'),
                        pd.read_parquet(OUT/'phresh_final_predictions.parquet').assign(dataset='PhreshPhish')],ignore_index=True)
    intervals=[];paired=[]
    for dataset,external_part in external.groupby('dataset',sort=True):
        part_intervals,part_difference=external_bootstrap(external_part,freeze)
        intervals.extend([dict(dataset=dataset,**row) for row in part_intervals])
        paired.append(dict(dataset=dataset,**part_difference))
    pd.DataFrame(intervals).to_csv(PUB/'external_group_bootstrap.csv',index=False)
    save(PUB/'external_paired_difference.json',paired)
    measure_cost(frame,prediction,selected,masks_path=OUT/'modality_masks.npy',freeze=freeze)
    save(OUT/'postfreeze_diagnostics.json',dict(status='PASS_EXECUTION',test_used_for_model_or_threshold_selection=False))
    print('POSTFREEZE_DIAGNOSTICS_COMPLETED',flush=True)


def external_bootstrap(external,freeze):
    unique,inverse=np.unique(external['group'].to_numpy(),return_inverse=True)
    rng=np.random.default_rng(9342);values={name:[] for name in freeze['external_url_policies']};values['U1_V1']=[]
    selected_name=freeze['selected_standalone_url'];differences=[]
    for _ in range(500):
        counts=np.bincount(rng.integers(0,len(unique),len(unique)),minlength=len(unique));weight=counts[inverse]
        for name in values:
            threshold=freeze['v1_reference_threshold'] if name=='U1_V1' else freeze['external_url_policies'][name]['thresholds']['fpr05']
            if threshold is None:continue
            result=metrics(external.label_id,external[name],threshold,weight)
            values[name].append([result['AP'],result['recall'],result['FPR']])
        differences.append(values[selected_name][-1][0]-values['U1_V1'][-1][0])
    intervals=[]
    for name,array in values.items():
        if not array:continue
        for j,key in enumerate(['AP','recall','FPR']):
            lo,hi=np.quantile(np.asarray(array)[:,j],[.025,.975]);intervals.append(dict(model=name,metric=key,low=lo,high=hi,replicates=500,scope='external domains, conditional on checkpoints'))
    return intervals,dict(AP_selected_v2_minus_v1_CI95=np.quantile(differences,[.025,.975]).tolist(),replicates=500)


def measure_cost(frame,prediction,selected,masks_path,freeze):
    # Warm inference timings on 64 real, complete held-out scans, not fabricated inputs.
    features=json.loads((ROOT/'models/preprocess.json').read_text(encoding='utf8'))['features']
    masks=np.load(masks_path);sample=np.flatnonzero(selected&(masks.sum(axis=1)==4))[:64]
    assert len(sample)>0
    data=frame.iloc[sample];raw=data[features].to_numpy(np.float32);missing=~np.isfinite(raw)
    tech=json.loads((OUT/'technical_preprocess.json').read_text(encoding='utf8'))
    values=(np.where(missing,tech['median'],raw)-tech['mean'])/np.asarray(tech['scale'])
    x4=np.c_[values,missing].astype(np.float32)
    images=np.stack([np.load(ROOT/path) for path in data.image_relpath]).astype(np.float32)/255
    inputs=[torch.tensor(url_array(data.target_url),dtype=torch.long),torch.tensor(np.load(OUT/'html_encoded.npy',mmap_mode='r')[sample].astype(np.int64)),
            torch.tensor(images),torch.tensor(x4)]
    costs=[];encoder_cost={}
    for i,name in enumerate(['U1','U2','U3','U4']):
        if name in ['U1','U2']:model=MaskedSequenceCNN(257 if name=='U1' else len(json.loads((OUT/'html_vocab.json').read_text(encoding='utf8')))+2)
        elif name=='U3':model=CompactImageCNN()
        else:model=DenseEncoder(42)
        model.load_state_dict(torch.load(OUT/'neural'/name/'best.pt',weights_only=True));model.eval();times=[]
        with torch.inference_mode():
            model(inputs[i])
            for _ in range(5):
                start=time.perf_counter();model(inputs[i]);times.append(time.perf_counter()-start)
        info=json.loads((OUT/'neural'/name/'complete.json').read_text(encoding='utf8'))
        row=dict(model=name,parameters=info['parameters'],checkpoint_bytes=(OUT/'neural'/name/'best.pt').stat().st_size,
            encoder_training_seconds=info['training_seconds'],head_training_seconds=0.,
            warm_batch_size=len(sample),median_ms_per_scan=1000*np.median(times)/len(sample),min_batch_seconds=min(times),max_batch_seconds=max(times),repetitions=5)
        costs.append(row);encoder_cost[name]=row;del model
    embedding=np.concatenate([np.load(OUT/f'U{i}_embeddings.npy')[sample] for i in range(1,5)]+[masks[sample]],axis=1).astype(np.float32)
    scaler=joblib.load(OUT/'fusion/scaler.joblib');x=torch.tensor(scaler.transform(embedding),dtype=torch.float32)
    model=DenseEncoder(132);model.load_state_dict(torch.load(OUT/'neural/M2/best.pt',weights_only=True));model.eval()
    with torch.inference_mode():
        model(x);times=[]
        for _ in range(5):
            start=time.perf_counter();model(x);times.append(time.perf_counter()-start)
    info=json.loads((OUT/'neural/M2/complete.json').read_text(encoding='utf8'))
    base_time=sum(r['encoder_training_seconds'] for r in encoder_cost.values());base_bytes=sum(r['checkpoint_bytes'] for r in encoder_cost.values());base_params=sum(r['parameters'] for r in encoder_cost.values())
    costs.append(dict(model='M2',parameters=base_params+info['parameters'],checkpoint_bytes=base_bytes+(OUT/'neural/M2/best.pt').stat().st_size,
        encoder_training_seconds=base_time,head_training_seconds=info['training_seconds'],warm_batch_size=len(sample),
        median_ms_per_scan=sum(r['median_ms_per_scan'] for r in encoder_cost.values())+1000*np.median(times)/len(sample),
        min_batch_seconds=min(times),max_batch_seconds=max(times),repetitions=5))
    for name in ['M1',*[h['name'] for h in freeze['heads']],*['LATE_'+'_'.join(str(i+1) for i in h['choice']) for h in freeze['heads']]]:
        head=next((h for h in freeze['heads'] if h['name']==name),None)
        choice=[0,1,2,3] if name=='M1' else (head['choice'] if head else [int(i)-1 for i in name.split('_')[1:]])
        prerequisites=[encoder_cost['U'+str(i+1)] for i in choice];times=[]
        p=prediction.iloc[sample][['U'+str(i+1) for i in choice]].to_numpy()
        learned=joblib.load(OUT/'fusion'/f'{name}.joblib') if head else None
        for _ in range(5):
            start=time.perf_counter()
            if head:learned.predict_proba(embedding[:,head['columns']])
            else:p.mean(axis=1)
            times.append(time.perf_counter()-start)
        head_parameters=int(learned[-1].coef_.size+learned[-1].intercept_.size) if learned is not None else 0
        costs.append(dict(model=name,parameters=sum(r['parameters'] for r in prerequisites)+head_parameters,
            checkpoint_bytes=sum(r['checkpoint_bytes'] for r in prerequisites)+((OUT/'fusion'/f'{name}.joblib').stat().st_size if head else 0),
            encoder_training_seconds=sum(r['encoder_training_seconds'] for r in prerequisites),head_training_seconds=head['seconds'] if head else 0.,
            warm_batch_size=len(sample),median_ms_per_scan=sum(r['median_ms_per_scan'] for r in prerequisites)+1000*np.median(times)/len(sample),
            min_batch_seconds=min(times),max_batch_seconds=max(times),repetitions=5))
    pd.DataFrame(costs).to_csv(PUB/'model_compute_cost.csv',index=False)
    save(PUB/'compute_scope.json',dict(status='MEASURED',models=len(costs),warm_repetitions=5,
        data='64 real complete original-test captures',neural_model_time='Forward math only, excludes archive reading and service overhead',
        fusion_total_latency='Sum of measured prerequisite encoder times and measured head time; not end-to-end API latency',
        training_time='Includes validation/checkpoint costs; light tasks may overlap during the campaign',
        shared_encoders='Counted once per required model dependency, not retrained for each ablation'))

if __name__=='__main__':main()
