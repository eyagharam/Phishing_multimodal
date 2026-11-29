"""Seal only a locally produced, completed pack bundle and its feature provenance."""
from pathlib import Path
import argparse,hashlib,json,importlib.metadata
ROOT=Path(__file__).resolve().parents[2]
def sha(path):
    value=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):value.update(block)
    return value.hexdigest()
def seal(output):
    output=Path(output);status=json.loads((output/'status.json').read_text(encoding='utf8'))
    if status.get('train',{}).get('status')!='OK':raise RuntimeError('Training must have completed before sealing')
    file=output/'models/phishark_v2_bundle.joblib'
    provenance=json.loads((output/'experiment_identity.json').read_text(encoding='utf8'))
    sources={name:sha(ROOT/name) for name in ['src/v2/features.py','src/v2/modeling.py','src/url_guard.py','src/v2/vision.py']}
    for name,expected in sources.items():
        if provenance['sources'][name]!=expected:raise RuntimeError('Training source changed before model sealing: '+name)
    manifest=dict(status='SEALED_LOCAL_TRAINING',bundle_filename=file.name,bundle_sha256=sha(file),
        experiment_signature=provenance['signature'],commit=provenance['commit'],source_sha256=sources,
        sklearn_version=importlib.metadata.version('scikit-learn'),open_clip_version=importlib.metadata.version('open_clip_torch'),
        encoder='ViT-B-32/laion2b_s34b_b79k',embedding_dimension=512,cache_quantization='float16 then float32',security_validation=False)
    hub=ROOT/'data/model_cache/huggingface/hub'
    weights=list((hub/'models--laion--CLIP-ViT-B-32-laion2B-s34B-b79K/snapshots').glob('*/open_clip_model.safetensors'))
    if len(weights)!=1:raise RuntimeError('Expected one unambiguous locally used CLIP checkpoint; inspect the execution log')
    manifest.update(torch_version=importlib.metadata.version('torch'),torchvision_version=importlib.metadata.version('torchvision'),
        inference_adapter_sha256=sha(ROOT/'src/v2/inference.py'),
        encoder_weights=dict(relative_cache_path=weights[0].relative_to(hub).as_posix(),snapshot=weights[0].parent.name,sha256=sha(weights[0])))
    (file.parent/'bundle_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8');return manifest
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out',required=True);args=parser.parse_args();print(json.dumps(seal(args.out)))
