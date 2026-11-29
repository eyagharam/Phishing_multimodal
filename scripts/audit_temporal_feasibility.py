"""Composition-only audit of chronological windows; no models or thresholds are fitted."""
from pathlib import Path
from datetime import datetime,timezone
import ast,json,sys,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'))
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROLES=['train_encoder','train_fusion','validation','calibration','test']

def main():
    output=ROOT/'artifacts/soutenance_readiness'/('temporal_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    output.mkdir(parents=True)
    source=json.loads((ROOT/'artifacts/provenance/executed_full_code.json').read_text(encoding='utf8'))
    env={}
    for cell in source['cells']:
        if cell['cell_type']!='code':continue
        for node in ast.parse(''.join(cell['source'])).body:
            if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='IDENTITY_KEYS' for t in node.targets):
                env['IDENTITY_KEYS']=ast.literal_eval(node.value)
            if isinstance(node,ast.FunctionDef) and node.name=='connected_groups':
                exec(compile(ast.Module(body=[node],type_ignores=[]),'frozen_grouping','exec'),env)
    cache=ROOT/'data/processed/aea0809c7521684e3b49/canonical.parquet'
    available=pq.ParquetFile(cache).schema_arrow.names
    columns=['scan_id','label_id','scan_created_at','primary_eligible',*[key for key in env['IDENTITY_KEYS'] if key in available]]
    frame=pd.read_parquet(cache,columns=list(dict.fromkeys(columns)))
    frame=frame.loc[frame.primary_eligible].copy();frame['group_id']=env['connected_groups'](frame)
    dates=pd.to_datetime(frame.scan_created_at,format='mixed',utc=True)
    original=json.loads((ROOT/'artifacts/published/temporal_feasibility.json').read_text(encoding='utf8'))
    candidates=[('original_quantiles',pd.to_datetime(original['boundaries_utc'],utc=True),None)]
    # Calendar windows are predeclared here, before any model performance is observed.
    # They are an exploratory feasibility study, not a newly independent final test.
    for offset in range(5):
        base=pd.Timestamp('2026-06-01',tz='UTC')+pd.Timedelta(days=offset)
        candidates.append((f'calendar_{offset+1}',pd.DatetimeIndex([base+pd.Timedelta(days=3*k) for k in range(4)]),base+pd.Timedelta(days=12)))
    records=[];summaries=[]
    for name,edges,end in candidates:
        selected=frame.loc[dates<end].copy() if end is not None else frame.copy()
        d=pd.to_datetime(selected.scan_created_at,format='mixed',utc=True)
        code=np.searchsorted(edges.asi8,d.array.asi8,side='right')
        selected['split']=[ROLES[int(k)] for k in code]
        crosses=selected.groupby('group_id').split.nunique().gt(1)
        purged=int(selected.group_id.map(crosses).sum())
        kept=selected.loc[~selected.group_id.map(crosses)].copy()
        both=True;practical=True
        for role in ROLES:
            part=kept.loc[kept.split.eq(role)];counts=part.label_id.value_counts()
            n0=int(counts.get(0,0));n1=int(counts.get(1,0))
            both &= min(n0,n1)>0;practical &= min(n0,n1)>=50
            records.append(dict(protocol=name,split=role,benign=n0,phishing=n1,n=n0+n1,min_utc=part.scan_created_at.min() if len(part) else '',max_utc=part.scan_created_at.max() if len(part) else ''))
        assert kept.groupby('group_id').split.nunique().max()==1
        private=output/(name+'_manifest.csv');kept[['scan_id','label_id','group_id','split']].to_csv(private,index=False)
        summaries.append(dict(protocol=name,status='POTENTIALLY_FEASIBLE' if practical else ('SPARSE' if both else 'NOT_FEASIBLE'),both_classes_in_all_roles=bool(both),at_least_50_per_class_role=bool(practical),raw_observations=len(selected),purged=purged,retained=len(kept),boundaries=[str(v) for v in edges],end_exclusive=str(end) if end is not None else None,manifest_sha256=hashlib.sha256(private.read_bytes()).hexdigest()))
    original_counts={r['split']:{'0':r['benign'],'1':r['phishing']} for r in records if r['protocol']=='original_quantiles'}
    for role,expected in original['counts'].items():
        for label in ['0','1']:assert original_counts[role][label]==expected.get(label,0),(role,label)
    assert summaries[0]['purged']==original['purged']
    pd.DataFrame(records).to_csv(output/'class_counts.csv',index=False)
    (output/'summary.json').write_text(json.dumps(dict(status='PASS',original_reproduced=True,models_fitted=False,thresholds_selected=False,labels_modified=False,scope='Exploratory feasibility only; no new independent evaluation',protocols=summaries),indent=2),encoding='utf8')
    print(json.dumps(dict(output=output.relative_to(ROOT).as_posix(),original_reproduced=True,protocols=[dict(protocol=p['protocol'],status=p['status'],retained=p['retained']) for p in summaries])))

if __name__=='__main__':main()
