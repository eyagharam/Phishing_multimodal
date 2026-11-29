"""Small resource/progress monitor and post-run sealing; no model fitting or push."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,json,subprocess,sys,time
import psutil
ROOT=Path(__file__).resolve().parents[2]
def read(path):
    try:return json.loads(path.read_text(encoding='utf8'))
    except (FileNotFoundError,json.JSONDecodeError):return {}
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--primary-root',required=True);args=parser.parse_args()
    primary=Path(args.primary_root);folder=ROOT/'integration_execution';peaks={};last_refresh=0
    while True:
        state=read(folder/'full_supervisor.json');stage=state.get('stage','starting')
        sample=dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,status=state.get('status','STARTING'),available_ram=psutil.virtual_memory().available)
        pid=state.get('child_pid');rss=0;count=0
        try:
            parent=psutil.Process(pid);processes=[parent]+parent.children(recursive=True)
            for p in processes:
                try:rss+=p.memory_info().rss;count+=1
                except psutil.Error:pass
        except (psutil.Error,TypeError):pass
        peaks[stage]=max(peaks.get(stage,0),rss);sample.update(rss_sum_bytes=rss,processes=count)
        (folder/'runtime_health.json').write_text(json.dumps(sample,indent=2),encoding='utf8')
        (folder/'memory_observed_peaks.json').write_text(json.dumps(dict(scope='Sum of RSS of stage child tree; shared pages may be counted twice; sampled every 10s, not exact private peak',stages=peaks),indent=2),encoding='utf8')
        chunks=ROOT/'data/processed/full_binome/chunks';clips=ROOT/'data/processed/full_binome/clip'
        progress=f"# FULL du binôme — suivi réel\n\nStatut : {sample['status']} ; étape : {stage}.\n\nBlocs extraction : {len(list(chunks.glob('features_*.parquet')))} ; blocs CLIP : {len(list(clips.glob('clip_*.npz')))}.\n\nRAM disponible : {sample['available_ram']/1e9:.2f} Go ; RSS cumulés de l’étape : {rss/1e9:.2f} Go. Ce dernier chiffre peut compter les pages partagées plusieurs fois.\n\nActualisé à {sample['utc']}. Le FULL n’est pas déclaré terminé avant PASS.\n"
        (folder/'LIVE_PROGRESS.md').write_text(progress,encoding='utf8')
        if time.time()-last_refresh>120:
            subprocess.run([sys.executable,str(primary/'scripts/integration_generate_audit.py')],cwd=primary,check=False);last_refresh=time.time()
        if state.get('status')=='PASS':
            output=ROOT/'resultats_a_renvoyer/v2'
            for script,options in [('seal_bundle.py',['--out',str(output)]),('review_shareable_results.py',['--out',str(output),'--package'])]:
                result=subprocess.run([sys.executable,str(ROOT/'scripts/integration'/script),*options],cwd=ROOT)
                if result.returncode:
                    (folder/'postprocessing_status.json').write_text(json.dumps(dict(status='PARTIAL',failed_stage=script)),encoding='utf8');break
            else:(folder/'postprocessing_status.json').write_text(json.dumps(dict(status='PASS_SHARE_REVIEW',push_performed=False,scientific_validation='PARTIAL')),encoding='utf8')
            subprocess.run([sys.executable,str(primary/'scripts/integration_generate_audit.py')],cwd=primary,check=False);return
        if state.get('status')=='FAIL':return
        time.sleep(10)
if __name__=='__main__':main()
