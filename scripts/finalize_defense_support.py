"""Consolidate final evidence; never trains, chooses thresholds or promotes test scores."""
from pathlib import Path
from datetime import datetime, timezone
import json, hashlib
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];PARTNER=ROOT.parent/'PhiShark-Binome-V2'
FINAL=ROOT/'reports/final';INTEGRATION=ROOT/'reports/integration_binome';OUT=PARTNER/'resultats_a_renvoyer/v2'
def read(path):
    try:return json.loads(path.read_text(encoding='utf8'))
    except (FileNotFoundError,json.JSONDecodeError):return {}
def md(frame):
    def value(x):
        if pd.isna(x):return 'Non défini'
        return f'{x:.6f}' if isinstance(x,float) else str(x)
    return '| '+' | '.join(frame.columns)+' |\n|'+'---|'*len(frame.columns)+'\n'+'\n'.join('| '+' | '.join(value(x) for x in row)+' |' for row in frame.itertuples(index=False))+'\n'
def main():
    FINAL.mkdir(parents=True,exist_ok=True)
    full=read(PARTNER/'integration_execution/full_supervisor.json');completion=read(ROOT/'artifacts/integration_binome/completion/status.json')
    verified=read(INTEGRATION/'verified_full_summary.json');valid=read(OUT/'completed_validation.json')
    technical=verified.get('status')=='VERIFIED_FULL' and valid.get('status')=='PASS_TECHNICAL_CHECKS'
    metrics=pd.read_csv(OUT/'metrics_all.csv') if (OUT/'metrics_all.csv').exists() else pd.DataFrame()
    stamp=datetime.now(timezone.utc).isoformat()
    header=f'\n\nActualisé en UTC : {stamp}. Résultats FULL contrôlés : **{"PASS" if technical else "RUNNING/PARTIAL"}** ; validation scientifique : **PARTIAL**.\n\n'
    def write(name,title,body):
        (FINAL/name).write_text('# '+title+header+body+'\n',encoding='utf8')
    write('EXECUTION_PROGRESS.md','Finalisation : preuves et étapes',
        'Le FULL existant est conservé ; aucun second FULL n’est lancé.\n\n'
        +f"Registre disponible : {len(metrics)} lignes de métriques. Mesures RQ3 écrites : {len(pd.read_csv(OUT/'rq3_benchmark.csv')) if (OUT/'rq3_benchmark.csv').is_file() else 0} / 36. Ces compteurs ne remplacent pas les contrôles finaux.\n\n"
        +'```json\n'+json.dumps(dict(full=full,completion=completion),indent=2,ensure_ascii=False)+'\n```\n\n'
        'Les étapes lourdes et leurs durées sont dans le status du pack. Les logs détaillés restent privés dans le worktree. '
        'Les autres rapports de ce dossier synthétisent les preuves existantes ; un état PARTIAL ne devient pas PASS par rédaction.\n\n'
        'Voir [suivi détaillé](../integration_binome/EXECUTION_PROGRESS.md), [état des livrables](../SOUTENANCE_READINESS.md) et [synthèse FULL](../integration_binome/FINAL_SCIENTIFIC_SYNTHESIS.md).')
    write('FULL_VALIDATION.md','Validation de l’exécution FULL',
        'Corpus : 67 502 scans bruts, une quarantaine, 67 501 admissibles. CLIP 512 dimensions et 55 indices de marque. '
        'Le FULL et le smoke 2 000 observations ont des chemins distincts. Les contrôles effectuent l’audit des effectifs, IDs, groupes, matrices, métriques, dates, sources, seuils et dimensions.\n\n'
        +'\n\n'.join('**'+name+'**\n```json\n'+json.dumps(read(OUT/name),indent=2,ensure_ascii=False)+'\n```' for name in ['audited_gate.json','inference_parity.json','served_bundle_verification.json','rq3_equivalence_pilot.json','rq3_memory_scope.json'])+
        '\n\nLe contrôle du bundle recalcule les métriques P1 des six têtes exportées. La parité de prétraitement porte sur deux captures réelles ; l’équivalence des moteurs sur 16. Ces contrôles techniques ne certifient pas la généralisation. Sources détaillées : [validation du pack](../integration_binome/FULL_EXECUTION_STATUS.md).')
    write('SCIENTIFIC_AUDIT.md','Audit scientifique consolidé',
        'Mécanismes confirmés : association source/classe, chevauchements familiaux V1 connus, motifs lexicaux contributeurs au faux positif Facebook, changement conjoint de période/source en août. '
        'Corrections : fermeture des familles vérifiées, transformations train-only dans les plis OOF, calibration distincte, seuils hors test, suppression de Tranco futur dans P2 et dates UTC corrigées.\n\n'
        'Hypothèses ouvertes : part causale précise des artefacts, familles visuelles non détectées, label d’URL versus contenu capturé, robustesse de nouvelles campagnes. '
        'Aucune whitelist ne corrige les poids et aucun label n’est modifié automatiquement. [Audit détaillé](../integration_binome/SCIENTIFIC_AUDIT.md), [correction URL](../v3/SCIENTIFIC_SYNTHESIS.md).')
    comparison=pd.DataFrame([
        ['V1','CNN URL/HTML/image + MLP technique ; M1/M2 + 22 combinaisons','13 212 complets historiques','Chevauchements familiaux connus ; diagnostique'],
        ['Correction V2','Quatre encodeurs corrigés 32D ; TF-IDF URL autonome ; 28 configurations','13 208 complets historiques','Familles vérifiées fermées ; externe multimodal absent'],
        ['Pack audité','HGB URL/HTML/TECH ; TEXT TF-IDF ; CLIP gelé + logistique ; cinq fusions','P1/P2/P3 propres au pack','Sources/classes confondues ; priors rétrospectifs'],
        ['V3 URL','Six candidats légers ; whole_natural choisi hors test','10 533 nouveaux cas Phresh réservés','56 FP évités, 361 FN ajoutés ; aucun gain universel']
    ],columns=['Version','Architecture','Population','Limites'])
    catalog=[]
    for version,path in [('V1',ROOT/'artifacts/published/table_28_common.csv'),('V2_NEURAL',ROOT/'reports/v2/multimodal_historical_metrics.csv')]:
        if path.is_file():
            part=pd.read_csv(path)
            if 'policy' in part:part=part.loc[part.policy.eq('max_f1')&part.model.ne('WEIGHTED_LATE')]
            part=part.copy();part['version']=version
            if version=='V2_NEURAL' and (ROOT/'reports/v2/model_compute_cost.csv').is_file():
                training=pd.read_csv(ROOT/'reports/v2/neural_training.csv')
                for encoder in ['U1','U2','U3','U4']:
                    saved=ROOT/'models/v2'/encoder/'best.pt'
                    expected=training.loc[training.model.eq(encoder),'checkpoint_sha256']
                    if len(expected)!=1 or hashlib.sha256(saved.read_bytes()).hexdigest()!=expected.iloc[0]:
                        raise RuntimeError('Compute cost provenance differs from deployed encoder: '+encoder)
                cost=pd.read_csv(ROOT/'reports/v2/model_compute_cost.csv')
                cost['training_seconds']=cost.encoder_training_seconds+cost.head_training_seconds
                cost['inference_seconds']=cost.median_ms_per_scan/1000
                cost=cost.rename(columns={'checkpoint_bytes':'model_bytes'})
                part=part.merge(cost[['model','training_seconds','inference_seconds','model_bytes','parameters']],on='model',how='left',validate='one_to_one')
            part['evaluation']='historical_common_diagnostic';catalog.append(part)
    if technical:
        part=metrics.copy();part['version']='BINOME_AUDITED';part['evaluation']=part.protocol+' / '+part.cohort+' / seed '+part.seed.astype(str);catalog.append(part)
    if catalog:
        combined=pd.concat(catalog,ignore_index=True)
        total=combined[['TP','FP','FN','TN']].sum(axis=1)
        combined['accuracy']=(combined.TP+combined.TN)/total.where(total.gt(0))
        combined['balanced_accuracy']=.5*(combined.TP/(combined.TP+combined.FN).where((combined.TP+combined.FN).gt(0))+combined.TN/(combined.TN+combined.FP).where((combined.TN+combined.FP).gt(0)))
        required=['version','evaluation','model','n','coverage','threshold','AP','ROC_AUC','accuracy','balanced_accuracy','precision','recall','F1','FPR','FNR','TN','FP','FN','TP','training_seconds','inference_seconds','model_bytes','parameters']
        for column in required:
            if column not in combined:combined[column]=float('nan')
        combined[required].to_csv(FINAL/'MODEL_METRICS_CATALOG.csv',index=False)
    paired=OUT/'paired_versions_metrics.csv'
    write('V1_V2_BINOME_COMPARISON.md','Comparaison des générations',md(comparison)+
        '\nLa V2 conserve ses rôles train_encoder/train_fusion/validation/calibration/test historique. Le pack conserve ses propres splits. '
        'La comparaison interversions exige l’intersection réellement hors entraînement et exclut les familles du pack touchant un rôle local non-test. '
        'Les différences de quantité d’apprentissage et de représentations persistent ; ne pas attribuer causalement un gain à CLIP.\n\n'+
        (md(pd.read_csv(paired)) if technical and paired.exists() else 'Comparaison appariée en attente des contrôles FULL.')+
        '\n[Catalogue des métriques](MODEL_METRICS_CATALOG.csv) : accuracy et balanced accuracy sont recalculées à partir des matrices ; les temps, tailles ou paramètres non mesurés restent vides. '
        'Les coûts V2 proviennent de model_compute_cost.csv, avec checkpoints des quatre encodeurs vérifiés contre neural_training.csv. Ils incluent les encodeurs nécessaires à chaque fusion : ne pas sommer les lignes comme des entraînements indépendants. '
        'La latence V2 est une estimation chaude par scan sur lots de 64, cinq répétitions, hors extraction ; elle ne représente pas la latence du pont CLIP avec démarrage de processus. '
        '[Comparaison et coûts détaillés](../integration_binome/V1_V2_COMPARISON.md).')
    write('FINAL_ARCHITECTURE_DECISION.md','Décision d’architecture finale',
        '**Décision : architecture de recherche commune, moteurs et contrats séparés.** La V2 neuronale est la référence pédagogique de l’interface, sans prétention de champion opérationnel. '
        'Conserver CNN URL/HTML/image, MLP technique, moyenne et fusion d’embeddings, les 22 combinaisons et la baseline URL autonome sélectionnée sur validation. '
        'Conserver CLIP gelé et stacking du pack comme variante complémentaire après contrôle FULL. V3 reste une étude URL distincte, sans remplacement automatique de la V2.\n\n'
        'Entrée → validation → sélection explicite de version → prétraitement/poids/seuils de cette version → scores et contributions → classe expérimentale. '
        'Le pont `src/companion_inference.py` lance `scripts/companion_worker.py` dans le Python isolé du pack. Les exceptions ne déclenchent aucun fallback de modèle. '
        'Une même interface présente URL, ZIP, exemples, résultats et architecture. Aucune concaténation de poids incompatibles.\n\n'
        'Politique : scores bruts et seuils gelés, garde-fou informatif séparé, aucune garantie de sécurité. Les ensembles conformes restent une expérience du rapport ; aucun nouveau seuil d’abstention n’est inventé. '
        'Le choix d’architecture préserve provenance, coût, exigences Deep Learning et diagnostic ; il ne choisit pas un champion sur le test futur.')
    write('DATA_LEAKAGE_AUDIT.md','Fuites et indépendance',
        'V1 : familles vérifiées transversales, résultats diagnostiques. V2 : 1 653 paires vérifiées regroupées sans chevauchement de rôle ; candidats HTML supplémentaires encore ouverts. '
        'Pack : union des familles locales vérifiées, domaines/locataires et contenus identiques ; les collisions sémantiques et visuelles non détectées restent une limite. '
        'OOF : vocabulaire TF-IDF et colonnes TECH appris dans chaque train interne ; HGB sans validation interne aléatoire par lignes ; calibration indépendante.\n\n'
        'P1 70/15/15 concerne les groupes avant séparation validation/calibration, pas directement les scans. Les grosses composantes modifient la composition selon la graine. '
        'Aucun résultat futur n’ajuste features, checkpoint ou seuil. Voir [audit](../integration_binome/SCIENTIFIC_AUDIT.md) et les compositions du pack. '
        'Conclusion : contrôles spécifiques PASS lorsqu’attestés ; indépendance sémantique exhaustive PARTIAL.')
    write('ROBUSTNESS_VALIDATION.md','Robustesse et cas difficiles',
        'Facebook reste un faux positif : ancien CNN 0,938818, V2 autonome ≈0,899218, V3 ≈0,860103, chacun avec son propre seuil gelé. '
        'Les cas Facebook/Google/GitHub et la batterie publique de 100 URL sont du débogage connu, pas un benchmark indépendant. '
        'Les ablations URL, masques, sous-ensembles et modalités manquantes documentent des associations ; elles ne prouvent pas une robustesse adversariale.\n\n'
        '[Diagnostic réel V3](../v3/SCIENTIFIC_SYNTHESIS.md), [analyse URL](../URL_FALSE_POSITIVE_DIAGNOSIS.md), [règles du pack](../integration_binome/URL_GUARD_EVALUATION.md). '
        'Les pages 404 et indisponibles ne sont pas automatiquement relabellisées. Les contradictions vont à une revue humaine.')
    sanity=OUT/'sanity_urls_v2.csv'
    if technical and sanity.is_file():
        known=pd.read_csv(sanity);known=known.loc[known.url.isin(['https://www.facebook.com/','https://www.google.com/','https://github.com/','https://www.github.com/'])]
        with (FINAL/'ROBUSTNESS_VALIDATION.md').open('a',encoding='utf8') as stream:
            stream.write('\n\n## Cas connus du pack FULL\n\n'+md(known[['model','url','score','threshold','correct']])+ '\nUn cas corrigé ne démontre pas une généralisation globale. Les faux positifs restants ne sont pas masqués.')
    write('EXTERNAL_VALIDATION.md','Validation externe et nouveaux lots',
        'Les lots UCI et Phresh déjà ouverts restent diagnostiques. UCI est un benchmark URL : aucune validation M1/M2 multimodale n’y est prétendue. '
        'La V2 URL obtient AP≈0,893075 sur UCI et ≈0,950612 sur l’ancien Phresh, selon leurs populations et labels propres. '
        'V3 utilise de nouveaux domaines réservés du même corpus Phresh : AP 0,937169 contre 0,943440 pour V2 sur 10 533 observations. '
        'Ces valeurs ne permettent pas de comparer directement V2 et V3 sur deux cohortes externes différentes.\n\n'
        'Prochain protocole : collecte prospective à quatre modalités, classes croisées avec source/période/plateforme/conditions de capture, revue des labels, fermeture des familles, '
        'gel candidats/features/calibration/seuils puis évaluation unique d’un nouveau lot jamais consulté. Les licences et mappings des lots existants restent ceux de leurs rapports de provenance, sans nouvelle licence supposée.')
    for protocol,name,title in [('P1_groupe','RQ1_FINAL.md','RQ1 : apport des modalités'),('P2_temporel','RQ2_FINAL.md','RQ2 : période future et source nouvelle')]:
        text=('Comparaison interne sur test commun de la graine 0 ; seuils propres aux modèles gelés hors test. '
            'Interpréter les gains à l’aide des intervalles groupés dans la synthèse. Les cinq fusions du pack complètent les 28 configurations neuronales. '
            if protocol=='P1_groupe' else 'Apprentissage avant le 1er août 2026, test sur nouveaux groupes d’août, Tranco de novembre exclu. '
            'La source bénigne change aussi : diagnostic temporel exécuté ne signifie pas généralisation satisfaisante ni causalité du temps. ')
        if technical:
            part=metrics.loc[metrics.protocol.eq(protocol)&metrics.seed.eq(0)&metrics.cohort.eq('test_commun')]
            text+='\n\n'+md(part[['model','n','AP','ROC_AUC','threshold','precision','recall','FPR','FNR','TP','FP','FN','TN']])
        else:text+='\n\nRésultats présents mais pas encore promus avant contrôles FULL.'
        write(name,title,text+'\n\n[Synthèse et interprétation conditionnelle](../integration_binome/FINAL_SCIENTIFIC_SYNTHESIS.md).')
    benchmark=OUT/'rq3_benchmark.csv';rq3='Trois moteurs, fractions 5/10/25/50 %, trois répétitions prévues. JVM séparée, même extraction et écriture Parquet driver, ordre fixe, caches non purgés. '
    if technical and benchmark.exists():
        b=pd.read_csv(benchmark);agg=b.groupby(['engine','fraction','n']).seconds.agg(['mean','std','count']).reset_index()
        seq=agg.loc[agg.engine.eq('python_sequential')].set_index('fraction')['mean']
        agg['speedup_descriptif']=agg.apply(lambda r:seq.loc[r.fraction]/r['mean'],axis=1)
        agg.to_csv(FINAL/'rq3_summary.csv',index=False);rq3+='\n\n'+md(agg)
        import matplotlib;matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        fig,axes=plt.subplots(1,2,figsize=(11,4.5))
        for engine,part in b.groupby('engine'):
            a=part.groupby('n').agg(seconds=('seconds','mean'),std=('seconds','std'),throughput=('throughput','mean'))
            axes[0].errorbar(a.index,a.seconds,yerr=a['std'],marker='o',label=engine)
            axes[1].plot(a.index,a.throughput,marker='o',label=engine)
        axes[0].set(xlabel='Archives',ylabel='Secondes, moyenne ± écart type');axes[1].set(xlabel='Archives',ylabel='Archives / seconde')
        for ax in axes:ax.grid(alpha=.2);ax.legend(fontsize=8)
        fig.suptitle('Extraction réelle Windows · 3 répétitions · Spark local');fig.tight_layout();fig.savefig(FINAL/'RQ3_scalability.png',dpi=160);plt.close(fig)
        rq3+='\n\n![Temps et débit selon volume](RQ3_scalability.png)'
    write('RQ3_FINAL.md','RQ3 : coût et scalabilité locale',rq3+'\n\nL’équivalence exacte est vérifiée sur un pilote de 16 archives, pas chaque fraction. La mémoire RSS échantillonnée peut compter des pages partagées plusieurs fois. '
        'Le benchmark Linux historique de 48 mesures porte sur un autre périmètre ; ne pas fusionner ces séries. Aucune preuve de scalabilité multi-nœuds.')
    write('CALIBRATION_VALIDATION.md','Seuils, calibration et abstention',
        'Trois notions séparées : seuil de décision, calibration probabiliste et ensemble conforme. Les scores restent bruts dans l’application. '
        'Objectifs FPR≤5 % et rappel≥90 % : souhaités, non garantis ; la politique n’est pas retouchée à partir des erreurs de test. '
        'La calibration conforme du pack est distincte et utilise des maxima par groupe. L’échangeabilité n’est pas établie sous changement de source. '
        'Les taux sont empiriques, sans promesse inconditionnelle de sécurité.\n\n'+
        (md(pd.read_csv(OUT/'conformal_abstention.csv')) if technical else 'Tableau conforme en attente des contrôles FULL.'))
    write('URL_GUARD_EVALUATION.md','Garde-fou : règles et apprentissage',
        'La batterie publique connue reproduit 33/100 pour l’ancien CNN et 98/100 pour l’hybride. Ce n’est pas un gain des poids CNN. '
        'Le garde-fou seul a une couverture distincte et des abstentions ; comparer le système sur les sous-populations couvertes et non couvertes. '
        'L’interface commune présente cet indice séparément sans remplacer la classe apprise. Tranco n’est pas une garantie de bénignité. '
        'Domaines compromis et plateformes partagées restent des risques ; la variante règle comme feature est une hypothèse expérimentale et non une amélioration déclarée sans mesure. '
        '[Mesures et variantes réellement exécutées](../integration_binome/URL_GUARD_EVALUATION.md).')
    write('INTERFACE_VALIDATION.md','Interface, inférence et démonstration',
        'Application commune : `app.py`. V1/V2/V3 gardent leurs contrats ; le pack est disponible après contrôle FULL via `CompanionInferenceEngine` et un processus isolé. '
        'Le score appris reste visible, la règle est informative, les contributions sont celles du logit du stacking. Les ensembles conformes ne sont pas prétendus exportés. '
        'Aucune navigation de l’URL saisie, aucune capture live. Archives locales seulement pour le phishing.\n\n'
        'Lancement Windows : `powershell -File scripts/launch_final_app.ps1 -Python CHEMIN/python.exe`. Port par défaut 8504, adresse 127.0.0.1. '
        'Configurer `PHISHARK_COMPANION_PYTHON` sur une autre machine. Tests : `tests/test_interface.py`, `tests/test_companion_bridge.py`, contrôles de parité du pack. '
        '[Guide de démonstration](../../presentation/DEMONSTRATION_FINALE.md).')
    write('FINAL_TEST_REPORT.md','Contrôles finaux et preuves',
        'Les comptes effectifs sont dans [l’état des livrables](../SOUTENANCE_READINESS.md) et les reçus XML/JSON privés de finalisation. '
        'La syntaxe du notebook ne remplace pas son exécution dans un noyau propre. Les contrôles incluent intégrité des modèles, parité, modèles servis, nettoyage des exports et conservation des anciennes expériences.\n\n'
        'Coordinateur :\n```json\n'+json.dumps(completion,indent=2,ensure_ascii=False)+'\n```\n\n'
        'Les tests synthétiques vérifient du logiciel, pas une généralisation réelle. Le FULL ne devient confirmé qu’après PASS des contrôles requis. '
        'Une répétition humaine de l’oral et l’inspection des nouvelles pages/diapositives restent des contrôles distincts.')
    visual_proof=read(FINAL/'visual_review.json')
    visual=visual_proof.get('status')=='PASS'
    if visual:
        visual=all(visual_proof.get(key)==hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for key,name in [
            ('pdf_sha256','reports/PHISHARK2026_RAPPORT_FINAL.pdf'),('pptx_sha256','presentation/PHISHARK2026_SOUTENANCE.pptx')])
    app_proof=read(FINAL/'APP_RUNTIME_VALIDATION.json')
    app_valid=app_proof.get('status')=='PASS_OFFLINE_APP' and bool(app_proof.get('source_sha256'))
    if app_valid:app_valid=all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected for name,expected in app_proof['source_sha256'].items())
    automated=completion.get('status')=='PASS_AUTOMATED_DELIVERY'
    ready_state='PASS' if automated and visual else 'RUNNING'
    readiness=[]
    for criterion,status,evidence,limit in [
        ('Respect du sujet','PASS','PDF, quatre modalités et RQ1/RQ2/RQ3','Résultat de recherche, pas une certification'),
        ('Dataset','PASS','Contrat admissible, quarantaine et sauvegardes','Accès contrôlé et labels hérités'),
        ('EDA','PASS','Compositions par source, date, classe et disponibilité','Source/classe confondues'),
        ('Prétraitement','PASS','Train-only y compris les plis OOF','Dépendance au contrat de chaque version'),
        ('Fuites','PARTIAL','Familles vérifiées et transformations OOF','Fuites sémantiques non exhaustivement exclues'),
        ('Deep Learning','PASS','CNN/MLP neufs et CLIP gelé','Backbone CLIP non fine-tuné'),
        ('Machine Learning','PASS','TF-IDF/logistique et HGB','Baselines distinctes des réseaux'),
        ('Fusion multimodale','PASS' if technical else 'RUNNING','28 configurations locales et pack complémentaire','Cohortes propres à chaque étude'),
        ('RQ1','PASS' if technical else 'RUNNING','Test commun et intervalles groupés','Gain conditionnel au protocole'),
        ('RQ2','PASS' if technical else 'RUNNING','Avant août versus nouveaux groupes d’août','Temps et source changent ensemble'),
        ('RQ3','PASS' if technical else 'RUNNING','36 mesures, 3 moteurs et mémoire','Spark local, ordre fixe et pilote de 16 scans'),
        ('Généralisation','PARTIAL','Tests historiques et externes URL','Faux positifs futurs importants'),
        ('Externe multimodal','BLOCKED_DATA','Lots externes disponibles URL seulement','Nouvelle collecte nécessaire'),
        ('Calibration','PARTIAL','Politiques gelées, ensembles conformes','Pas de calibration probabiliste certifiée'),
        ('Robustesse','PARTIAL','Cas connus, ablations et tests externes','Aucune certification opérationnelle'),
        ('Reproductibilité','PARTIAL','Sources, SHA, freeze et contrats','Nouvelle reproduction intégrale indépendante non exécutée'),
        ('Interface','PASS' if app_valid else 'RUNNING','AppTest et pont isolé, URL et deux archives réelles','Capture live désactivée ; aperçu navigateur assistant bloqué par ses outils, vérification humaine à la répétition'),
        ('Notebook',ready_state,'Exécution PRESENTATION en noyau propre','FULL_EXPERIMENT explicitement coûteux'),
        ('Rapport',ready_state,'PDF compilé, métriques et rendu vérifiés','Historique et annexes distingués'),
        ('Présentation',ready_state,'12 diapositives et rendus inspectés','Chronométrage humain à réaliser'),
        ('Documentation','PASS','17 synthèses, guide et 60 questions','Les limites restent visibles'),
        ('Tests','PASS' if automated and app_valid else 'RUNNING','XML/JSON et parités réelles','Tests de données privées distincts des tests synthétiques'),
        ('GitHub','BLOCKED_PERMISSION','Commit local et contrôle de partage','Autorisation explicite avant push'),
        ('Répétition humaine','PARTIAL','Budget 14 min, dont démo 2 min','Durée réellement prononcée à mesurer')]:readiness.append([criterion,status,evidence,limit])
    write('JURY_READINESS_AUDIT.md','Préparation de la soutenance',md(pd.DataFrame(readiness,columns=['Critère','Statut','Preuves','Limites']))+
        '\nLe respect du sujet n’est pas une validation en production. READY_WITH_LIMITATIONS exige livrables automatiques contrôlés et revue visuelle ; la répétition reste à faire par les étudiants.')
    status='READY_WITH_LIMITATIONS' if technical and automated and visual and app_valid else 'NOT_READY'
    write('FINAL_PROJECT_STATUS.md','Bilan destiné au binôme',
        f'**Statut actuel : {status}.**\n\n'
        'Déjà réalisé : CNN/MLP, 28 configurations, audits, baselines et diagnostics externes. Apport du binôme : CLIP gelé, HGB enrichis, stacking, conforme et benchmark des archives. '
        'Corrections : train-only dans les plis, familles, dates, seuils, exclusion de Tranco futur et parité. Architecture retenue : moteurs traçables séparés dans une interface commune ; aucune supériorité universelle sélectionnée sur test.\n\n'
        'Livrables : [notebook](../../notebooks/PhiShark2026_FINAL.ipynb), [HTML](../PhiShark2026_RESTITUTION.html), [mémoire PDF](../PHISHARK2026_RAPPORT_FINAL.pdf), '
        '[sources LaTeX](../latex/main.tex), [PowerPoint](../../presentation/PHISHARK2026_SOUTENANCE.pptx), [script oral](../../presentation/SCRIPT_ORAL.md), '
        '[PDF de soutenance](../../presentation/PHISHARK2026_SOUTENANCE.pdf), '
        '[60 questions](../../presentation/QUESTIONS_JURY_COMPLETES.md), [révision](../../presentation/GUIDE_REVISION_COMPLET.md).\n\n'
        'Limites non résolues : Facebook FP pour les branches URL V2/V3, d’autres FP pour le HGB du FULL malgré sa réussite sur ce cas connu, confusion source/classe, absence de validation multimodale externe prospective, familles restantes et politique de risque. '
        'Aucun push n’est automatique. L’archive ne contient que les fichiers autorisés par le contrôle de partage. La répétition humaine et la revue visuelle conditionnent l’usage final.')
    (FINAL/'status.json').write_text(json.dumps(dict(status=status,utc=stamp,technical_full_verified=technical,
        scientific_status='PARTIAL',human_rehearsal_measured=False,final_visual_review='PASS' if visual else 'PENDING_OR_STALE',
        app_runtime_status='PASS' if app_valid else 'PENDING_OR_STALE'),indent=2),encoding='utf8')
    print('FINAL_REPORTS_WRITTEN',status)
if __name__=='__main__':main()
