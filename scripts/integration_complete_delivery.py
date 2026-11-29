"""Durable completion queue. Never trains again or commits the running experiment branch."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,os,re,shutil,subprocess,sys,time,zipfile
import psutil
ROOT=Path(__file__).resolve().parents[1];PARTNER=ROOT.parent/'PhiShark-Binome-V2'
PRIVATE=ROOT/'artifacts/integration_binome/completion';PRIVATE.mkdir(parents=True,exist_ok=True)
PUB=ROOT/'reports/integration_binome';OUT=PARTNER/'resultats_a_renvoyer/v2'
PARTNER_PY=PARTNER/'.venv/Scripts/python.exe'
RUNTIME_PY=Path('C:/Users/pc/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
NODE=Path('C:/Users/pc/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe')
MY_ENV=Path('C:/Users/pc/anaconda3/envs/my_env/python.exe')
COORDINATOR_CODE_SHA256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
def read(path):
    try:return json.loads(path.read_text(encoding='utf8'))
    except (FileNotFoundError,json.JSONDecodeError):return {}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def state(stage,status='RUNNING',**extra):
    value=dict(status=status,stage=stage,pid=os.getpid(),utc=datetime.now(timezone.utc).isoformat(),coordinator_source_sha256=COORDINATOR_CODE_SHA256,**extra)
    (PRIVATE/'status.json').write_text(json.dumps(value,indent=2),encoding='utf8');print(json.dumps(value),flush=True)
    if stage!='waiting_for_FULL_and_postchecks':
        with (PRIVATE/'status_refresh.log').open('a',encoding='utf8') as stream:
            subprocess.run([str(PARTNER_PY),str(ROOT/'scripts/integration_generate_audit.py')],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,check=False)
def run(name,command,cwd=ROOT,env=None):
    receipt=PRIVATE/(name+'.json')
    if read(receipt).get('status')=='PASS':print('Already completed',name,flush=True);return
    state(name)
    with (PRIVATE/(name+'.log')).open('a',encoding='utf8') as stream:
        result=subprocess.run([str(x) for x in command],cwd=cwd,env=dict(os.environ,**(env or {})),stdout=stream,stderr=subprocess.STDOUT)
    if result.returncode:raise RuntimeError(name+' failed; inspect '+str(PRIVATE/(name+'.log')))
    receipt.write_text(json.dumps(dict(status='PASS',utc=datetime.now(timezone.utc).isoformat()),indent=2),encoding='utf8')
def prepare_local_commit():
    import pandas as pd
    review=read(OUT/'share_review.json')
    if review.get('status')!='PASS_SHARE_REVIEW':raise RuntimeError('No shareable result receipt')
    base='6c09074f95d607ba7bc5539ab08ef99d8c1220b6';branch='results-binome-v2-20261128'
    prefix=Path('resultats_a_renvoyer/v2_audite')
    folder=ROOT.parent/'PhiShark-Binome-Results'
    def git(*args,cwd=ROOT):return subprocess.check_output(['git',*args],cwd=cwd,text=True,stderr=subprocess.STDOUT).strip()
    if not folder.exists():
        # A separate results worktree keeps both the primary dirty worktree and the execution HEAD intact.
        git('worktree','add','-b',branch,str(folder),base)
    if git('branch','--show-current',cwd=folder)!=branch:raise RuntimeError('Unexpected publication branch')
    existing=read(PRIVATE/'publication.json')
    if existing.get('commit') and git('rev-parse','HEAD',cwd=folder)!=existing['commit']:raise RuntimeError('Publication HEAD changed')
    if git('status','--porcelain',cwd=folder):raise RuntimeError('Publication worktree has local changes; nothing overwritten or committed')
    if existing.get('commit'):
        (PUB/'PUBLICATION_STATUS.json').write_text(json.dumps(existing,indent=2),encoding='utf8');return existing
    files=[]
    for item in review['files']:
        source=OUT/item['file']
        if sha(source)!=item['sha256']:raise RuntimeError('Reviewed artifact changed: '+item['file'])
        relative=prefix/item['file'];target=folder/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target);files.append(relative.as_posix())
    (PUB/'PUBLICATION_CONTENTS.md').write_text('''# Contenu du commit de résultats

Les résultats audités sont placés dans `resultats_a_renvoyer/v2_audite/`. Ce chemin distinct empêche leur chargement automatique par l’ancien adaptateur non corrigé de la branche de base. Le dossier FULL local original reste `resultats_a_renvoyer/v2/` dans le worktree d’exécution.

Le commit contient uniquement les résultats autorisés, le bundle contrôlé, son manifeste, un instantané des sources auditées et les rapports. Pour servir ce bundle, suivre `REPRODUCIBILITY.md` et reconstruire les sources exactes dans un dossier neuf. Aucun CNN historique ni code applicatif de la branche de base n’est remplacé silencieusement. Aucun corpus, HTML brut, screenshot, identifiant de scan ou log brut n’est inclus. La publication distante reste bloquée jusqu’à une autorisation spécifique.
''',encoding='utf8')
    extra=[OUT/'share_review.json']+list(PUB.glob('*.md'))+[PUB/'verified_full_summary.json']
    meta=pd.read_csv(PARTNER/'data/raw/phishark2026_public_metadata.csv',dtype={'scan_id':str})
    private_ids=set(meta.scan_id);private_urls=set(meta.target_url.dropna().astype(str))
    public_urls=set(pd.read_csv(PARTNER/'resources/sanity_urls.csv').url)
    for source in extra:
        text=source.read_text(encoding='utf8')
        urls=set(re.findall(r'https?://[^\s\"<>|,]+',text))
        if ((urls&private_urls)-public_urls) or any(scan in text for scan in private_ids):raise RuntimeError('Private corpus value in '+source.name)
        if re.search(r'\b(?:gh[pousr]_[A-Za-z0-9]{25,}|AKIA[A-Z0-9]{16}|sk-[A-Za-z0-9]{32,})\b',text):raise RuntimeError('Secret pattern in '+source.name)
        relative=(prefix/'share_review.json' if source.name=='share_review.json' else Path('reports/integration_binome')/source.name)
        target=folder/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text,encoding='utf8');files.append(relative.as_posix())
    if not existing.get('commit'):
        git('add','-f','--',*files,cwd=folder)
        staged=git('diff','--cached','--name-only',cwd=folder).splitlines()
        if set(staged)-set(files):raise RuntimeError('Unexpected staged files; no commit permitted')
        git('commit','-m','results: add audited PhiShark FULL companion experiments',cwd=folder)
        existing=dict(status='COMMITTED',branch=branch,commit=git('rev-parse','HEAD',cwd=folder),files=len(staged),results_directory=prefix.as_posix(),push_performed=False)
        (PRIVATE/'publication.json').write_text(json.dumps(existing,indent=2),encoding='utf8')
    existing['push_status']='BLOCKED_PERMISSION'
    existing['push_performed']=False
    (PRIVATE/'publication.json').write_text(json.dumps(existing,indent=2),encoding='utf8')
    (PUB/'PUBLICATION_STATUS.json').write_text(json.dumps(existing,indent=2),encoding='utf8');return existing

def main():
    parser=argparse.ArgumentParser();parser.parse_args()
    state('waiting_for_FULL_and_postchecks')
    try:
        missing_supervisor=0
        while True:
            full=read(PARTNER/'integration_execution/full_supervisor.json');post=read(PARTNER/'integration_execution/postprocessing_status.json')
            if full.get('status')=='RUNNING' and full.get('supervisor_pid'):
                missing_supervisor=0 if psutil.pid_exists(full['supervisor_pid']) else missing_supervisor+1
                if missing_supervisor>=3:raise RuntimeError('FULL supervisor is no longer alive; no automatic restart or false completion')
            if full.get('status')=='FAIL':raise RuntimeError('FULL failed; no report or model promotion permitted')
            if full.get('status')=='PASS' and post.get('status')=='PARTIAL':raise RuntimeError('FULL postprocessing failed: '+str(post.get('failed_stage')))
            if full.get('status')=='PASS' and post.get('status')=='PASS_SHARE_REVIEW':break
            time.sleep(20)
        run('paired_comparison',[PARTNER_PY,'scripts/integration/compare_frozen_versions.py','--primary-root',ROOT],PARTNER)
        run('reproducible_source_snapshot',[PARTNER_PY,'scripts/integration_snapshot_sources.py'])
        run('review_extended_exports',[PARTNER_PY,'scripts/integration/review_shareable_results.py','--out',OUT,'--package'],PARTNER)
        run('scientific_synthesis',[PARTNER_PY,'scripts/integration_finalize_results.py'])
        run('package_extension',[PARTNER_PY,'scripts/integration_package_extension.py'])
        run('extension_parity',[PARTNER_PY,PARTNER/'scripts/integration/check_inference_parity.py','--phase','full','--verify-only'],ROOT/'extensions/binome_v2',
            env=dict(PHISHARK_INFERENCE_SOURCE_ROOT=str(ROOT/'extensions/binome_v2'),PHISHARK_PRIVATE_DATA_ROOT=str(PARTNER)))
        run('notebook_presentation',[MY_ENV,'scripts/verify_presentation.py'])
        run('offline_restitution',[MY_ENV,'scripts/export_final_restitution.py'])
        run('primary_tests',[MY_ENV,'scripts/run_project_tests.py','tests','-q','--junitxml='+str(PRIVATE/'primary_tests.xml')])
        run('partner_tests',[PARTNER_PY,'-m','pytest','tests/test_integration_hardening.py','tests/test_url_guard.py','tests/test_v2_pack.py','tests/test_interface.py','tests/test_audited_offline.py','-q','--junitxml='+str(PRIVATE/'partner_tests.xml')],PARTNER)
        run('latex_sources',[MY_ENV,'scripts/build_latex_report.py'])
        run('latex_compile',['powershell','-NoProfile','-File',ROOT/'scripts/compile_latex_report.ps1'])
        run('latex_render',[RUNTIME_PY,'scripts/inspect_latex_pdf.py'])
        run('latex_validation',[RUNTIME_PY,'scripts/validate_latex_report.py'])
        run('oral_source',[MY_ENV,'scripts/prepare_soutenance_15min.py'])
        run('slides',[NODE,'--max-old-space-size=512','scripts/build_soutenance_15min.mjs','--publish'])
        run('preservation',[PARTNER_PY,'scripts/integration_recheck_preservation.py'])
        run('refresh_reports',[PARTNER_PY,'scripts/integration_generate_audit.py'])
        state('publication_results')
        publication=prepare_local_commit()
        state('automated_delivery_completed',status='PASS_AUTOMATED_DELIVERY',publication=publication,
            scientific_validation='PARTIAL',human_rehearsal_measured=False,
            final_new_PDF_pages_and_slides_need_agent_visual_review=True)
        subprocess.run([str(PARTNER_PY),str(ROOT/'scripts/integration_generate_audit.py')],cwd=ROOT,check=True)
    except Exception as error:
        state('completion_interrupted',status='FAIL',reason=str(error));raise
if __name__=='__main__':main()
