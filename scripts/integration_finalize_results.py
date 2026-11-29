"""Write the final companion study only from completed, validated FULL evidence."""
from pathlib import Path
import hashlib,json,sys,shutil
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];PARTNER=ROOT.parent/'PhiShark-Binome-V2';PUB=ROOT/'reports/integration_binome'
OUT=PARTNER/'resultats_a_renvoyer/v2'
TABLE_SERIAL=0
def read(path):return json.loads(path.read_text(encoding='utf8'))
def table(df):
    global TABLE_SERIAL
    TABLE_SERIAL+=1
    columns=list(df.columns)
    def value(x):
        if pd.isna(x):return 'Non défini'
        return f'{x:.6f}' if isinstance(x,float) else str(x)
    title=('Composition des partitions' if 'role' in columns else 'Seuils et matrices de confusion' if 'TP' in columns else 'Différences d’AP et intervalles appariés' if 'lower95' in columns else 'Coût des trois moteurs d’extraction' if 'engine' in columns else 'Couverture des ensembles et abstention' if 'alpha' in columns else 'Sensibilité aux graines et aux compositions' if 'AP_moyenne' in columns else 'Classement et compromis entre erreurs sur une même cohorte')
    return f'**Tableau {TABLE_SERIAL} — {title}.**\n\n'+'| '+' | '.join(columns)+' |\n|'+'---|'*len(columns)+'\n'+'\n'.join('| '+' | '.join(value(x) for x in row)+' |' for row in df.itertuples(index=False))+'\n'
def main():
    for file,key in [('completed_validation.json','PASS_TECHNICAL_CHECKS'),('share_review.json','PASS_SHARE_REVIEW'),('inference_parity.json','PASS_TECHNICAL_PARITY'),('rq3_equivalence_pilot.json','PASS_PILOT_EQUIVALENCE'),('served_bundle_verification.json','PASS_SERVED_BUNDLE_MATCHES_P1'),('paired_versions_provenance.json','PASS_PAIRED_DIAGNOSTIC')]:
        if read(OUT/file)['status']!=key:raise RuntimeError('Incomplete prerequisite: '+file)
    m=pd.read_csv(OUT/'metrics_all.csv');common=m.loc[m.cohort.eq('test_commun')&m.seed.eq(0)&m.protocol.isin(['P1_groupe','P2_temporel'])]
    columns=['model','n','AP','precision','recall','FPR','FNR']
    confusion=['model','threshold','TP','FP','FN','TN']
    sections=['# Étude complémentaire : CLIP gelé et stacking audité',
      '## Périmètre, provenance et questions',
      'Cette étude exécute le pack du binôme sur les 67 501 scans admissibles, dans un worktree et un environnement Python 3.12 isolés. Le commit reçu est 6c09074f95d607ba7bc5539ab08ef99d8c1220b6 ; les corrections locales sont liées aux résultats par des empreintes de sources. Les CNN, MLP et fusions neuronales V1/V2 restent conservés. Le CLIP ViT-B/32 est un encodeur profond préentraîné gelé ; sa tête image est une régression logistique. Il ne s’agit pas d’un fine-tuning du ViT ni d’un nouvel entraînement des anciens CNN.',
      '## Protocole et corrections avant mesure',
      'Les modèles URL, HTML et technique utilisent HistGradientBoosting ; TEXT utilise TF-IDF et régression logistique ; IMAGE utilise un embedding CLIP de 512 dimensions. Les fusions comparées sont moyenne, stacking logistique sur scores hors-pli et fusion précoce. La fusion exportée sans TEXT reste distincte de la fusion avec TEXT évaluée dans le pack.',
      'Le pack possède six têtes unimodales, mais quatre sources physiques : URL et URL+POP sont deux représentations de l’adresse ; HTML et TEXT dérivent de la même capture HTML. Ces têtes ne constituent pas six modalités indépendantes. FUSION_EARLY apprend un HGB sur les variables explicites et les scores hors-pli TEXT/IMAGE ; l’encodeur visuel reste gelé. Les cinq variantes de fusion de ce pack complètent les 28 configurations neuronales locales, sans remplacer leur étude systématique des sous-ensembles.',
      'Les familles vérifiées locales sont préservées et renforcées avec domaines/locataires et contenus identiques. TF-IDF et filtrage des colonnes TECH sont appris dans les trains autorisés, y compris les plis de stacking. Les seuils maximisent F1 sur validation ; une calibration conforme indépendante par groupes est réservée. La liste Tranco de novembre est exclue de P2 temporel. Une réparation documentée du parsing ISO conserve labels, scans et représentations CLIP.',
      'Les listes de marques restantes sont des connaissances externes rétrospectives. Leur retrait de Tranco ne prouve pas que chaque ressource était disponible sous cette forme au moment des captures. Le test d’août et les anciens tests externes ont déjà été consultés dans l’audit global : les résultats restent diagnostiques et ne remplacent pas une validation prospective indépendante.',
      'P1 utilise trois graines 0, 1 et 2, mais change à la fois la partition et le modèle. La graine 0 utilise trois plis OOF, les autres deux : leur dispersion ne mesure pas uniquement la variance d’initialisation. P2 apprend avant le 1er août et évalue les nouveaux groupes d’août ; sa validation est groupée dans le passé, pas une fenêtre glissante. P3 retire une source. Les sources étant associées aux classes, certains tests P3 n’ont qu’une classe : AP et ROC-AUC y sont non définies. Aucun chiffre manquant n’est remplacé par une performance inventée.']
    sections += ['## Composition et représentativité des partitions',
      'Les proportions P1 de 70/15/15 portent sur le nombre de groupes avant séparation validation/calibration, pas directement sur les scans. Les familles volumineuses peuvent déplacer fortement les effectifs et prévalences d’une graine à l’autre. Leur profil et les compositions par source sont publiés sans identifiants privés.',
      table(pd.read_csv(OUT/'audited_partition_summary.csv')[['protocol','role','n','groups','phishing','prevalence_phishing']]),
      'Profil de taille des familles : '+json.dumps(read(OUT/'audited_group_size_profile.json'),ensure_ascii=False)+'. Les dates UTC exactes sont dans audited_partition_summary.csv et les compositions détaillées dans audited_partition_sources.csv.']
    figure=OUT/'fig_served_bundle_common.png'
    if hashlib.sha256(figure.read_bytes()).hexdigest()!=read(OUT/'served_bundle_verification.json')['common_plot_sha256']:
        raise RuntimeError('Common-cohort figure differs from the verified exported heads')
    shutil.copy2(figure,PUB/figure.name)
    boot=pd.read_csv(OUT/'bootstrap_ap_differences.csv')
    for protocol in ['P1_groupe','P2_temporel']:
        part=common.loc[common.protocol.eq(protocol)]
        sections+=['## Résultats '+protocol+' sur cohorte commune, graine 0',table(part[columns]) if len(part) else 'Non faisable ou non mesuré ; voir splits.csv.']
        if len(part):sections.append(f"La prévalence phishing de cette cohorte commune est {100*float(part.iloc[0]['prevalence']):.2f} %. La baseline AP aléatoire dépend de cette prévalence. Les AP de P1 et P2 ne sont donc pas une comparaison contrôlée à composition constante ; interpréter aussi les matrices, le rappel et le FPR.")
        if len(part):sections+=['Seuils gelés et matrices de confusion :',table(part[confusion])]
        fixed=part.set_index('model')
        if {'URL','FUSION_STACK','FUSION_STACK_NOTEXT'}<=set(fixed.index):
            url=fixed.loc['URL'];stack=fixed.loc['FUSION_STACK'];served=fixed.loc['FUSION_STACK_NOTEXT']
            text=(f"Sur {int(url['n'])} scans communs, le stacking avec TEXT a une AP de {stack['AP']:.6f}, contre {url['AP']:.6f} pour URL. "
                f"La différence préspécifiée stacking moins URL est {stack['AP']-url['AP']:+.6f}. ")
            interval=boot.loc[boot.protocol.eq(protocol)&boot.reference.eq('FUSION_STACK')&boot.compared.eq('URL')]
            if len(interval):
                ci=interval.iloc[0];text+=f"Son intervalle à 95 % par groupes est [{ci['lower95']:.6f} ; {ci['upper95']:.6f}]. "
                text+=('Il contient zéro : une différence nette n’est pas établie sur cette cohorte. ' if ci['lower95']<=0<=ci['upper95'] else 'Il exclut zéro pour cette comparaison conditionnelle aux checkpoints et à cette cohorte. ')
            text+=(f"Le bundle servi sans TEXT a une AP de {served['AP']:.6f}, un rappel de {100*served['recall']:.2f} % et un FPR de {100*served['FPR']:.2f} %. "
                f"Avec ses propres seuils figés hors test, ses écarts fusion moins URL sont de {int(served['FP']-url['FP']):+d} FP et {int(served['FN']-url['FN']):+d} FN. "
                'Une valeur négative signifie moins d’erreurs de ce type ; les méthodes peuvent privilégier des compromis différents. Ces constats descriptifs ne sélectionnent aucun nouveau modèle ou seuil sur le test.')
            sections.append(text)
        if protocol=='P1_groupe':sections+=['![Figure — Courbes P1 des six têtes exportées sur une cohorte strictement commune. La ligne horizontale rappelle la prévalence phishing.](integration_binome/fig_served_bundle_common.png)']
    seeds=m.loc[m.cohort.eq('test_commun')&m.protocol.eq('P1_groupe')].groupby('model').agg(AP_moyenne=('AP','mean'),AP_ecart_type=('AP','std'),FPR_moyen=('FPR','mean'),rappel_moyen=('recall','mean')).reset_index()
    sections+=['## Sensibilité aux graines et compositions',table(seeds),'Ces résumés concernent des cohortes de test différentes selon la graine. Ils ne remplacent ni une comparaison contrôlée de splits ni plusieurs réentraînements profonds sur une partition identique.']
    paired=pd.read_csv(OUT/'paired_versions_metrics.csv')
    paired['model']=paired.version+' / '+paired.model
    sections+=['## Comparaison appariée avec la correction neuronale locale',
      'La cohorte est l’intersection des observations réellement hors entraînement dans les deux versions, avec quatre modalités disponibles et labels concordants. Les familles plus larges du pack sont aussi exclues si elles touchent un rôle local autre que test. Aucun seuil n’est réajusté sur cette intersection. Les tailles et représentations d’apprentissage restent différentes : la comparaison est descriptive, sans attribution causale à CLIP ou à une architecture.',
      table(paired[columns]),table(paired[confusion]),
      table(pd.read_csv(OUT/'paired_versions_bootstrap.csv')),
      'Les intervalles appariés rééchantillonnent des familles entières et sont conditionnels aux checkpoints. La V1 conserve des chevauchements historiques documentés ; ses scores sont gardés dans les chapitres précédents, sans classement direct sur des populations différentes.']
    sections+=['## Intervalles des apports multimodaux',table(pd.read_csv(OUT/'bootstrap_ap_differences.csv')),
      'Une différence d’AP dont l’intervalle contient zéro n’établit pas de supériorité sur cette population. Ces résultats ne servent pas à sélectionner rétroactivement des features ou seuils sur le test.']
    conformal=pd.read_csv(OUT/'conformal_abstention.csv')
    sections+=['## Calibration et abstention',table(conformal[['model','alpha','calibration_groups','set_coverage','mean_set_size','abstentions','n']]),
      table(conformal[['model','alpha','decided_fraction','error_when_decided','empty_sets']]),
      'Les scores de non-conformité sont agrégés par maximum de groupe sur une calibration distincte. L’échangeabilité des groupes et la stabilité des sources ne sont pas établies, surtout en temporalité. Les couvertures et erreurs affichées sont empiriques ; aucune garantie opérationnelle de 2 % ou 5 % n’est annoncée.']
    bench=pd.read_csv(OUT/'rq3_benchmark.csv');agg=bench.groupby(['engine','fraction','n']).agg(repetitions=('seconds','size'),secondes_moyennes=('seconds','mean'),secondes_ecart_type=('seconds','std'),debit_moyen=('throughput','mean')).reset_index()
    sections+=['## RQ3 : coût de l’extraction réelle des archives',table(agg),
      'Les trois moteurs exécutent la même extraction et une écriture Parquet via pandas sur le driver. Les mêmes fractions 5 %, 10 %, 25 % et 50 % sont mesurées trois fois. Le démarrage JVM est rapporté séparément. L’équivalence exacte des colonnes est vérifiée sur un pilote réel de 16 scans ; elle ne constitue pas un checksum de chaque fraction chronométrée. Spark est local sur une machine Windows, sans cluster. Les pics RSS du moniteur sont des sommes échantillonnées pouvant compter des pages partagées plusieurs fois. Les 48 mesures tabulaires Linux antérieures restent une autre expérience, avec un autre périmètre.']
    memory=pd.read_csv(OUT/'rq3_memory.csv')
    memory_summary=memory.groupby(['engine','fraction']).agg(pic_RSS_observe_Mio=('observed_peak_RSS_sum_MiB','max'),echantillons=('samples','sum')).reset_index()
    sections += ['Mémoire observée pendant les mêmes fenêtres chronométrées :',table(memory_summary),
      'Un observateur passif échantillonne les RSS de l’arbre des processus environ chaque seconde, puis aligne les fenêtres avec l’heure d’écriture des mesures et leur durée. Ce sont des maxima observés, avec des pages partagées potentiellement comptées plusieurs fois, et non des pics exacts de mémoire privée. L’ordre séquentiel puis multiprocessing puis Spark est fixe et les caches système ne sont pas purgés ; les effets d’ordre et de cache limitent la portée causale des comparaisons. La machine n’est pas un serveur dédié au benchmark.']
    sections+=['![Figure — Temps et débit de l’extraction réelle selon volume, trois répétitions par moteur.](final/RQ3_scalability.png)']
    sections+=['## Interface, règles et faux positifs',
      'Le bundle exporté est scellé et ses prétraitements sont vérifiés avant désérialisation. La parité d’inférence est vérifiée sur deux captures réelles, sans confondre ce test technique et un benchmark. Les dates de capture, le redimensionnement et la quantification CLIP correspondent à l’entraînement. Les résultats appris et les règles sont présentés séparément. La batterie publique connue retrouve 33/100 pour le CNN ancien et 98/100 pour son système hybride ; les poids CNN ne sont pas améliorés par ces règles. Tranco ne garantit pas qu’un domaine connu soit sain. Aucun cas Facebook ne choisit un nouveau seuil.',
      'Le manifeste conserve la révision et le SHA-256 des poids publics CLIP, les versions des bibliothèques visuelles et l’empreinte du code d’inférence. L’adaptateur refuse des poids, un prétraitement ou une version incompatibles ; le cache vérifié est servi hors ligne. Un instantané texte des sources exactes et une procédure de reconstruction accompagnent les résultats, sans corpus ni captures privées.',
      'Les six têtes exportées reproduisent les métriques P1 enregistrées, sur le test disponible et sa cohorte commune, sans ajuster les seuils. Ce contrôle global du bundle complète la parité du prétraitement sur deux captures ; il confirme quels modèles sont réellement servis, sans transformer le test historique en preuve externe.',
      'La capture live reste désactivée. Les démonstrations utilisent des archives locales. Un bundle du pack n’écrase pas silencieusement les CNN historiques. L’interface principale et les prétraitements neuronaux gardent leur provenance.']
    sanity=pd.read_csv(OUT/'sanity_urls_v2.csv')
    known=sanity.loc[sanity.url.isin(['https://www.facebook.com/','https://www.google.com/','https://github.com/'])]
    sections+=['### Cas publics connus : sorties apprises du FULL',table(known[['model','url','score','threshold','correct']]),
      'Ces URL ont déjà été utilisées pendant les diagnostics. Une correction sur Facebook ne valide pas la généralisation ; un autre site connu peut rester faux positif. Les seuils sont ceux de la validation, sans ajustement par site ni substitution du garde-fou. Les CNN et les branches TF-IDF V2/V3 conservent leurs résultats propres.']
    sections+=['## Conclusion, limites et prochaine évaluation',
      'L’exécution technique complète est vérifiée, tandis que la validation scientifique reste partielle. Les sources de collecte et les classes restent confondues. Le test d’août change simultanément la période et la source bénigne. Les familles et collisions contrôlées ne prouvent pas l’absence exhaustive de toutes les familles visuelles non détectées. La contribution causale précise des artefacts n’est pas identifiée.',
      'La prochaine collecte doit croiser classe, période, plateforme, source et condition de capture, distinguer réputation de l’URL et contenu observé, conserver les erreurs HTTP et organiser une double annotation des contradictions. Après gel des modèles, features, calibration et seuils, un nouveau lot indépendant doit mesurer le compromis entre faux positifs et phishing manqués. Les anciens tests externes consultés restent diagnostiques. Aucun label n’est modifié automatiquement.']
    sections+=['## Architecture commune de démonstration',
      'L’application principale propose aussi le pack dans un moteur isolé via CompanionInferenceEngine et un pont JSON local. Les environnements, poids, prétraitements et seuils restent distincts. Le garde-fou est informatif et ne remplace pas la classe apprise. Une erreur du moteur ne déclenche aucun repli silencieux vers une ancienne version. Les onglets communs présentent URL, ZIP, exemples, résultats scientifiques et architecture. Les ensembles conformes ne sont pas annoncés comme une politique d’inférence exportée. Les tests logiciels et la parité complètent cette intégration sans constituer une validation externe.']
    text='\n\n'.join(sections)+'\n';(PUB/'FINAL_SCIENTIFIC_SYNTHESIS.md').write_text(text,encoding='utf8')
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    payload=dict(status='VERIFIED_FULL',scientific_status='PARTIAL',metrics_sha256=sha(OUT/'metrics_all.csv'),bundle_sha256=read(OUT/'models/bundle_manifest.json')['bundle_sha256'],
        common_metrics=json.loads(common.to_json(orient='records')),rq3=json.loads(agg.to_json(orient='records')),paired_provenance=read(OUT/'paired_versions_provenance.json'),synthesis_sha256=sha(PUB/'FINAL_SCIENTIFIC_SYNTHESIS.md'))
    (PUB/'verified_full_summary.json').write_text(json.dumps(payload,indent=2,allow_nan=False),encoding='utf8')
    print('FULL_SYNTHESIS_WRITTEN',len(m),'metric rows')
if __name__=='__main__':main()
