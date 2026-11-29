# Correction complémentaire URL et livrable de soutenance

## Ce qui a été réalisé après la V2

Les poids V1 et V2 sont conservés. La nouvelle étude V3 traite la branche URL autonome ; elle ne rebaptise pas les quatre encodeurs et les fusions V2. Six pipelines légers sont réellement entraînés : n-grammes caractères globaux ou sans préfixe www, avec fréquence naturelle ou équilibre des classes, puis deux représentations hôte/chemin/mesures lexicales. Aucune whitelist n’est ajoutée et aucun label historique n’est modifié.

La décomposition du modèle V2 reconstruit exactement son logit : intercept plus somme des contributions TF-IDF pondérées. Les fragments fac, face ou ceboo ont une contribution positive pour Facebook. Cela établit une dépendance aux motifs lexicaux du modèle, pas la dangerosité du site ni une cause unique des biais. La représentation globale partage les n-grammes entre hôte et chemin. Les variantes séparant ces composants sont donc une expérience motivée, même si leur résultat peut être inférieur.

## Nouveau protocole fixé avant scores

Les shards natifs PhreshPhish 0003, 0004 et 0005 de chaque split ont été réservés avant le fitting. Seules les colonnes URL, label, date et identifiant sont acquises par plages Parquet. Aucun site n’est visité. Les identités de tout PhiShark, de tout UCI et des anciens shards Phresh sont exclues, ainsi que les domaines de débogage connus. Les composantes unissent domaines enregistrés avec suffixes privés, préfixes encodés et identifiants natifs ; les recouvrements du test natif avec le développement sont purgés. L’indépendance est contrôlée pour ces identités URL ; les contenus externes ne sont pas disponibles pour une fermeture exhaustive de leurs familles.

Il s’agit de nouveaux domaines dans le même corpus PhreshPhish, pas d’une nouvelle source de collecte ni d’un test prospectif. Les labels publics sont hérités. Une annotation indépendante en ligne n’est pas prétendue.

| split | label_id | n |
| --- | --- | --- |
| calibration | 0 | 849 |
| calibration | 1 | 807 |
| test_sealed | 0 | 5036 |
| test_sealed | 1 | 5497 |
| train_encoder | 0 | 3789 |
| train_encoder | 1 | 4135 |
| validation | 0 | 750 |
| validation | 1 | 863 |

L’apprentissage utilise 73219 URL autorisées. La sélection sur quatre validations retient `whole_natural`, avec moyenne AP 0.950340. Le seuil commun FPR05 est le maximum des seuils calculés sur les trois calibrations externes. Le gel précède le marqueur d’ouverture du nouveau test. Aucune nouvelle sélection ne suit ses résultats.

### Validation des candidats

| model | population | n | AP |
| --- | --- | --- | --- |
| whole_balanced | internal | 6023 | 0.971073 |
| whole_balanced | external | 33076 | 0.910158 |
| whole_balanced | phresh_v2 | 1225 | 0.959296 |
| whole_balanced | phresh_new | 1613 | 0.960646 |
| whole_natural | internal | 6023 | 0.971063 |
| whole_natural | external | 33076 | 0.910371 |
| whole_natural | phresh_v2 | 1225 | 0.959364 |
| whole_natural | phresh_new | 1613 | 0.960563 |
| nowww_balanced | internal | 6023 | 0.970758 |
| nowww_balanced | external | 33076 | 0.900621 |
| nowww_balanced | phresh_v2 | 1225 | 0.954863 |
| nowww_balanced | phresh_new | 1613 | 0.956269 |
| nowww_natural | internal | 6023 | 0.970571 |
| nowww_natural | external | 33076 | 0.900875 |
| nowww_natural | phresh_v2 | 1225 | 0.954721 |
| nowww_natural | phresh_new | 1613 | 0.956092 |
| split_char_balanced | internal | 6023 | 0.967773 |
| split_char_balanced | external | 33076 | 0.909172 |
| split_char_balanced | phresh_v2 | 1225 | 0.937457 |
| split_char_balanced | phresh_new | 1613 | 0.939881 |
| split_word_balanced | internal | 6023 | 0.961687 |
| split_word_balanced | external | 33076 | 0.892571 |
| split_word_balanced | phresh_v2 | 1225 | 0.936736 |
| split_word_balanced | phresh_new | 1613 | 0.937700 |

Deux variantes structurées atteignent la limite de 300 itérations du solveur. Elles ne sont pas sélectionnées ; leurs scores restent des diagnostics d’optimisation incomplète. Le candidat retenu converge en six itérations. Un temps écoulé de fitting anormalement long est enregistré pour whole_natural ; la suspension ou charge de la machine n’est pas contrôlée. Ce temps mural ne permet pas d’affirmer un coût CPU de trois heures. Les mesures de coûts V2 restent séparées.

## Résultat du nouveau test, sans réajustement

| model | n | AP | precision | recall | FPR | FNR | FP | FN |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whole_natural | 10533 | 0.937169 | 0.947761 | 0.646898 | 0.038920 | 0.353102 | 196 | 1941 |
| URL_V2_REFERENCE | 10533 | 0.943440 | 0.939554 | 0.712570 | 0.050040 | 0.287430 | 252 | 1580 |

L’intervalle bootstrap groupé à 95 % de la différence AP V3 moins V2 est [-0.008005 ; -0.004426] sur 500 rééchantillonnages de composantes. Il est négatif : cette expérience ne démontre pas une amélioration du classement. Elle réduit les faux positifs au prix de davantage de phishing manqués. Il ne faut donc pas présenter la nouvelle version comme une correction universelle. Le choix du candidat reste celui fixé sur validation ; le test ne sert pas à désigner un autre gagnant. L’objectif conjoint FPR≤5 % et rappel≥90 % est **NON_ATTAINED**.

![Courbes sur les nouveaux domaines réservés, modèles et seuils gelés](v3/figures/v3_new_test_curves.png)

### Cas connus et revue humaine

| url | score | threshold | predicted_class |
| --- | --- | --- | --- |
| https://www.facebook.com/ | 0.860103 | 0.654173 | 1 |
| https://www.google.com/ | 0.530510 | 0.654173 | 0 |
| https://www.wikipedia.org/ | 0.020557 | 0.654173 | 0 |
| https://github.com/ | 0.252944 | 0.654173 | 0 |

Google est prédit bénin par le candidat V3, mais Facebook reste un faux positif. Ces sondes connues ne sont ni une preuve indépendante ni une base d’ajustement opportuniste. La file privée de revue des erreurs comporte 2137 observations, avec statut unreviewed, proposition de label vide et champ de preuve indépendante. Aucun label n’est corrigé automatiquement. Les 4 712 candidats HTML historiques restent distincts de cette file et ne sont pas tous des erreurs de labels.

Les analyses racine/profondeur sont publiées séparément. La classe annotée peut décrire la réputation d’une URL alors que la capture montre une page expirée ou 404. Il faut conserver ces deux informations, examiner la date et les redirections et faire arbitrer les contradictions. Le score brut reste non certifié comme probabilité de risque.

## Contributions et réponses au sujet

Le projet fournit un pipeline CRISP-DM traçable, quatre encodeurs neufs V2, M1 et M2, les 22 ablations supplémentaires, les politiques de décision gelées, les diagnostics de fuite et biais, une interface hors ligne et une comparaison pandas/Spark local mesurée. Les résultats défavorables sont conservés.

RQ1 : M1 et M2 sont comparées aux quatre unimodaux sur les mêmes 13 208 scans complets V2, avec AP respectives de 0,953295 et 0,964884. Les gains sont internes et diagnostiques ; ils ne prouvent pas une robustesse externe multimodale. Les anciens 13 212 scans V1 diffèrent de quatre HTML tronqués, et la comparaison appariée V1/V2 emploie les mêmes 13 208 identifiants.

RQ2 : deux calendriers et deux graines comparent trois modalités classiques et leur moyenne sur des observations futures communes, avec groupes purgés. Les fenêtres se chevauchent, les dates doivent être clarifiées et les quatre réseaux temporels ne sont pas validés. Une expérience URL seule n’est pas substituée à la fusion.

RQ3 : 48 mesures locales Linux comparent pandas/PyArrow et Spark local sur quatre volumes et deux scénarios, avec relecture exacte et démarrage JVM séparé. Le volume tabulaire maximal est 67 501 lignes ; il ne représente pas le coût de capture des archives brutes. Aucun cluster distribué n’a été testé.

## Limites indispensables et collecte suivante

La confusion source/classe historique reste majeure. L’AP élevée de validation ne suffit pas à prouver la généralisation : l’indépendance des groupes, les familles de contenus, la composition et la disponibilité des captures changent la difficulté. La part causale précise des artefacts n’est pas identifiée. Les représentations d’image restent faibles ; aucun transfert préentraîné complet n’est revendiqué. La variance des entraînements profonds sur plusieurs graines est ouverte. Les sources externes disponibles ici ne livrent pas les quatre modalités compatibles ; la validation quadrimodale externe est BLOCKED_DATA. Les tests logiciels et la parité d’inférence ne lèvent pas ces limites scientifiques.

La prochaine collecte doit croiser classes, périodes, sources, plateformes et conditions HTTP/capture. Enregistrer séparément URL originale, redirections, label de réputation, source et date du label, heure UTC et contenu capturé, qualité HTML/image, disponibilité technique et empreintes. Prévoir deux annotateurs et arbitrage pour les contradictions. Définir les familles avant affectation des rôles ; garder les échecs et pages difficiles. Aucun changement de modèle, feature, calibration ou seuil après ouverture du prochain lot scellé. Une modification ultérieure nécessite un autre lot.

## Restitution de soutenance

Le mémoire LaTeX conserve étude de l’existant, méthodologie, choix techniques, expériences, analyse critique, limites et perspectives. La présentation principale comporte 12 diapositives, un budget de 12 minutes de parole, 2 minutes de démonstration locale et 1 minute de marge. Le script et les notes donnent les sources et les transitions. Cette durée est planifiée ; les auteurs doivent encore répéter oralement avec leur propre débit. Aucun entraînement ni accès à un site suspect n’est nécessaire pendant la démonstration.
