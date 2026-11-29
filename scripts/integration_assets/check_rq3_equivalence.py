"""Check extraction parity on a small real pilot, after the FULL resource-heavy stages."""
from pathlib import Path
import argparse,json,os,sys,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import pandas as pd
import numpy as np

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',required=True);args=parser.parse_args()
    os.environ['PHISHARK_IDENTITY_MAP']=str(ROOT/'data/processed/integration_identity_map.parquet')
    os.environ['JAVA_HOME']='C:/Program Files/Java/jdk-17';os.environ['PATH']=os.environ['JAVA_HOME']+'/bin;'+os.environ['PATH']
    os.environ['PYSPARK_PYTHON']=sys.executable;os.environ['PYSPARK_DRIVER_PYTHON']=sys.executable
    from scripts.v2.run_pack import load_meta,tasks_of,run_extraction
    from src.v2.features import extract_one
    from pyspark.sql import SparkSession
    meta=load_meta(ROOT/'data/raw');tasks=tasks_of(meta.iloc[np.random.default_rng(0).permutation(len(meta))[:16]])
    def canonical(records):return pd.DataFrame(records).sort_values('scan_id').sort_index(axis=1).reset_index(drop=True)
    seq=canonical(run_extraction(tasks,1));multi=canonical(run_extraction(tasks,2))
    pd.testing.assert_frame_equal(seq,multi,check_exact=True)
    spark=(SparkSession.builder.master('local[2]').appName('phishark-extraction-parity-pilot')
        .config('spark.driver.memory','1g').config('spark.ui.enabled','false')
        .config('spark.executorEnv.PYTHONPATH',str(ROOT)).getOrCreate())
    try:
        spark.sparkContext.setLogLevel('ERROR')
        parallel=canonical(spark.sparkContext.parallelize(tasks,4).map(extract_one).collect())
        pd.testing.assert_frame_equal(seq,parallel,check_exact=True)
    finally:spark.stop()
    digest=hashlib.sha256(pd.util.hash_pandas_object(seq,index=False).values.tobytes()).hexdigest()
    proof=dict(status='PASS_PILOT_EQUIVALENCE',real_scans=len(seq),engines=['python_sequential','python_multiprocessing','spark_local'],
        all_columns_exactly_equal=True,result_sha256=digest,scope='16 real scans only; not a checksum of every timed FULL fraction',
        timing_scope='Timed pack writes pandas Parquet on driver for all engines; Spark JVM startup reported separately; local machine, not distributed cluster')
    proof['experiment_signature']=json.loads((Path(args.out)/'experiment_identity.json').read_text(encoding='utf8'))['signature']
    (Path(args.out)/'rq3_equivalence_pilot.json').write_text(json.dumps(proof,indent=2),encoding='utf8');print(json.dumps(proof))
if __name__=='__main__':main()
