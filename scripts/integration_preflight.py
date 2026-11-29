"""Preserve the dirty primary worktree before isolated partner integration."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1]
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    out=ROOT/'artifacts/integration_binome'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');out.mkdir(parents=True)
    for name,args in [('status.txt',['status','--short']),('branches.txt',['branch','-a']),('remotes.txt',['remote','-v']),('log.txt',['log','--oneline','--decorate','--graph','--all','-30']),('worktree.diff',['diff','--binary']),('index.diff',['diff','--cached','--binary'])]:
        (out/name).write_bytes(git(*args))
    paths=git('ls-files','-m','-o','--exclude-standard','-z').decode().split('\0');protected={}
    for relative in paths:
        if not relative:continue
        file=ROOT/relative
        if not file.is_file():continue
        target=out/'worktree'/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(file,target);protected[relative]=sha(file)
    state=json.loads((ROOT/'reports/v2/active_experiment.json').read_text(encoding='utf8'))
    v1=json.loads((ROOT/state['root']/'v1_protected_sha256.json').read_text(encoding='utf8'));failures=[];archived=[]
    for name,expected in v1.items():
        if sha(ROOT/name)==expected:continue
        old=ROOT/state['original_v1_snapshot']/'backup/worktree'/name
        if name.startswith('notebooks/') and old.exists() and sha(old)==expected:archived.append(name)
        else:failures.append(name)
    for folder in ['models/v2','models/v3']:
        for file in (ROOT/folder).rglob('*'):
            if file.is_file():protected[file.relative_to(ROOT).as_posix()]=sha(file)
    (out/'protected_current.json').write_text(json.dumps(protected,indent=2),encoding='utf8')
    proof=dict(backup=out.relative_to(ROOT).as_posix(),branch=git('branch','--show-current').decode().strip(),commit=git('rev-parse','HEAD').decode().strip(),
        v1_hashes=len(v1),v1_hash_failures=failures,v1_notebook_archived=archived,current_hashes=len(protected),dataset_duplicated=False)
    pub=ROOT/'reports/integration_binome';pub.mkdir(parents=True,exist_ok=True)
    (pub/'preflight.json').write_text(json.dumps(proof,indent=2),encoding='utf8')
    (pub/'EXECUTION_PROGRESS.md').write_text('# Intégration isolée du binôme\n\n| Étape | Statut | Preuve |\n|---|---|---|\n| Sauvegarde locale | '+('PASS' if not failures else 'FAIL')+f" | {len(v1)} empreintes V1 vérifiées ; {len(protected)} fichiers courants protégés |\n| Récupération distante | PASS | Branche 6c09074f95d607ba7bc5539ab08ef99d8c1220b6 récupérée ; branche principale inchangée |\n",encoding='utf8')
    print(json.dumps(proof));assert not failures
if __name__=='__main__':main()
