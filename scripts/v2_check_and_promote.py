"""Activate V2 in the interface only after actual URL and multimodal parity passes."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT/'.runtime'))
import pandas as pd
from src.v2_inference import V2InferenceEngine
from v2_audit_prepare import OUT,PUB,save,sha

def main():
    candidate=ROOT/'models/v2_candidate';engine=V2InferenceEngine(candidate)
    predictions=pd.read_parquet(OUT/'internal_v2_predictions.parquet')
    metadata=pd.read_parquet(OUT/'audit_metadata.parquet',columns=['scan_id','archive_filename'])
    masks=engine.architecture.np.load(OUT/'modality_masks.npy')
    order=json.loads((OUT/'encoded_row_order.json').read_text(encoding='utf8'))
    eligible=set(scan for scan,mask in zip(order,masks) if sum(mask)==4)
    scan=sorted(set(predictions.loc[predictions.split.eq('test_historical_diagnostic'),'scan_id'])&eligible)[0]
    archive=metadata.set_index('scan_id').loc[scan,'archive_filename']
    actual=engine.predict_archive(ROOT/'data/raw'/archive,include_combinations=True)
    expected=predictions.set_index('scan_id').loc[scan];errors={}
    assert len(actual['models'])==6 and len(actual['combinations'])==22
    for name,result in {**actual['models'],**actual['combinations']}.items():
        errors[name]=abs(result['score']-float(expected[name]));assert errors[name]<1e-5,(name,errors[name])
    external=pd.read_parquet(OUT/'external_manifest.parquet');external_predictions=pd.read_parquet(OUT/'external_final_predictions.parquet')
    sample=external.loc[external.split.eq('external_test_sealed')].sort_values('scan_id').iloc[0]
    url_result=engine.predict_url(sample.target_url);name=engine.release['url_selected']
    error=abs(url_result['models']['U1']['score']-float(external_predictions.set_index('scan_id').loc[sample.scan_id,name]))
    assert error<1e-5,error
    assert url_result['models']['U1']['security_verdict_established'] is False
    assert not (ROOT/'models/v2').exists(),'Do not overwrite an already deployed V2 release'
    proof=dict(status='PASS_TECHNICAL_PARITY',multimodal_models=6,combinations=22,
               max_capture_score_difference=max(errors.values()),url_score_difference=error,
               security_validation=False,source_sha256=sha(Path(__file__)),release_manifest_sha256=sha(candidate/'manifest.json'))
    save(PUB/'interface_parity.json',proof)
    candidate.rename(ROOT/'models/v2')
    with (PUB/'EXECUTION_PROGRESS.md').open('a',encoding='utf8') as f:f.write('\n| 12 — interface V2 | PASS technique / PARTIAL scientifique | Parité sur vraie capture et URL externe ; mode historique conservé ; aucune certification de sécurité |\n')
    print(json.dumps(proof))

if __name__=='__main__':main()
