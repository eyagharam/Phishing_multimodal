"""Resume the existing isolated V2, preserving completed evidence and a sealed test."""
from pathlib import Path
from datetime import datetime,timezone
import json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'))
import psutil

def main():
    state=json.loads((ROOT/'reports/v2/active_experiment.json').read_text(encoding='utf8'));out=ROOT/state['root']
    stages=[('neural','v2_neural.py',out/'neural_stage.json'),
            ('url_deep_enrichment','v2_train_url_enriched.py',out/'url_enrichment_stage.json'),
            ('technical_selection','v2_tech_selected.py',out/'neural/U4_semantic_values_mlp/complete.json'),
            ('html_baseline','v2_html_baseline.py',out/'baselines/U2_word_tfidf/complete.json'),
            ('controls','v2_controlled_url.py',out/'controlled_url_design.json'),
            ('temporal_check','v2_temporal_check.py',out/'temporal_v2_status.json'),
            ('temporal_light','v2_temporal_light.py',out/'temporal_light_execution.json'),
            ('external_identities','v2_check_external_integrity.py',out/'external_identity_checks.json'),
            ('fusion_evaluation','v2_fusion_evaluate.py',out/'evaluation_stage.json'),
            ('postfreeze_diagnostics','v2_finalize_diagnostics.py',out/'postfreeze_diagnostics.json'),
            ('scientific_outputs','v2_scientific_outputs.py',out/'scientific_outputs.json'),
            ('package','v2_package_models.py',ROOT/'models/v2_candidate/manifest.json'),
            ('interface_parity','v2_check_and_promote.py',ROOT/'models/v2/manifest.json')]
    for stage,script,marker in stages:
        release=ROOT/'models/v2/manifest.json'
        if stage in ['package','interface_parity'] and release.exists():
            deployed=json.loads(release.read_text(encoding='utf8'))
            if deployed.get('experiment')==state['experiment_id']:
                print('RESUME skip already verified deployment',stage,flush=True);continue
            print('Deployment preserved for another experiment; new results remain isolated',flush=True)
            (out/'deployment_pending_review.json').write_text(json.dumps(dict(status='PARTIAL',reason='Another V2 release is active; no overwrite'),indent=2),encoding='utf8')
            continue
        if marker.exists():print('RESUME skip completed',stage,flush=True);continue
        # Never start a second writer over an encoder that is already running.
        while True:
            existing=[]
            for p in psutil.process_iter(['cmdline','cwd']):
                try:
                    if p.pid!=psutil.Process().pid and p.info['cwd'] and Path(p.info['cwd']).resolve()==ROOT and any(Path(a).name==script for a in p.info['cmdline'] or []):existing.append(p.pid)
                except (psutil.Error,OSError):pass
            if not existing:break
            print('Waiting for existing',script,existing,flush=True);time.sleep(15)
        if marker.exists():continue
        log=out/(stage+'_console.log')
        with log.open('a',encoding='utf8') as stream:
            process=subprocess.Popen([sys.executable,'-u',str(ROOT/'scripts'/script)],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT)
            print('START',stage,'pid',process.pid,flush=True);code=process.wait()
        if code or not marker.exists():
            failure=dict(status='FAIL',stage=stage,returncode=code,log=log.relative_to(ROOT).as_posix(),utc=datetime.now(timezone.utc).isoformat())
            (out/'continuation_status.json').write_text(json.dumps(failure,indent=2),encoding='utf8');print(json.dumps(failure),flush=True);raise SystemExit(1)
        subprocess.run([sys.executable,str(ROOT/'scripts/v2_refresh_reports.py')],cwd=ROOT,check=True)
        print('COMPLETED',stage,flush=True)
    (out/'continuation_status.json').write_text(json.dumps(dict(status='PASS_EXECUTION',scientific_validation='PARTIAL'),indent=2),encoding='utf8')
    print('ALL_V2_COMPUTATION_STAGES_COMPLETED',flush=True)

if __name__=='__main__':main()
