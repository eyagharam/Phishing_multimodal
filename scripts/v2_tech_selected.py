"""Semantic technical ablation: remove explicit presence flags, without test selection."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'))
import numpy as np
import torch
from threadpoolctl import threadpool_limits
from v2_train_baselines import load_data
from v2_neural import ArrayDataset,DenseEncoder,fit,predict
from v2_audit_prepare import OUT,PUB,save,sha

def main():
    threadpool_limits(2);torch.set_num_threads(2)
    frame,_,_,_=load_data();order=json.loads((OUT/'encoded_row_order.json').read_text(encoding='utf8'));frame=frame.set_index('scan_id').loc[order].reset_index()
    prep=json.loads((OUT/'technical_preprocess.json').read_text(encoding='utf8'));features=prep['features']
    chosen=[i for i,name in enumerate(features) if not name.endswith('_present')]
    raw=frame[features].to_numpy(np.float32);missing=~np.isfinite(raw)
    values=((np.where(missing,prep['median'],raw)-prep['mean'])/np.asarray(prep['scale'])).astype(np.float32)[:,chosen]
    train=np.flatnonzero(frame.split.eq('train_encoder').to_numpy());valid=np.flatnonzero(frame.split.eq('validation').to_numpy())
    model,info=fit('U4_semantic_values_mlp',lambda:DenseEncoder(len(chosen)),ArrayDataset(values,frame.label_id,train),dict(internal=ArrayDataset(values,frame.label_id,valid)))
    np.save(OUT/'U4_semantic_values_mlp_probabilities.npy',predict(model,ArrayDataset(values,frame.label_id)))
    save(PUB/'technical_selected.json',dict(**info,selected_features=[features[i] for i in chosen],
        removed_features=[name for i,name in enumerate(features) if i not in chosen],selection_source_sha256=sha(Path(__file__)),
        selection_rule='Semantic suffix _present removed; explicit missing masks omitted; no test score used',
        remaining_collection_proxies_possible=True,not_automatically_promoted_to_main_encoder=True))
    print('TECHNICAL_SEMANTIC_ABLATION_COMPLETE',len(chosen),flush=True)

if __name__=='__main__':main()
