"""Durable isolated-stage launcher; full execution is gated by real smoke evidence."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,ctypes,json,os,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[2]
def save(path,value):path.write_text(json.dumps(value,indent=2,ensure_ascii=False),encoding='utf8')
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--phase',choices=['smoke','full'],required=True)
    parser.add_argument('--until',choices=['extract','clip','train','spark','report'],default='report');args=parser.parse_args()
    private=ROOT/'integration_execution';private.mkdir(exist_ok=True)
    smoke=ROOT/'resultats_smoke_binome'
    if args.phase=='full':
        proof=json.loads((smoke/'audited_gate.json').read_text(encoding='utf8'))
        if proof['status']!='PASS':raise RuntimeError('FULL requires the completed actual smoke gate')
    work=ROOT/'data/processed'/('smoke_binome' if args.phase=='smoke' else 'full_binome')
    out=smoke if args.phase=='smoke' else ROOT/'resultats_a_renvoyer/v2'
    out.mkdir(parents=True,exist_ok=True)
    env=dict(os.environ,PHISHARK_V2_WORK=str(work),PHISHARK_V2_OUT=str(out),
        PHISHARK_IDENTITY_MAP=str(ROOT/'data/processed/integration_identity_map.parquet'),
        HF_HOME=str(ROOT/'data/model_cache/huggingface'),TORCH_HOME=str(ROOT/'data/model_cache/torch'),
        HF_HUB_DISABLE_XET='1',PYTHONUTF8='1',PYTHONIOENCODING='utf-8',PYTHONHASHSEED='0',
        OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',NUMEXPR_NUM_THREADS='2',
        JAVA_HOME='C:/Program Files/Java/jdk-17')
    env['PATH']=env['JAVA_HOME']+'/bin;'+env['PATH']
    options=['--data',str(ROOT/'data/raw'),'--workers','2','--batch','4','--spark-memory','1g']
    options+=['--limit','2000','--seeds','0','--bootstrap','20','--fractions','0.1','--repeats','1'] if args.phase=='smoke' else ['--seeds','0,1,2','--bootstrap','200','--fractions','0.05,0.1,0.25,0.5','--repeats','3']
    stages=['machine','extract','clip','train','spark','report'];stages=stages[:stages.index(args.until)+1]
    state_file=private/(args.phase+'_supervisor.json');start=time.time()
    if os.name=='nt':ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    try:
        for step in stages:
            state=dict(status='RUNNING',phase=args.phase,stage=step,supervisor_pid=os.getpid(),utc=datetime.now(timezone.utc).isoformat(),elapsed_seconds=time.time()-start)
            log=private/(args.phase+'_'+step+'.log')
            with log.open('a',encoding='utf8') as stream:
                process=subprocess.Popen([sys.executable,'-u',str(ROOT/'scripts/v2/run_pack.py'),step,*options],cwd=ROOT,env=env,
                    stdout=stream,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
                state['child_pid']=process.pid;save(state_file,state)
                print('RUNNING',args.phase,step,'PID',process.pid,flush=True)
                code=process.wait()
            saved=json.loads((out/'status.json').read_text(encoding='utf8')) if (out/'status.json').exists() else {}
            if code or saved.get(step,{}).get('status')!='OK':
                save(state_file,dict(**{k:v for k,v in state.items() if k!='status'},status='FAIL',returncode=code,log=str(log)))
                raise SystemExit(code or 1)
        if args.until!='report':save(state_file,dict(status='PARTIAL',phase=args.phase,completed_through=args.until));return
        import pandas as pd,numpy as np
        features=pd.read_parquet(work/'features.parquet');models=out/'models/phishark_v2_bundle.joblib'
        clip_parts=sorted((work/'clip').glob('clip_*.npz'));clip_n=sum(len(np.load(p)['ids']) for p in clip_parts)
        metrics=pd.read_csv(out/'metrics_all.csv');complete=set(['URL','HTML','TEXT','TECH','IMAGE','FUSION_MEAN','FUSION_STACK'])<=set(metrics.model)
        gate=dict(status='PASS' if models.exists() and clip_n>0 and complete else 'FAIL',phase=args.phase,n=len(features),clip_rows=clip_n,
            identity_groups=int(features.group.nunique()),all_stages_completed=True,scientific_status='PARTIAL',
            note='Execution gate only: not a security certificate; group families, source shift and conformal assumptions remain explicit')
        save(out/'audited_gate.json',gate);save(state_file,dict(status=gate['status'],phase=args.phase,n=len(features),elapsed_seconds=time.time()-start))
        if gate['status']!='PASS':raise SystemExit(1)
        print('AUDITED_EXECUTION_COMPLETED',json.dumps(gate),flush=True)
    finally:
        if os.name=='nt':ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
if __name__=='__main__':main()
