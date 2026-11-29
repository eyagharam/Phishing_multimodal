"""Pack v2.1 — réentraînement débiaisé à partir des caches v2 existants (aucune nouvelle extraction ni CLIP).

    python scripts/v2/run_v21.py --cache <dossier contenant features.parquet et clip/> --out resultats_a_renvoyer/v21

Le cache n'est que lu. Durée indicative : ~1 h sur 2 cœurs. Résultats agrégés uniquement.
"""
import argparse
import gc
from datetime import datetime,timezone
import hashlib
import importlib.metadata
import json
import logging
from pathlib import Path
import sys
import time
import traceback

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd

from src.v2 import modeling as M
from src.v2 import debias as D

log=logging.getLogger('pack')
CUTOFF='2026-08-01'
SOURCES=('src/v2/features.py','src/v2/modeling.py','src/v2/vision.py','src/url_guard.py','src/v2/debias.py','scripts/v2/run_v21.py','scripts/v2/run_v21_resume.py')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_clip(cache):
    files=sorted((cache/'clip').glob('clip_*.npz'))
    if not files:return None
    parts=[np.load(f) for f in files]
    return dict(ids=np.concatenate([p['ids'] for p in parts]),emb=np.concatenate([p['emb'] for p in parts]).astype(np.float32),
                brand=np.concatenate([p['brand'] for p in parts]).astype(np.float32),generic=np.concatenate([p['generic'] for p in parts]))


def protocols(df,seed):
    """P1 groupé, P2 temporel, P3 leave-one-source-out (identiques au pack v2)."""
    yield 'P1_groupe',M.grouped_split(df,(.7,.15,.15),seed),3,True
    cut=pd.Timestamp(CUTOFF,tz='UTC');before=(df.date<cut).to_numpy();after=(df.date>=cut).to_numpy()
    split=M.grouped_split(df,(.85,.15),seed,('train','val'),before)
    test=after&~df.group.isin(set(df.group[before])).to_numpy();split[test]='test'
    yield 'P2_temporel',split,3,False
    for source in sorted(df.source_name.dropna().unique()):
        held=(df.source_name==source).to_numpy();split=M.grouped_split(df,(.85,.15),seed,('train','val'),~held)
        test=held&~df.group.isin(set(df.group[~held])).to_numpy();split[test]='test'
        if test.sum()>=20:yield f'P3_sans_{source}',split,2,True


def main():
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--cache',required=True,help='dossier du cache v2 (features.parquet, clip/)')
    parser.add_argument('--out',default=str(ROOT/'resultats_a_renvoyer/v21'))
    parser.add_argument('--seed',type=int,default=0)
    parser.add_argument('--tau',type=float,default=D.TAU)
    parser.add_argument('--bootstrap',type=int,default=200)
    parser.add_argument('--threads',type=int,default=2)
    parser.add_argument('--min-text-groups',type=int,default=D.MIN_TEXT_GROUPS,help='vocabulaire TEXT : familles minimales par terme (test uniquement)')
    parser.add_argument('--partial',required=True,help='Original partial V2.1 results')
    args=parser.parse_args()
    D.MIN_TEXT_GROUPS=args.min_text_groups
    cache=Path(args.cache);out=Path(args.out);partial=Path(args.partial)
    if out.resolve()==partial.resolve() or out.exists():
        raise SystemExit('Use a NEW output directory, preserve original results.')
    if args.seed!=0 or args.tau!=D.TAU or args.min_text_groups!=D.MIN_TEXT_GROUPS:
        raise SystemExit('Original run used default scientific parameters.')
    previous=json.loads((partial/'status_v21.json').read_text(encoding='utf-8'))
    old=pd.read_csv(partial/'metrics_v21.csv')
    expected={(f'P3_sans_{source}',v) for source in ('benign_combined','benign_domains_6616','benign_platform_strict','openphish','usom') for v in ('REWEIGHT','DEBIAS_REWEIGHT')} - {('P3_sans_usom','DEBIAS_REWEIGHT')}
    completed={(p,v) for p,v in expected if str(previous.get(p+':'+v,'')).startswith('OK ') and len(old[(old.protocol==p)&(old.variant==v)])==22}
    if completed!=expected:
        raise SystemExit('Original P3 partial results do not match expected nine completed runs.')
    out.mkdir(parents=True)
    old[old.protocol.str.startswith('P3_')].to_csv(out/'preserved_p3_reference.csv',index=False)
    json.dump(dict(partial_status_sha256=sha(partial/'status_v21.json'),partial_metrics_sha256=sha(partial/'metrics_v21.csv'),reused=sorted(completed),method='P1/P2 retrained, P3 nine aggregate results reused; original default seed and hyperparameters'),open(out/'resume_provenance.json','w',encoding='utf-8'),indent=2)
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(message)s',
        handlers=[logging.StreamHandler(sys.stdout),logging.FileHandler(out/'run_v21.log',encoding='utf-8')])
    from threadpoolctl import threadpool_limits
    threadpool_limits(args.threads)
    status={};started=time.perf_counter()
    try:
        features=pd.read_parquet(cache/'features.parquet');clip=load_clip(cache)
        df,emb,cols=M.prepare(features,clip)
        del features,clip
        gc.collect()
        log.info('cache : %d scans, CLIP %s',len(df),'présent' if emb is not None else 'absent')
        metric_rows=old[old.apply(lambda row:(row.protocol,row.variant) in completed,axis=1)].to_dict('records');conf_rows=[];paired_rows=[];runs={};dropped={};served=None
        for p,v in sorted(completed):status[p+':'+v]=previous[p+':'+v]+' (reused aggregate)'
        pd.DataFrame(metric_rows).to_csv(out/'metrics_v21.csv',index=False)
        for protocol,split,folds,allow_pop in protocols(df,args.seed):
            variants=D.VARIANTS if protocol in ('P1_groupe','P2_temporel') else ('REWEIGHT','DEBIAS_REWEIGHT')
            for variant in variants:
                if (protocol,variant) in completed:
                    log.info('%s · %s : aggregate reused',protocol,variant);continue
                gc.collect()
                t=time.perf_counter();log.info('%s · %s',protocol,variant)
                try:
                    run=D.fit_protocol_v21(df,emb,cols,split,args.seed,folds,variant,allow_popularity=allow_pop,tau=args.tau)
                except ValueError as error:
                    log.info('%s %s infaisable : %s',protocol,variant,error);status[f'{protocol}:{variant}']='NOT_FEASIBLE';continue
                rows,_=M.evaluate(df,run,protocol,args.seed)
                metric_rows+=[dict(variant=variant,**r) for r in rows]
                dropped[f'{protocol}:{variant}']=run['dropped']
                if protocol in ('P1_groupe','P2_temporel'):
                    rows,quantiles=D.mondrian(df,run,'FUSION_STACK');conf_rows+=[dict(protocol=protocol,variant=variant,**r) for r in rows]
                    if protocol=='P1_groupe' and run['probe'] is not None:run['probe'].to_csv(out/'source_probe_P1.csv',index=False)
                    # Bootstrap only needs scores and indices. Export only needs fitted P1 BASE/DEBIAS.
                    if protocol=='P1_groupe' and variant in ('BASE','DEBIAS_REWEIGHT'):
                        for obj in run['fitted'].values():
                            if isinstance(obj,D.WModality):
                                obj.tfidf=None;obj.emb=None;obj.weights=None
                        runs[(protocol,variant)]=run
                    else:
                        runs[(protocol,variant)]={'scores':run['scores'],'idx':run['idx']}
                del run
                gc.collect()
                status[f'{protocol}:{variant}']=f'OK {time.perf_counter()-t:.0f}s'
                pd.DataFrame(metric_rows).to_csv(out/'metrics_v21.csv',index=False)
        for protocol in ('P1_groupe','P2_temporel'):
            base=runs.get((protocol,'BASE'))
            for variant in ('REWEIGHT','DEBIAS_REWEIGHT'):
                other=runs.get((protocol,variant))
                if base is None or other is None:continue
                for model in ('FUSION_STACK','FUSION_EARLY','URL','TECH'):
                    r=D.paired_ap(df,base,other,model,args.bootstrap,args.seed)
                    if r:paired_rows.append(dict(protocol=protocol,variant=variant,reference='BASE',**r))
        pd.DataFrame(conf_rows).to_csv(out/'conformal_mondrian.csv',index=False)
        pd.DataFrame(paired_rows).to_csv(out/'paired_ap_vs_base.csv',index=False)
        json.dump(dropped,open(out/'dropped_features.json','w',encoding='utf-8'),indent=1)
        json.dump({'missing_dropped_feature_lists_for_reused_runs':sorted(completed),'reason':'original run did not persist these lists'},open(out/'resume_limitations.json','w',encoding='utf-8'),indent=2)
        # Règle de service annoncée : validation P1 uniquement.
        y=df.label.to_numpy()
        def val_ap(variant):
            run=runs.get(('P1_groupe',variant))
            if run is None:return np.nan
            s=run['scores']['val']['FUSION_STACK'];ok=np.isfinite(s);return float(M.average_precision_score(y[run['idx']['val']][ok],s[ok]))
        choice={v:val_ap(v) for v in D.VARIANTS}
        served='DEBIAS_REWEIGHT' if np.isfinite(choice['DEBIAS_REWEIGHT']) and choice['DEBIAS_REWEIGHT']>=choice['BASE']-0.01 else 'BASE'
        json.dump(dict(rule='DEBIAS_REWEIGHT si AP validation P1 >= BASE - 0.01, sinon BASE',validation_ap=choice,served=served),
                  open(out/'serving_choice.json','w',encoding='utf-8'),indent=1)
        export(df,runs[('P1_groupe',served)],out,served,args)
        sanity(df,runs[('P1_groupe',served)],out)
        summary(out)
        status['global']='OK'
    except Exception as error:
        status['global']=f'FAILED {type(error).__name__}: {error}'[:500];status['trace']=traceback.format_exc()[-3000:]
        log.error('échec : %s',error)
    status['seconds']=round(time.perf_counter()-started,1)
    json.dump(status,open(out/'status_v21.json','w',encoding='utf-8'),indent=1)
    log.info('terminé : %s',status.get('global'))
    if status['global']!='OK':raise SystemExit(1)


def export(df,run,out,variant,args):
    import joblib
    folder=out/'models';folder.mkdir(parents=True,exist_ok=True);y=df.label.to_numpy();va=run['idx']['val']
    thresholds={m:M.best_threshold(y[va],run['scores']['val'][m]) for m in run['scores']['val']}
    _,quantiles=D.mondrian(df,run,'FUSION_STACK')
    f=run['fitted']
    bundle=dict(variant=variant,columns={k:f[k].cols for k in ('URL','URL+POP','HTML','TECH') if k in f},thresholds=thresholds,
        url=f['URL'].model,url_pop=f['URL+POP'].model if 'URL+POP' in f else None,html=f['HTML'].model,tech=f['TECH'].model,
        image=f['IMAGE'].model if 'IMAGE' in f else None,text=f['TEXT'].model if 'TEXT' in f else None,
        text_vectorizer=f['TEXT'].vectorizer if 'TEXT' in f else None,stack=f['FUSION_STACK'],stack_notext=f['FUSION_STACK_NOTEXT'],
        flags=M.FLAGS,conformal_quantiles=quantiles,dropped_features=run['dropped'],
        note=f'v2.1 {variant}, P1 graine {args.seed}. Vocabulaire TEXT limité aux termes présents dans ≥{D.MIN_TEXT_GROUPS} familles.')
    path=folder/'phishark_v21_bundle.joblib';joblib.dump(bundle,path,compress=3)
    manifest=dict(status='SEALED_LOCAL_TRAINING',bundle_filename=path.name,bundle_sha256=sha(path),variant=variant,
        created_utc=datetime.now(timezone.utc).isoformat(),source_sha256={s:sha(ROOT/s) for s in SOURCES},
        sklearn_version=importlib.metadata.version('scikit-learn'),open_clip_version=importlib.metadata.version('open_clip_torch'),
        torch_version=importlib.metadata.version('torch'),text_vocabulary_terms=len(bundle['text_vectorizer'].vocabulary_) if bundle['text_vectorizer'] else 0,
        min_text_groups=D.MIN_TEXT_GROUPS,tau=args.tau)
    json.dump(manifest,open(folder/'bundle_manifest.json','w',encoding='utf-8'),indent=1)
    json.dump(thresholds,open(folder/'thresholds.json','w',encoding='utf-8'),indent=1)


def sanity(df,run,out):
    from src.v2.features import url_features
    battery=pd.read_csv(ROOT/'resources/sanity_urls.csv');rows=[];y=df.label.to_numpy();va=run['idx']['val']
    feats=pd.DataFrame([url_features(u)[0] for u in battery.url])
    for name in ('URL','URL+POP'):
        model=run['fitted'].get(name)
        if model is None or model.model is None:continue
        t=M.best_threshold(y[va],run['scores']['val'][name]);s=model.model.predict_proba(feats[model.cols].to_numpy(np.float32))[:,1]
        rows+=[dict(model=name,category=c,expected=e,correct=(v>=t)==(e=='phishing')) for c,e,v in zip(battery.category,battery.expected,s)]
    frame=pd.DataFrame(rows)
    if len(frame):frame.groupby(['model','category'],sort=False).correct.agg(['size','sum']).rename(columns={'size':'n','sum':'correct'}).reset_index().to_csv(out/'sanity_urls_v21.csv',index=False)


def summary(out):
    m=pd.read_csv(out/'metrics_v21.csv');lines=['# Résultats v2.1 (agrégés)','',
        'Variants : BASE (v2), REWEIGHT (sources rééquilibrées), DEBIAS_REWEIGHT (sonde de source + rééquilibrage).','']
    keep=[c for c in ('AP','ROC_AUC','F1','recall','FPR','mean_score','n') if c in m]
    for protocol in sorted(m.protocol.unique()):
        part=m[m.protocol==protocol];part=part[part.cohort==('test_commun' if (part.cohort=='test_commun').any() else 'test_disponible')]
        part=part[part.model.isin(['URL','HTML','TEXT','TECH','IMAGE','FUSION_STACK','FUSION_STACK_NOTEXT','FUSION_EARLY','FUSION_MEAN'])]
        lines+=[f'## {protocol} ({part.cohort.iloc[0]})','',M.markdown(part[['variant','model']+keep].sort_values(['model','variant'])),'']
    for name,title in (('paired_ap_vs_base.csv','Différences appariées d’AP (variant − BASE), bootstrap par groupes'),
                       ('conformal_mondrian.csv','Prédiction conforme de Mondrian (couverture par classe)'),
                       ('serving_choice.json',None),('sanity_urls_v21.csv','Batterie de cohérence URL')):
        path=out/name
        if not path.is_file():continue
        if name.endswith('.json'):lines+=['## Choix du modèle servi','','```json',path.read_text(encoding='utf-8'),'```','']
        else:lines+=[f'## {title}','',M.markdown(pd.read_csv(path)),'']
    if (out/'source_probe_P1.csv').is_file():
        lines+=['## Caractéristiques les plus liées à la source (P1, train)','',M.markdown(pd.read_csv(out/'source_probe_P1.csv').head(25)),'']
    (out/'RESUME_v21.md').write_text('\n'.join(lines),encoding='utf-8')


if __name__=='__main__':main()
