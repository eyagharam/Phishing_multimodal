"""Reassess predeclared calendars under the stronger V2 identity closure."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'))
import pandas as pd
import numpy as np
from v2_audit_prepare import ACTIVE,OUT,PUB,save

def main():
    metadata=pd.read_parquet(OUT/'audit_metadata.parquet',columns=['scan_id','label_id','scan_created_at'])
    manifest=pd.read_parquet(OUT/'internal_manifest.parquet')
    frame=metadata.merge(manifest[['scan_id','group_id']],on='scan_id',validate='one_to_one')
    time=pd.to_datetime(frame.scan_created_at,format='mixed',utc=True)
    roles=['train_encoder','train_fusion','validation','calibration','future_test'];records=[];summaries=[]
    for offset in [1,4]:
        base=pd.Timestamp('2026-06-01',tz='UTC')+pd.Timedelta(days=offset)
        edges=pd.DatetimeIndex([base+pd.Timedelta(days=3*k) for k in range(4)])
        selected=frame.loc[time<base+pd.Timedelta(days=12)].copy()
        codes=np.searchsorted(edges.asi8,pd.to_datetime(selected.scan_created_at,format='mixed',utc=True).array.asi8,side='right')
        selected['split']=[roles[k] for k in codes]
        crosses=selected.groupby('group_id').split.nunique().gt(1)
        kept=selected.loc[~selected.group_id.map(crosses)].copy();both=True
        for role in roles:
            g=kept.loc[kept.split.eq(role)];counts=g.label_id.value_counts();benign=int(counts.get(0,0));phishing=int(counts.get(1,0))
            both &= benign>0 and phishing>0
            records.append(dict(calendar=offset+1,split=role,benign=benign,phishing=phishing,n=len(g)))
        summaries.append(dict(calendar=offset+1,status='POTENTIALLY_FEASIBLE' if both else 'NOT_FEASIBLE',
            boundaries=[str(e) for e in edges],purged=len(selected)-len(kept),retained=len(kept),
            groups_overlap_after_purge=0,source_of_groups='V2 exact identities and encoded collision closure',scores_consulted=False))
        kept.to_parquet(OUT/f'temporal_calendar_{offset+1}.parquet',index=False)
    pd.DataFrame(records).to_csv(PUB/'temporal_v2_counts.csv',index=False)
    save(PUB/'temporal_v2_status.json',dict(calendars=summaries,models_trained=False,
         RQ2='PARTIAL' if any(s['status']=='POTENTIALLY_FEASIBLE' for s in summaries) else 'NOT_FEASIBLE',
         original_protocol='NOT_FEASIBLE: historical calibration has no benign class',
         note='Stronger V2 groups can invalidate candidates that were feasible under a weaker raw-identity grouping.'))
    with (PUB/'EXECUTION_PROGRESS.md').open('a',encoding='utf8') as f:
        f.write('\n| 10 — audit des fenêtres temporelles | '+('PARTIAL' if both else 'NOT_FEASIBLE')+' | Voir temporal_v2_counts.csv ; aucune fenêtre choisie par ses scores |\n')
    print(json.dumps(summaries))
    save(OUT/'temporal_v2_status.json',json.loads((PUB/'temporal_v2_status.json').read_text(encoding='utf8')))

if __name__=='__main__':main()
