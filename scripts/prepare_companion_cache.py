"""Prépare le cache CLIP épinglé attendu par le moteur isolé du pack (aucune donnée privée).

    python scripts/prepare_companion_cache.py

Copie les poids publics OpenCLIP ViT-B/32 (LAION-2B) depuis le cache Hugging Face de l'utilisateur,
ou les télécharge, puis vérifie leur SHA-256 contre bundle_manifest.json.
"""
from pathlib import Path
import hashlib,json,os,shutil,sys

ROOT=Path(__file__).resolve().parents[1]
EXTENSION=ROOT/'extensions/binome_v2'
MANIFEST=EXTENSION/'resultats_a_renvoyer/v2/models/bundle_manifest.json'


def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):h.update(block)
    return h.hexdigest()


def main():
    weights=json.loads(MANIFEST.read_text(encoding='utf8'))['encoder_weights'];relative=Path(weights['relative_cache_path'])
    target=EXTENSION/'data/model_cache/huggingface/hub'/relative
    if target.is_file() and digest(target)==weights['sha256']:print('Cache CLIP déjà prêt :',target);return
    homes=[Path(os.environ['HF_HOME']) if os.environ.get('HF_HOME') else None,Path.home()/'.cache/huggingface']
    source=next((h/'hub'/relative for h in homes if h and (h/'hub'/relative).is_file()),None)
    if source is None:
        from huggingface_hub import hf_hub_download
        repo=relative.parts[0].removeprefix('models--').replace('--','/')
        source=Path(hf_hub_download(repo,relative.name,revision=weights['snapshot']))
    if digest(source)!=weights['sha256']:sys.exit('Poids CLIP trouvés mais empreinte différente du manifeste : arrêt.')
    target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
    ref=EXTENSION/'data/model_cache/huggingface/hub'/relative.parts[0]/'refs/main'
    ref.parent.mkdir(parents=True,exist_ok=True);ref.write_text(weights['snapshot'],encoding='utf8')
    print('Cache CLIP prêt et vérifié :',target)


if __name__=='__main__':main()
