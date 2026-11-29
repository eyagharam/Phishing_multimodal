"""Technical resource-sampler test with a timed fixture, never a dataset benchmark."""
from pathlib import Path
import json,shutil,subprocess,sys
ROOT=Path(__file__).resolve().parents[1];PARTNER=ROOT.parent/'PhiShark-Binome-V2'
def main():
    folder=ROOT/'artifacts/integration_binome/observer_validation';out=folder/'fixture_results'
    out.mkdir(parents=True,exist_ok=True);script=folder/'scripts/integration/sample_benchmark_resources.py';script.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(ROOT/'scripts/integration_assets/sample_benchmark_resources.py',script)
    (out/'experiment_identity.json').write_text(json.dumps(dict(signature='SYNTHETIC_TIMING_FIXTURE_ONLY',configuration=dict(repeats=1,fractions='0.1'))),encoding='utf8')
    worker=folder/'timed_fixture.py'
    worker.write_text('''from pathlib import Path
import csv,sys,time
out=Path(sys.argv[1]);rows=[];allocated=bytearray(10*1024*1024)
for engine in ['python_sequential','python_multiprocessing','spark_local']:
    start=time.perf_counter();time.sleep(2);seconds=time.perf_counter()-start
    rows.append(dict(engine=engine,fraction=.1,n=1,workers=1,repeat=0,seconds=seconds,throughput=1/seconds))
    with (out/'rq3_benchmark.csv').open('w',encoding='utf8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
''',encoding='utf8')
    python=PARTNER/'.venv/Scripts/python.exe'
    process=subprocess.Popen([str(python),str(worker),str(out)])
    try:
        result=subprocess.run([str(python),str(script),'--pid',str(process.pid),'--out',str(out)],check=True,capture_output=True,text=True)
        process.wait(timeout=10)
    finally:
        if process.poll() is None:process.terminate();process.wait(timeout=10)
    proof=json.loads((out/'rq3_memory_scope.json').read_text(encoding='utf8'))
    assert proof['status']=='PASS_SAMPLED_MEMORY',proof
    result=dict(status='PASS_TECHNICAL_FIXTURE',synthetic_timing_fixture=True,not_an_ML_or_Spark_experiment=True,observed_measurements=proof['observed_measurements'])
    (folder/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result))
if __name__=='__main__':main()
