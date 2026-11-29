"""PhiShark2026 local research demo. Start with python -m streamlit run app.py."""
from pathlib import Path
import json
import sys
import zipfile

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'.runtime'))
sys.path.insert(0,str(ROOT))
import pandas as pd
import streamlit as st
from src.app_inference import InferenceEngine,example_scans,project_results

st.set_page_config(page_title='PhiShark2026 — test local',page_icon='🛡️',layout='wide')
st.markdown('''<style>
.block-container {max-width:1160px;padding-top:2rem;}
h1,h2,h3 {color:#10243c;}
[data-testid="stMetric"] {background:#fff;border:1px solid #dfe7ef;border-radius:14px;padding:18px;}
.eyebrow {color:#149a91;font-size:.78rem;font-weight:700;letter-spacing:.14em;}
</style>''',unsafe_allow_html=True)
st.markdown('<div class="eyebrow">PROJET ACADÉMIQUE · DÉMONSTRATION LOCALE</div>',unsafe_allow_html=True)
st.title('PhiShark2026')
st.write('Teste les modèles entraînés sur une adresse ou sur les preuves capturées d’une page.')
st.caption('Prototype de recherche : prédictions expérimentales, sans verdict de sécurité établi. Aucune visite du site saisi.')

MODEL_NAMES={'U1':'CNN URL','U2':'CNN HTML','U3':'CNN screenshot','U4':'MLP technique',
             'M1':'Moyenne des probabilités','M2':'Fusion des embeddings'}

V2_AVAILABLE=(ROOT/'models/v2/manifest.json').is_file()
V3_AVAILABLE=(ROOT/'models/v3/manifest.json').is_file()
from src.companion_inference import available as companion_available
BINOME_AVAILABLE=companion_available()
version_label=st.sidebar.selectbox('Version des modèles',['V1 · historique']+(['V2 · comparaison expérimentale'] if V2_AVAILABLE else [])+(['V3 · étude URL complémentaire'] if V3_AVAILABLE else [])+(['Binôme · FULL CLIP et stacking'] if BINOME_AVAILABLE else []),index=1 if V2_AVAILABLE else 0,key='model_version')
MODEL_VERSION='BINOME' if version_label.startswith('Binôme') else ('V3' if version_label.startswith('V3') else ('V2' if version_label.startswith('V2') else 'V1'))
if st.session_state.get('_active_model_version')!=MODEL_VERSION:
    for result_key in ['url_result','capture_result','example_result']:st.session_state.pop(result_key,None)
    st.session_state['_active_model_version']=MODEL_VERSION
st.sidebar.caption('V1 et V2 conservent leurs propres poids, prétraitements et seuils. La comparaison ne constitue pas une certification de sécurité.')
if not V2_AVAILABLE:st.sidebar.info('V2 en préparation : les nouveaux modèles seront disponibles après gel, évaluation et vérification de parité.')
compare_versions=st.sidebar.checkbox('Comparer V1 et V2 sur la même entrée',value=False,disabled=not V2_AVAILABLE or MODEL_VERSION=='BINOME',key='compare_versions')
if MODEL_VERSION=='BINOME':compare_versions=False


@st.cache_resource(show_spinner=False)
def engine(version='V1'):
    if version=='BINOME':
        from src.companion_inference import CompanionInferenceEngine
        return CompanionInferenceEngine()
    if version=='V3':
        from src.final_inference import FinalInferenceEngine
        return FinalInferenceEngine()
    if version=='V2':
        from src.v2_inference import V2InferenceEngine
        return V2InferenceEngine()
    return InferenceEngine()


@st.cache_data(show_spinner=False)
def examples():return example_scans()


@st.cache_data(show_spinner=False)
def historical_results():return project_results()


def render_result(result,key):
    st.subheader('Prédiction expérimentale du modèle')
    st.warning('Verdict de sécurité non établi. Une classe prédite peut être erronée, même pour une adresse connue. Le score brut n’est pas une probabilité de danger validée.')
    st.caption('Modalités exploitées : '+', '.join(result['modalities_present']))
    st.caption('Version : '+result.get('model_version','V1')+' · '+result.get('experiment_id',result.get('trained_code','historique')))
    display_names={**MODEL_NAMES,**result.get('model_display_names',{})}
    highlights=result.get('highlights') or (['M1','M2'] if result['input_kind']=='capture' else ['U1'])
    columns=st.columns(len(highlights))
    for column,name in zip(columns,highlights):
        item=result['models'][name]
        with column:
            st.metric(display_names.get(name,name)+' · classe prédite',item['decision']+' prédit')
            st.caption(f"Score brut : {item['score']:.4f} · seuil expérimental : {item['threshold']:.4f}")
    rows=[dict(Modèle=name+' · '+display_names.get(name,name),Score=value['score'],Seuil=value['threshold'],Classe_prédite=value['decision'])
          for name,value in result['models'].items()]
    st.dataframe(pd.DataFrame(rows),hide_index=True,width='stretch')
    if result.get('guard'):
        st.info('Garde-fou informatif : '+str(result['guard'].get('verdict','indéterminé'))+'. Aucun score ni classe du modèle ci-dessus n’est remplacé.')
    if result.get('contributions'):
        st.bar_chart(pd.Series(result['contributions'],name='Contribution au logit du stacking'))
    st.caption('Les classes ci-dessus sont des prédictions, pas des labels vérifiés. Les seuils gelés propres à chaque version sont conservés ; aucun ajustement n’est effectué à partir de l’URL saisie.')
    if result.get('uniform_image'):st.warning('Le screenshot est presque uniforme : son contenu visuel peut être peu informatif.')
    if result.get('warnings'):st.warning('Remarques : '+', '.join(result['warnings']))
    if result.get('target_status')=='NON_ATTAINED':st.warning('Les objectifs conjoints FPR ≤ 5 % et rappel ≥ 90 % n’ont pas été atteints sur la calibration de cette version.')
    if result.get('comparison'):
        st.subheader('Comparaison des versions sur cette entrée')
        comparison=[dict(Version=version,Modèle=name,Score=value['score'],Seuil=value['threshold'],Classe_prédite=value['decision'])
                    for version,other in result['comparison'].items() for name,value in other['models'].items()]
        st.dataframe(pd.DataFrame(comparison),hide_index=True,width='stretch')
        st.caption('Les classes et seuils sont propres à chaque version. L’URL seule peut utiliser une famille de modèles différente en V2 ; elle ne teste pas la fusion multimodale.')
    if result['combinations']:
        with st.expander('Les 22 combinaisons multimodales',expanded=True):
            extra=[dict(Configuration=name,Score=value['score'],Seuil=value['threshold'],Décision=value['decision'])
                   for name,value in result['combinations'].items()]
            st.dataframe(pd.DataFrame(extra),hide_index=True,width='stretch')
            st.caption('Les modalités demandées disponibles sont utilisées. Aucune modalité demandée présente : abstention.')
    st.download_button('Télécharger le résultat JSON',json.dumps(result,ensure_ascii=False,indent=2),
                       file_name='phishark_resultat.json',mime='application/json',key=key+'_download')


def run_analysis(call,result_key):
    try:
        with st.spinner('Chargement des poids vérifiés et calcul des scores…'):
            result=call(engine(MODEL_VERSION))
            if compare_versions:
                other_version='V1' if MODEL_VERSION=='V2' else 'V2'
                other=call(engine(other_version))
                result['comparison']={MODEL_VERSION:{k:v for k,v in result.items() if k!='comparison'},other_version:other}
        st.session_state[result_key]=result
    except (ValueError,RuntimeError,OSError,zipfile.BadZipFile,EOFError) as error:
        st.session_state.pop(result_key,None)
        st.error(str(error))


def live_capture(url):
    """Capture dans un processus séparé (navigateur isolé) ; renvoie (octets du ZIP, résumé)."""
    import os,subprocess,tempfile
    with tempfile.TemporaryDirectory(prefix='phishark-live-') as directory:
        target=Path(directory)/'capture.zip'
        try:
            done=subprocess.run([sys.executable,'-m','src.live_capture',url,str(target)],cwd=ROOT,capture_output=True,text=True,
                                encoding='utf-8',errors='replace',timeout=150,env=dict(os.environ,PYTHONIOENCODING='utf-8',PYTHONUTF8='1'),
                                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        except subprocess.TimeoutExpired:raise ValueError('La capture a dépassé 2 min 30.') from None
        lines=[l for l in done.stdout.splitlines() if l.strip().startswith('{')]
        summary=json.loads(lines[-1]) if lines else dict(ok=False,error='Navigateur indisponible : installer requirements_live.txt puis « python -m playwright install chromium ».')
        if not summary.get('ok'):raise ValueError(summary.get('error','Capture impossible.'))
        return target.read_bytes(),summary


def full_analysis(url,consent):
    """Capture live -> pack FULL isolé -> décision finale selon la politique annoncée."""
    import tempfile
    from src.app_inference import validate_url
    url=validate_url(url)
    if not consent:raise ValueError('Coche la case d’autorisation : l’analyse complète visite réellement le site.')
    payload,summary=live_capture(url)
    with tempfile.TemporaryDirectory(prefix='phishark-live-') as directory:
        path=Path(directory)/'capture.zip';path.write_bytes(payload)
        result=engine('BINOME').predict_live(path,url)
        with zipfile.ZipFile(path) as archive:screenshot=archive.read('artifacts/screenshot.png')
    guard=result['guard'];stack=result['models']['FUSION_STACK_NOTEXT']
    if guard['verdict']=='trusted':final=dict(decision='Bénin',source='Règle : domaine reconnu (Tranco / domaine officiel)')
    elif guard['verdict']=='impersonation':final=dict(decision='Phishing',source='Règle : marque usurpée dans le nom de domaine')
    else:final=dict(decision=stack['decision'],source='Stacking FULL (URL + HTML + technique + CLIP)',score=stack['score'],threshold=stack['threshold'])
    return dict(url=url,capture=summary,result=result,final=final,screenshot=screenshot,zip=payload)


def render_live(live):
    final=live['final'];result=live['result']
    text=f"**Décision finale : {final['decision']}** — {final['source']}"
    if 'score' in final:text+=f" · score {final['score']:.3f} (seuil gelé {final['threshold']:.3f})"
    {'Bénin':st.success,'Phishing':st.error}.get(final['decision'],st.info)(text)
    st.caption('Politique annoncée : la règle de domaine s’applique d’abord ; sinon la classe prédite par le stacking. '
               'Prototype de recherche : ce n’est pas une certification de sécurité. Les scores des modèles restent affichés sans modification.')
    for reason in result['guard'].get('reasons',[]):st.caption(reason)
    left,right=st.columns(2)
    with left:st.image(live['screenshot'],caption='Capture de '+live['capture']['final_url'][:80],width='stretch')
    with right:
        heat=result.get('heatmap')
        if heat:
            import base64
            st.image(base64.b64decode(heat['png']),width='stretch',
                     caption=f"Carte d’occlusion de la tête IMAGE (score {heat['base_score']:.2f}) : rouge = zone qui pousse vers « phishing », bleu = vers « bénin ».")
    a,b=st.columns(2)
    with a:
        st.markdown('**Indices relevés**');icons={'phishing':'🔴','bénin':'🟢','neutre':'⚪'}
        for item in result.get('evidence') or [dict(indice='Aucun indice particulier.',sens='neutre')]:st.write(icons.get(item['sens'],'⚪')+' '+item['indice'])
        visual=result.get('visual')
        if visual:st.write(f"Marque reconnue sur la capture (CLIP zéro-shot) : **{visual['brand'] or 'aucune'}** ({visual['brand_prob']:.0%})")
    with b:
        names=result.get('model_display_names',{})
        st.dataframe(pd.DataFrame([dict(Modèle=names.get(k,k),Score=v['score'],Seuil=v['threshold'],Classe_prédite=v['decision'])
                                   for k,v in result['models'].items()]),hide_index=True,width='stretch')
    if result.get('contributions'):
        st.markdown('**Contribution de chaque élément au logit du stacking**')
        st.bar_chart(pd.Series(result['contributions'],name='Contribution'),horizontal=True)
    with st.expander('Conditions de la capture'):
        st.write(f"HTTP {live['capture'].get('http_status')} · {live['capture'].get('seconds')} s")
        for note in live['capture'].get('notes',[]):st.caption(note)
    st.download_button('Télécharger la capture (ZIP au format PhiShark)',live['zip'],file_name='capture_phishark.zip',mime='application/zip',key='live_zip')


live_tab,url_tab,capture_tab,results_tab,science_tab,about_tab=st.tabs(['Analyse complète d’un site','URL seule','Capture multimodale','Exemples et résultats','Résultats scientifiques','Projet et architecture'])
with live_tab:
    st.subheader('Analyser un site de bout en bout')
    st.write('Un navigateur isolé capture la page (sans téléchargement ni envoi de formulaire). L’URL, le HTML, la capture et les mesures '
             'techniques passent ensuite par le pack FULL (HGB, CLIP gelé, stacking), dans son processus Python vérifié.')
    st.warning('Analyse active : le site est réellement contacté et des services publics (DNS, RDAP) sont interrogés. Adresses privées ou '
               'locales refusées. Certains sites bloquent les navigateurs automatisés ; c’est signalé, pas contourné.')
    if not BINOME_AVAILABLE:
        st.info('Pack FULL indisponible : exécuter `python scripts/prepare_companion_cache.py` et installer `requirements_live.txt`.')
    with st.form('live_form'):
        live_url=st.text_input('Adresse du site',placeholder='https://exemple.org/connexion',key='live_url')
        consent=st.checkbox('J’autorise la visite réelle de ce site',key='live_consent')
        live_submitted=st.form_submit_button('Analyser le site',type='primary',key='live_submit',disabled=not BINOME_AVAILABLE)
    if live_submitted:
        try:
            with st.spinner('Capture de la page puis analyse multimodale (≈ 30 s à 2 min)…'):
                st.session_state['live_result']=full_analysis(live_url,consent)
        except (ValueError,RuntimeError,OSError,zipfile.BadZipFile) as error:
            st.session_state.pop('live_result',None);st.error(str(error))
    if 'live_result' in st.session_state:render_live(st.session_state['live_result'])

with url_tab:
    st.subheader('Tester une adresse')
    st.write('Le modèle URL de la version choisie analyse l’adresse seule. Il ne télécharge ni HTML ni screenshot. Le modèle V2 est choisi sur validation parmi CNN, TF-IDF et HGB lexical.')
    if MODEL_VERSION=='BINOME':st.info('Pack FULL : HGB URL et variante URL+popularité. Le garde-fou reste informatif. Les poids et prétraitements sont vérifiés dans un processus Python isolé.')
    try:
        if MODEL_VERSION=='V3':
            release=json.loads((ROOT/'models/v3/release.json').read_text(encoding='utf8'));point=release['new_test']
            st.warning(f"V3 URL · test réservé de {int(point['n']):,} URL : AP {point['AP']:.4f}, FPR {100*point['FPR']:.2f} %, rappel {100*point['recall']:.2f} %. Ce résultat ne démontre pas une supériorité globale sur V2. Facebook reste un faux positif connu.")
        elif MODEL_VERSION=='V2':
            release=json.loads((ROOT/'models/v2/release.json').read_text(encoding='utf8'));point=release['external_url_metrics']
            st.warning(f"V2 · {release['url_selected']} : FPR mesuré {100*point['FPR']:.2f} %, rappel {100*point['recall']:.2f} % sur le lot URL UCI tenu à l’écart ({int(point['n']):,} exemples). Ce résultat concerne les annotations de ce corpus ; il ne valide pas l’état actuel de sites arbitraires.")
            if release.get('external_phresh_metrics'):
                deep=release['external_phresh_metrics']
                st.info(f"Lot PhreshPhish indépendant, comprenant des URL bénignes profondes : FPR {100*deep['FPR']:.2f} %, rappel {100*deep['recall']:.2f} %, {int(deep['n']):,} exemples. Même modèle et même seuil gelé.")
        elif MODEL_VERSION!='BINOME':
            url_evidence=historical_results().set_index('model').loc['U1']
            benign_count=int(url_evidence['TN'])+int(url_evidence['FP'])
            st.warning(f"Limite mesurée du CNN URL : {100*float(url_evidence['FPR']):.2f} % de faux positifs sur les URLs annotées bénignes du test historique commun ({int(url_evidence['FP']):,} / {benign_count:,}). Ce taux concerne ce corpus ; la fiabilité sur de nouveaux sites n’est pas validée.")
    except (OSError,ValueError,KeyError):
        st.warning('La fiabilité du CNN URL sur de nouveaux sites n’est pas validée. Les métriques historiques sont indisponibles.')
    with st.form('url_form'):
        url=st.text_input('Adresse à analyser',placeholder='https://exemple.org/connexion',key='url_value')
        submitted=st.form_submit_button('Analyser l’URL',type='primary',key='url_submit')
    if submitted:
        run_analysis(lambda predictor:predictor.predict_url(url),'url_result')
    if 'url_result' in st.session_state:render_result(st.session_state['url_result'],'url')

with capture_tab:
    st.subheader('Tester une capture complète')
    if MODEL_VERSION=='V3':st.info('V3 concerne uniquement la branche URL autonome. Cette capture utilise les quatre encodeurs et les fusions V2 inchangés ; leur provenance reste affichée.')
    st.write('Charge une archive ZIP PhiShark contenant metadata.json, les JSON techniques et, si disponibles, le HTML et le screenshot.')
    with st.form('capture_form'):
        uploaded=st.file_uploader('Archive ZIP · 32 Mio maximum',type=['zip'],key='capture_zip')
        missing_url=st.text_input('URL de la page, uniquement si elle est absente de l’archive',key='capture_url')
        all_combos=st.checkbox('Calculer aussi les 22 combinaisons',value=False,key='capture_combos',disabled=MODEL_VERSION=='BINOME')
        submitted=st.form_submit_button('Analyser la capture',type='primary',key='capture_submit')
    if submitted:
        if uploaded is None:st.error('Choisis une archive ZIP avant de lancer l’analyse.')
        else:run_analysis(lambda predictor:predictor.predict_bytes(uploaded.getvalue(),missing_url,all_combos),'capture_result')
    if 'capture_result' in st.session_state:render_result(st.session_state['capture_result'],'capture')

with results_tab:
    st.subheader('Essayer les captures déjà disponibles')
    st.caption('Ces exemples appartiennent au test historique du projet. Les réanalyser est une démonstration, pas une nouvelle validation indépendante.')
    try:
        available=examples()
        selected=st.selectbox('Exemple à réanalyser',available,
            format_func=lambda item:('Bénin' if item['label_id']==0 else 'Phishing')+' annoté · '+item['scan_id'][:12])
        example_combos=st.checkbox('Inclure les 22 combinaisons pour cet exemple',key='example_combos')
        if not available:st.info('Installer les données originales pour ces exemples. URL et import ZIP restent disponibles.')
        if st.button('Analyser cet exemple',key='analyze_example',type='primary',disabled=not available):
            run_analysis(lambda predictor:predictor.predict_archive(selected['archive'],include_combinations=example_combos),'example_result')
        if 'example_result' in st.session_state:render_result(st.session_state['example_result'],'example')
    except (ValueError,RuntimeError,OSError) as error:st.error(str(error))
    st.divider()
    st.subheader('Résultats historiques V1')
    try:
        table=historical_results()
        a,b,c=st.columns(3);a.metric('Configurations',len(table));b.metric('Scans communs',f"{int(table.n.iloc[0]):,}".replace(',',' '));c.metric('Couverture',f"{table.coverage.iloc[0]*100:.2f} %")
        st.dataframe(table[['model','modalities','AP','precision','recall','F1','FPR','FP','FN']],hide_index=True,width='stretch')
        st.caption('Cohorte commune de quatre modalités disponibles. Les comparaisons sont internes et exploratoires ; elles ne choisissent pas un gagnant final indépendant.')
    except (ValueError,OSError) as error:st.error(str(error))
    if V2_AVAILABLE:
        st.subheader('Résultats V2 historiques — comparaison appariée disponible')
        try:
            v2table=pd.read_csv(ROOT/'reports/v2/multimodal_historical_metrics.csv')
            v2table=v2table.loc[v2table.policy.eq('max_f1')&v2table.model.ne('WEIGHTED_LATE')]
            st.dataframe(v2table[['model','n','AP','precision','recall','F1','FPR','FP','FN']],hide_index=True,width='stretch')
            st.caption('28 configurations principales sur 13 208 scans complets V2, contre 13 212 pour le tableau V1 ci-dessus. La comparaison exactement appariée V1/V2 est dans reports/v2/v1_v2_matched.csv. L’ancien test reste diagnostique ; les performances URL externes sont séparées.')
        except (ValueError,OSError) as error:st.error(str(error))

with science_tab:
    st.subheader('Questions de recherche et populations évaluées')
    summary=ROOT/'reports/integration_binome/verified_full_summary.json'
    if summary.exists():
        proof=json.loads(summary.read_text(encoding='utf8'))
        metrics=pd.DataFrame(proof['common_metrics'])
        for protocol in ['P1_groupe','P2_temporel']:
            st.markdown('**'+('RQ1 · test groupé' if protocol=='P1_groupe' else 'RQ2 · diagnostic août 2026')+'**')
            part=metrics.loc[metrics.protocol.eq(protocol)]
            st.dataframe(part[['model','n','AP','precision','recall','FPR','FP','FN']],hide_index=True,width='stretch')
            if len(part):
                names=part.model.tolist()
                chosen=st.selectbox('Matrice de confusion · '+protocol,names,index=names.index('FUSION_STACK_NOTEXT') if 'FUSION_STACK_NOTEXT' in names else 0,key='matrix_'+protocol)
                row=part.loc[part.model.eq(chosen)].iloc[0]
                st.dataframe(pd.DataFrame([[int(row.TN),int(row.FP)],[int(row.FN),int(row.TP)]],
                    index=['Réel bénin','Réel phishing'],columns=['Prédit bénin','Prédit phishing']),width='stretch')
        st.caption('P1 et P2 ont leurs propres cohortes. P2 change simultanément de période et de source bénigne. Les comparaisons entre versions utilisent une intersection hors entraînement distincte.')
        st.markdown('**RQ3 · extraction des archives, trois répétitions**')
        st.dataframe(pd.DataFrame(proof['rq3']),hide_index=True,width='stretch')
        st.caption('Spark local Windows, caches non purgés et ordre fixe. Le benchmark Linux historique mesure un autre périmètre.')
        curves=ROOT/'extensions/binome_v2/resultats_a_renvoyer/v2/fig_served_bundle_common.png'
        if curves.is_file():st.image(str(curves),caption='Courbes P1 des six têtes exportées, sur une cohorte commune vérifiée.')
        scaling=ROOT/'reports/final/RQ3_scalability.png'
        if scaling.is_file():st.image(str(scaling),caption='Temps et débit de l’extraction locale, trois répétitions par moteur et volume.')
    else:st.info('Le FULL et ses contrôles doivent être terminés avant de publier ici ses tableaux.')
    st.write('Les résultats détaillés, matrices et limites figurent dans reports/final/ et le mémoire. AP, calibration probabiliste et fiabilité opérationnelle sont des notions différentes.')
with about_tab:
    st.subheader('Architecture commune, modèles séparés et traçables')
    st.write('Quatre modalités physiques : URL, HTML, image et technique. V1/V2 : CNN et MLP, moyenne et fusion des embeddings, plus 22 combinaisons. Pack complémentaire : features HGB, TF-IDF, CLIP gelé et stacking hors pli.')
    st.write('La version choisie et le checkpoint sont toujours affichés. Le pack utilise son propre environnement par processus isolé. Aucune fusion de poids ou de prétraitements entre versions.')
    st.write('Méthodologie CRISP-DM. Corpus à accès contrôlé : 67 502 scans bruts, dont une archive en quarantaine. Biais source/classe confirmé. '
             'Capture web en direct disponible dans l’onglet dédié, avec consentement explicite ; ses mesures techniques approximent le scanner d’origine.')
    st.caption('La V2 reste le point de départ pédagogique. Les résultats historiques et les tests déjà consultés ne sélectionnent pas un champion de production. Une nouvelle collecte indépendante reste nécessaire.')

with st.expander('Ce que ce prototype permet de vérifier'):
    st.write('Comparer les scores de réseaux déjà entraînés, tester leur seuil de décision et observer les désaccords entre modalités. Aucun label, checkpoint ou seuil n’est modifié.')
    st.write('L’URL seule utilise le candidat propre à la version choisie. Les fusions nécessitent une capture. Deux tests externes URL sont mesurés en V2 ; la généralisation multimodale externe et celle des quatre réseaux dans le futur restent non démontrées.')
