"""Bounded JVM smoke test, separate from the real-data Parquet benchmark."""
from pathlib import Path
from datetime import datetime,timezone
import json,os,sys,time,traceback
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'))
os.environ['PYSPARK_PYTHON']=sys.executable
os.environ['PYSPARK_DRIVER_PYTHON']=sys.executable
os.environ['SPARK_LOCAL_IP']='127.0.0.1'
from pyspark.sql import SparkSession,functions as F

def main():
    folder=ROOT/'artifacts/soutenance_readiness'/('spark_probe_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    folder.mkdir(parents=True)
    status=dict(status='STARTED',scope='Synthetic JVM smoke test only; not a PhiShark benchmark',master='local[1]',heap='512m',networks_trained=False)
    spark=None
    try:
        start=time.perf_counter()
        spark=(SparkSession.builder.master('local[1]').appName('PhiSharkSoutenanceSmoke')
            .config('spark.driver.memory','512m').config('spark.executor.memory','512m')
            .config('spark.driver.host','127.0.0.1').config('spark.driver.bindAddress','127.0.0.1')
            .config('spark.ui.enabled','false').config('spark.sql.shuffle.partitions','1').getOrCreate())
        status['startup_seconds']=time.perf_counter()-start
        spark.sparkContext.setLogLevel('ERROR')
        start=time.perf_counter()
        result=spark.range(10000).select((F.col('id')%2).alias('label')).groupBy('label').count().orderBy('label').collect()
        assert [r['count'] for r in result]==[5000,5000]
        status.update(status='PASS',spark_version=spark.version,query_seconds=time.perf_counter()-start,synthetic_rows=10000)
    except Exception as error:
        status.update(status='FAIL',error_type=type(error).__name__,reason=str(error)[:1800])
        (folder/'traceback.txt').write_text(traceback.format_exc(),encoding='utf8')
    finally:
        if spark is not None:spark.stop()
        (folder/'status.json').write_text(json.dumps(status,indent=2),encoding='utf8')
    print(json.dumps(status))

if __name__=='__main__':main()
