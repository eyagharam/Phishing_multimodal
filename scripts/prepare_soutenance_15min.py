"""Prepare a 12-slide defense, timed script and jury questions from the final report."""
from pathlib import Path
import json,sys,re
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'))
import pandas as pd

def main():
    destination=ROOT/'presentation';source=destination/'source'
    internal=pd.read_csv(ROOT/'reports/v2/multimodal_historical_metrics.csv');internal=internal.loc[internal.policy.eq('max_f1')].set_index('model')
    external=pd.read_csv(ROOT/'reports/v3/new_test_metrics.csv');selected=json.loads((ROOT/'reports/v3/frozen.json').read_text())['selected']
    current=external.loc[external.model.eq(selected)&external.policy.eq('fpr05')].iloc[0];reference=external.loc[external.model.eq('URL_V2_REFERENCE')].iloc[0]
    slides=[]
    def add(title,subtitle,kind,points,notes,seconds):slides.append(dict(number=len(slides)+1,title=title,subtitle=subtitle,kind=kind,points=points,notes=notes,seconds=seconds))
    add('Détection multimodale du phishing','PhiShark2026 · démarche CRISP-DM · étude expérimentale','cover',[],
        'Nous présentons PhiShark2026, une étude de détection du phishing par quatre modalités. L’objectif est de mesurer la contribution de leur fusion, le compromis entre erreurs et les limites de généralisation. Le travail comprend le pipeline de données, les modèles, les expériences, une interface locale et un audit critique. Nous distinguons systématiquement les résultats exécutés des validations encore ouvertes. La démonstration est incluse dans ces quinze minutes.',25)
    add('Détecter une attaque avec des preuves incomplètes','Un faux positif bloque un site légitime ; un faux négatif laisse passer une attaque.','problem',
        ['URL : structure de l’adresse','HTML : texte et contenu capturé','Image : apparence de la page','Technique : signaux réseau et transport'],
        'Une URL seule ne décrit pas nécessairement ce que la page affiche. Le HTML peut contenir des indices textuels, l’image des indices visuels et les mesures techniques un contexte complémentaire. Une capture peut aussi manquer ou montrer une page d’erreur. Notre problématique est donc la complémentarité des preuves, et pas uniquement la maximisation d’une accuracy. Nous posons trois questions : la fusion aide-t-elle, résiste-t-elle à des périodes nouvelles, et quel est son coût de traitement ? Les études de Vulfin et CrossPhire motivent les fusions ; Aljofey justifie aussi une baseline classique.',60)
    add('67 502 scans, une qualité à auditer','67 501 admissibles · URL, HTML, screenshot et mesures techniques','data',
        ['34 115 bénins / 33 387 phishing avant quarantaine','Une archive en quarantaine, label conservé','Source et classe parfaitement associées','Pages expirées et modalités manquantes conservées'],
        'Nous réutilisons le corpus original sans visiter les sites. Une archive reste en quarantaine pour incohérence d’intégrité. Le point critique est la confusion parfaite entre source et classe : certains modèles peuvent apprendre les conditions de collecte. Nous examinons donc statuts HTTP, captures uniformes, valeurs manquantes et dates. Une page 404 n’est pas relabellisée automatiquement : réputation de l’URL et contenu capturé sont deux objets différents. Cette analyse explique pourquoi un excellent score de validation interne ne suffit pas à certifier la fiabilité sur de nouveaux sites.',60)
    add('CRISP-DM : préparer avant d’apprendre','Données → identités → cinq rôles → entraînement → évaluation gelée','protocol',
        ['Train encodeurs','Train fusion','Validation','Calibration','Test'],
        'La démarche CRISP-DM commence par la compréhension du problème et des données. La préparation ferme les identités de sites, locataires et contenus contrôlés, puis les collisions après encodage. En V2, 1653 paires proches vérifiées sont réunies. Une première tentative traversée par des familles a été disqualifiée. Les cinq rôles séparent apprentissage des encodeurs, apprentissage de la fusion, sélection, seuils et évaluation. Les vocabulaires et scalers voient seulement leur train autorisé. Le test historique déjà consulté reste diagnostique ; les nouveaux tests externes sont ouverts après gel.',75)
    add('Quatre encodeurs, quatre embeddings de 32 valeurs','Tous les encodeurs V2 sont entraînés depuis zéro sur leurs partitions autorisées.','models',
        ['U1 · CNN caractères URL, convolutions et pooling masqué','U2 · CNN du texte HTML visible, vocabulaire train seul','U3 · CNN RGB 96×96, résultat faible conservé','U4 · MLP de 21 mesures et 21 masques d’absence'],
        'Le CNN URL apprend des motifs locaux de caractères ; le CNN HTML des motifs de tokens du texte visible. Le pooling masqué évite que le padding devienne une preuve. Le petit CNN image traite le screenshot global. Le MLP technique reçoit les valeurs imputées et normalisées ainsi que les masques. Chaque branche fournit 32 valeurs. Les checkpoints sont choisis sur validation avec early stopping. La baseline TF-IDF/logistique de l’URL autonome reste distincte du CNN utilisé par la fusion. Les contraintes matérielles sont documentées ; le transfert visuel lourd n’est pas prétendu exécuté.',75)
    add('Fusion centrale et ablation : 28 configurations','Encodeurs gelés · têtes entraînées sur train_fusion · seuils sur calibration','fusion',
        ['M1 : moyenne renormalisée des scores présents','M2 : 128 embeddings + 4 masques → MLP','11 sous-ensembles × moyenne / tête logistique','4 unimodaux + M1 + M2 + 22 variantes'],
        'M1 combine les scores disponibles à poids égaux. M2 exploite les représentations intermédiaires et les masques. Nous étudions aussi les six paires, quatre triplets et le quadruplet, chacun par moyenne et régression logistique sur embeddings. Les 22 variantes ne sont pas 22 nouveaux CNN : elles partagent les encodeurs gelés. Une moyenne pondérée est une étude supplémentaire. Une modalité absente n’est jamais remplacée par un faux HTML ou screenshot ; sa présence est explicite et l’absence de toute preuve mène à une abstention.',65)
    add('RQ1 · La fusion apporte un signal complémentaire','13 208 scans complets V2, même cohorte historique diagnostique','central_chart',[],
        f"Sur les mêmes observations, M1 obtient une AP de {internal.loc['M1','AP']:.4f} et M2 de {internal.loc['M2','AP']:.4f}. Les quatre unimodaux ont des performances inférieures sur cette cohorte. L’image seule est faible, et nous conservons ce résultat. AP mesure le classement, indépendamment du seuil ; elle ne donne pas le nombre de fausses alertes en exploitation. Les intervalles rééchantillonnent des groupes entiers et restent conditionnels aux checkpoints. Une seule graine profonde ne décrit pas toute la variabilité d’entraînement. Les chiffres V1 restent dans le rapport, sur leur population et leur protocole propres.",80)
    add('Ajouter une modalité ne garantit pas un gain','Paires, triplets et quadruplet : l’ablation vérifie leur contribution.','ablation_chart',[],
        'Nous comparons ici URL et HTML, puis l’ajout de technique et d’image, avec deux méthodes de fusion. Le gain dépend de la tête et de la qualité du signal. Un faible CNN image peut ajouter du bruit. Les 28 configurations sont publiées ; l’ancien test ne choisit pas rétroactivement un gagnant final. Cette étude apporte une réponse interne à RQ1, pas une garantie que quatre modalités seront toujours meilleures que trois. La validation externe de la fusion exige de vraies captures compatibles.',55)
    add('URL seule : nouveau test, compromis défavorable au rappel','10 533 nouvelles URL réservées · modèle sélectionné sur quatre validations','external_chart',[],
        f"Le faux positif Facebook a déclenché six expériences URL supplémentaires. Le candidat est choisi avant le nouveau test. Il atteint AP {current.AP:.4f}, FPR {100*current.FPR:.2f} pour cent et rappel {100*current.recall:.2f} pour cent. La référence V2 obtient AP {reference.AP:.4f}. La différence d’AP est négative avec le bootstrap groupé. V3 évite 56 faux positifs mais manque 361 phishing supplémentaires à ces points de fonctionnement. Google devient bénin prédit, Facebook reste un faux positif. Aucun seuil n’est réajusté après test. L’objectif conjoint FPR au plus cinq pour cent et rappel au moins quatre-vingt-dix pour cent n’est pas atteint.",85)
    add('RQ2 et RQ3 : des réponses au périmètre précis','Deux fenêtres temporelles légères ; 48 mesures pandas / Spark local','scale',
        ['RQ2 : URL + HTML + TECH classiques, 2 calendriers et 2 graines','Fenêtres chevauchantes ; quatre réseaux futurs non validés','RQ3 : 0,524 s pandas / 2,246 s Spark, scénario non partitionné','67 501 lignes tabulaires ; JVM séparée ; aucun cluster testé'],
        'Le protocole temporel initial était infaisable car sa calibration ne contenait pas de bénins. Deux calendriers prédéfinis permettent une étude légère à trois modalités et deux graines, après purge des groupes. Ils ne valident pas M2 dans le futur et se chevauchent. Pour RQ3, nous avons 48 mesures Linux réellement exécutées : mêmes opérations, volumes et relecture exacte, avec démarrage JVM séparé. À ce volume tabulaire, pandas est plus rapide que Spark local. Nous ne présentons ni cette expérience comme distribuée, ni le traitement tabulaire comme le coût complet de capture des archives.',65)
    add('Démonstration locale · deux minutes','Aucun entraînement, aucune visite du site, modèles et seuils figés.','demo',
        ['V2 : charger benign.zip puis phishing.zip','Afficher scores, seuils, M1/M2 et les combinaisons','Distinguer label historique et prédiction','Montrer Facebook et rappeler le faux positif'],
        'Exécuter la démonstration décrite dans reports/v3/DEMONSTRATION_2_MINUTES.md. Les deux archives locales réelles sont préparées dans artifacts/v3/demo et les 28 scores sont vérifiés. Il s’agit d’illustrations choisies après évaluation, pas d’un nouveau benchmark. Si l’interface ralentit, montrer le HTML autonome et annoncer explicitement des résultats enregistrés. Garder le cas Facebook visible comme limite, sans changer le seuil pour la démonstration.',120)
    add('Contributions, limites et prochaine validation','Un pipeline reproductible et une étude critique ; un prototype de recherche.','closing',
        ['Réalisé : pipeline, 4 encodeurs, 28 configurations, interface et audits','Mesuré : compromis FP/FN et nouveaux tests URL après gel','Ouvert : captures externes, répétitions profondes, RQ2 et cluster','Suite : collecte croisée, revue humaine et prochain lot scellé'],
        'Les contributions sont la traçabilité du pipeline, l’étude de complémentarité multimodale, les diagnostics des biais et une évaluation qui conserve les résultats défavorables. Le projet fournit un livrable académique vérifiable ; il n’est pas certifié pour sécuriser des URL arbitraires. La suite prioritaire est une collecte croisant classes, sources, périodes et plateformes, avec de vraies captures et une revue humaine des contradictions. Le modèle, les features, la calibration et les seuils doivent être figés avant le prochain lot indépendant. Nous terminons sur cette distinction entre réalisation technique et niveau de preuve scientifique.',75)
    partner_file=ROOT/'reports/integration_binome/verified_full_summary.json'
    partner=json.loads(partner_file.read_text(encoding='utf8')) if partner_file.exists() else None
    if partner:
        assert partner['status']=='VERIFIED_FULL'
        slides[8].update(title='Étude complémentaire : CLIP et stacking',subtitle='Pack audité · P1 graine 0 · stacking servi sans TEXT · cohorte propre au pack',kind='partner_chart',
            notes='Le pack complémentaire associe des modèles explicites à un encodeur CLIP préentraîné gelé. Il ne remplace pas les quatre encodeurs neuronaux présentés avant. Les têtes sont entraînées sur PhiShark et le stacking apprend sur scores hors-pli, avec prétraitements réappris dans chaque pli. Ce graphique compare uniquement les modalités sur la cohorte commune P1 de ce pack. Les chiffres ne se comparent pas directement aux diapositives précédentes, dont la population et le protocole diffèrent. Une comparaison appariée entre versions est documentée dans le mémoire, sans réajuster de seuil. Les règles URL restent séparées des modèles appris ; les 98 cas réussis sur 100 ne corrigent pas les poids du CNN.')
        slides[4]['notes']=slides[4]['notes'].replace('le transfert visuel lourd n’est pas prétendu exécuté.','une étude CLIP gelée distincte est présentée ensuite, avec ses propres têtes et partitions.')
        slides[9]['notes']='Le protocole complémentaire P2 entraîne avant août et teste de nouveaux groupes en août. Il change aussi de source bénigne : la baisse ou hausse ne peut être attribuée au temps seul. Les variables de popularité issues de novembre sont exclues. Pour RQ3, Python séquentiel, multiprocessing et Spark local exécutent une même extraction d’archives, sur quatre fractions et trois répétitions. L’écriture Parquet se fait sur le driver pour les trois moteurs et le démarrage JVM est séparé. Un pilote de seize scans vérifie l’égalité exacte des colonnes. Ce benchmark reste local et diffère des quarante-huit mesures tabulaires Linux antérieures. Les sources, matrices de confusion et limites figurent dans le rapport.'
        slides[9]['subtitle']='Août : stacking sans TEXT · période et source nouvelles · coût local mesuré'
        slides[11]['points'][2]='Ouvert : captures externes, répétitions profondes et cluster'
    assert len(slides)==12 and sum(s['seconds'] for s in slides)==840
    word_count=sum(len(re.findall(r'\b\w+\b',s['notes'])) for s in slides if s['kind']!='demo')
    timing=dict(main_slides=12,speaking_budget_seconds=720,demo_seconds=120,margin_seconds=60,total_limit_seconds=900,planned_seconds=840,
        script_words_excluding_demo=word_count,estimated_at_110_words_per_minute_seconds=word_count/110*60+120,
        human_rehearsal_measured=False,source_report='reports/PHISHARK2026_RAPPORT_FINAL.pdf')
    assert timing['estimated_at_110_words_per_minute_seconds']<=840
    # pandas exports missing measurements as JSON null, never the invalid JSON token NaN.
    payload=dict(slides=slides,internal=json.loads(internal.reset_index().to_json(orient='records')),
        external=json.loads(pd.DataFrame([reference,current]).to_json(orient='records')),timing=timing,partner=partner)
    (source/'soutenance_15min.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
    (destination/'TIMING_15_MINUTES.json').write_text(json.dumps(timing,indent=2),encoding='utf8')
    script='# Script oral final — 15 minutes maximum, démonstration comprise\n\nBudget : 12 minutes de parole, 2 minutes de démonstration, 1 minute de marge. Le débit de parole doit être vérifié par répétition réelle. Les deux ZIP sont déjà préparés ; aucun entraînement pendant l’oral.\n\n'
    elapsed=0
    for s in slides:
        end=elapsed+s['seconds'];script+=f"## {s['number']}. {s['title']} — {elapsed//60:02d}:{elapsed%60:02d} à {end//60:02d}:{end%60:02d}\n\n{s['notes']}\n\n";elapsed=end
    (destination/'SCRIPT_ORAL.md').write_text(script,encoding='utf8')
    (destination/'narrative_plan.md').write_text('# Plan final de soutenance\n\nProblématique → corpus et biais → CRISP-DM et protocole → architectures → fusions → résultats et ablations → généralisation URL → temporalité et coût → démonstration → limites et contributions.\n\n12 diapositives principales, 14 minutes planifiées dont 2 de démonstration, 1 minute de marge. Les détails complets restent dans le mémoire et les réponses du jury.\n',encoding='utf8')
    questions=destination/'QUESTIONS_JURY.md'
    extra='''\n\n## Que démontre la nouvelle étude V3 ?

Six variantes sont comparées sur quatre validations, puis le candidat gelé est évalué sur 10 533 nouveaux domaines/observations réservés. Le candidat sélectionné whole_natural a une AP de 0,937169 contre 0,943440 pour V2. L’intervalle de différence d’AP est négatif. À leurs seuils gelés, V3 évite 56 FP mais ajoute 361 FN ; Google est prédit bénin, Facebook reste FP. Ce n’est pas une amélioration universelle. Les deux variantes structurées atteignent la limite du solveur et ne sont pas présentées comme optimisations convergées.

## Pourquoi peut-on soutenir un projet qui conserve des erreurs ?

Un travail académique doit définir une question, exécuter une méthode reproductible, comparer les modèles, analyser les erreurs et circonscrire ses conclusions. Les résultats négatifs sont une contribution lorsqu’ils sont traçables. Cela ne permet pas de vendre le prototype comme détecteur de sécurité validé.

## Que reste-t-il avant un vrai déploiement ?

Collecte prospective équilibrée et annotée indépendamment, captures externes compatibles à quatre modalités, contrôle des familles, répétitions profondes, politique FP/FN préenregistrée et nouveau lot scellé. Aucun label n’est corrigé automatiquement à partir d’un score ou d’une page 404.
'''
    previous=questions.read_text(encoding='utf8').split('\n\n## Que démontre la nouvelle étude V3 ?')[0];questions.write_text(previous+extra,encoding='utf8')
    (destination/'ARGUMENTAIRE_SOUTENANCE.md').write_text((ROOT/'reports/v3/SCIENTIFIC_SYNTHESIS.md').read_text(encoding='utf8'),encoding='utf8')
    print('SOUTENANCE_SOURCE_READY',json.dumps(timing))

if __name__=='__main__':main()
