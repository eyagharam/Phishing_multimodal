# Étude complémentaire : CLIP gelé et stacking audité

## Périmètre, provenance et questions

Cette étude exécute le pack du binôme sur les 67 501 scans admissibles, dans un worktree et un environnement Python 3.12 isolés. Le commit reçu est 6c09074f95d607ba7bc5539ab08ef99d8c1220b6 ; les corrections locales sont liées aux résultats par des empreintes de sources. Les CNN, MLP et fusions neuronales V1/V2 restent conservés. Le CLIP ViT-B/32 est un encodeur profond préentraîné gelé ; sa tête image est une régression logistique. Il ne s’agit pas d’un fine-tuning du ViT ni d’un nouvel entraînement des anciens CNN.

## Protocole et corrections avant mesure

Les modèles URL, HTML et technique utilisent HistGradientBoosting ; TEXT utilise TF-IDF et régression logistique ; IMAGE utilise un embedding CLIP de 512 dimensions. Les fusions comparées sont moyenne, stacking logistique sur scores hors-pli et fusion précoce. La fusion exportée sans TEXT reste distincte de la fusion avec TEXT évaluée dans le pack.

Le pack possède six têtes unimodales, mais quatre sources physiques : URL et URL+POP sont deux représentations de l’adresse ; HTML et TEXT dérivent de la même capture HTML. Ces têtes ne constituent pas six modalités indépendantes. FUSION_EARLY apprend un HGB sur les variables explicites et les scores hors-pli TEXT/IMAGE ; l’encodeur visuel reste gelé. Les cinq variantes de fusion de ce pack complètent les 28 configurations neuronales locales, sans remplacer leur étude systématique des sous-ensembles.

Les familles vérifiées locales sont préservées et renforcées avec domaines/locataires et contenus identiques. TF-IDF et filtrage des colonnes TECH sont appris dans les trains autorisés, y compris les plis de stacking. Les seuils maximisent F1 sur validation ; une calibration conforme indépendante par groupes est réservée. La liste Tranco de novembre est exclue de P2 temporel. Une réparation documentée du parsing ISO conserve labels, scans et représentations CLIP.

Les listes de marques restantes sont des connaissances externes rétrospectives. Leur retrait de Tranco ne prouve pas que chaque ressource était disponible sous cette forme au moment des captures. Le test d’août et les anciens tests externes ont déjà été consultés dans l’audit global : les résultats restent diagnostiques et ne remplacent pas une validation prospective indépendante.

P1 utilise trois graines 0, 1 et 2, mais change à la fois la partition et le modèle. La graine 0 utilise trois plis OOF, les autres deux : leur dispersion ne mesure pas uniquement la variance d’initialisation. P2 apprend avant le 1er août et évalue les nouveaux groupes d’août ; sa validation est groupée dans le passé, pas une fenêtre glissante. P3 retire une source. Les sources étant associées aux classes, certains tests P3 n’ont qu’une classe : AP et ROC-AUC y sont non définies. Aucun chiffre manquant n’est remplacé par une performance inventée.

## Composition et représentativité des partitions

Les proportions P1 de 70/15/15 portent sur le nombre de groupes avant séparation validation/calibration, pas directement sur les scans. Les familles volumineuses peuvent déplacer fortement les effectifs et prévalences d’une graine à l’autre. Leur profil et les compositions par source sont publiés sans identifiants privés.

**Tableau 1 — Composition des partitions.**

| protocol | role | n | groups | phishing | prevalence_phishing |
|---|---|---|---|---|---|
| P1_seed0 | train | 38653 | 22925 | 15744 | 0.407316 |
| P1_seed0 | val | 4255 | 2457 | 2212 | 0.519859 |
| P1_seed0 | cal | 5260 | 2456 | 2069 | 0.393346 |
| P1_seed0 | test | 19333 | 4912 | 13361 | 0.691098 |
| P1_seed1 | train | 51828 | 22925 | 26483 | 0.510979 |
| P1_seed1 | val | 3940 | 2457 | 1878 | 0.476650 |
| P1_seed1 | cal | 4163 | 2456 | 1962 | 0.471295 |
| P1_seed1 | test | 7570 | 4912 | 3063 | 0.404624 |
| P1_seed2 | train | 48645 | 22925 | 25872 | 0.531853 |
| P1_seed2 | val | 4206 | 2457 | 1955 | 0.464812 |
| P1_seed2 | cal | 4365 | 2456 | 1996 | 0.457274 |
| P1_seed2 | test | 10285 | 4912 | 3563 | 0.346427 |
| P2_temporel | train | 51109 | 24090 | 27002 | 0.528322 |
| P2_temporel | val | 3479 | 2126 | 1639 | 0.471112 |
| P2_temporel | cal | 3301 | 2125 | 1255 | 0.380188 |
| P2_temporel | test | 5588 | 4409 | 1638 | 0.293128 |


Profil de taille des familles : {"groups": 32750, "min": 1, "median": 1.0, "p90": 2.0, "p99": 10.0, "max": 11620, "largest_group_fraction": 0.1721455978429949, "private_group_identifiers_exported": false}. Les dates UTC exactes sont dans audited_partition_summary.csv et les compositions détaillées dans audited_partition_sources.csv.

## Résultats P1_groupe sur cohorte commune, graine 0

**Tableau 2 — Classement et compromis entre erreurs sur une même cohorte.**

| model | n | AP | precision | recall | FPR | FNR |
|---|---|---|---|---|---|---|
| URL | 18944 | 0.967608 | 0.928752 | 0.842834 | 0.143830 | 0.157166 |
| URL+POP | 18944 | 0.969578 | 0.934588 | 0.839620 | 0.130723 | 0.160380 |
| HTML | 18944 | 0.965892 | 0.944691 | 0.781544 | 0.101787 | 0.218456 |
| TEXT | 18944 | 0.978165 | 0.974594 | 0.836560 | 0.048511 | 0.163440 |
| TECH | 18944 | 0.990622 | 0.960192 | 0.919122 | 0.084766 | 0.080878 |
| IMAGE | 18944 | 0.906563 | 0.858042 | 0.761726 | 0.280340 | 0.238274 |
| FUSION_STACK | 18944 | 0.996673 | 0.977506 | 0.954319 | 0.048851 | 0.045681 |
| FUSION_STACK_NOTEXT | 18944 | 0.995752 | 0.969465 | 0.959599 | 0.067234 | 0.040401 |
| FUSION_STACK_POP | 18944 | 0.996681 | 0.977109 | 0.956997 | 0.049872 | 0.043003 |
| FUSION_MEAN | 18944 | 0.995586 | 0.977173 | 0.953172 | 0.049532 | 0.046828 |
| FUSION_EARLY | 18944 | 0.996490 | 0.968056 | 0.966945 | 0.070979 | 0.033055 |


La prévalence phishing de cette cohorte commune est 68.99 %. La baseline AP aléatoire dépend de cette prévalence. Les AP de P1 et P2 ne sont donc pas une comparaison contrôlée à composition constante ; interpréter aussi les matrices, le rappel et le FPR.

Seuils gelés et matrices de confusion :

**Tableau 3 — Seuils et matrices de confusion.**

| model | threshold | TP | FP | FN | TN |
|---|---|---|---|---|---|
| URL | 0.412544 | 11015 | 845 | 2054 | 5030 |
| URL+POP | 0.450289 | 10973 | 768 | 2096 | 5107 |
| HTML | 0.476847 | 10214 | 598 | 2855 | 5277 |
| TEXT | 0.544285 | 10933 | 285 | 2136 | 5590 |
| TECH | 0.323414 | 12012 | 498 | 1057 | 5377 |
| IMAGE | 0.429242 | 9955 | 1647 | 3114 | 4228 |
| FUSION_STACK | 0.409771 | 12472 | 287 | 597 | 5588 |
| FUSION_STACK_NOTEXT | 0.326673 | 12541 | 395 | 528 | 5480 |
| FUSION_STACK_POP | 0.378932 | 12507 | 293 | 562 | 5582 |
| FUSION_MEAN | 0.406702 | 12457 | 291 | 612 | 5584 |
| FUSION_EARLY | 0.093642 | 12637 | 417 | 432 | 5458 |


Sur 18944 scans communs, le stacking avec TEXT a une AP de 0.996673, contre 0.967608 pour URL. La différence préspécifiée stacking moins URL est +0.029065. Son intervalle à 95 % par groupes est [0.020670 ; 0.068345]. Il exclut zéro pour cette comparaison conditionnelle aux checkpoints et à cette cohorte. Le bundle servi sans TEXT a une AP de 0.995752, un rappel de 95.96 % et un FPR de 6.72 %. Avec ses propres seuils figés hors test, ses écarts fusion moins URL sont de -450 FP et -1526 FN. Une valeur négative signifie moins d’erreurs de ce type ; les méthodes peuvent privilégier des compromis différents. Ces constats descriptifs ne sélectionnent aucun nouveau modèle ou seuil sur le test.

![Figure — Courbes P1 des six têtes exportées sur une cohorte strictement commune. La ligne horizontale rappelle la prévalence phishing.](integration_binome/fig_served_bundle_common.png)

## Résultats P2_temporel sur cohorte commune, graine 0

**Tableau 4 — Classement et compromis entre erreurs sur une même cohorte.**

| model | n | AP | precision | recall | FPR | FNR |
|---|---|---|---|---|---|---|
| URL | 5538 | 0.585957 | 0.329873 | 0.711886 | 0.591198 | 0.288114 |
| HTML | 5538 | 0.848794 | 0.534336 | 0.861854 | 0.307047 | 0.138146 |
| TEXT | 5538 | 0.882622 | 0.663344 | 0.911014 | 0.189010 | 0.088986 |
| TECH | 5538 | 0.635561 | 0.361806 | 0.972620 | 0.701348 | 0.027380 |
| IMAGE | 5538 | 0.605670 | 0.381433 | 0.917859 | 0.608497 | 0.082141 |
| FUSION_STACK | 5538 | 0.838240 | 0.480085 | 0.982576 | 0.435004 | 0.017424 |
| FUSION_STACK_NOTEXT | 5538 | 0.815370 | 0.400102 | 0.978220 | 0.599593 | 0.021780 |
| FUSION_MEAN | 5538 | 0.863909 | 0.506350 | 0.967642 | 0.385653 | 0.032358 |
| FUSION_EARLY | 5538 | 0.947918 | 0.637251 | 0.975109 | 0.226914 | 0.024891 |


La prévalence phishing de cette cohorte commune est 29.02 %. La baseline AP aléatoire dépend de cette prévalence. Les AP de P1 et P2 ne sont donc pas une comparaison contrôlée à composition constante ; interpréter aussi les matrices, le rappel et le FPR.

Seuils gelés et matrices de confusion :

**Tableau 5 — Seuils et matrices de confusion.**

| model | threshold | TP | FP | FN | TN |
|---|---|---|---|---|---|
| URL | 0.371378 | 1144 | 2324 | 463 | 1607 |
| HTML | 0.475197 | 1385 | 1207 | 222 | 2724 |
| TEXT | 0.436152 | 1464 | 743 | 143 | 3188 |
| TECH | 0.502025 | 1563 | 2757 | 44 | 1174 |
| IMAGE | 0.212947 | 1475 | 2392 | 132 | 1539 |
| FUSION_STACK | 0.561505 | 1579 | 1710 | 28 | 2221 |
| FUSION_STACK_NOTEXT | 0.511886 | 1572 | 2357 | 35 | 1574 |
| FUSION_MEAN | 0.442441 | 1555 | 1516 | 52 | 2415 |
| FUSION_EARLY | 0.724107 | 1567 | 892 | 40 | 3039 |


Sur 5538 scans communs, le stacking avec TEXT a une AP de 0.838240, contre 0.585957 pour URL. La différence préspécifiée stacking moins URL est +0.252282. Son intervalle à 95 % par groupes est [0.183724 ; 0.307024]. Il exclut zéro pour cette comparaison conditionnelle aux checkpoints et à cette cohorte. Le bundle servi sans TEXT a une AP de 0.815370, un rappel de 97.82 % et un FPR de 59.96 %. Avec ses propres seuils figés hors test, ses écarts fusion moins URL sont de +33 FP et -428 FN. Une valeur négative signifie moins d’erreurs de ce type ; les méthodes peuvent privilégier des compromis différents. Ces constats descriptifs ne sélectionnent aucun nouveau modèle ou seuil sur le test.

## Sensibilité aux graines et compositions

**Tableau 6 — Sensibilité aux graines et aux compositions.**

| model | AP_moyenne | AP_ecart_type | FPR_moyen | rappel_moyen |
|---|---|---|---|---|
| FUSION_EARLY | 0.997350 | 0.000802 | 0.031320 | 0.974551 |
| FUSION_MEAN | 0.995917 | 0.000289 | 0.030552 | 0.955064 |
| FUSION_STACK | 0.997640 | 0.000919 | 0.025544 | 0.972960 |
| FUSION_STACK_NOTEXT | 0.996056 | 0.001095 | 0.034636 | 0.968910 |
| FUSION_STACK_POP | 0.997632 | 0.000877 | 0.027294 | 0.976039 |
| HTML | 0.944825 | 0.021360 | 0.098080 | 0.828973 |
| IMAGE | 0.835221 | 0.062034 | 0.445292 | 0.847720 |
| TECH | 0.992327 | 0.002162 | 0.053097 | 0.956025 |
| TEXT | 0.972592 | 0.008135 | 0.070075 | 0.898992 |
| URL | 0.950525 | 0.014898 | 0.085299 | 0.830770 |
| URL+POP | 0.953837 | 0.013661 | 0.071248 | 0.824907 |


Ces résumés concernent des cohortes de test différentes selon la graine. Ils ne remplacent ni une comparaison contrôlée de splits ni plusieurs réentraînements profonds sur une partition identique.

## Comparaison appariée avec la correction neuronale locale

La cohorte est l’intersection des observations réellement hors entraînement dans les deux versions, avec quatre modalités disponibles et labels concordants. Les familles plus larges du pack sont aussi exclues si elles touchent un rôle local autre que test. Aucun seuil n’est réajusté sur cette intersection. Les tailles et représentations d’apprentissage restent différentes : la comparaison est descriptive, sans attribution causale à CLIP ou à une architecture.

**Tableau 7 — Classement et compromis entre erreurs sur une même cohorte.**

| model | n | AP | precision | recall | FPR | FNR |
|---|---|---|---|---|---|---|
| PARTNER / URL | 1988 | 0.945967 | 0.873684 | 0.833029 | 0.147982 | 0.166971 |
| PARTNER / HTML | 1988 | 0.966143 | 0.942308 | 0.804745 | 0.060538 | 0.195255 |
| PARTNER / TECH | 1988 | 0.992851 | 0.948952 | 0.949818 | 0.062780 | 0.050182 |
| PARTNER / IMAGE | 1988 | 0.867687 | 0.790409 | 0.812044 | 0.264574 | 0.187956 |
| PARTNER / FUSION_STACK_NOTEXT | 1988 | 0.995921 | 0.953819 | 0.979927 | 0.058296 | 0.020073 |
| LOCAL_NEURAL_V2 / U1 | 1988 | 0.934225 | 0.794002 | 0.917883 | 0.292601 | 0.082117 |
| LOCAL_NEURAL_V2 / U2 | 1988 | 0.909664 | 0.843590 | 0.600365 | 0.136771 | 0.399635 |
| LOCAL_NEURAL_V2 / U3 | 1988 | 0.677781 | 0.573362 | 0.966241 | 0.883408 | 0.033759 |
| LOCAL_NEURAL_V2 / U4 | 1988 | 0.896645 | 0.741419 | 0.886861 | 0.380045 | 0.113139 |
| LOCAL_NEURAL_V2 / M1 | 1988 | 0.973569 | 0.924132 | 0.922445 | 0.093049 | 0.077555 |
| LOCAL_NEURAL_V2 / M2 | 1988 | 0.985754 | 0.967961 | 0.909672 | 0.036996 | 0.090328 |


**Tableau 8 — Seuils et matrices de confusion.**

| model | threshold | TP | FP | FN | TN |
|---|---|---|---|---|---|
| PARTNER / URL | 0.412544 | 913 | 132 | 183 | 760 |
| PARTNER / HTML | 0.476847 | 882 | 54 | 214 | 838 |
| PARTNER / TECH | 0.323414 | 1041 | 56 | 55 | 836 |
| PARTNER / IMAGE | 0.429242 | 890 | 236 | 206 | 656 |
| PARTNER / FUSION_STACK_NOTEXT | 0.326673 | 1074 | 52 | 22 | 840 |
| LOCAL_NEURAL_V2 / U1 | 0.524469 | 1006 | 261 | 90 | 631 |
| LOCAL_NEURAL_V2 / U2 | 0.268236 | 658 | 122 | 438 | 770 |
| LOCAL_NEURAL_V2 / U3 | 0.258814 | 1059 | 788 | 37 | 104 |
| LOCAL_NEURAL_V2 / U4 | 0.184122 | 972 | 339 | 124 | 553 |
| LOCAL_NEURAL_V2 / M1 | 0.429090 | 1011 | 83 | 85 | 809 |
| LOCAL_NEURAL_V2 / M2 | 0.672295 | 997 | 33 | 99 | 859 |


**Tableau 9 — Différences d’AP et intervalles appariés.**

| reference | compared | AP_difference | lower95 | upper95 | replicates | groups |
|---|---|---|---|---|---|---|
| PARTNER_FUSION_STACK_NOTEXT | LOCAL_M1 | 0.022352 | 0.012621 | 0.039469 | 500 | 773 |
| PARTNER_FUSION_STACK_NOTEXT | LOCAL_M2 | 0.010167 | 0.003365 | 0.027582 | 500 | 773 |


Les intervalles appariés rééchantillonnent des familles entières et sont conditionnels aux checkpoints. La V1 conserve des chevauchements historiques documentés ; ses scores sont gardés dans les chapitres précédents, sans classement direct sur des populations différentes.

## Intervalles des apports multimodaux

**Tableau 10 — Différences d’AP et intervalles appariés.**

| protocol | reference | compared | AP_difference | lower95 | upper95 | replicates | groups |
|---|---|---|---|---|---|---|---|
| P1_groupe | FUSION_STACK | URL | 0.029065 | 0.020670 | 0.068345 | 200 | 4820 |
| P1_groupe | FUSION_STACK | URL+POP | 0.027095 | 0.018723 | 0.066495 | 200 | 4820 |
| P1_groupe | FUSION_STACK | HTML | 0.030781 | 0.023991 | 0.048843 | 200 | 4820 |
| P1_groupe | FUSION_STACK | TEXT | 0.018508 | 0.014428 | 0.022941 | 200 | 4820 |
| P1_groupe | FUSION_STACK | TECH | 0.006051 | 0.002771 | 0.006648 | 200 | 4820 |
| P1_groupe | FUSION_STACK | IMAGE | 0.090110 | 0.061251 | 0.174379 | 200 | 4820 |
| P1_groupe | FUSION_STACK | FUSION_MEAN | 0.001087 | 0.000598 | 0.003464 | 200 | 4820 |
| P1_groupe | FUSION_STACK | FUSION_EARLY | 0.000183 | -0.000085 | 0.000605 | 200 | 4820 |
| P1_groupe | FUSION_STACK | FUSION_STACK_NOTEXT | 0.000921 | 0.000553 | 0.002769 | 200 | 4820 |
| P2_temporel | FUSION_STACK | URL | 0.252282 | 0.183724 | 0.307024 | 200 | 4362 |
| P2_temporel | FUSION_STACK | HTML | -0.010554 | -0.093897 | 0.091423 | 200 | 4362 |
| P2_temporel | FUSION_STACK | TEXT | -0.044382 | -0.091950 | 0.008805 | 200 | 4362 |
| P2_temporel | FUSION_STACK | TECH | 0.202679 | 0.132536 | 0.243267 | 200 | 4362 |
| P2_temporel | FUSION_STACK | IMAGE | 0.232570 | 0.138731 | 0.300939 | 200 | 4362 |
| P2_temporel | FUSION_STACK | FUSION_MEAN | -0.025669 | -0.071851 | 0.021211 | 200 | 4362 |
| P2_temporel | FUSION_STACK | FUSION_EARLY | -0.109678 | -0.168242 | -0.056151 | 200 | 4362 |
| P2_temporel | FUSION_STACK | FUSION_STACK_NOTEXT | 0.022870 | -0.012946 | 0.050629 | 200 | 4362 |


Une différence d’AP dont l’intervalle contient zéro n’établit pas de supériorité sur cette population. Ces résultats ne servent pas à sélectionner rétroactivement des features ou seuils sur le test.

## Calibration et abstention

**Tableau 11 — Couverture des ensembles et abstention.**

| model | alpha | calibration_groups | set_coverage | mean_set_size | abstentions | n |
|---|---|---|---|---|---|---|
| FUSION_STACK | 0.050000 | 2456 | 0.891740 | 0.904309 | 1850 | 19333 |
| FUSION_STACK | 0.020000 | 2456 | 0.942275 | 0.986086 | 269 | 19333 |
| FUSION_STACK | 0.050000 | 2125 | 0.518611 | 0.733178 | 1491 | 5588 |
| FUSION_STACK | 0.020000 | 2125 | 0.662670 | 0.996958 | 17 | 5588 |


**Tableau 12 — Couverture des ensembles et abstention.**

| model | alpha | decided_fraction | error_when_decided | empty_sets |
|---|---|---|---|---|
| FUSION_STACK | 0.050000 | 0.904309 | 0.013899 | 1850 |
| FUSION_STACK | 0.020000 | 0.986086 | 0.044429 | 269 |
| FUSION_STACK | 0.050000 | 0.733178 | 0.292653 | 1491 |
| FUSION_STACK | 0.020000 | 0.996958 | 0.335308 | 17 |


Les scores de non-conformité sont agrégés par maximum de groupe sur une calibration distincte. L’échangeabilité des groupes et la stabilité des sources ne sont pas établies, surtout en temporalité. Les couvertures et erreurs affichées sont empiriques ; aucune garantie opérationnelle de 2 % ou 5 % n’est annoncée.

## RQ3 : coût de l’extraction réelle des archives

**Tableau 13 — Coût des trois moteurs d’extraction.**

| engine | fraction | n | repetitions | secondes_moyennes | secondes_ecart_type | debit_moyen |
|---|---|---|---|---|---|---|
| python_multiprocessing | 0.050000 | 3375 | 3 | 31.664195 | 1.219525 | 106.690488 |
| python_multiprocessing | 0.100000 | 6750 | 3 | 63.988599 | 0.406615 | 105.490374 |
| python_multiprocessing | 0.250000 | 16875 | 3 | 159.948624 | 3.180012 | 105.530125 |
| python_multiprocessing | 0.500000 | 33750 | 3 | 372.707924 | 69.170957 | 92.540097 |
| python_sequential | 0.050000 | 3375 | 3 | 51.323159 | 8.567535 | 66.893417 |
| python_sequential | 0.100000 | 6750 | 3 | 112.027860 | 7.331443 | 60.432179 |
| python_sequential | 0.250000 | 16875 | 3 | 291.284917 | 2.955940 | 57.936938 |
| python_sequential | 0.500000 | 33750 | 3 | 595.524076 | 4.934798 | 56.675378 |
| spark_local | 0.050000 | 3375 | 3 | 42.137276 | 3.192194 | 80.390043 |
| spark_local | 0.100000 | 6750 | 3 | 68.941377 | 4.151607 | 98.152593 |
| spark_local | 0.250000 | 16875 | 3 | 180.175132 | 5.481100 | 93.717206 |
| spark_local | 0.500000 | 33750 | 3 | 333.653727 | 16.774804 | 101.319178 |


Les trois moteurs exécutent la même extraction et une écriture Parquet via pandas sur le driver. Les mêmes fractions 5 %, 10 %, 25 % et 50 % sont mesurées trois fois. Le démarrage JVM est rapporté séparément. L’équivalence exacte des colonnes est vérifiée sur un pilote réel de 16 scans ; elle ne constitue pas un checksum de chaque fraction chronométrée. Spark est local sur une machine Windows, sans cluster. Les pics RSS du moniteur sont des sommes échantillonnées pouvant compter des pages partagées plusieurs fois. Les 48 mesures tabulaires Linux antérieures restent une autre expérience, avec un autre périmètre.

Mémoire observée pendant les mêmes fenêtres chronométrées :

**Tableau 14 — Coût des trois moteurs d’extraction.**

| engine | fraction | pic_RSS_observe_Mio | echantillons |
|---|---|---|---|
| python_multiprocessing | 0.050000 | 928.804688 | 94 |
| python_multiprocessing | 0.100000 | 849.062500 | 189 |
| python_multiprocessing | 0.250000 | 1150.167969 | 474 |
| python_multiprocessing | 0.500000 | 1605.234375 | 1101 |
| python_sequential | 0.050000 | 393.929688 | 152 |
| python_sequential | 0.100000 | 462.343750 | 332 |
| python_sequential | 0.250000 | 923.527344 | 863 |
| python_sequential | 0.500000 | 1538.484375 | 1765 |
| spark_local | 0.050000 | 1181.421875 | 125 |
| spark_local | 0.100000 | 1026.398438 | 204 |
| spark_local | 0.250000 | 1410.781250 | 534 |
| spark_local | 0.500000 | 1922.710938 | 989 |


Un observateur passif échantillonne les RSS de l’arbre des processus environ chaque seconde, puis aligne les fenêtres avec l’heure d’écriture des mesures et leur durée. Ce sont des maxima observés, avec des pages partagées potentiellement comptées plusieurs fois, et non des pics exacts de mémoire privée. L’ordre séquentiel puis multiprocessing puis Spark est fixe et les caches système ne sont pas purgés ; les effets d’ordre et de cache limitent la portée causale des comparaisons. La machine n’est pas un serveur dédié au benchmark.

![Figure — Temps et débit de l’extraction réelle selon volume, trois répétitions par moteur.](final/RQ3_scalability.png)

## Interface, règles et faux positifs

Le bundle exporté est scellé et ses prétraitements sont vérifiés avant désérialisation. La parité d’inférence est vérifiée sur deux captures réelles, sans confondre ce test technique et un benchmark. Les dates de capture, le redimensionnement et la quantification CLIP correspondent à l’entraînement. Les résultats appris et les règles sont présentés séparément. La batterie publique connue retrouve 33/100 pour le CNN ancien et 98/100 pour son système hybride ; les poids CNN ne sont pas améliorés par ces règles. Tranco ne garantit pas qu’un domaine connu soit sain. Aucun cas Facebook ne choisit un nouveau seuil.

Le manifeste conserve la révision et le SHA-256 des poids publics CLIP, les versions des bibliothèques visuelles et l’empreinte du code d’inférence. L’adaptateur refuse des poids, un prétraitement ou une version incompatibles ; le cache vérifié est servi hors ligne. Un instantané texte des sources exactes et une procédure de reconstruction accompagnent les résultats, sans corpus ni captures privées.

Les six têtes exportées reproduisent les métriques P1 enregistrées, sur le test disponible et sa cohorte commune, sans ajuster les seuils. Ce contrôle global du bundle complète la parité du prétraitement sur deux captures ; il confirme quels modèles sont réellement servis, sans transformer le test historique en preuve externe.

La capture live reste désactivée. Les démonstrations utilisent des archives locales. Un bundle du pack n’écrase pas silencieusement les CNN historiques. L’interface principale et les prétraitements neuronaux gardent leur provenance.

### Cas publics connus : sorties apprises du FULL

**Tableau 15 — Classement et compromis entre erreurs sur une même cohorte.**

| model | url | score | threshold | correct |
|---|---|---|---|---|
| URL | https://www.google.com/ | 0.515362 | 0.412544 | False |
| URL | https://www.facebook.com/ | 0.346842 | 0.412544 | True |
| URL+POP | https://www.google.com/ | 0.021591 | 0.450289 | True |
| URL+POP | https://www.facebook.com/ | 0.009276 | 0.450289 | True |


Ces URL ont déjà été utilisées pendant les diagnostics. Une correction sur Facebook ne valide pas la généralisation ; un autre site connu peut rester faux positif. Les seuils sont ceux de la validation, sans ajustement par site ni substitution du garde-fou. Les CNN et les branches TF-IDF V2/V3 conservent leurs résultats propres.

## Conclusion, limites et prochaine évaluation

L’exécution technique complète est vérifiée, tandis que la validation scientifique reste partielle. Les sources de collecte et les classes restent confondues. Le test d’août change simultanément la période et la source bénigne. Les familles et collisions contrôlées ne prouvent pas l’absence exhaustive de toutes les familles visuelles non détectées. La contribution causale précise des artefacts n’est pas identifiée.

La prochaine collecte doit croiser classe, période, plateforme, source et condition de capture, distinguer réputation de l’URL et contenu observé, conserver les erreurs HTTP et organiser une double annotation des contradictions. Après gel des modèles, features, calibration et seuils, un nouveau lot indépendant doit mesurer le compromis entre faux positifs et phishing manqués. Les anciens tests externes consultés restent diagnostiques. Aucun label n’est modifié automatiquement.

## Architecture commune de démonstration

L’application principale propose aussi le pack dans un moteur isolé via CompanionInferenceEngine et un pont JSON local. Les environnements, poids, prétraitements et seuils restent distincts. Le garde-fou est informatif et ne remplace pas la classe apprise. Une erreur du moteur ne déclenche aucun repli silencieux vers une ancienne version. Les onglets communs présentent URL, ZIP, exemples, résultats scientifiques et architecture. Les ensembles conformes ne sont pas annoncés comme une politique d’inférence exportée. Les tests logiciels et la parité complètent cette intégration sans constituer une validation externe.
