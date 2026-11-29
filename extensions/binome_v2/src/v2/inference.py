"""Inférence v2 pour l'application : caractéristiques explicites, CLIP gelé et fusion apprise expliquée.

Les modèles v2 sont produits par le pack (scripts/v2/run_pack.py) chez la personne qui a le corpus.
Ils sont cherchés dans models/v2/ puis resultats_a_renvoyer/v2/models/. Sans eux, l'analyse
renvoie quand même les indices qui ne demandent aucun entraînement (marque reconnue par CLIP,
cohérence marque/domaine, structure du formulaire).
"""
from datetime import datetime,timezone
import io
import os
from pathlib import Path
import zipfile

import numpy as np

ROOT=Path(__file__).resolve().parents[2]
BUNDLE_PATHS=(ROOT/'models/v2/phishark_v2_bundle.joblib',ROOT/'resultats_a_renvoyer/v2/models/phishark_v2_bundle.joblib')
LABELS={'URL':'URL','HTML':'Structure HTML','TECH':'Mesures techniques','IMAGE':'Capture (CLIP)',
        'url__brand_impersonation':'Marque usurpée dans l’URL','html__title_brand_mismatch':'Marque du titre ≠ domaine',
        'html__login_form_brand_mismatch':'Formulaire de connexion d’une marque étrangère au domaine',
        'vis__brand_mismatch':'Marque reconnue sur la capture ≠ domaine','vis__brand_prob':'Confiance de la marque visuelle',
        'vis__generic_prob':'Page visuellement générique'}


def bundle_path():
    custom=os.environ.get('PHISHARK_V2_BUNDLE')
    for path in ((Path(custom),) if custom else ())+BUNDLE_PATHS:
        if path.is_file():return path
    return None


class V2Engine:
    def __init__(self,use_clip=True):
        self.path=bundle_path();self.bundle=None;self.use_clip=use_clip
        if self.path is not None:
            import joblib
            import json,hashlib,importlib.metadata
            manifest_file=self.path.parent/'bundle_manifest.json'
            if not manifest_file.is_file():raise RuntimeError('Bundle non scellé : vérifier sa provenance avant chargement.')
            manifest=json.loads(manifest_file.read_text(encoding='utf8'))
            if hashlib.sha256(self.path.read_bytes()).hexdigest()!=manifest['bundle_sha256']:raise RuntimeError('Empreinte du bundle incohérente')
            for name in ['src/v2/features.py','src/v2/modeling.py','src/url_guard.py','src/v2/vision.py']:
                if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=manifest['source_sha256'][name]:raise RuntimeError('Prétraitement différent du bundle évalué')
            if importlib.metadata.version('scikit-learn')!=manifest['sklearn_version']:raise RuntimeError('Version scikit-learn différente du bundle')
            adapter=manifest.get('inference_adapter_sha256')
            if adapter and hashlib.sha256(Path(__file__).read_bytes()).hexdigest()!=adapter:
                raise RuntimeError('Adaptateur différent de celui vérifié par la parité')
            if use_clip:
                for package,key in [('open_clip_torch','open_clip_version'),('torch','torch_version'),('torchvision','torchvision_version')]:
                    expected=manifest.get(key)
                    if expected and importlib.metadata.version(package)!=expected:
                        raise RuntimeError('Version différente du bundle : '+package)
                weights=manifest.get('encoder_weights')
                if weights:
                    relative=Path(weights['relative_cache_path'])
                    if relative.is_absolute() or '..' in relative.parts:raise RuntimeError('Chemin de poids invalide')
                    home=Path(os.environ.get('HF_HOME',ROOT/'data/model_cache/huggingface'))
                    checkpoint=home/'hub'/relative
                    digest=hashlib.sha256()
                    if not checkpoint.is_file():raise RuntimeError('Poids CLIP épinglés absents : préparer le cache public décrit dans REPRODUCIBILITY.md')
                    with checkpoint.open('rb') as stream:
                        for block in iter(lambda:stream.read(1024*1024),b''):digest.update(block)
                    if digest.hexdigest()!=weights['sha256']:raise RuntimeError('Poids CLIP différents de ceux évalués')
                    ref=home/'hub'/relative.parts[0]/'refs/main'
                    if ref.exists() and ref.read_text(encoding='utf8').strip()!=weights['snapshot']:
                        raise RuntimeError('Révision CLIP du cache différente du manifeste')
                    ref.parent.mkdir(parents=True,exist_ok=True)
                    if not ref.exists():ref.write_text(weights['snapshot'],encoding='utf8')
                    # This adapter serves the locally verified snapshot, without a network refresh.
                    os.environ['HF_HUB_OFFLINE']='1'
            self.bundle=joblib.load(self.path)  # fichier local produit par le pack du projet (source de confiance)

    @property
    def trained(self):return self.bundle is not None

    def visual(self,archive_path,registered):
        from src.v2.features import official
        from src.v2.vision import BRAND_THRESHOLD,encode,brand_names
        try:
            with zipfile.ZipFile(archive_path) as z:
                from PIL import Image
                with Image.open(io.BytesIO(z.read('artifacts/screenshot.png'))) as image:
                    image.thumbnail((1280,1280));image=image.convert('RGB')
        except Exception:return None
        emb,brands,generic=encode([image]);emb=emb.astype(np.float16).astype(np.float32);brands=brands.astype(np.float16).astype(np.float32);names=brand_names();i=int(brands[0].argmax());p=float(brands[0][i])
        brand=names[i] if p>=BRAND_THRESHOLD and p>float(generic[0]) else ''
        return dict(embedding=emb,brand=brand,brand_prob=p,generic_prob=float(generic[0]),
                    mismatch=float(bool(brand) and not official(brand,registered)),
                    top3=[(names[j],float(brands[0][j])) for j in np.argsort(-brands[0])[:3]])

    def predict_url(self,url):
        from src.v2.features import url_features
        from src.app_inference import validate_url
        import pandas as pd
        url=validate_url(url);result={}
        if not self.trained:return result
        row=pd.DataFrame([url_features(url)[0]])
        for name,key in [('URL','url'),('URL+POP','url_pop')]:
            model=self.bundle.get(key)
            if model is None:continue
            score=float(model.predict_proba(row[self.bundle['columns'][name]].to_numpy(np.float32))[0,1])
            threshold=float(self.bundle['thresholds'][name])
            result[name]=dict(score=score,threshold=threshold,decision='Phishing' if score>=threshold else 'Bénin',rule_override=False)
        return result

    def analyze(self,archive_path,url,scan_date=None):
        from src.v2.features import extract_one
        if scan_date is None:
            import json
            with zipfile.ZipFile(archive_path) as archive:
                meta=json.loads(archive.read('metadata.json')) if 'metadata.json' in archive.namelist() else {}
            scan_date=meta.get('created_at') or meta.get('captured_at') or meta.get('scan_created_at')
        # Unknown capture dates stay unknown; do not replace historical timestamps with today.
        row=extract_one(('local',str(archive_path),url,scan_date or ''))
        registered=row.get('group','');vis=self.visual(archive_path,registered) if self.use_clip else None
        row['avail__clip']=1. if vis else 0.
        row['vis__brand_prob']=vis['brand_prob'] if vis else np.nan
        row['vis__generic_prob']=vis['generic_prob'] if vis else np.nan
        row['vis__brand_mismatch']=vis['mismatch'] if vis else np.nan
        evidence=self.evidence(row,vis)
        result=dict(trained=self.trained,bundle=str(self.path) if self.path else None,evidence=evidence,
                    visual=None if not vis else {k:v for k,v in vis.items() if k!='embedding'})
        if self.trained:result.update(self.score(row,vis))
        return result

    def evidence(self,row,vis):
        """Indices lisibles, indépendants de tout modèle entraîné."""
        items=[]
        def add(condition,text,weight):
            if condition:items.append(dict(indice=text,sens=weight))
        add(row.get('url__brand_impersonation')==1,'Une marque connue apparaît dans le nom de domaine sans lui appartenir.','phishing')
        add(row.get('html__title_brand_mismatch')==1,'Le titre de la page cite une marque qui ne possède pas ce domaine.','phishing')
        add(row.get('html__login_form_brand_mismatch')==1,'Formulaire avec mot de passe sur une page se présentant comme une autre marque.','phishing')
        add(vis is not None and vis['mismatch']==1,f"La capture ressemble à la page de {vis['brand'] if vis else ''} (CLIP {vis['brand_prob']:.0%} ) alors que le domaine ne lui appartient pas." if vis else '','phishing')
        add((row.get('html__forms_action_external') or 0)>0,'Un formulaire envoie ses données vers un autre domaine.','phishing')
        add((row.get('html__inputs_password') or 0)>0,'La page demande un mot de passe.','neutre')
        add((row.get('html__inputs_financial') or 0)>0,'La page demande des informations bancaires.','phishing')
        add((row.get('html__iframes_hidden') or 0)>0,'Iframe cachée dans la page (fréquent aussi sur les sites légitimes).','neutre')
        age=row.get('tech__domain_age_days');age=np.nan if age is None else float(age)
        add(age is not None and np.isfinite(age) and age<90,f'Domaine enregistré très récemment ({age:.0f} jours).' if age==age else '','phishing')
        add(age is not None and np.isfinite(age) and age>5*365,f'Domaine ancien ({age/365:.0f} ans).' if age==age else '','bénin')
        add(vis is not None and not vis['brand'] and vis['generic_prob']>.5,'La capture ressemble à une page générique, sans marque reconnue.','neutre')
        return items

    def score(self,row,vis):
        from src.v2.modeling import FLAGS,meta_matrix
        import pandas as pd
        b=self.bundle;cols=b['columns'];frame=pd.DataFrame([row])
        for c in set(sum(cols.values(),[]))|set(FLAGS):
            if c not in frame:frame[c]=np.nan
        scores={}
        for name,key in (('URL','url'),('HTML','html'),('TECH','tech')):
            avail={'URL':'avail__url','HTML':'avail__html','TECH':'avail__tech'}[name]
            scores[name]=np.array([b[key].predict_proba(frame[cols[name]].to_numpy(np.float32))[0,1] if frame[avail].iloc[0]>0 else np.nan])
        scores['IMAGE']=np.array([b['image'].predict_proba(vis['embedding'])[0,1] if vis is not None and b.get('image') is not None else np.nan])
        head,names=b['stack_notext'];X=meta_matrix(frame,np.array([0]),scores,names)
        probability=float(head.predict_proba(X)[0,1]);threshold=float(b['thresholds']['FUSION_STACK_NOTEXT'])
        scaler,lr=head[0],head[-1];z=(X[0]-scaler.mean_)/scaler.scale_;terms=lr.coef_[0]*z
        labels=[f'{n}:{k}' for n in names for k in ('score','dispo')]+list(FLAGS)+[f'{f}:dispo' for f in FLAGS]
        contrib={}
        for label,value in zip(labels,terms):
            key=label.split(':')[0];contrib[LABELS.get(key,key)]=contrib.get(LABELS.get(key,key),0.)+float(value)
        return dict(probability=probability,threshold=threshold,decision='Phishing' if probability>=threshold else 'Bénin',
                    modality_scores={LABELS[k]:(None if not np.isfinite(v[0]) else float(v[0])) for k,v in scores.items()},
                    contributions=dict(sorted(contrib.items(),key=lambda kv:-abs(kv[1]))))
