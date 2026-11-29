"""Experiment/cache identity and preservation of audited site/content families."""
from pathlib import Path
from collections import Counter
import hashlib,json,os,re,subprocess
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def identity_file():
    value=os.environ.get('PHISHARK_IDENTITY_MAP')
    return Path(value) if value else None

def admissible_metadata(frame):
    path=identity_file()
    if path is None:return frame
    identity=pd.read_parquet(path).set_index('scan_id')
    valid=frame.scan_id.isin(identity.index);selected=frame.loc[valid].copy()
    if len(selected)==0:raise ValueError('Identity contract has no observations in this dataset')
    if not selected.label_id.astype(int).eq(selected.scan_id.map(identity.label_id).astype(int)).all():
        raise ValueError('Label mismatch with the preserved admissibility contract; no relabelling allowed')
    return selected

def bind_experiment(args,work,out):
    work=Path(work);out=Path(out);work.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    metadata=Path(args.data)/'phishark2026_public_metadata.csv'
    frame=pd.read_csv(metadata,dtype={'scan_id':str})
    frame=frame.sort_values('scan_id').reset_index(drop=True)
    if args.limit:
        keep=[g.sample(min(len(g),args.limit//2),random_state=0).index for _,g in frame.groupby('label_id')]
        frame=frame.loc[sorted(np.concatenate(keep))]
    frame=admissible_metadata(frame)
    stats=[]
    for scan in frame.scan_id:
        file=Path(args.data)/(str(scan)+'.zip')
        s=file.stat() if file.exists() else None
        stats.append((str(scan),s.st_size if s else None,s.st_mtime_ns if s else None))
    files=['src/v2/features.py','src/v2/modeling.py','src/v2/vision.py','src/v2/integration_integrity.py','scripts/v2/run_pack.py','src/url_guard.py','resources/url_guard_lists.json','resources/tranco_top10k.txt']
    config={k:getattr(args,k) for k in ['limit','workers','batch','seeds','bootstrap','fractions','repeats','spark_memory','no_clip','no_spark']}
    identity=identity_file()
    contract=dict(schema=1,metadata_sha256=sha(metadata),raw_file_stats_sha256=hashlib.sha256(json.dumps(stats).encode()).hexdigest(),
        n=len(frame),identity_map_sha256=sha(identity) if identity else None,sources={f:sha(ROOT/f) for f in files},configuration=config,
        commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip())
    signature=hashlib.sha256(json.dumps(contract,sort_keys=True).encode()).hexdigest()
    file=work/'experiment_identity.json'
    if file.exists():
        previous=json.loads(file.read_text(encoding='utf8'))
        if previous.get('signature')!=signature:raise RuntimeError('Cache contract mismatch: use distinct work/output directories; nothing was deleted or reused')
    else:file.write_text(json.dumps(dict(signature=signature,**contract),indent=2),encoding='utf8')
    (out/'experiment_identity.json').write_text(json.dumps(dict(signature=signature,n=len(frame),commit=contract['commit'],
        sources=contract['sources'],configuration=config,admissibility_and_group_contract=identity is not None),indent=2),encoding='utf8')

def strengthen_groups(features):
    frame=features.copy().reset_index(drop=True);parent=np.arange(len(frame))
    frame['registered_domain']=frame.group.fillna('').astype(str)
    def find(a):
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return int(a)
    def join_column(values):
        seen={}
        for i,value in enumerate(values):
            if value is None or value=='':continue
            if value in seen:
                a,b=find(i),find(seen[value]);parent[max(a,b)]=min(a,b)
            else:seen[value]=i
    join_column(frame.group.fillna('').astype(str))
    path=identity_file()
    if path is not None:
        identity=pd.read_parquet(path).set_index('scan_id')
        if not frame.scan_id.isin(identity.index).all():raise ValueError('An observation bypassed admissibility filtering')
        join_column(frame.scan_id.map(identity.group_id).astype(str))
    text=(frame.title.fillna('')+' '+frame.text.fillna('')).str.lower().str.replace(r'\s+',' ',regex=True).str.strip()
    join_column([hashlib.sha256(t.encode()).hexdigest() if t else '' for t in text])
    # Conservative bag-of-word identity, independent of labels and before any vocabulary fitting.
    signatures=[]
    for t in text:
        words=Counter(re.findall(r'(?u)\b[^\W\d_]{2,}\b',t))
        signatures.append(hashlib.sha256(json.dumps(sorted(words.items())).encode()).hexdigest() if words else '')
    join_column(signatures)
    frame['group']=['family_'+str(find(i)) for i in range(len(frame))]
    frame.attrs['identity_policy']='Registered tenants + preserved verified families + nonempty exact text/token bags; not an exhaustive new near-image audit'
    return frame
