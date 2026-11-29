"""Generate the required V2 reports from executed evidence, including partial statuses."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'))
import pandas as pd
from v2_audit_prepare import ACTIVE,OUT,PUB,save,sha

def read(path,default=None):return json.loads(path.read_text(encoding='utf8')) if path.exists() else default
def table(frame,columns=None):
    if columns is not None:frame=frame[columns]
    def cell(v):return f'{v:.6f}' if isinstance(v,float) else str(v).replace('|','/')
    return '| '+' | '.join(frame.columns)+' |\n| '+' | '.join(['---']*len(frame.columns))+' |\n'+'\n'.join('| '+' | '.join(cell(v) for v in row)+' |' for row in frame.itertuples(index=False,name=None))+'\n'
def write(name,text):(PUB/name).write_text(text,encoding='utf8',newline='\n')

def main():
    family=read(PUB/'verified_near_family_audit.json',{})
    encoding=read(PUB/'encoding_and_split_checks.json',{})
    evaluation=read(OUT/'evaluation_stage.json',{})
    baseline=pd.read_csv(PUB/'baseline_validation.csv') if (PUB/'baseline_validation.csv').exists() else pd.DataFrame()
    status=[]
    protected=read(OUT/'v1_protected_sha256.json',{})
    failures=[];archived_notebook=False
    for name,expected in protected.items():
        if sha(ROOT/name)!=expected:
            if name.startswith('notebooks/'):
                original=ROOT/ACTIVE.get('original_v1_snapshot',ACTIVE['root'])/'backup/worktree'/name
                if original.exists() and sha(original)==expected:archived_notebook=True;continue
            failures.append(name)
    status.append(dict(control='Préservation V1',status='PASS' if not failures else 'FAIL',evidence=f'{len(protected)} empreintes ; notebook V1 archivé={archived_notebook}'))
    status.append(dict(control='Identités et paires proches vérifiées',status='PASS' if encoding.get('group_overlaps')==0 and family.get('final_crossings')==0 else 'PARTIAL',evidence='Fermeture des familles vérifiées ; candidats HTML ouverts conservés'))
    status.append(dict(control='Familles HTML non vérifiées / revue humaine',status='PARTIAL',evidence=f"{family.get('open_html_candidates','?')} candidats ; {family.get('cross_label_html_candidates','?')} paires à labels différents ; aucun label modifié"))
    status.append(dict(control='Apprentissage des branches V2',status='PASS' if (OUT/'neural_stage.json').exists() else 'PARTIAL',evidence='Checkpoints neufs et validation uniquement ; source et split signés'))
    status.append(dict(control='Évaluation finale URL indépendante des choix',status='PASS' if evaluation else 'PARTIAL',evidence='UCI et PhreshPhish, domaines séparés et ouverture après gel ; lots historiques, non prospectifs'))
    status.append(dict(control='Validation multimodale externe',status='BLOCKED_DATA',evidence='Aucune capture multimodale externe compatible disponible ; aucune capture fabriquée'))
    status.append(dict(control='Répétitions de tous les réseaux',status='PARTIAL',evidence='Une graine pour les réseaux ; bootstrap conditionnel distinct de la variabilité des entraînements'))
    temporal=read(PUB/'temporal_light_execution.json',{})
    status.append(dict(control='RQ2 temporel',status='PARTIAL' if temporal and temporal.get('status')!='NOT_FEASIBLE' else 'NOT_FEASIBLE',evidence='Protocole initial non faisable ; deux calendriers alternatifs prédéfinis pour une expérience légère à trois modalités'))
    spark=read(ROOT/'reports/validation_soutenance/spark_status.json',{})
    status.append(dict(control='RQ3 Spark local',status='PASS' if spark.get('status')=='PASS' else 'BLOCKED_RESOURCE',evidence='48 mesures comparables Linux préexistantes ; ne prouve pas un cluster'))
    status.append(dict(control='RQ3 cluster multi-exécuteurs',status='BLOCKED_RESOURCE',evidence='Aucun cluster multi-exécuteurs disponible'))
    pd.DataFrame(status).to_csv(PUB/'validation_status.csv',index=False)
    write('JURY_READINESS_AUDIT.md','# État de validation scientifique V2\n\n'+table(pd.DataFrame(status))+'\n**Statut global : PARTIAL.** Aucun feu vert de déploiement n’est déduit des tests logiciels ni des scores historiques. Les limites de données et les travaux non exécutés restent affichés.\n')
    write('DATASET_AND_SPLIT_AUDIT.md','# Audit des données et des partitions V2\n\n'
        '67 502 scans bruts, 67 501 admissibles ; cache canonique inchangé et signé. La source est parfaitement associée au label dans ce corpus (V de Cramér = 1). Aucun label n’est corrigé automatiquement. Les champs de cohérence CSV/archives et la quarantaine sont ceux de l’extraction V1 attestée ; les nouvelles expériences réutilisent ces données réelles.\n\n'
        '## Familles et corrections du protocole\n\n'
        f"La tentative préliminaire est exclue des résultats finaux : {family.get('preliminary_crossings','?')} paires vérifiées traversaient ses rôles. Le protocole actif unit {family.get('verified_pairs','?')} paires multimodales proches et ferme les collisions après encodage. Les groupes de l’ancien test restent hors apprentissage et sélection. La nouvelle population diagnostique peut être plus grande, donc les comparaisons V1/V2 sont restreintes aux mêmes scans de l’ancien test.\n\n"
        +table(pd.read_csv(PUB/'v2_partition_counts.csv'))+
        '\nLes quasi-doublons non vérifiés ne sont pas considérés automatiquement comme erreurs de labels. La file privée de revue contient les paires, leurs classes et la priorité ; les tableaux publiés restent agrégés. L’archive retrouvée contient 4 712 candidats et 154 paires à labels différents ; ces effectifs ne doivent pas être confondus avec le sous-ensemble de 201 cité dans un état d’audit antérieur.\n')
    write('ROOT_CAUSE_ANALYSIS.md','# Diagnostic de généralisation et correction scientifique de PhiShark2026\n\n'
        'Le faux positif Facebook de V1 est reproduit par son checkpoint. L’URL seule V1 a 41,14 % de faux positifs sur le test commun. Son AP validation 0,9930, contre 0,7444 en calibration, ne s’explique pas par le seul seuil : AP est indépendante du seuil.\n\n'
        'La composition des groupes diffère fortement : les plus grands groupes V1 ont 46 scans en train_encoder, 2 736 en validation et 1 402 en calibration. Les dérives KS/JS/PSI et différences standardisées sont publiées dans les CSV d’audit initiaux. Le classifieur adversarial groupé a produit des AUC instables (0,172 ; 0,855 ; 0,620) : il ne constitue pas une preuve stable d’un mécanisme unique. Les groupes massifs et la confusion source/classe limitent l’identification causale.\n\n'
        'La correction porte sur les familles indépendantes, l’affectation par composition, le padding masqué, les baselines et le développement externe séparé. La tentative préliminaire présentant des traversées de familles est conservée mais disqualifiée. Aucune fraction causale des performances attribuable aux artefacts n’est inventée. Les diagnostics longueur/hôte/chemin/query, qualité et masques mesurent des associations. Dans ce corpus, prédire la source revient à prédire le label : ces deux facteurs ne peuvent pas être isolés par une simple précision de classification.\n')
    write('UNIMODAL_COMPARISON.md','# Comparaison des candidats unimodaux V2\n\n'
        +'Validation uniquement ; les populations interne et externe sont indiquées séparément. Les diagnostics ne sont pas des candidats de sélection.\n\n'
        +(table(baseline) if len(baseline) else 'Apprentissage en cours ; aucun score inventé.\n')+
        ('\n## Entraînements neuronaux\n\n'+table(pd.read_csv(PUB/'neural_training.csv'),['model','best_epoch','validation_selection_AP','training_seconds','parameters']) if (PUB/'neural_training.csv').exists() else '\nLes encodeurs sont en cours d’entraînement ; seuls les checkpoints terminés font foi.\n')+
        '\nLa branche CNN URL de la fusion et le candidat URL autonome sélectionné ne sont pas confondus. Une baseline classique peut être retenue pour l’URL seule sans être rebaptisée CNN. U3 préentraîné et le cache 128px sont conditionnés au budget mesuré dans image_pilot.json.\n')
    if evaluation:
        freeze=read(OUT/'frozen_v2.json');external=pd.read_csv(PUB/'external_final_metrics.csv');multimodal=pd.read_csv(PUB/'multimodal_historical_metrics.csv')
        main=multimodal.loc[multimodal.policy.eq('max_f1')]
        selected=freeze['selected_standalone_url']
        write('MULTIMODAL_COMPARISON.md','# Fusions multimodales V2 réellement évaluées\n\n'
            'Quatre encodeurs neufs ; têtes ajustées seulement sur train_fusion ; seuils sur calibration. Les 28 configurations principales comprennent quatre unimodaux, M1, M2 et 11 sous-ensembles × LATE/LINEAR. Une moyenne pondérée apprise hors test est supplémentaire.\n\n'
            +table(main,['model','n','coverage','AP','precision','recall','F1','FPR','FNR','FP','FN'])+
            '\nLes lignes portent sur la cohorte commune de l’ancien test. Aucune conclusion de généralisation multimodale externe n’est tirée d’un test externe URL seul. Les intervalles groupés sont dans group_bootstrap_intervals.csv ; ils sont conditionnels aux checkpoints et ne mesurent pas la variabilité multi-graines.\n')
        calrows=[dict(model=name,joint_target=p['joint_target_status'],**p['thresholds']) for name,p in freeze['external_url_policies'].items()]
        write('CALIBRATION_ANALYSIS.md','# Calibration et politiques V2\n\n'
            'Les seuils max-F1, FPR≤5 %, rappel≥90 % et coût FP=FN sont calculés uniquement sur calibration. Les objectifs conjoints sont marqués NON_ATTAINED lorsqu’ils sont incompatibles.\n\n'
            +table(pd.DataFrame(calrows))+'\n## Calibration probabiliste distincte\n\n'+json.dumps(read(PUB/'probability_calibration.json'),indent=2,ensure_ascii=False)+
            '\n\nPlatt est ajusté sur une moitié groupée de calibration et évalué sur l’autre ; il reste diagnostique et n’est pas déployé comme probabilité certifiée. Une zone d’abstention n’est pas validée ; les erreurs restent dans les métriques globales.\n')
        chosen=external.loc[(external.model.eq(selected)&external.policy.eq('fpr05'))|external.model.eq('U1_V1')]
        write('EXTERNAL_VALIDATION.md','# Test externe URL tenu à l’écart\n\n'
            f"Candidat autonome sélectionné sur validation : `{selected}`. Les modèles et seuils ont été gelés avant l’ouverture du test. Le marqueur et son empreinte sont conservés. Aucun choix n’est révisé en fonction de ces résultats.\n\n"
            +table(chosen,['dataset','model','policy','n','AP','ROC_AUC','precision','recall','FPR','FNR','FP','FN'])+
            '\n[UCI PhiUSIIL 967](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset), Prasad & Chandra (2024), CC BY 4.0. Les labels natifs sont inversés pour adopter 1=phishing. Les domaines historiques et les adresses de débogage connues sont exclus ; les suffixes privés préservent les locataires. UCI présente seulement des racines HTTPS parmi ses bénins : sa bonne performance ne suffit pas pour les chemins légitimes profonds.\n\n'
            '[PhreshPhish](https://huggingface.co/datasets/phreshphish/phreshphish), CC BY 4.0 pour la recherche anti-phishing, apporte des URL profondes réelles. Les trois premiers shards de chaque split natif constituent un échantillon de convenance, pas un tirage représentatif global. URL/labels/dates sont lus par plages Parquet ; aucun site n’est visité. Les domaines et préfixes de tout PhiShark et de tout UCI sont exclus ; le test natif exclut aussi tout groupe du développement Phresh. Sa calibration est séparée ; les deux tests sont ouverts après le même gel.\n\n'
            'L’enrichissement et la pondération racine/profondeur ont été décidés sur la composition du train avant les nouveaux fits et avant les scores finaux. Ces tests ne sont ni prospectifs ni des vérités terrain revérifiées en ligne. Les gains ne sont pas attribués à l’architecture seule.\n\n**Multimodal externe : BLOCKED_DATA pour les quatre modalités.** Aucune capture n’est simulée.\n')
        matched=pd.read_csv(PUB/'v1_v2_matched.csv')
        write('V1_V2_COMPARISON.md','# Comparaison V1/V2 appariée\n\n'
            +table(matched,['version','model','n','AP','precision','recall','F1','FPR','FNR','FP','FN'])+
            '\nComparaison restreinte aux mêmes scans de l’ancien test, déjà consulté donc diagnostique. Le réentraînement, le protocole et l’ajout externe sont des changements simultanés ; aucun effet causal unique n’est affirmé. Les contrôles à taille/architecture constantes sont séparés dans controlled_url_design.json et leurs mesures diagnostiques quand disponibles.\n')
        summary='# Diagnostic de généralisation et correction scientifique de PhiShark2026\n\n'
        summary+='Les modèles V1 sont préservés. Une tentative V2 préliminaire a été disqualifiée après découverte de familles proches traversant ses partitions. Le résultat V2 ci-dessous emploie la fermeture de 1 653 paires vérifiées, le vocabulaire train-only et des checkpoints neufs. Le test externe n’a été ouvert qu’après gel.\n\n'
        summary+='## URL seule : résultat externe\n\n'+table(chosen,['dataset','model','n','AP','recall','precision','FPR','FNR'])
        summary+='\n## Comparaison multimodale appariée sur l’ancien test\n\n'+table(matched,['version','model','n','AP','recall','precision','FPR','FP','FN'])
        summary+='\n## Portée et limites\n\nLes tests externes portent sur des URL et annotations historiques UCI/PhreshPhish, avec domaines distincts, pas sur des captures multimodales externes ni une collecte prospective. L’audit UCI a révélé 100 % de racines HTTPS parmi les bénins : de vrais chemins bénins profonds Phresh ont été ajoutés avant les nouveaux apprentissages URL, avec pondération limitée au train. La sélection repose sur trois validations ; les deux tests sont ouverts après gel commun. Les 4 712 candidats HTML non vérifiés restent en revue, sans modification automatique des labels. Les objectifs FPR/rappel ne sont pas garantis. La variabilité des entraînements profonds n’est pas estimée avec plusieurs graines. La contribution multimodale reste une comparaison interne traçable.\n'
        supplement=PUB/'SCIENTIFIC_V2_SUPPLEMENT.md'
        if supplement.exists():summary+='\n'+supplement.read_text(encoding='utf8')
        write('SCIENTIFIC_V2_SYNTHESIS.md',summary)
    else:
        for name,title in [('MULTIMODAL_COMPARISON.md','Fusions'),('CALIBRATION_ANALYSIS.md','Calibration'),('EXTERNAL_VALIDATION.md','Validation externe'),('V1_V2_COMPARISON.md','V1/V2')]:
            write(name,f'# {title} — V2\n\nStatut PARTIAL : l’exécution correspondante n’est pas terminée. Aucun résultat final ni performance externe ne sont revendiqués.\n')
    temporal=pd.read_csv(PUB/'temporal_three_modalities.csv') if (PUB/'temporal_three_modalities.csv').exists() else pd.DataFrame()
    write('TEMPORAL_VALIDATION.md','# Validation temporelle\n\nLe protocole initial reste NOT_FEASIBLE. Deux calendriers historiques de juin, définis avant leurs scores et purgés par groupes V2, sont examinés.\n\n'
        +(table(temporal.loc[temporal.policy.eq('max_f1')],['calendar','seed','model','n','coverage','AP','recall','FPR','FP','FN']) if len(temporal) else 'Les apprentissages temporels légers restent à exécuter.\n')+
        '\nRQ2 reste PARTIAL : l’expérience légère compare trois modalités classiques réelles, pas les quatre encodeurs et M2 temporels. Les fenêtres se chevauchent et ne sont pas deux réplications indépendantes. Les horodatages natifs et les durées négatives demandent clarification.\n')
    write('BIG_DATA_VALIDATION.md','# RQ3 — preuves effectivement disponibles\n\n'
        'L’échec Windows initial et le microtest JVM sont historiques. Une comparaison locale Linux est déjà exécutée avec 48 mesures : 24 pandas/PyArrow et 24 Spark, quatre fractions, deux scénarios, trois répétitions et égalité exacte après relecture. Le démarrage JVM est mesuré séparément.\n\n'
        'À 67 501 lignes, les médianes sont 0,5236 s contre 2,2456 s sans partitionnement, et 0,9439 s contre 8,5762 s avec partitionnement. Les temps Windows ne sont pas appariés aux temps Linux. Les caches OS et l’ordre des moteurs ne sont pas contrôlés. Le corpus/cache tabulaire est identique ; cette preuve reste valable pour ce périmètre de traitement et n’est pas un coût de capture multimodale ni une preuve multi-nœuds. Voir reports/validation_soutenance/spark_pandas_measurements.csv et spark_status.json.\n\n'
        'Cluster multi-exécuteurs : BLOCKED_RESOURCE. La réexécution inutile du benchmark n’est pas prioritaire sur la correction des modèles.\n')
    save(PUB/'report_generation.json',dict(experiment=ACTIVE['experiment_id'],evaluation_available=bool(evaluation),global_status='PARTIAL',v1_hash_failures=failures))
    print('V2_REPORTS_REFRESHED','evaluation=',bool(evaluation),'V1 failures=',len(failures))

if __name__=='__main__':main()
