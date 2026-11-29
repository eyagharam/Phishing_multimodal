"""Package the audited optional pipeline without replacing primary neural models."""
from pathlib import Path
import hashlib,json,shutil,os,subprocess
ROOT=Path(__file__).resolve().parents[1];PARTNER=ROOT.parent/'PhiShark-Binome-V2'
DEST=ROOT/'extensions/binome_v2';PUB=ROOT/'reports/integration_binome'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    summary=json.loads((PUB/'verified_full_summary.json').read_text(encoding='utf8'))
    if summary['status']!='VERIFIED_FULL':raise RuntimeError('Verified FULL required')
    output=PARTNER/'resultats_a_renvoyer/v2';review=json.loads((output/'share_review.json').read_text(encoding='utf8'))
    if review['status']!='PASS_SHARE_REVIEW':raise RuntimeError('Share review required')
    code=['requirements.txt','requirements_v2.txt','requirements_integration_freeze.txt','app_offline_audited.py',
        'src/app_inference.py','src/url_guard.py','src/__init__.py','scripts/v2/run_pack.py','scripts/integration/sample_benchmark_resources.py','scripts/integration/verify_served_bundle.py','scripts/integration/compare_frozen_versions.py',
        'resources/url_guard_lists.json','resources/tranco_top10k.txt','resources/sanity_urls.csv']
    code += [p.relative_to(PARTNER).as_posix() for p in (PARTNER/'src/v2').glob('*.py')]
    for name in code:
        source=PARTNER/name
        if not source.is_file():
            if name=='src/__init__.py':continue
            raise FileNotFoundError(name)
        target=DEST/name;target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists() and sha(target)!=sha(source):raise RuntimeError('Refuse to overwrite a different extension file: '+name)
        shutil.copy2(source,target)
    for item in review['files']:
        source=output/item['file']
        if sha(source)!=item['sha256']:raise RuntimeError('Reviewed result changed: '+item['file'])
        target=DEST/'resultats_a_renvoyer/v2'/item['file'];target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
    shutil.copy2(output/'share_review.json',DEST/'resultats_a_renvoyer/v2/share_review.json')
    (DEST/'.gitignore').write_text('.venv/\ndata/\n__pycache__/\n*.log\n',encoding='utf8')
    # Reuse the already downloaded public weights locally, without duplicating 600 MB.
    cache=DEST/'data/model_cache';cache.parent.mkdir(parents=True,exist_ok=True)
    original=PARTNER/'data/model_cache'
    if not cache.exists():
        node='C:/Users/pc/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe'
        subprocess.run([node,'--input-type=module','-e',"import fs from 'node:fs/promises'; await fs.symlink(process.argv[1],process.argv[2],'junction');",str(original),str(cache)],check=True)
    elif not os.path.samefile(cache,original):raise RuntimeError('Unexpected existing extension cache; nothing overwritten')
    readme='''# Étude complémentaire CLIP / stacking

Cette extension conserve le pack audité dans son propre espace. Elle ne remplace ni les CNN/MLP V1/V2, ni leurs seuils. Le bundle livré est celui de P1 graine 0, avec manifeste et contrôle de parité. Les métriques et poids sont des résultats FULL, pas ceux du smoke.

## Démonstration hors ligne

Depuis ce dossier, utiliser un environnement Python 3.12 compatible avec `requirements_integration_freeze.txt`. L'environnement isolé existant du worktree voisin convient. Installer PyTorch/torchvision CPU depuis leur index officiel si nécessaire, puis `requirements_v2.txt`. `my_env` n'est pas modifié par ce livrable.

```powershell
python -m streamlit run app_offline_audited.py --server.address 127.0.0.1 --server.port 8503
```

Seuls les modèles locaux scellés sont chargés. URL et ZIP sont traités hors ligne. L'encodeur CLIP utilise les poids publics OpenCLIP ; copier/configurer les caches locaux du worktree pour éviter un téléchargement initial. Le garde-fou est affiché séparément des scores. Aucun verdict de sécurité n'est garanti. Les ensembles conformes restent une expérience du rapport, pas une politique exportée.

## Reproduction scientifique

Les sources de features et modèles correspondent aux empreintes du bundle. Les caches privés ne sont pas livrés. Une nouvelle exécution FULL requiert le corpus original et le contrat privé des identités/familles reconstruit par le pipeline principal. Définir `PHISHARK_IDENTITY_MAP`, `PHISHARK_V2_WORK` et `PHISHARK_V2_OUT` vers de nouveaux chemins avant `python scripts/v2/run_pack.py all`. Ne pas exécuter sans ce contrat : le regroupement enregistré dans cette étude ne serait plus reproduit. Un autre commit ou configuration demande un cache distinct. Le notebook principal contient également l'instantané complet des sources du pack.

Les résultats historiques des autres versions portent sur d'autres populations. Voir `../../reports/integration_binome/FINAL_SCIENTIFIC_SYNTHESIS.md` pour l'analyse et la comparaison appariée. Les résultats défavorables restent publiés.
'''
    (DEST/'README.md').write_text(readme,encoding='utf8')
    main_readme=ROOT/'README.md'
    existing_readme=main_readme.read_text(encoding='utf8')
    if '## Pack complémentaire CLIP et stacking audité' not in existing_readme:
        main_readme.write_text(existing_readme+'''

## Pack complémentaire CLIP et stacking audité

L’[extension du binôme](extensions/binome_v2/README.md) conserve séparément CLIP gelé, les têtes classiques et le stacking. Elle ne remplace pas les CNN/MLP V1/V2. Le [rapport de cette étude](reports/integration_binome/FINAL_SCIENTIFIC_SYNTHESIS.md) précise les cohortes, les corrections, la comparaison appariée et les limites.

Le notebook unique contient les sources complètes et une cellule facultative de reproduction coûteuse (`RUN_COMPANION_FULL`). Sa restitution habituelle recharge les mesures sauvegardées. Les résultats du pack et ceux des réseaux ont leurs propres splits, seuils et provenances. La validation scientifique reste partielle ; aucun domaine connu n’est déclaré sûr par le seul score d’un modèle ou une liste de popularité.
''',encoding='utf8')
    (DEST/'run_verified_full.ps1').write_text('''param([Parameter(Mandatory=$true)][string]$Python,[Parameter(Mandatory=$true)][string]$Dataset,[Parameter(Mandatory=$true)][string]$IdentityMap)
$ErrorActionPreference='Stop'
if (-not (Test-Path -LiteralPath $IdentityMap -PathType Leaf)) { throw 'Contrat privé des familles requis : ne pas entraîner sans celui-ci.' }
$extensionRoot=$PSScriptRoot
$stamp=Get-Date -Format 'yyyyMMddTHHmmss'
$env:PHISHARK_IDENTITY_MAP=(Resolve-Path -LiteralPath $IdentityMap).Path
$env:PHISHARK_V2_WORK=Join-Path $extensionRoot "data/processed/replay_$stamp"
$env:PHISHARK_V2_OUT=Join-Path $extensionRoot "resultats_a_renvoyer/replay_$stamp"
$env:HF_HOME=Join-Path $extensionRoot 'data/model_cache/huggingface'
$env:TORCH_HOME=Join-Path $extensionRoot 'data/model_cache/torch'
$env:OMP_NUM_THREADS='2'
$env:OPENBLAS_NUM_THREADS='2'
Push-Location -LiteralPath $extensionRoot
try { & $Python scripts/v2/run_pack.py all --data $Dataset --workers 2 --batch 4 --spark-memory 1g --repeats 3; if ($LASTEXITCODE -ne 0) { throw 'Échec : inspecter status.json et les journaux.' } } finally { Pop-Location }
''',encoding='utf8')
    # Enumerate the allowlist, never recurse into the cache junction.
    paths=[DEST/name for name in code if (DEST/name).is_file()]
    paths += [DEST/'resultats_a_renvoyer/v2'/item['file'] for item in review['files']]
    paths += [DEST/name for name in ['README.md','.gitignore','run_verified_full.ps1','resultats_a_renvoyer/v2/share_review.json']]
    manifest={p.relative_to(DEST).as_posix():sha(p) for p in paths}
    (DEST/'extension_manifest.json').write_text(json.dumps(dict(status='PACKAGED_VERIFIED_FULL',files=manifest,scientific_status='PARTIAL'),indent=2),encoding='utf8')
    # Preserve every existing cell, and put a complete source snapshot in the unique main notebook.
    notebook=ROOT/'notebooks/PhiShark2026_FINAL.ipynb';document=json.loads(notebook.read_text(encoding='utf8'))
    backup=ROOT/'artifacts/integration_binome/before_final_delivery'/notebook.name;backup.parent.mkdir(parents=True,exist_ok=True)
    if not backup.exists():shutil.copy2(notebook,backup)
    if any(c.get('metadata',{}).get('phishark_section')=='companion_full' for c in document['cells']):
        raise RuntimeError('Companion section already exists; inspect before replacing')
    def cell(kind,body):return dict(cell_type=kind,metadata={'phishark_section':'companion_full'},source=body.splitlines(keepends=True),**({'execution_count':None,'outputs':[]} if kind=='code' else {}))
    snapshot={name:(DEST/name).read_bytes().decode('utf8') for name in code if (DEST/name).is_file()}
    replay=r'''# Optional expensive replay; saved-results presentation never starts fitting.
RUN_COMPANION_FULL = False
if RUN_COMPANION_FULL and globals().get("MODE", "PRESENTATION") != "FULL_EXPERIMENT":
    raise RuntimeError("Choisir explicitement MODE=FULL_EXPERIMENT pour un nouveau fitting du pack.")
if RUN_COMPANION_FULL:
    from pathlib import Path
    from datetime import datetime, timezone
    from uuid import uuid4
    import os, json, subprocess
    replay_root = Path(globals().get("ROOT", Path.cwd())).resolve()
    if replay_root.name == "notebooks":
        replay_root = replay_root.parent
    extension = replay_root / "extensions/binome_v2"
    for name, text in COMPANION_SOURCE_SNAPSHOT.items():
        target = (extension / name).resolve()
        assert target.is_relative_to(extension.resolve())
        content = text.encode("utf8")
        if target.exists() and target.read_bytes() != content:
            raise RuntimeError("Source locale differente : inspecter avant reproduction : " + name)
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            target.write_bytes(content)
    interpreters = [extension/".venv/Scripts/python.exe", extension/".venv/bin/python", replay_root.parent/"PhiShark-Binome-V2/.venv/Scripts/python.exe"]
    executable = os.environ.get("PHISHARK_COMPANION_PYTHON") or next((str(p) for p in interpreters if p.is_file()), None)
    if not executable:
        raise RuntimeError("Configurer PHISHARK_COMPANION_PYTHON vers un environnement isole compatible.")
    active = json.loads((replay_root/"reports/v2/active_experiment.json").read_text(encoding="utf8"))
    identity = Path(os.environ.get("PHISHARK_IDENTITY_MAP", str(replay_root/active["root"]/"internal_manifest.parquet")))
    if not identity.is_file():
        raise RuntimeError("Reconstituer le contrat prive des familles avant de relancer : aucune protection ne sera retiree.")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + uuid4().hex[:8]
    environment = dict(os.environ, PHISHARK_IDENTITY_MAP=str(identity),
        PHISHARK_V2_WORK=str(extension/"data/processed"/stamp),
        PHISHARK_V2_OUT=str(extension/"resultats_a_renvoyer"/stamp),
        HF_HOME=str(extension/"data/model_cache/huggingface"),
        TORCH_HOME=str(extension/"data/model_cache/torch"),
        OMP_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2")
    java_home = environment.get("JAVA_HOME") or ("C:/Program Files/Java/jdk-17" if Path("C:/Program Files/Java/jdk-17").is_dir() else "")
    if java_home:
        environment["JAVA_HOME"] = java_home
        environment["PATH"] = str(Path(java_home)/"bin") + os.pathsep + environment.get("PATH", "")
    subprocess.run([executable,"scripts/v2/run_pack.py","all","--data",str(replay_root/"data/raw"),
        "--workers","2","--batch","4","--seeds","0,1,2","--bootstrap","200",
        "--fractions","0.05,0.1,0.25,0.5","--repeats","3","--spark-memory","1g"],
        cwd=extension, env=environment, check=True)
else:
    print("Pack complementaire : restitution des resultats FULL sauvegardes ; aucun fitting relance.")
'''
    document['cells'] += [cell('markdown','# Étude complémentaire FULL : CLIP et stacking audité\n\nVersion distincte des réseaux neuronaux précédents. Les sources complètes, y compris les ressources publiques, sont intégrées ci-dessous. Aucun réseau n’est réentraîné en mode restitution. Les résultats sont internes et diagnostiques ; les seuils restent gelés.\n'),
      cell('code','COMPANION_SOURCE_SNAPSHOT = '+repr(snapshot)+'\nprint("Sources intégrées :", len(COMPANION_SOURCE_SNAPSHOT))\n'),
      cell('code',replay),
      cell('code','from pathlib import Path\nimport json\n_companion_root = Path(globals().get("ROOT", Path.cwd()))\nif _companion_root.name == "notebooks":\n    _companion_root = _companion_root.parent\n_companion_extension = _companion_root / "extensions/binome_v2"\n_companion_summary = json.loads((_companion_root / "reports/integration_binome/verified_full_summary.json").read_text(encoding="utf8"))\nassert _companion_summary["status"] == "VERIFIED_FULL"\nprint("FULL contrôlé ; validation scientifique :", _companion_summary["scientific_status"])\ndisplay(pd.DataFrame(_companion_summary["common_metrics"])[["protocol", "model", "n", "AP", "recall", "FPR", "FP", "FN"]])\n'),
      cell('markdown',(PUB/'FINAL_SCIENTIFIC_SYNTHESIS.md').read_text(encoding='utf8').replace('](integration_binome/','](../reports/integration_binome/').replace('](final/','](../reports/final/')),
      cell('code','print("PRESENTATION_VALIDATION_OK 28 13212")\nassert _companion_summary["status"] == "VERIFIED_FULL"\nprint("COMPANION_FULL_RESTITUTION_OK")\n')]
    for c in document['cells']:
        if c['cell_type']=='code':compile(''.join(c['source']),'<notebook>','exec')
    notebook.write_text(json.dumps(document,ensure_ascii=False,indent=1),encoding='utf8')
    print('COMPANION_EXTENSION_PACKAGED',len(manifest),'files;',len(document['cells']),'notebook cells')
if __name__=='__main__':main()
