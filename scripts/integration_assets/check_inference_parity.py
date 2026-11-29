"""Compare real cached training inputs and the offline bundle adapter on actual captures."""
from pathlib import Path
import os,json,sys,argparse
ROOT=Path(os.environ.get('PHISHARK_INFERENCE_SOURCE_ROOT',str(Path(__file__).resolve().parents[2])))
DATA_ROOT=Path(os.environ.get('PHISHARK_PRIVATE_DATA_ROOT',str(ROOT)));sys.path.insert(0,str(ROOT))
os.environ.setdefault('HF_HOME',str(ROOT/'data/model_cache/huggingface'))
os.environ.setdefault('TORCH_HOME',str(ROOT/'data/model_cache/torch'))
os.environ.setdefault('HF_HUB_DISABLE_XET','1')
import pandas as pd
import numpy as np
import torch
torch.set_num_threads(2)
from src.v2.modeling import prepare,meta_matrix
from src.v2.inference import V2Engine

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--phase',choices=['smoke','full'],default='smoke');parser.add_argument('--verify-only',action='store_true');args=parser.parse_args()
    work=DATA_ROOT/'data/processed'/('full_binome' if args.phase=='full' else 'smoke_binome')
    out=ROOT/'resultats_a_renvoyer/v2' if args.phase=='full' else ROOT/'resultats_smoke_binome'
    os.environ['PHISHARK_V2_BUNDLE']=str(out/'models/phishark_v2_bundle.joblib')
    features=pd.read_parquet(work/'features.parquet');selected=[];parts=[]
    for file in sorted((work/'clip').glob('clip_*.npz')):
        with np.load(file) as part:
            for label in [0,1]:
                if label in selected:continue
                available=features.loc[features.label_id.eq(label)&features.scan_id.isin(part['ids'])]
                if len(available):
                    scan=available.iloc[0].scan_id;i=int(np.flatnonzero(part['ids']==scan)[0]);selected.append(label)
                    parts.append({k:part[k][i:i+1].copy() for k in ['ids','emb','brand','generic']})
        if len(selected)==2:break
    if len(selected)!=2:raise RuntimeError('Parity requires a capture from each class')
    clip={k:np.concatenate([p[k] for p in parts]) for k in ['ids','emb','brand','generic']}
    features=features.loc[features.scan_id.isin(clip['ids'])].reset_index(drop=True)
    clip['emb']=clip['emb'].astype(np.float32);clip['brand']=clip['brand'].astype(np.float32)
    frame,emb,cols=prepare(features,clip);engine=V2Engine()
    metadata=pd.read_csv(DATA_ROOT/'data/raw/phishark2026_public_metadata.csv',dtype={'scan_id':str}).set_index('scan_id')
    errors=[]
    for label in [0,1]:
        idx=int(frame.loc[frame.label.eq(label)&frame['avail__clip'].eq(1)].index[0]);r=frame.iloc[idx]
        actual=engine.analyze(DATA_ROOT/'data/raw'/f'{r.scan_id}.zip',metadata.loc[r.scan_id,'target_url'])
        b=engine.bundle;scores={}
        for name,key in [('URL','url'),('HTML','html'),('TECH','tech')]:
            available={'URL':'avail__url','HTML':'avail__html','TECH':'avail__tech'}[name]
            scores[name]=b[key].predict_proba(frame.iloc[[idx]][b['columns'][name]].to_numpy(np.float32))[:,1] if r[available]>0 else np.array([np.nan])
        scores['IMAGE']=b['image'].predict_proba(emb[[idx]])[:,1]
        head,names=b['stack_notext'];expected=float(head.predict_proba(meta_matrix(frame,np.array([idx]),scores,names))[0,1])
        difference=abs(expected-actual['probability']);errors.append(difference)
        assert difference<1e-4,(expected,actual['probability'],difference)
    public=dict(status='PASS_TECHNICAL_PARITY',real_captures=2,max_probability_difference=max(errors),
        tolerance=1e-4,capture_timestamp_used=True,clip_quantization_matched=True,security_validation=False,individual_identifiers_exported=False)
    public['bundle_sha256']=json.loads((out/'models/bundle_manifest.json').read_text(encoding='utf8'))['bundle_sha256']
    public['inference_adapter_sha256']=json.loads((out/'models/bundle_manifest.json').read_text(encoding='utf8')).get('inference_adapter_sha256')
    if not args.verify_only:(out/'inference_parity.json').write_text(json.dumps(public,indent=2),encoding='utf8')
    print(json.dumps(public))
if __name__=='__main__':main()
