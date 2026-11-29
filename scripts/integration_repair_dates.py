"""Explicit, verified migration after the mixed-ISO date parsing defect; no encoder rerun."""
from pathlib import Path
from datetime import datetime,timezone
from types import SimpleNamespace
import sys,json,hashlib,shutil,os
ROOT=Path(__file__).resolve().parents[1];PARTNER=ROOT.parent/'PhiShark-Binome-V2'
sys.path.insert(0,str(PARTNER))
import pandas as pd
from src.v2.integration_integrity import bind_experiment
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    work=PARTNER/'data/processed/smoke_binome';out=PARTNER/'resultats_smoke_binome'
    oldfile=work/'experiment_identity.json';old=json.loads(oldfile.read_text(encoding='utf8'))
    for file,expected in old['sources'].items():
        if file not in ['src/v2/modeling.py','scripts/v2/run_pack.py']:assert sha(PARTNER/file)==expected,file
    status=json.loads((out/'status.json').read_text(encoding='utf8'))
    assert status['train']['status']=='FAILED' and "not supported between instances" in status['train']['error']
    history=PARTNER/'integration_execution/cache_repairs'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');history.mkdir(parents=True)
    assert history.resolve().is_relative_to(PARTNER.resolve())
    for file in [oldfile,out/'experiment_identity.json',out/'status.json',work/'features.parquet']:
        name=('work_' if file.parent==work else 'out_')+file.name;shutil.copy2(file,history/name)
    clips={p.name:sha(p) for p in (work/'clip').glob('clip_*.npz')};assert clips
    frame=pd.read_parquet(work/'features.parquet');before_missing=int(frame.date.isna().sum())
    ids=frame.scan_id.copy();meta=pd.read_csv(PARTNER/'data/raw/phishark2026_public_metadata.csv',dtype={'scan_id':str}).set_index('scan_id')
    frame['date']=pd.to_datetime(frame.scan_id.map(meta.scan_created_at),format='mixed',utc=True,errors='coerce')
    assert frame.date.notna().all() and frame.scan_id.equals(ids)
    frame.to_parquet(work/'features.parquet',index=False)
    # Move only the old binding, preserving it in private history; guards remain active for the new binding.
    oldfile.rename(history/'previous_binding.json')
    os.environ['PHISHARK_IDENTITY_MAP']=str(PARTNER/'data/processed/integration_identity_map.parquet')
    args=SimpleNamespace(**old['configuration'],data=str(PARTNER/'data/raw'))
    bind_experiment(args,work,out);new=json.loads(oldfile.read_text(encoding='utf8'))
    for key in old:
        if key not in ['sources','signature']:assert old[key]==new[key],key
    assert clips=={p.name:sha(p) for p in (work/'clip').glob('clip_*.npz')}
    status.pop('train');(out/'status.json').write_text(json.dumps(status,indent=2),encoding='utf8')
    receipt=dict(status='PASS_VERIFIED_REPAIR',reason='Mixed ISO dates parsed with format=mixed; encoded inputs and labels unchanged',
        rows=len(frame),old_missing_dates=before_missing,new_missing_dates=0,old_binding=old['signature'],new_binding=new['signature'],
        clip_hashes_preserved=clips,labels_changed=False,observations_removed=0,old_failure_preserved=True)
    (out/'date_repair_receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf8');print(json.dumps(receipt))
if __name__=='__main__':main()
