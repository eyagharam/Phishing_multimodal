"""Preserve the dirty workspace and V1 evidence before a new, isolated experiment."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,importlib.metadata,json,os,platform,shutil,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'))
import psutil

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()

def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,indent=2,ensure_ascii=False,default=str),encoding='utf8',newline='\n')

def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)

def main():
    experiment='v2_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out=ROOT/'artifacts/v2'/experiment;out.mkdir(parents=True)
    public=ROOT/'reports/v2';public.mkdir(exist_ok=True)
    branch=git('branch','--show-current').decode().strip()
    assert branch=='correction-v2'
    (out/'worktree.diff').write_bytes(git('diff','--binary','HEAD'))
    candidates=git('ls-files','-m','-o','--exclude-standard','-z').decode('utf8').split('\0')
    for rel in candidates:
        if not rel:continue
        p=ROOT/rel
        if p.is_file():
            target=out/'backup/worktree'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
    # Copy only compact deployment assets, manifests and partitions. Corpus/cache are not duplicated.
    shutil.copytree(ROOT/'models',out/'backup/models')
    splits=ROOT/'data/splits/77162f55317be0844ec3'
    shutil.copytree(splits,out/'backup/v1_splits')
    protected={}
    for directory in ['models','artifacts/published','artifacts/provenance',
                      'artifacts/runs/full_experiment/grouped/77162f55317be0844ec3',
                      'data/splits/77162f55317be0844ec3','reports/FIGURES_ET_RESULTATS']:
        for p in (ROOT/directory).rglob('*'):
            if p.is_file():protected[p.relative_to(ROOT).as_posix()]=sha(p)
    notebook=ROOT/'notebooks/PhiShark2026_FINAL.ipynb'
    protected[notebook.relative_to(ROOT).as_posix()]=sha(notebook)
    save(out/'v1_protected_sha256.json',protected)
    versions={}
    for name in ['numpy','pandas','scikit-learn','scipy','pyarrow','torch','torchvision','pyspark','psutil','tldextract']:
        try:versions[name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:versions[name]=None
    import torch
    gpu=[dict(name=torch.cuda.get_device_name(i),vram=torch.cuda.get_device_properties(i).total_memory) for i in range(torch.cuda.device_count())]
    environment=dict(python=sys.version,executable=sys.executable,platform=platform.platform(),
        cpu_logical=psutil.cpu_count(),cpu_physical=psutil.cpu_count(logical=False),
        ram_total=psutil.virtual_memory().total,ram_available=psutil.virtual_memory().available,
        disk_free=shutil.disk_usage(ROOT).free,gpu=gpu,versions=versions,java=shutil.which('java'))
    save(out/'environment.json',environment)
    cache=ROOT/'data/processed/aea0809c7521684e3b49/canonical.parquet'
    state=dict(experiment_id=experiment,root=out.relative_to(ROOT).as_posix(),branch=branch,
               git_commit=git('rev-parse','HEAD').decode().strip(),
               v1_run='77162f55317be0844ec3',v1_hashes=len(protected),
               v1_manifest_sha256=sha(out/'v1_protected_sha256.json'),
               canonical_cache=cache.relative_to(ROOT).as_posix(),canonical_sha256=sha(cache),
               phase0_status='PASS',started_utc=datetime.now(timezone.utc).isoformat(),
               computation_budget=dict(cpu_threads=2,neural_epochs_max=10,patience=2,
                   url_cnn_estimate_minutes=5,html_cnn_estimate_minutes=10,image_pilot_max_minutes=3,
                   total_initial_budget_minutes=90,heavy_backbones='pilot first, no full run without measured feasibility'))
    save(out/'experiment.json',state);save(public/'active_experiment.json',state)
    (public/'EXECUTION_PROGRESS.md').write_text('# PhiShark2026 V2 — progression réelle\n\n'
        f"Expérience `{experiment}` ; branche `{branch}` ; référence V1 `{state['v1_run']}`.\n\n"
        '| Phase | Statut | Preuve |\n|---|---|---|\n'
        f"| 0 — préservation et environnement | PASS | {len(protected)} empreintes, sauvegarde des changements locaux et modèles compacts ; corpus non dupliqué |\n"
        '| 1 — audit des cinq partitions | À EXÉCUTER | Aucun résultat V2 encore revendiqué |\n',encoding='utf8',newline='\n')
    save(public/'environment.json',environment)
    print(json.dumps(state,ensure_ascii=False))

if __name__=='__main__':main()
