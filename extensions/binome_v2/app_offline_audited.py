"""Offline, explicitly separate interface for the audited companion FULL bundle."""
from pathlib import Path
import io,json,os,tempfile,zipfile
ROOT=Path(__file__).resolve().parent
os.environ.setdefault('HF_HOME',str(ROOT/'data/model_cache/huggingface'))
os.environ.setdefault('TORCH_HOME',str(ROOT/'data/model_cache/torch'))
OUT=ROOT/'resultats_a_renvoyer/v2'

def inspect_archive(payload):
    if len(payload)>32*1024**2:raise ValueError('Archive limitée à 32 Mio compressés.')
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        if sum(x.file_size for x in archive.infolist())>128*1024**2:raise ValueError('Archive trop volumineuse après décompression.')
        if len(archive.infolist())>1000:raise ValueError('Trop de fichiers dans cette capture.')
        if len(archive.namelist())!=len(set(archive.namelist())):raise ValueError('Noms de fichiers ZIP ambigus.')
        if 'metadata.json' not in archive.namelist():raise ValueError('metadata.json absent.')
        meta=json.loads(archive.read('metadata.json'))
        if not isinstance(meta,dict):raise ValueError('Métadonnées invalides.')
    return meta

def main():
    import pandas as pd
    import streamlit as st
    from src.url_guard import check_url
    st.set_page_config(page_title='PhiShark · étude CLIP/stacking',layout='wide')
    st.title('PhiShark2026 · pack CLIP et stacking audité')
    st.caption('Étude complémentaire distincte des CNN V1/V2. Analyse hors ligne, sans visite de l’URL.')
    validation=OUT/'completed_validation.json';parity=OUT/'inference_parity.json';manifest=OUT/'models/bundle_manifest.json'
    required=[(validation,'PASS_TECHNICAL_CHECKS'),(parity,'PASS_TECHNICAL_PARITY')]
    if not manifest.is_file() or any(not p.is_file() or json.loads(p.read_text(encoding='utf8')).get('status')!=s for p,s in required):
        st.info('FULL en cours ou contrôles finaux non terminés. Le modèle smoke n’est pas servi dans cette interface.')
        return
    proof=json.loads(manifest.read_text(encoding='utf8'));os.environ['PHISHARK_V2_BUNDLE']=str(OUT/'models/phishark_v2_bundle.joblib')
    st.caption('Bundle P1 graine 0 · empreinte '+proof['bundle_sha256'][:16]+' · seuils gelés sur validation.')
    @st.cache_resource(show_spinner=False)
    def engine(fingerprint,use_clip=True):
        from src.v2.inference import V2Engine
        return V2Engine(use_clip=use_clip)
    url_tab,zip_tab,metrics_tab=st.tabs(['URL : modèle et règle séparés','Capture multimodale locale','Résultats sauvegardés'])
    with url_tab:
        with st.form('learned_url'):
            url=st.text_input('URL à analyser',value='https://www.facebook.com/')
            submitted=st.form_submit_button('Calculer les scores URL')
        if submitted:
            try:
                learned=engine(proof['bundle_sha256'],False).predict_url(url)
                st.dataframe(pd.DataFrame([dict(Modèle=k,Score_brut=v['score'],Seuil=v['threshold'],Classe_prédite=v['decision']) for k,v in learned.items()]),hide_index=True)
                guard=check_url(url)
                st.write('Règle heuristique séparée :',guard['verdict'])
                st.caption('La règle ne remplace pas les scores ci-dessus. Un domaine connu peut être compromis ; ce résultat n’est pas une certification de sécurité.')
            except (ValueError,RuntimeError,OSError) as error:st.error(str(error))
    with zip_tab:
        with st.form('offline_capture'):
            uploaded=st.file_uploader('ZIP PhiShark local',type=['zip'])
            explicit=st.text_input('URL si absente de metadata.json')
            submitted=st.form_submit_button('Analyser la capture locale')
        if submitted:
            try:
                if uploaded is None:raise ValueError('Sélectionner une archive locale.')
                data=uploaded.getvalue();meta=inspect_archive(data)
                target=meta.get('target_url') or meta.get('target') or meta.get('url') or explicit
                if not isinstance(target,str) or not target:raise ValueError('Renseigner l’URL de cette capture.')
                from src.app_inference import validate_url
                target=validate_url(target)
                with tempfile.TemporaryDirectory(prefix='phishark-offline-') as temp:
                    file=Path(temp)/'capture.zip';file.write_bytes(data)
                    with st.spinner('Extraction locale et scores des modalités…'):result=engine(proof['bundle_sha256']).analyze(file,target)
                st.metric('Stacking sans TEXT · classe prédite',result['decision'])
                st.write(f"Score brut {result['probability']:.6f} ; seuil gelé {result['threshold']:.6f}")
                st.dataframe(pd.DataFrame([dict(Modalité=k,Score_brut=v,Disponible=v is not None) for k,v in result['modality_scores'].items()]),hide_index=True)
                st.bar_chart(pd.Series(result['contributions'],name='Contribution au logit'))
                st.caption('Les contributions sont celles de la tête logistique sur scores, disponibilités et indices ; elles ne décrivent pas causalement les pixels ou le HTML.')
                if result.get('visual'):st.json(result['visual'])
                for item in result.get('evidence',[]):st.write('• '+item['indice'])
                st.caption('Les ensembles conformes sont évalués dans le rapport mais ne sont pas exportés dans ce bundle ; aucune garantie de couverture n’est appliquée à cette capture.')
            except (ValueError,RuntimeError,OSError,zipfile.BadZipFile,KeyError,TypeError) as error:st.error(str(error))
    with metrics_tab:
        st.caption('Résultats internes sauvegardés. P1, P2 et les autres versions ont des populations différentes.')
        metrics=pd.read_csv(OUT/'metrics_all.csv');st.dataframe(metrics,hide_index=True)

if __name__=='__main__':main()
