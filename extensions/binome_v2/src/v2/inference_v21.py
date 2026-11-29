"""Inférence du bundle v2.1 (DEBIAS_REWEIGHT) servi selon la règle annoncée, avec comparaison v2.

Réutilise le moteur v2 scellé (extraction, CLIP épinglé, indices) sans le modifier, puis applique le
bundle v2.1 : têtes URL/HTML/TECH/IMAGE débiaisées, TEXT à vocabulaire public et fusion FUSION_STACK.
Le bundle est vérifié (empreinte, sources, version de scikit-learn) avant tout chargement.
"""
import hashlib
import importlib.metadata
import json
from pathlib import Path
import zipfile

import numpy as np

from src.v2.inference import LABELS,V2Engine

ROOT=Path(__file__).resolve().parents[2]
FOLDER=ROOT/'resultats_a_renvoyer/v21_completed/models'
CHECKED=('src/v2/features.py','src/v2/modeling.py','src/v2/vision.py','src/url_guard.py','src/v2/debias.py')
NAMES={**LABELS,'TEXT':'Texte visible'}


def available():
    return (FOLDER/'bundle_manifest.json').is_file() and (FOLDER/'phishark_v21_bundle.joblib').is_file()


class V21Engine:
    def __init__(self):
        manifest=json.loads((FOLDER/'bundle_manifest.json').read_text(encoding='utf8'))
        path=FOLDER/manifest['bundle_filename']
        if hashlib.sha256(path.read_bytes()).hexdigest()!=manifest['bundle_sha256']:raise RuntimeError('Empreinte du bundle v2.1 incohérente')
        for name in CHECKED:
            if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=manifest['source_sha256'][name]:
                raise RuntimeError('Prétraitement différent du bundle v2.1 évalué : '+name)
        if importlib.metadata.version('scikit-learn')!=manifest['sklearn_version']:raise RuntimeError('Version scikit-learn différente du bundle v2.1')
        import joblib
        self.manifest=manifest;self.bundle=joblib.load(path)  # bundle local scellé produit par le pack du projet
        self.base=V2Engine()                                    # moteur v2 scellé : extraction, CLIP épinglé, indices

    def analyze(self,archive_path,url):
        from src.v2.features import extract_one
        with zipfile.ZipFile(archive_path) as archive:
            meta=json.loads(archive.read('metadata.json')) if 'metadata.json' in archive.namelist() else {}
        scan_date=meta.get('created_at') or meta.get('captured_at') or meta.get('scan_created_at') or ''
        row=extract_one(('local',str(archive_path),url,scan_date))
        vis=self.base.visual(archive_path,row.get('group',''))
        row['avail__clip']=1. if vis else 0.
        row['vis__brand_prob']=vis['brand_prob'] if vis else np.nan
        row['vis__generic_prob']=vis['generic_prob'] if vis else np.nan
        row['vis__brand_mismatch']=vis['mismatch'] if vis else np.nan
        result=dict(evidence=self.base.evidence(row,vis),visual=None if not vis else {k:v for k,v in vis.items() if k!='embedding'})
        result.update(self.score(row,vis))
        v2=self.base.score(row,vis)
        result['comparison_v2']=dict(probability=v2['probability'],threshold=v2['threshold'],decision=v2['decision'])
        return result

    def score(self,row,vis):
        import pandas as pd
        from src.v2.modeling import FLAGS,meta_matrix
        b=self.bundle;cols=b['columns'];frame=pd.DataFrame([row])
        for c in set(sum(cols.values(),[]))|set(FLAGS):
            if c not in frame:frame[c]=np.nan
        scores={}
        for name,key,avail in (('URL','url','avail__url'),('HTML','html','avail__html'),('TECH','tech','avail__tech')):
            model=b.get(key)
            ok=model is not None and frame[avail].iloc[0]>0
            scores[name]=np.array([model.predict_proba(frame[cols[name]].to_numpy(np.float32))[0,1] if ok else np.nan])
        doc=(str(row.get('title') or '')+' '+str(row.get('text') or '')).strip()
        text_ok=b.get('text') is not None and b.get('text_vectorizer') is not None and row.get('avail__html',0)>0 and doc
        scores['TEXT']=np.array([b['text'].predict_proba(b['text_vectorizer'].transform([doc]))[0,1] if text_ok else np.nan])
        image_ok=vis is not None and b.get('image') is not None
        emb=vis['embedding'].astype(np.float16).astype(np.float32) if image_ok else None
        scores['IMAGE']=np.array([b['image'].predict_proba(emb)[0,1] if image_ok else np.nan])
        head,names=b['stack'];X=meta_matrix(frame,np.array([0]),scores,names)
        probability=float(head.predict_proba(X)[0,1]);threshold=float(b['thresholds']['FUSION_STACK'])
        scaler,lr=head[0],head[-1];terms=lr.coef_[0]*(X[0]-scaler.mean_)/scaler.scale_
        labels=[f'{n}:{k}' for n in names for k in ('score','dispo')]+list(FLAGS)+[f'{f}:dispo' for f in FLAGS]
        contributions={}
        for label,value in zip(labels,terms):
            key=NAMES.get(label.split(':')[0],label.split(':')[0]);contributions[key]=contributions.get(key,0.)+float(value)
        thresholds={k:float(b['thresholds'][k]) for k in ('URL','HTML','TECH','TEXT','IMAGE') if k in b['thresholds']}
        return dict(probability=probability,threshold=threshold,decision='Phishing' if probability>=threshold else 'Bénin',
                    modality_scores={k:(None if not np.isfinite(v[0]) else float(v[0])) for k,v in scores.items()},
                    modality_thresholds=thresholds,image_head=b.get('image'),
                    contributions=dict(sorted(contributions.items(),key=lambda kv:-abs(kv[1]))))
