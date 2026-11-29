# Diagnostic de généralisation et correction scientifique de PhiShark2026

Les modèles V1 sont préservés. Une tentative V2 préliminaire a été disqualifiée après découverte de familles proches traversant ses partitions. Le résultat V2 ci-dessous emploie la fermeture de 1 653 paires vérifiées, le vocabulaire train-only et des checkpoints neufs. Le test externe n’a été ouvert qu’après gel.

## URL seule : résultat externe

| dataset | model | n | AP | recall | precision | FPR | FNR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UCI967 | U1_char_tfidf_C2p0 | 32652 | 0.893075 | 0.661590 | 0.931186 | 0.031540 | 0.338410 |
| UCI967 | U1_V1 | 32652 | 0.711671 | 0.895501 | 0.437934 | 0.741435 | 0.104499 |
| PhreshPhish | U1_char_tfidf_C2p0 | 7407 | 0.950612 | 0.735681 | 0.942803 | 0.053349 | 0.264319 |
| PhreshPhish | U1_V1 | 7407 | 0.718724 | 0.934292 | 0.554199 | 0.898340 | 0.065708 |

## Comparaison multimodale appariée sur l’ancien test

| version | model | n | AP | recall | precision | FPR | FP | FN |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V1 | M1 | 13208 | 0.972181 | 0.940376 | 0.884018 | 0.121044 | 807 | 390 |
| V1 | M2 | 13208 | 0.978946 | 0.846201 | 0.975159 | 0.021149 | 141 | 1006 |
| V1 | U1 | 13208 | 0.904591 | 0.968048 | 0.697818 | 0.411279 | 2742 | 209 |
| V1 | U2 | 13208 | 0.933901 | 0.851858 | 0.833009 | 0.167542 | 1117 | 969 |
| V1 | U3 | 13208 | 0.592783 | 0.653111 | 0.539054 | 0.547923 | 3653 | 2269 |
| V1 | U4 | 13208 | 0.906017 | 0.842685 | 0.809398 | 0.194690 | 1298 | 1029 |
| V2 | U1 | 13208 | 0.885648 | 0.850329 | 0.753046 | 0.273586 | 1824 | 979 |
| V2 | U2 | 13208 | 0.880827 | 0.777251 | 0.769603 | 0.228289 | 1522 | 1457 |
| V2 | U3 | 13208 | 0.614096 | 0.973704 | 0.516126 | 0.895605 | 5971 | 172 |
| V2 | U4 | 13208 | 0.890966 | 0.872649 | 0.685563 | 0.392680 | 2618 | 833 |
| V2 | M1 | 13208 | 0.953295 | 0.923406 | 0.855645 | 0.152842 | 1019 | 501 |
| V2 | M2 | 13208 | 0.964884 | 0.877847 | 0.925234 | 0.069597 | 464 | 799 |

## Portée et limites

Les tests externes portent sur des URL et annotations historiques UCI/PhreshPhish, avec domaines distincts, pas sur des captures multimodales externes ni une collecte prospective. L’audit UCI a révélé 100 % de racines HTTPS parmi les bénins : de vrais chemins bénins profonds Phresh ont été ajoutés avant les nouveaux apprentissages URL, avec pondération limitée au train. La sélection repose sur trois validations ; les deux tests sont ouverts après gel commun. Les 4 712 candidats HTML non vérifiés restent en revue, sans modification automatique des labels. Les objectifs FPR/rappel ne sont pas garantis. La variabilité des entraînements profonds n’est pas estimée avec plusieurs graines. La contribution multimodale reste une comparaison interne traçable.

## Démarche, décisions et portée de la V2

Le problème déclencheur est un faux positif réel de la branche URL V1 sur Facebook. La parité technique initiale a exclu une erreur de chargement évidente. Une AP mesure un classement et ne fixe pas le nombre de fausses alertes : la V1 affichait déjà un FPR de 41,14 % sur son test commun. Son écart validation/calibration est un problème de distribution des scores, que le seul déplacement du seuil ne peut pas expliquer.

La V2 modifie simultanément le partitionnement, le padding et le développement URL externe. Les contrôles à taille et famille de modèle constantes sont donc indispensables ; ils sont diagnostiques et ne permettent pas d'attribuer tout changement au CNN. Le test historique est connu et reste un diagnostic. Les nouveaux tests externes, réservés au préalable, n'ont été ouverts qu'après gel des candidats et seuils. Ils sont désormais consommés : une prochaine correction exige un autre lot pour une confirmation indépendante.

### Données, identités et causes établies

Le cache de 67 501 scans admissibles est conservé sans changement de labels. Les cinq rôles séparent entraînement des encodeurs, entraînement de fusion, validation, calibration et test diagnostique. Les composantes regroupent sites, locataires, doublons contrôlés, collisions d'encodage et 1 653 paires proches vérifiées. La fermeture est monotone ; le vocabulaire HTML est réappris sur le train jusqu'à stabilisation. La première tentative V2, encore traversée par 376 paires, est conservée mais disqualifiée.

L'audit retrouve aussi 280 paires vérifiées traversant les rôles V1, dont 161 impliquent le test. Les chiffres V1 restent reproductibles mais cette indépendance imparfaite empêche de considérer leur comparaison avec V2 comme un essai causal à protocole identique. Les familles HTML candidates non vérifiées restent en revue humaine ; une page d'erreur ne suffit pas à changer l'étiquette de réputation d'une URL.

La confusion source/classe est confirmée, ainsi que des tailles de groupes très différentes entre validation et calibration. Elle rend impossible une séparation causale simple entre signal de classe et signal de collecte. Le classifieur adversarial groupé est instable ; il ne prouve pas une cause unique. Les masques et la qualité de capture apportent du signal diagnostique, sans établir quelle proportion exacte des performances vient des artefacts.

### Correction URL et sélection avant test

L'inspection du corpus UCI a révélé que ses bénins sont tous des racines HTTPS. Un développement limité à UCI ne vérifie donc pas les chemins légitimes profonds. Un échantillon PhreshPhish fournit des adresses profondes réelles : 25 281 URL ont été acquises et 16 164 restent après exclusions d'identités. Environ 90 % des bénins de son train sont profonds. Les trois premiers shards natifs de chaque split forment un échantillon de convenance, avec ses limites de représentativité.

Les candidats URL sont réentraînés sur 65 295 observations, avec pondération train-only des quatre strates label × racine/profondeur. Le contrôle négatif mélange uniquement les labels train et recalcule les poids avec ces labels mélangés. Le CNN conserve convolutions multi-échelles et pooling masqué ; la baseline caractères TF-IDF/logistique et le HGB lexical utilisent les mêmes partitions. La moyenne des trois AP de validation, puis leur minimum en départage, est le critère fixé avant test. La baseline sélectionnée pour une URL seule n'est pas renommée CNN : la fusion conserve son encodeur CNN URL distinct.

Le candidat autonome retenu est `U1_char_tfidf_C2p0`. Le seuil commun FPR05 est **0.661270**, maximum des seuils FPR≤5 % des deux calibrations. Ce choix privilégie les fausses alertes ; son objectif conjoint rappel≥90 % / FPR≤5 % est **NON_ATTAINED**. Le test ne change ni ce seuil ni le candidat.

| dataset | n | AP | precision | recall | FPR | FNR | FP | FN |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UCI967 | 32652 | 0.893075 | 0.931186 | 0.661590 | 0.031540 | 0.338410 | 626 | 4333 |
| PhreshPhish | 7407 | 0.950612 | 0.942803 | 0.735681 | 0.053349 | 0.264319 | 180 | 1066 |

![Courbes PR et ROC externes, checkpoints gelés](v2/figures/v2_external_pr_roc.png)

![Scores externes et seuil commun figé](v2/figures/v2_external_scores.png)

### Cas de débogage connus, après gel

| url | score | threshold | predicted_class |
| --- | --- | --- | --- |
| https://www.facebook.com/ | 0.899218 | 0.661270 | 1 |
| https://www.google.com/ | 0.712751 | 0.661270 | 1 |
| https://www.wikipedia.org/ | 0.013251 | 0.661270 | 0 |
| https://github.com/ | 0.476945 | 0.661270 | 0 |

Facebook et Google restent des faux positifs. Wikipedia et GitHub sont prédits bénins. Aucun de ces cas connus ne constitue un nouveau test vierge ; aucune liste blanche ni révision opportuniste du seuil n’est ajoutée. L’amélioration agrégée des lots externes ne résout donc pas toute la généralisation aux adresses courantes.

### Architecture multimodale et coût

Les quatre encodeurs V2 sont neufs. URL et HTML produisent chacun 32 valeurs par convolutions 1D masquées ; le screenshot RGB 96×96 passe dans un CNN compact ; les 21 mesures techniques et leurs 21 masques passent dans un MLP. Les prétraitements ne voient que leur train autorisé. M1 moyenne les scores disponibles. M2 apprend sur 128 valeurs et quatre masques, après standardisation ajustée sur train_fusion. Les 11 sous-ensembles (six paires, quatre triplets, un quadruplet) sont évalués par moyenne et tête logistique : quatre unimodaux + deux fusions centrales + 22 variantes = 28 configurations principales. La moyenne pondérée est une expérience supplémentaire.

| model | n | AP | recall | precision | FPR | FP | FN |
| --- | --- | --- | --- | --- | --- | --- | --- |
| U1 | 13208 | 0.885648 | 0.850329 | 0.753046 | 0.273586 | 1824 | 979 |
| U2 | 13208 | 0.880827 | 0.777251 | 0.769603 | 0.228289 | 1522 | 1457 |
| U3 | 13208 | 0.614096 | 0.973704 | 0.516126 | 0.895605 | 5971 | 172 |
| U4 | 13208 | 0.890966 | 0.872649 | 0.685563 | 0.392680 | 2618 | 833 |
| M1 | 13208 | 0.953295 | 0.923406 | 0.855645 | 0.152842 | 1019 | 501 |
| M2 | 13208 | 0.964884 | 0.877847 | 0.925234 | 0.069597 | 464 | 799 |
| LATE_1_2 | 13208 | 0.923637 | 0.742241 | 0.887082 | 0.092695 | 618 | 1686 |
| LINEAR_1_2 | 13208 | 0.919951 | 0.791469 | 0.889213 | 0.096745 | 645 | 1364 |
| LATE_1_3 | 13208 | 0.865336 | 0.875860 | 0.727123 | 0.322484 | 2150 | 812 |
| LINEAR_1_3 | 13208 | 0.860129 | 0.832747 | 0.722510 | 0.313784 | 2092 | 1094 |
| LATE_1_4 | 13208 | 0.946470 | 0.814554 | 0.908440 | 0.080546 | 537 | 1213 |
| LINEAR_1_4 | 13208 | 0.931383 | 0.834888 | 0.877551 | 0.114294 | 762 | 1080 |
| LATE_2_3 | 13208 | 0.856222 | 0.812873 | 0.738165 | 0.282886 | 1886 | 1224 |
| LINEAR_2_3 | 13208 | 0.882638 | 0.801865 | 0.748430 | 0.264437 | 1763 | 1296 |
| LATE_2_4 | 13208 | 0.927631 | 0.958875 | 0.716145 | 0.372881 | 2486 | 269 |
| LINEAR_2_4 | 13208 | 0.928237 | 0.918820 | 0.793399 | 0.234738 | 1565 | 531 |
| LATE_3_4 | 13208 | 0.879014 | 0.883198 | 0.698043 | 0.374831 | 2499 | 764 |
| LINEAR_3_4 | 13208 | 0.879224 | 0.898028 | 0.674707 | 0.424779 | 2832 | 667 |
| LATE_1_2_3 | 13208 | 0.918301 | 0.741477 | 0.886492 | 0.093145 | 621 | 1691 |
| LINEAR_1_2_3 | 13208 | 0.921785 | 0.790705 | 0.886983 | 0.098845 | 659 | 1369 |
| LATE_1_2_4 | 13208 | 0.955430 | 0.925088 | 0.866285 | 0.140093 | 934 | 490 |
| LINEAR_1_2_4 | 13208 | 0.945070 | 0.872344 | 0.912814 | 0.081746 | 545 | 835 |
| LATE_1_3_4 | 13208 | 0.943175 | 0.942975 | 0.759138 | 0.293535 | 1957 | 373 |
| LINEAR_1_3_4 | 13208 | 0.934700 | 0.848953 | 0.869150 | 0.125394 | 836 | 988 |
| LATE_2_3_4 | 13208 | 0.923552 | 0.932120 | 0.729393 | 0.339283 | 2262 | 444 |
| LINEAR_2_3_4 | 13208 | 0.932546 | 0.931968 | 0.764101 | 0.282286 | 1882 | 445 |
| LATE_1_2_3_4 | 13208 | 0.953295 | 0.923406 | 0.855645 | 0.152842 | 1019 | 501 |
| LINEAR_1_2_3_4 | 13208 | 0.950779 | 0.886256 | 0.907341 | 0.088796 | 592 | 744 |
| WEIGHTED_LATE | 13208 | 0.936528 | 0.904449 | 0.813531 | 0.203390 | 1356 | 625 |

Les 13208 observations complètes communes V1/V2 diffèrent des 13212 complètes V1 : la disponibilité HTML V2 exige l’état ok, alors que V1 accepte aussi truncated. Les états des observations de différence sont {'truncated': 4}. Toutes les lignes appariées emploient exactement les mêmes identifiants. Le tableau available_historical_metrics.csv publie aussi la couverture sur tout l’ancien test et les abstentions par classe ; les observations incomplètes ne disparaissent pas du dénominateur global de phishing détectés.

![Matrices historiques V2 au seuil max-F1 de calibration](v2/figures/v2_historical_confusion.png)

![Courbes de validation des entraînements V2](v2/figures/v2_learning_curves.png)

### Compromis opérationnel et incertitude

Les politiques max-F1, coût égal, FPR05 et rappel90 sont calculées hors test. La calibration probabiliste Platt reste distincte : ajustement et mesure sur deux moitiés groupées de calibration, sans déploiement comme risque certifié. Le bootstrap rééchantillonne 500 fois des groupes entiers. Ses intervalles sont conditionnels aux checkpoints ; une seule graine profonde ne mesure pas la variabilité des entraînements. Les seuils ne garantissent pas leur contrainte sur une autre population. Une zone de rejet optimisée n’a pas été validée.

![Compromis de quatre politiques gelées sur les tests externes](v2/figures/v2_threshold_tradeoff.png)

Intervalles percentile à 95 %, bootstrap de domaines (500 réplications), pour le candidat URL sélectionné :

| dataset | metric | low | high |
| --- | --- | --- | --- |
| PhreshPhish | AP | 0.944640 | 0.956028 |
| PhreshPhish | recall | 0.718031 | 0.751872 |
| PhreshPhish | FPR | 0.045772 | 0.060831 |
| UCI967 | AP | 0.885616 | 0.901479 |
| UCI967 | recall | 0.647967 | 0.678100 |
| UCI967 | FPR | 0.028990 | 0.034068 |

Les strates externes racine/profondeur et protocole sont publiées séparément dans external_url_structure_strata.csv. Une strate sans les deux classes a AP/ROC-AUC non définies ; elle n’est pas supprimée pour embellir le bilan.

### Comparaison contrôlée URL

Même famille TF-IDF/logistique et seuil commun 0,5 ; tailles et origines sont explicites. Le test historique est utilisé seulement après gel pour décrire ces écarts. Ces bras n’incluent pas la nouvelle pondération Phresh ; ils isolent certaines modifications, pas la totalité de la correction enrichie.

| model | training_n | historical_training_n | external_training_n | AP | recall | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| CONTROL_V1_SPLIT | 27121 | 27121 | 0 | 0.926708 | 0.778869 | 0.119302 |
| CONTROL_V2_SPLIT | 27121 | 27121 | 0 | 0.925569 | 0.753628 | 0.094387 |
| CONTROL_V2_MIXED_MATCHED_N | 27121 | 13560 | 13561 | 0.891014 | 0.795042 | 0.195808 |
| CONTROL_V2_MIXED_LARGE | 54242 | 27121 | 27121 | 0.900085 | 0.803507 | 0.183057 |

### RQ1, RQ2 et RQ3

RQ1 : la fusion est évaluée sur une cohorte interne appariée, avec classement, erreurs et coût ; aucune supériorité externe multimodale n’est établie. RQ2 : deux calendriers historiques prédéfinis, purgés par groupes, et deux graines comparent URL, HTML, TECH et leur moyenne. Ils ne valident pas les quatre encodeurs neuronaux dans le futur. Les fenêtres se chevauchent ; les dates natives demandent encore clarification. RQ3 : 48 mesures Linux pandas/Spark local réellement exécutées sont conservées, JVM séparée ; elles ne démontrent pas un cluster distribué.

### Limites et collecte suivante

Le transfert image et le cache 128px dépassent le budget mesuré ; le CNN compact faible reste publié. La revue humaine des captures et labels, l’exhaustivité des quasi-doublons, les répétitions profondes et une collecte externe à quatre modalités restent ouvertes. Les annotations publiques sont héritées, sans revérification en ligne. Aucun site suspect n’est visité. Les tests externes URL ne valident pas les fusions.

La prochaine collecte doit croiser classes, périodes, sources, plateformes, racines et chemins, conditions HTTP et disponibilité des captures. Enregistrer provenance et heure de la réputation séparément du contenu capturé, conserver les échecs, contrôler les familles avant affectation et faire arbitrer les contradictions. Un nouveau lot scellé par sites et campagnes devra être annoté indépendamment puis ouvert une seule fois après préenregistrement des modèles, coûts FP/FN, calibration et seuils. Tout retour des résultats au développement consomme ce lot comme test final.
