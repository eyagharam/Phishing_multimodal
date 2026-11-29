"""Harden serving provenance without changing the running feature/model sources."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];PARTNER=ROOT.parent/'PhiShark-Binome-V2'
def main():
    file=PARTNER/'src/v2/inference.py';text=file.read_text(encoding='utf8')
    if 'encoder_weights' in text:raise RuntimeError('Inspect an already pinned adapter before changing it')
    text=text.replace("for name in ['src/v2/features.py','src/url_guard.py','src/v2/vision.py']:","for name in ['src/v2/features.py','src/v2/modeling.py','src/url_guard.py','src/v2/vision.py']:")
    marker="            self.bundle=joblib.load(self.path)  # fichier local produit par le pack du projet (source de confiance)"
    assert marker in text
    addition='''            adapter=manifest.get('inference_adapter_sha256')
            if adapter and hashlib.sha256(Path(__file__).read_bytes()).hexdigest()!=adapter:
                raise RuntimeError('Adaptateur différent de celui vérifié par la parité')
            if use_clip:
                for package,key in [('open_clip_torch','open_clip_version'),('torch','torch_version'),('torchvision','torchvision_version')]:
                    expected=manifest.get(key)
                    if expected and importlib.metadata.version(package)!=expected:
                        raise RuntimeError('Version différente du bundle : '+package)
                weights=manifest.get('encoder_weights')
                if weights:
                    relative=Path(weights['relative_cache_path'])
                    if relative.is_absolute() or '..' in relative.parts:raise RuntimeError('Chemin de poids invalide')
                    home=Path(os.environ.get('HF_HOME',ROOT/'data/model_cache/huggingface'))
                    checkpoint=home/'hub'/relative
                    digest=hashlib.sha256()
                    if not checkpoint.is_file():raise RuntimeError('Poids CLIP épinglés absents : préparer le cache public décrit dans REPRODUCIBILITY.md')
                    with checkpoint.open('rb') as stream:
                        for block in iter(lambda:stream.read(1024*1024),b''):digest.update(block)
                    if digest.hexdigest()!=weights['sha256']:raise RuntimeError('Poids CLIP différents de ceux évalués')
                    ref=home/'hub'/relative.parts[0]/'refs/main'
                    if ref.exists() and ref.read_text(encoding='utf8').strip()!=weights['snapshot']:
                        raise RuntimeError('Révision CLIP du cache différente du manifeste')
                    ref.parent.mkdir(parents=True,exist_ok=True)
                    if not ref.exists():ref.write_text(weights['snapshot'],encoding='utf8')
                    # This adapter serves the locally verified snapshot, without a network refresh.
                    os.environ['HF_HUB_OFFLINE']='1'
'''
    text=text.replace(marker,addition+marker)
    file.write_text(text,encoding='utf8',newline='\n');print('INFERENCE_ENCODER_PINNING_APPLIED')
if __name__=='__main__':main()
