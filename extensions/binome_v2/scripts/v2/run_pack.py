"""Pack d'expériences PhiShark2026 v2 — une commande, reprise automatique, résultats agrégés uniquement.

    python scripts/v2/run_pack.py all --data data/raw

Étapes (relançables séparément) : machine, extract, clip, train, spark, report.
Données intermédiaires privées : data/processed/v2/ (ne jamais partager).
Résultats à renvoyer : resultats_a_renvoyer/v2/ (métriques, tableaux, figures, modèles tabulaires).
"""
import argparse
import json
import logging
import os
from pathlib import Path
import platform
import sys
import time
import traceback

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
os.environ.setdefault('PYTHONPATH',str(ROOT))
import numpy as np
import pandas as pd

WORK=Path(os.environ.get('PHISHARK_V2_WORK',ROOT/'data/processed/v2'))
OUT=Path(os.environ.get('PHISHARK_V2_OUT',ROOT/'resultats_a_renvoyer/v2'))
CHUNK=2000
TEMPORAL_CUTOFF='2026-08-01'
log=logging.getLogger('pack')


# ----------------------------------------------------------------------------- utilitaires
def setup_logging():
    OUT.mkdir(parents=True,exist_ok=True)
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(message)s',
        handlers=[logging.StreamHandler(sys.stdout),logging.FileHandler(OUT/'run.log',encoding='utf-8')])


def save_json(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,default=str),encoding='utf-8')


def load_meta(data,limit=None):
    frame=pd.read_csv(Path(data)/'phishark2026_public_metadata.csv',dtype={'scan_id':str},low_memory=False)
    frame=frame.sort_values('scan_id').reset_index(drop=True)
    frame['path']=[str(Path(data)/f'{s}.zip') for s in frame.scan_id]
    frame['date']=pd.to_datetime(frame.scan_created_at,format='mixed',utc=True,errors='coerce')
    if limit:
        keep=[g.sample(min(len(g),limit//2),random_state=0).index for _,g in frame.groupby('label_id')]
        frame=frame.loc[sorted(np.concatenate(keep))]
    from src.v2.integration_integrity import admissible_metadata
    return admissible_metadata(frame).reset_index(drop=True)


def tasks_of(meta):
    return list(zip(meta.scan_id,meta.path,meta.target_url.fillna(''),meta.scan_created_at.astype(str)))


# ----------------------------------------------------------------------------- étape machine
def step_machine(args):
    import psutil,shutil
    mem=psutil.virtual_memory()
    info=dict(python=sys.version,platform=platform.platform(),cpu_logical=os.cpu_count(),
        ram_total_gb=round(mem.total/1e9,2),ram_available_gb=round(mem.available/1e9,2),
        disk_free_gb=round(shutil.disk_usage(ROOT).free/1e9,2),java=shutil.which('java') is not None)
    for module in ('torch','sklearn','open_clip','pyspark','pyarrow'):
        try:info[module]=__import__(module).__version__
        except Exception:info[module]=None
    save_json(OUT/'machine.json',info);log.info('machine %s',info)


# ----------------------------------------------------------------------------- étape extract
def run_extraction(tasks,workers):
    from multiprocessing import Pool
    from src.v2.features import extract_one
    if workers<=1:return [extract_one(t) for t in tasks]
    with Pool(workers) as pool:return pool.map(extract_one,tasks,chunksize=16)


def step_extract(args):
    meta=load_meta(args.data,args.limit);tasks=tasks_of(meta)
    folder=WORK/'chunks';folder.mkdir(parents=True,exist_ok=True);timing=[]
    for start in range(0,len(tasks),CHUNK):
        target=folder/f'features_{start//CHUNK:04d}.parquet'
        if target.is_file():continue
        t=time.perf_counter();rows=run_extraction(tasks[start:start+CHUNK],args.workers)
        pd.DataFrame(rows).to_parquet(target,index=False)
        timing.append(dict(start=start,n=len(rows),seconds=time.perf_counter()-t,workers=args.workers))
        log.info('extract %d/%d (%.1fs)',min(start+CHUNK,len(tasks)),len(tasks),timing[-1]['seconds'])
    if timing:pd.DataFrame(timing).to_csv(OUT/'extract_timing.csv',mode='a',index=False,header=not (OUT/'extract_timing.csv').is_file())
    features=pd.concat([pd.read_parquet(p) for p in sorted(folder.glob('features_*.parquet'))],ignore_index=True)
    features=features.merge(meta[['scan_id','label_id','source_name','date']],on='scan_id',how='inner')
    from src.v2.integration_integrity import strengthen_groups
    features=strengthen_groups(features)
    features.to_parquet(WORK/'features.parquet',index=False)
    errors=features.error.fillna('').str.split(';').explode().replace('',np.nan).dropna().value_counts().to_dict()
    save_json(OUT/'extract_summary.json',dict(n=len(features),columns=int(features.shape[1]),errors=errors,
        availability={c:float(features[c].mean()) for c in features if c.startswith('avail__')}))
    log.info('features %s',features.shape)


# ----------------------------------------------------------------------------- étape clip
def step_clip(args):
    import io,zipfile
    from concurrent.futures import ThreadPoolExecutor
    import torch
    from PIL import Image
    from src.v2.vision import encode,brand_names
    torch.set_num_threads(2)
    meta=load_meta(args.data,args.limit);folder=WORK/'clip';folder.mkdir(parents=True,exist_ok=True)

    def read(path):
        try:
            with zipfile.ZipFile(path) as z:
                with Image.open(io.BytesIO(z.read('artifacts/screenshot.png'))) as image:
                    image.thumbnail((1280,1280));return image.convert('RGB')
        except Exception:return None

    pool=ThreadPoolExecutor(4)
    for start in range(0,len(meta),CHUNK):
        target=folder/f'clip_{start//CHUNK:04d}.npz'
        if target.is_file():continue
        part=meta.iloc[start:start+CHUNK];t=time.perf_counter();ids=[];embs=[];brands=[];generic=[]
        for i in range(0,len(part),args.batch):
            # Stream only one batch; 2000 decoded screenshots can exceed physical RAM.
            images=list(pool.map(read,part.path.iloc[i:i+args.batch]))
            batch=[(s,im) for s,im in zip(part.scan_id.iloc[i:i+args.batch],images) if im is not None]
            if not batch:continue
            e,b,g=encode([im for _,im in batch])
            ids+= [s for s,_ in batch];embs.append(e.astype(np.float16));brands.append(b.astype(np.float16));generic.append(g)
        np.savez(target,ids=np.array(ids),emb=np.concatenate(embs) if embs else np.zeros((0,512),np.float16),
                 brand=np.concatenate(brands) if brands else np.zeros((0,len(brand_names())),np.float16),
                 generic=np.concatenate(generic) if generic else np.zeros(0))
        log.info('clip %d/%d (%.1fs)',min(start+CHUNK,len(meta)),len(meta),time.perf_counter()-t)


def load_clip():
    files=sorted((WORK/'clip').glob('clip_*.npz'))
    if not files:return None
    parts=[np.load(f) for f in files]
    return dict(ids=np.concatenate([p['ids'] for p in parts]),emb=np.concatenate([p['emb'] for p in parts]).astype(np.float32),
                brand=np.concatenate([p['brand'] for p in parts]).astype(np.float32),generic=np.concatenate([p['generic'] for p in parts]))


# ----------------------------------------------------------------------------- étape train
def step_train(args):
    from src.v2 import modeling
    features=pd.read_parquet(WORK/'features.parquet')
    clip=load_clip()
    if clip is None:log.info('CLIP absent : la modalité image est ignorée')
    results=modeling.run_all(features,clip,OUT,seeds=args.seeds,bootstrap=args.bootstrap,cutoff=TEMPORAL_CUTOFF,
                             sanity_file=ROOT/'resources/sanity_urls.csv')
    log.info('train terminé : %s',results)


# ----------------------------------------------------------------------------- étape spark (RQ3)
def step_spark(args):
    import shutil,tempfile
    meta=load_meta(args.data,args.limit);tasks=tasks_of(meta);rng=np.random.default_rng(0)
    order=rng.permutation(len(tasks));rows=[];status=dict(spark='NOT_RUN')
    fractions=[float(f) for f in args.fractions.split(',')]

    def write(records):
        with tempfile.TemporaryDirectory() as d:pd.DataFrame(records).to_parquet(Path(d)/'x.parquet',index=False)

    def measure(engine,fraction,workers,function):
        subset=[tasks[i] for i in order[:max(1,int(len(tasks)*fraction))]]
        for repeat in range(args.repeats):
            t=time.perf_counter();records=function(subset);write(records);seconds=time.perf_counter()-t
            rows.append(dict(engine=engine,fraction=fraction,n=len(subset),workers=workers,repeat=repeat,seconds=seconds,
                             throughput=len(subset)/seconds))
            log.info('rq3 %s fraction=%.2f n=%d workers=%d %.1fs',engine,fraction,len(subset),workers,seconds)
            pd.DataFrame(rows).to_csv(OUT/'rq3_benchmark.csv',index=False)

    for f in fractions:measure('python_sequential',f,1,lambda s:run_extraction(s,1))
    for f in fractions:measure('python_multiprocessing',f,args.workers,lambda s:run_extraction(s,args.workers))
    try:
        if shutil.which('java') is None:raise RuntimeError('Java introuvable (installer un JDK 17 et l’ajouter au PATH)')
        os.environ['PYSPARK_PYTHON']=sys.executable;os.environ['PYSPARK_DRIVER_PYTHON']=sys.executable
        from pyspark.sql import SparkSession
        from src.v2.features import extract_one
        t=time.perf_counter()
        spark=(SparkSession.builder.master(f'local[{args.workers}]').appName('phishark-rq3')
               .config('spark.driver.memory',args.spark_memory).config('spark.ui.enabled','false')
               .config('spark.executorEnv.PYTHONPATH',str(ROOT)).getOrCreate())
        startup=time.perf_counter()-t;sc=spark.sparkContext;sc.setLogLevel('ERROR')
        status=dict(spark='OK',jvm_startup_seconds=startup,version=spark.version,master=f'local[{args.workers}]',memory=args.spark_memory)
        for f in fractions:measure('spark_local',f,args.workers,lambda s:sc.parallelize(s,args.workers*4).map(extract_one).collect())
        spark.stop()
    except Exception as error:
        status=dict(spark='FAILED',reason=f'{type(error).__name__}: {error}'[:500])
        log.info('spark indisponible : %s',status['reason'])
    save_json(OUT/'rq3_spark_status.json',status)
    if status.get('spark')=='FAILED':raise RuntimeError('Spark benchmark failed; inspect rq3_spark_status.json')


# ----------------------------------------------------------------------------- étape report
def step_report(args):
    from src.v2 import modeling
    modeling.write_summary(OUT)


STEPS=dict(machine=step_machine,extract=step_extract,clip=step_clip,train=step_train,spark=step_spark,report=step_report)


def main():
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('step',choices=list(STEPS)+['all'])
    parser.add_argument('--data',default=str(ROOT/'data/raw'))
    parser.add_argument('--workers',type=int,default=max(1,min(6,(os.cpu_count() or 2)-1)))
    parser.add_argument('--limit',type=int,default=None,help='sous-échantillon pour un essai rapide')
    parser.add_argument('--batch',type=int,default=32)
    parser.add_argument('--seeds',default='0,1,2')
    parser.add_argument('--bootstrap',type=int,default=200)
    parser.add_argument('--fractions',default='0.05,0.1,0.25,0.5')
    parser.add_argument('--repeats',type=int,default=1)
    parser.add_argument('--spark-memory',default='2g')
    parser.add_argument('--no-clip',action='store_true');parser.add_argument('--no-spark',action='store_true')
    args=parser.parse_args();args.seeds=[int(s) for s in args.seeds.split(',')]
    from src.v2.integration_integrity import bind_experiment
    bind_experiment(args,WORK,OUT)
    setup_logging()
    order=['machine','extract','clip','train','spark','report'] if args.step=='all' else [args.step]
    if args.no_clip and 'clip' in order:order.remove('clip')
    if args.no_spark and 'spark' in order:order.remove('spark')
    status={}
    if (OUT/'status.json').is_file():status=json.loads((OUT/'status.json').read_text(encoding='utf-8'))
    for name in order:
        if status.get(name,{}).get('status')=='OK':
            log.info('reprise : étape %s déjà terminée pour ce contrat',name);continue
        t=time.perf_counter();log.info('=== étape %s',name)
        try:
            STEPS[name](args);status[name]=dict(status='OK',seconds=round(time.perf_counter()-t,1))
        except Exception as error:
            status[name]=dict(status='FAILED',error=f'{type(error).__name__}: {error}'[:500],trace=traceback.format_exc()[-2000:])
            log.error('étape %s en échec : %s',name,error)
            if name in ('extract',):save_json(OUT/'status.json',status);raise
        save_json(OUT/'status.json',status)
    log.info('terminé : %s',{k:v['status'] for k,v in status.items()})
    if any(v.get('status')=='FAILED' for v in status.values()):raise SystemExit(1)


if __name__=='__main__':main()
