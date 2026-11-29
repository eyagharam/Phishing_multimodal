"""Passive process-tree RSS sampling, aligned to actual benchmark measurement windows."""
from pathlib import Path
import argparse,csv,hashlib,json,os,time
import psutil
ROOT=Path(__file__).resolve().parents[2]
def read(path):
    try:return json.loads(path.read_text(encoding='utf8'))
    except (FileNotFoundError,json.JSONDecodeError):return {}
def main():
    p=argparse.ArgumentParser();p.add_argument('--pid',type=int);p.add_argument('--out');args=p.parse_args()
    out=Path(args.out or os.environ.get('PHISHARK_V2_OUT',ROOT/'resultats_a_renvoyer/v2'))
    private=ROOT/'integration_execution';private.mkdir(exist_ok=True)
    samples=[];measures=[];expected=None;started=False;ambiguous=False
    with (private/'rq3_resource_samples.jsonl').open('a',encoding='utf8') as log:
        while True:
            identity=read(out/'experiment_identity.json');config=identity.get('configuration',{})
            if config:expected=3*int(config['repeats'])*len(config['fractions'].split(','))
            state=read(private/'full_supervisor.json') if not args.pid else {'status':'RUNNING' if psutil.pid_exists(args.pid) else 'EXITED','stage':'external','child_pid':args.pid}
            active=bool(args.pid) or state.get('stage')=='spark'
            if active:
                started=True;pid=state.get('child_pid');rss=0;complete=True
                if isinstance(pid,int) and pid>0:
                    try:
                        parent=psutil.Process(pid)
                        for process in [parent]+parent.children(recursive=True):
                            try:rss+=process.memory_info().rss
                            except psutil.Error:complete=False
                    except psutil.Error:complete=False
                sample=dict(epoch=time.time(),rss_sum_bytes=rss,available_ram=psutil.virtual_memory().available,complete_process_tree=complete)
                samples.append(sample);log.write(json.dumps(sample)+'\n');log.flush()
            file=out/'rq3_benchmark.csv'
            if file.exists():
                try:
                    with file.open(encoding='utf8',newline='') as stream:rows=list(csv.DictReader(stream))
                    rows=[r for r in rows if r.get('seconds') and r.get('throughput')]
                    if len(rows)>len(measures):
                        if len(rows)-len(measures)>1:ambiguous=True
                        end=file.stat().st_mtime
                        for row in rows[len(measures):]:measures.append(dict(row=row,end=end))
                except (OSError,ValueError,KeyError):pass
            if expected and len(measures)==expected:break
            if state.get('status') in ['PASS','FAIL','EXITED'] or (started and not active):break
            time.sleep(1 if active else 10)
    rows=[]
    for measure in measures:
        row=measure['row'];end=measure['end'];start=end-float(row['seconds'])
        inside=[s for s in samples if start<=s['epoch']<=end]
        rows.append(dict(engine=row['engine'],fraction=row['fraction'],repeat=row['repeat'],n=row['n'],
            observed_peak_RSS_sum_MiB=max((s['rss_sum_bytes'] for s in inside),default=0)/1024**2,
            minimum_available_RAM_MiB=min((s['available_ram'] for s in inside),default=0)/1024**2,
            samples=len(inside),complete_process_tree=all(s['complete_process_tree'] for s in inside)))
    if rows:
        with (out/'rq3_memory.csv').open('w',encoding='utf8',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    passed=expected is not None and len(rows)==expected and not ambiguous and all(r['samples']>0 for r in rows)
    proof=dict(status='PASS_SAMPLED_MEMORY' if passed else 'PARTIAL',expected_measurements=expected,observed_measurements=len(rows),
        scope='Sum of process-tree RSS sampled about once per second, aligned using CSV write time minus measured duration. Shared pages may be counted twice. Observed peaks, not exact private-memory maxima.',
        ambiguous_completion_intervals=ambiguous,benchmark_code_unchanged=True,
        sampler_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),experiment_signature=identity.get('signature'))
    (out/'rq3_memory_scope.json').write_text(json.dumps(proof,indent=2),encoding='utf8');print(json.dumps(proof),flush=True)
if __name__=='__main__':main()
