"""Post-run checks only: no fitting, threshold selection or label editing."""
from pathlib import Path
import argparse,json,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))

def validate(out):
    from src.v2.modeling import grouped_split
    out=Path(out);full=out.name=='v2'
    work=ROOT/'data/processed'/('full_binome' if full else 'smoke_binome')
    failures=[];checks={}
    def check(name,condition):
        checks[name]=bool(condition)
        if not condition:failures.append(name)
    status=json.loads((out/'status.json').read_text(encoding='utf8'))
    check('all_six_stages_OK',all(status.get(k,{}).get('status')=='OK' for k in ['machine','extract','clip','train','spark','report']))
    df=pd.read_parquet(work/'features.parquet')
    check('expected_row_count',len(df)==(67501 if full else 2000))
    check('scan_ids_unique',df.scan_id.is_unique)
    check('known_dates',df.date.notna().all())
    check('both_classes',set(df.label_id.unique())=={0,1})
    check('registered_domains_have_one_family',df.groupby('registered_domain').group.nunique().le(1).all())
    clip_ids=[]
    for file in sorted((work/'clip').glob('clip_*.npz')):
        with np.load(file) as part:
            ids=part['ids'];clip_ids.extend(ids.tolist())
            check(file.stem+'_dimensions_finite',part['emb'].shape==(len(ids),512) and part['brand'].shape==(len(ids),55) and all(np.isfinite(part[k]).all() for k in ['emb','brand','generic']))
    check('clip_ids_unique',len(clip_ids)==len(set(clip_ids)))
    check('clip_ids_admissible',set(clip_ids)<=set(df.scan_id))
    partitions=[];compositions=[]
    def describe(name,split,seed):
        refined=grouped_split(df,(.5,.5),seed+101,('val','cal'),split=='val')
        split=split.copy();split[split=='val']=refined[split=='val']
        used=split!=''
        check(name+'_family_independence',pd.DataFrame({'group':df.group[used],'role':split[used]}).groupby('group').role.nunique().le(1).all())
        for role in ['train','val','cal','test']:
            part=df.loc[split==role]
            partitions.append(dict(protocol=name,role=role,n=len(part),groups=int(part.group.nunique()),phishing=int(part.label_id.sum()),prevalence_phishing=float(part.label_id.mean()) if len(part) else None,min_utc=str(part.date.min()),max_utc=str(part.date.max())))
            for source,subset in part.groupby('source_name'):
                compositions.append(dict(protocol=name,role=role,source=source,n=len(subset),phishing=int(subset.label_id.sum()),benign=int(subset.label_id.eq(0).sum())))
        return split
    for seed in ([0,1,2] if full else [0]):describe('P1_seed'+str(seed),grouped_split(df,(.7,.15,.15),seed),seed)
    cut=pd.Timestamp('2026-08-01',tz='UTC');before=(df.date<cut).to_numpy();after=(df.date>=cut).to_numpy()
    split=grouped_split(df,(.85,.15),0,('train','val'),before)
    split[after&~df.group.isin(set(df.group[before])).to_numpy()]='test'
    describe('P2_temporel',split,0)
    m=pd.read_csv(out/'metrics_all.csv')
    check('P1_seeds',set(m.loc[m.protocol.eq('P1_groupe'),'seed'])==({0,1,2} if full else {0}))
    check('no_future_Tranco',not m.loc[m.protocol.eq('P2_temporel'),'model'].isin(['URL+POP','FUSION_STACK_POP']).any())
    check('confusion_matrix_sizes',m[['TP','FP','FN','TN']].sum(axis=1).eq(m.n).all())
    for name,numerator,denominator in [('precision',m.TP,m.TP+m.FP),('recall',m.TP,m.TP+m.FN),('FPR',m.FP,m.FP+m.TN),('FNR',m.FN,m.FN+m.TP)]:
        ok=denominator.gt(0);check('recomputed_'+name,np.allclose(m.loc[ok,name],(numerator/denominator)[ok],atol=1e-10,equal_nan=True))
    conf=pd.read_csv(out/'conformal_abstention.csv')
    check('no_unproved_conformal_guarantee',not conf.coverage_guarantee_established.any())
    bench=pd.read_csv(out/'rq3_benchmark.csv')
    check('RQ3_expected_rows',len(bench)==(36 if full else 3))
    check('RQ3_equal_sizes',bench.groupby(['fraction','repeat']).n.nunique().eq(1).all())
    check('RQ3_valid_timings',bench.seconds.gt(0).all() and np.isfinite(bench.throughput).all())
    if full:
        resource_file=out/'rq3_memory_scope.json'
        resource=json.loads(resource_file.read_text(encoding='utf8')) if resource_file.exists() else {}
        check('RQ3_memory_observed',resource.get('status')=='PASS_SAMPLED_MEMORY')
        check('RQ3_memory_matches_experiment',resource.get('experiment_signature')==json.loads((out/'experiment_identity.json').read_text(encoding='utf8'))['signature'])
        if (out/'rq3_memory.csv').exists():
            memory=pd.read_csv(out/'rq3_memory.csv');keys=['engine','fraction','repeat','n']
            check('RQ3_memory_aligned',set(memory[keys].itertuples(index=False,name=None))==set(bench[keys].itertuples(index=False,name=None)))
            check('RQ3_memory_samples_positive',memory.samples.gt(0).all() and memory.observed_peak_RSS_sum_MiB.gt(0).all())
    pd.DataFrame(partitions).to_csv(out/'audited_partition_summary.csv',index=False)
    pd.DataFrame(compositions).to_csv(out/'audited_partition_sources.csv',index=False)
    pd.crosstab(df.source_name,df.label_id).to_csv(out/'audited_source_class_counts.csv')
    sizes=df.groupby('group').size()
    group_profile=dict(groups=len(sizes),min=int(sizes.min()),median=float(sizes.median()),p90=float(sizes.quantile(.9)),p99=float(sizes.quantile(.99)),max=int(sizes.max()),largest_group_fraction=float(sizes.max()/len(df)),private_group_identifiers_exported=False)
    (out/'audited_group_size_profile.json').write_text(json.dumps(group_profile,indent=2),encoding='utf8')
    report=dict(status='PASS_TECHNICAL_CHECKS' if not failures else 'FAIL',checks=checks,failures=failures,n=len(df),clip_rows=len(clip_ids),
        scientific_status='PARTIAL',limitations=['Source and class confounding remains possible','Seeds change partition and model; seed 0 uses three OOF folds, others two','Temporal validation is historical grouped validation, not a rolling window','New independent external validation remains necessary'])
    (out/'completed_validation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if failures:raise RuntimeError('Post-run validation failed: '+', '.join(failures))
    print(json.dumps({k:v for k,v in report.items() if k!='checks'}));return report

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);validate(p.parse_args().out)
