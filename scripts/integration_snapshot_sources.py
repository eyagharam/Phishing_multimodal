"""Preserve the actual audited source tree with result artifacts, never private data."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1];PARTNER=ROOT.parent/'PhiShark-Binome-V2'
def main():
    names=['src/__init__.py','src/url_guard.py','src/app_inference.py','app_offline_audited.py','scripts/v2/run_pack.py',
        'requirements.txt','requirements_v2.txt','requirements_integration_freeze.txt',
        'resources/url_guard_lists.json','resources/tranco_top10k.txt','resources/sanity_urls.csv','scripts/integration/sample_benchmark_resources.py','scripts/integration/verify_served_bundle.py','scripts/integration/compare_frozen_versions.py']
    names += [p.relative_to(PARTNER).as_posix() for p in (PARTNER/'src/v2').glob('*.py')]
    files={name:(PARTNER/name).read_bytes().decode('utf8') for name in names}
    payload=dict(status='AUDITED_SOURCE_SNAPSHOT',base_commit='6c09074f95d607ba7bc5539ab08ef99d8c1220b6',
        note='The received commit is the base, not a claim of an unchanged tree. Source fingerprints identify the corrected code used by the experiment. No raw corpus, private identity map or cached observations are included.',
        sha256={name:hashlib.sha256((PARTNER/name).read_bytes()).hexdigest() for name in names},files=files)
    out=PARTNER/'resultats_a_renvoyer/v2/audited_sources.json'
    out.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf8');print('AUDITED_SOURCES_SAVED',len(files))
    (out.parent/'REPRODUCIBILITY.md').write_text('''# Reproduire le pack audité

Le commit reçu est une base. Les sources corrigées utilisées par cette expérience sont dans `audited_sources.json`, avec empreintes exactes. Ne pas charger le nouveau bundle avec les anciens prétraitements. Utiliser les résultats uniquement après PASS des contrôles FULL et de partage. La validation scientifique reste partielle.

Depuis ce dossier, ce code recrée un dossier neuf avec les sources et les seuls fichiers autorisés par le manifeste de partage. Il ne copie aucun corpus ni cache privé.

```python
from pathlib import Path
import hashlib, json, shutil
here = Path.cwd()
snapshot = json.loads((here / "audited_sources.json").read_text(encoding="utf8"))
review = json.loads((here / "share_review.json").read_text(encoding="utf8"))
assert review["status"] == "PASS_SHARE_REVIEW"
destination = (here.parent / "phishark_companion_reproduction").resolve()
assert not destination.exists(), "Choisir un nouveau dossier vide"
destination.mkdir()
for name, text in snapshot["files"].items():
    target = (destination / name).resolve()
    assert target.is_relative_to(destination)
    content = text.encode("utf8")
    assert hashlib.sha256(content).hexdigest() == snapshot["sha256"][name]
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
for item in review["files"]:
    source = (here / item["file"]).resolve()
    assert source.is_relative_to(here.resolve())
    assert hashlib.sha256(source.read_bytes()).hexdigest() == item["sha256"]
    target = (destination / "resultats_a_renvoyer/v2" / item["file"]).resolve()
    assert target.is_relative_to(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
print(destination)
```

Créer un environnement Python 3.12 isolé, installer PyTorch CPU depuis son index officiel puis `requirements_v2.txt`. Le freeze indique les versions mesurées. Les poids publics OpenCLIP restent à télécharger ou à reprendre depuis un cache local de confiance ; ils ne sont pas des captures du corpus.

Le manifeste épingle aussi la révision et le SHA-256 des poids publics. Avant de démarrer l'application sur une nouvelle machine, préparer ce cache depuis le dossier de reproduction créé ci-dessus :

```python
from pathlib import Path
import json, os
from huggingface_hub import hf_hub_download
root = Path.cwd()
manifest = json.loads((root / "resultats_a_renvoyer/v2/models/bundle_manifest.json").read_text(encoding="utf8"))
pin = manifest["encoder_weights"]
home = root / "data/model_cache/huggingface"
os.environ["HF_HOME"] = str(home)
hf_hub_download("laion/CLIP-ViT-B-32-laion2B-s34B-b79K", "open_clip_model.safetensors", revision=pin["snapshot"], cache_dir=str(home / "hub"))
```

L'adaptateur vérifie cette empreinte et sert le cache épinglé hors ligne. Les versions OpenCLIP/PyTorch/torchvision doivent correspondre au manifeste ; les scores URL seuls n'exigent pas le chargement de CLIP.

```powershell
python -m streamlit run app_offline_audited.py --server.address localhost --server.port 8503
```

L’interface sépare scores appris et règle URL ; aucune visite de l’URL saisie n’est effectuée. L’expérience conforme n’est pas une garantie de sécurité exportée. Les métriques historiques des autres versions ne sont pas directement comparables ; voir la comparaison appariée et les limites.
''',encoding='utf8')
if __name__=='__main__':main()
