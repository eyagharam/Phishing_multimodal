"""JSON bridge to the audited offline pack; no fitting, HTTP calls or label changes."""
from pathlib import Path
import contextlib, json, math, os, sys

def main():
    extension=Path(sys.argv[1]).resolve()
    expected=Path(__file__).resolve().parents[1]/'extensions/binome_v2'
    if extension!=expected.resolve(): raise ValueError('Extension inattendue.')
    sys.path.insert(0,str(extension))
    request=json.load(sys.stdin)
    output=extension/'resultats_a_renvoyer/v2'
    for name,status in [('completed_validation.json','PASS_TECHNICAL_CHECKS'),('inference_parity.json','PASS_TECHNICAL_PARITY')]:
        if json.loads((output/name).read_text(encoding='utf8'))['status']!=status:
            raise RuntimeError('Contrôles FULL incomplets : '+name)
    os.environ['PHISHARK_V2_BUNDLE']=str(output/'models/phishark_v2_bundle.joblib')
    os.environ['HF_HOME']=str(extension/'data/model_cache/huggingface')
    os.environ['TORCH_HOME']=str(extension/'data/model_cache/torch')
    from src.v2.inference import V2Engine, LABELS
    from src.url_guard import check_url
    from src.app_inference import validate_url
    def decision(score, threshold):
        if not math.isfinite(float(score)) or not 0<=float(score)<=1: raise ValueError('Score invalide.')
        return dict(score=float(score),threshold=float(threshold),decision='Phishing' if score>=threshold else 'Bénin',
            predicted_class=int(score>=threshold),security_verdict_established=False,score_calibrated_as_risk=False)
    if request['kind']=='url':
        url=validate_url(request['url']); engine=V2Engine(use_clip=False); raw=engine.predict_url(url)
        models={key:decision(value['score'],value['threshold']) for key,value in raw.items()}
        highlights=['URL']; modalities=['URL']; contributions={}
    elif request['kind']=='live':
        # Capture produite par src/live_capture.py : même extraction que l'entraînement, plus indices et carte d'occlusion.
        import base64,io,zipfile
        from PIL import Image
        from src.v2.explain_visual import occlusion_map
        file=Path(request['path']);url=validate_url(request['url'])
        engine=V2Engine();raw=engine.analyze(file,url)
        inverse={value:key for key,value in LABELS.items()}
        models={inverse.get(key,key):decision(value,engine.bundle['thresholds'][inverse.get(key,key)]) for key,value in raw['modality_scores'].items()
            if value is not None and math.isfinite(float(value))}
        models['FUSION_STACK_NOTEXT']=decision(raw['probability'],raw['threshold'])
        heatmap=None
        if engine.bundle.get('image') is not None:
            with zipfile.ZipFile(file) as archive:
                if 'artifacts/screenshot.png' in archive.namelist():
                    with Image.open(io.BytesIO(archive.read('artifacts/screenshot.png'))) as image:
                        result=occlusion_map(image,engine.bundle['image'])
                    heatmap=dict(base_score=result['base_score'],deltas=result['deltas'],png=base64.b64encode(result['png']).decode())
        return dict(input_kind='live',url=url,models=models,model_version='BINOME_FULL',experiment_id='P1_groupe_seed0',
            highlights=['FUSION_STACK_NOTEXT'],modalities_present=[name for name in models if name!='FUSION_STACK_NOTEXT'],
            contributions=raw.get('contributions',{}),evidence=raw.get('evidence',[]),visual=raw.get('visual'),
            guard=check_url(url),heatmap=heatmap,network_access=True,ground_truth=None,combinations={},
            model_display_names={'URL':'HGB URL','HTML':'HGB structure HTML','TECH':'HGB technique','IMAGE':'CLIP gelé + logistique',
                'FUSION_STACK_NOTEXT':'Stacking CLIP/HTML/technique/URL sans TEXT'},
            warnings=['Capture live : format PhiShark reproduit, mesures techniques approximatives (voir conditions de capture).'])
    elif request['kind']=='archive':
        from app_offline_audited import inspect_archive
        file=Path(request['path']);meta=inspect_archive(file.read_bytes())
        stored=meta.get('target_url') or meta.get('target') or meta.get('url')
        fallback=request.get('url','')
        if stored and fallback and validate_url(stored)!=validate_url(fallback):
            raise ValueError('L’URL fournie diffère de celle de la capture.')
        url=validate_url(stored or fallback)
        engine=V2Engine(); raw=engine.analyze(file,url)
        inverse={value:key for key,value in LABELS.items()}
        models={inverse.get(key,key):decision(value,engine.bundle['thresholds'][inverse.get(key,key)]) for key,value in raw['modality_scores'].items()
            if value is not None and math.isfinite(float(value))}
        models['FUSION_STACK_NOTEXT']=decision(raw['probability'],raw['threshold'])
        highlights=['FUSION_STACK_NOTEXT'];modalities=[name for name in models if name!='FUSION_STACK_NOTEXT']
        contributions=raw.get('contributions',{})
    else: raise ValueError('Type de requête inconnu.')
    return dict(input_kind='url_only' if request['kind']=='url' else 'capture',url=url,models=models,
        model_version='BINOME_FULL',experiment_id='P1_groupe_seed0',highlights=highlights,
        model_display_names={'URL':'HGB URL','URL+POP':'HGB URL + popularité','HTML':'HGB structure HTML',
            'TECH':'HGB technique','IMAGE':'CLIP gelé + logistique','FUSION_STACK_NOTEXT':'Stacking CLIP/HTML/technique/URL sans TEXT'},
        combinations={},modalities_present=modalities,network_access=False,ground_truth=None,
        guard=check_url(url),contributions=contributions,
        warnings=['Scores expérimentaux ; garde-fou informatif uniquement. Les sources et classes du corpus restent confondues.'])

if __name__=='__main__':
    try:
        with contextlib.redirect_stdout(sys.stderr): result=main()
        print(json.dumps(result,ensure_ascii=False,allow_nan=False))
    except Exception as error:
        print(json.dumps({'error':str(error)},ensure_ascii=False));sys.exit(1)
