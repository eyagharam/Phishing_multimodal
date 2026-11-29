# Soixante questions pour la soutenance

Lire ces réponses avec les tableaux finaux ; elles ne remplacent pas leurs périmètres. Les deux membres doivent pouvoir expliquer chaque point. Les contributions individuelles historiques ne sont pas attribuées sans preuve.

## 1. Quelle est la problématique ?
Déterminer si URL, HTML, image et technique apportent des informations complémentaires, et si leur fusion reste utile sur de nouvelles entités et périodes, à un coût mesuré.

## 2. Quelles sont les trois questions de recherche ?
RQ1 compare fusion et unimodaux ; RQ2 examine les campagnes postérieures ; RQ3 mesure le coût et le débit selon volume et moteur de traitement. Le sujet est dans `docs/specification/Projet_phishing_multimodal.pdf`.

## 3. Pourquoi un modèle peut-il se tromper sur Facebook ?
Il apprend des régularités d’un corpus limité et biaisé. La décomposition TF-IDF révèle des n-grammes contributeurs, pas une connaissance de la réputation actuelle. Une forte sortie brute indique un désaccord du modèle avec ce cas connu, pas la preuve d’un danger.

## 4. Avez-vous résolu le cas Facebook ?
Les branches URL V2 et V3 donnent environ 0,899218 et 0,860103 et conservent ce FP. Le HGB URL du FULL classe Facebook bénin avec 0,346842 au seuil 0,412544, sans remplacer la classe par une règle ; il classe cependant Google phishing avec 0,515362 au même seuil. Un cas corrigé ne résout donc pas la généralisation. Tous ces cas sont du débogage connu.

## 5. Pourquoi les scores V1 étaient-ils élevés ?
Des familles vérifiées traversaient les rôles, et source et classe sont parfaitement associées. Ces mécanismes rendent l’évaluation historique favorable. La part causale exacte de chaque artefact n’est pas identifiée par une simple comparaison d’AP.

## 6. Le dataset est-il inutilisable ?
Il permet une étude riche et des diagnostics, mais pas une validation universelle. Il faut documenter les biais et collecter un nouveau lot croisant classes, périodes, sources et conditions de capture.

## 7. Pourquoi deux effectifs, 67 502 et 67 501 ?
Le premier décrit le corpus brut. Le second correspond aux observations admissibles après la quarantaine d’une archive. Aucun label difficile n’est modifié pour augmenter les scores.

## 8. HTTPS signifie-t-il bénin ?
Non. TLS protège le canal et authentifie un serveur selon un certificat ; un site frauduleux peut disposer d’un certificat valide.

## 9. Quel est le rôle de DNS et WHOIS/RDAP ?
Ils renseignent résolution et enregistrement. Leur disponibilité et leurs dates peuvent être discriminantes mais aussi refléter la collecte. On lit les captures existantes et on audite les absences.

## 10. Une page 404 phishing est-elle mal étiquetée ?
Pas nécessairement : l’URL a pu être signalée avant la disparition du contenu. Nous séparons réputation de l’URL, date du signalement et contenu capturé ; la revue humaine reste nécessaire.

## 11. Pourquoi CRISP-DM ?
Il relie objectif, données, préparation, modèles, évaluation et usage. Il rend explicite qu’un défaut d’inférence peut nécessiter de revenir à la compréhension des données.

## 12. Qu’est-ce qu’une fuite de données ?
Une information non autorisée de validation/test influence l’apprentissage ou la sélection. Exemples : scaler global, TF-IDF avant les plis, même famille dans train/test, seuil réglé sur le test.

## 13. Comment regroupez-vous les sites ?
Domaines enregistrés avec suffixes privés, locataires de plateformes et familles vérifiées sont réunis en composantes. La protection concerne les relations effectivement détectées ; elle n’est pas une preuve exhaustive d’indépendance sémantique.

## 14. Pourquoi contrôler après encodage ?
Normalisation, troncature ou vocabulaire peuvent rendre identiques des entrées initialement différentes. Ces collisions doivent être auditées avant une partition présentée comme indépendante.

## 15. Que signifie train-only ?
Vocabulaire, IDF, imputation, scaling et filtrage de colonnes sont ajustés dans les seules observations autorisées à entraîner le modèle correspondant. Dans le stacking, cela s’applique aussi à chaque pli interne.

## 16. À quoi servent les cinq rôles locaux ?
Train_encoder ajuste les encodeurs ; train_fusion ajuste la fusion ; validation sert aux choix ; calibration fixe les politiques autorisées ; test_historical_diagnostic mesure les performances finales historiques. Les responsabilités exactes restent versionnées.

## 17. Pourquoi conserver la V1 ?
Pour préserver le travail initial, reproduire les résultats et expliquer les corrections. Ses limites connues interdisent de la présenter comme référence confirmatoire indépendante.

## 18. Qu’est-ce qu’un CNN1D ?
Un réseau convolutif appliqué à une séquence. Il apprend des motifs locaux de caractères ou de tokens, puis agrège l’information pour classer l’URL ou le HTML.

## 19. Pourquoi un pooling masqué ?
Pour que le padding ne soit pas traité comme une position informative. La V2 corrige cette interaction tout en conservant des longueurs et vocabulaires gelés.

## 20. Qu’est-ce qu’un CNN2D ?
Un réseau utilisant des filtres spatiaux sur l’image. Le CNN compact historique traite des screenshots 96×96 ; il est distinct du prétraitement du ViT CLIP.

## 21. Qu’est-ce qu’un MLP ?
Un réseau de couches denses et activations non linéaires. Il sert ici à encoder des mesures techniques et à apprendre une fusion d’embeddings concaténés.

## 22. Qu’est-ce qu’un embedding ?
Un vecteur appris résumant une entrée. Dans la V2 neuronale, chaque encodeur produit 32 valeurs ; quatre vecteurs et quatre masques forment 132 valeurs. Le CLIP du pack produit 512 valeurs visuelles.

## 23. Pourquoi CLIP ?
Pour tester une représentation visuelle préentraînée, susceptible de mieux capturer le contenu qu’un petit CNN appris depuis zéro. Son apport doit être mesuré sur une même cohorte, pas déduit de sa taille.

## 24. CLIP est-il réentraîné ?
Le backbone est gelé dans ce pack. Une régression logistique locale apprend sur ses embeddings. Nous n’annonçons pas un fine-tuning du Transformer.

## 25. Quel est le rôle du ViT ?
Il transforme des patches d’image en séquence et combine leurs informations par attention. ViT-B/32 décrit une architecture et une taille de patch, pas un seuil de phishing.

## 26. Qu’apporte la reconnaissance de marque ?
Un indice de cohérence entre aspect visuel et domaine. Il reste dépendant des prompts, des marques connues et de la capture ; une ressemblance n’établit pas seule une fraude.

## 27. Pourquoi du ML classique dans un projet Deep Learning ?
Pour disposer de baselines et de têtes légères comparables. Les CNN/MLP appris et le backbone CLIP restent présents ; les remplacer silencieusement par HGB ne respecterait pas la démarche annoncée.

## 28. Comment fonctionne TF-IDF ?
Il pondère la fréquence des termes par leur rareté dans le train. Nous utilisons notamment des n-grammes de caractères, utiles pour les motifs URL. L’IDF et le vocabulaire doivent être appris hors test.

## 29. Pourquoi HistGradientBoosting ?
Il représente des interactions non linéaires de variables structurées avec un coût raisonnable. Il est une baseline, pas une solution automatiquement supérieure aux réseaux.

## 30. Comment fonctionne la logistique ?
Elle applique une sigmoid à un score linéaire. Ses coefficients permettent une décomposition du logit, mais pas une interprétation causale des données de collecte.

## 31. Que signifie early fusion ?
Fusionner des représentations avant le classifieur final. Dans le pack, FUSION_EARLY est un HGB sur variables explicites et scores OOF TEXT/IMAGE ; ce n’est pas une nouvelle attention multimodale entraînée conjointement.

## 32. Que signifie late fusion ?
Combiner les sorties de plusieurs branches. La moyenne M1 est fixe ; le stacking apprend une combinaison. Les scores peuvent avoir des calibrations différentes.

## 33. Pourquoi le stacking utilise-t-il des scores OOF ?
Chaque score d’entraînement de la méta-tête provient d’un modèle n’ayant pas appris sur cette observation. Les groupes empêchent aussi de voir des membres liés dans le train du pli.

## 34. Combien de combinaisons étudiez-vous ?
Onze sous-ensembles d’au moins deux modalités, chacun avec deux méthodes, donnent 22 combinaisons. Quatre unimodaux et M1/M2 donnent 28 configurations locales. Le pack supplémentaire compte ses propres 11 configurations, pas 11 nouvelles modalités.

## 35. Comment gérez-vous les modalités manquantes ?
Masques et politiques propres à chaque méthode, avec couverture rapportée. Comparer les métriques sur une cohorte complète commune, et séparément sur les observations disponibles, évite un classement biaisé par la couverture.

## 36. Que mesure AP ?
La qualité du classement via précision et rappel à différents seuils. La convention utilisée est average_precision de sklearn. Sa baseline dépend de la prévalence phishing.

## 37. Pourquoi aussi ROC-AUC ?
Elle résume le classement selon TPR et FPR. Elle complète AP, mais peut sembler favorable lorsque les négatifs sont nombreux ; nous conservons matrices et erreurs au seuil.

## 38. Quelle différence entre précision et rappel ?
La précision mesure la part réellement phishing parmi les alertes ; le rappel la part détectée parmi les phishing. Baisser le seuil augmente généralement le rappel et le nombre de faux positifs.

## 39. Comment calculez-vous FPR et FNR ?
FPR=FP/(FP+TN) parmi les bénins ; FNR=FN/(FN+TP) parmi les phishing. FNR=1-recall lorsque le dénominateur positif est non nul.

## 40. Pourquoi l’accuracy seule est-elle insuffisante ?
Elle agrège les classes et peut être élevée avec un modèle majoritaire. Nous publions AP, ROC-AUC, précision, rappel, F1, FPR, FNR, couverture et matrice.

## 41. Les objectifs 5 % de FPR et 90 % de rappel sont-ils garantis ?
Non. Il faut les vérifier conjointement selon une politique figée sur validation/calibration. Si aucune politique autorisée ne les atteint, nous indiquons NOT_ATTAINED.

## 42. Le score est-il une probabilité de danger ?
Pas une probabilité certifiée. Sigmoid et predict_proba fournissent des scores de modèle ; leur calibration et leur stabilité sur une nouvelle distribution doivent être évaluées séparément.

## 43. La prédiction conforme garantit-elle 95 % de sécurité ?
Non. Sa couverture dépend des hypothèses et de l’unité d’échangeabilité. Le pack rapporte une couverture empirique par une calibration de groupes distincte ; le shift de sources limite toute garantie future.

## 44. Pourquoi des ensembles vides ou doubles ?
Ils reflètent les seuils de non-conformité pour chaque classe. Un ensemble double ne tranche pas ; un ensemble vide rejette les deux hypothèses selon la procédure. Nous ne les convertissons pas automatiquement en verdict de sécurité.

## 45. Pourquoi un bootstrap par groupes ?
Les scans d’une même famille ne sont pas indépendants. Rééchantillonner les familles respecte mieux cette dépendance ; l’appariement compare les modèles sur les mêmes tirages.

## 46. Un intervalle contenant zéro prouve-t-il l’équivalence ?
Non. Il ne démontre pas une différence nette dans ce cadre ; établir l’équivalence nécessiterait une marge et un protocole spécifiques fixés avant l’analyse.

## 47. Que démontre RQ2 dans ce projet ?
P2 teste de nouveaux groupes d’août après apprentissage historique. Il mesure un décalage conjoint de période et de source bénigne. Il ne permet pas d’isoler causalement le vieillissement du modèle.

## 48. Pourquoi les résultats UCI ne valident-ils pas M1/M2 ?
Ce benchmark externe disponible fournit des URL et ne reconstitue pas les captures multimodales nécessaires. Seules les branches URL correspondantes y sont évaluées.

## 49. Les tests externes restent-ils scellés ?
Les lots déjà consultés sont déclarés diagnostiques. V3 a évalué de nouveaux domaines réservés du même corpus Phresh ; ce n’est pas une collecte prospective indépendante. La prochaine validation exige un nouveau lot non utilisé pour les choix.

## 50. Que concluez-vous de V3 ?
Sur 10 533 cas, AP 0,937169 contre 0,943440 pour V2. V3 évite 56 FP mais ajoute 361 FN aux seuils gelés ; l’intervalle de différence AP est négatif. Ce n’est pas une amélioration universelle.

## 51. Le garde-fou est-il une whitelist ?
La politique hybride historique peut imposer bénin aux domaines reconnus : ce comportement s’apparente à une liste de confiance et a des risques. Dans l’accès commun final, l’indice est informatif et la classe apprise reste affichée sans remplacement.

## 52. Que signifie 98/100 contre 33/100 ?
Une batterie publique connue de débogage donne ces résultats au système hybride et à l’ancien CNN. Elle n’est pas un benchmark indépendant, et les règles n’améliorent pas les poids CNN.

## 53. Pourquoi exclure Tranco du test temporel ?
La liste utilisée date de novembre alors que le test porte sur août. L’inclure ferait entrer une connaissance postérieure. P2 exclut URL+POP et son stacking correspondant ; les autres priors rétrospectifs restent signalés.

## 54. Spark est-il plus rapide ?
La réponse dépend des mesures réelles, du volume et du périmètre. Comparer les moyennes et dispersions dans RQ3_FINAL.md ; le coût JVM, la RAM et les caches peuvent annuler le gain. Aucun gain n’est présumé.

## 55. Avez-vous utilisé un cluster ?
Non : Spark local Windows, deux workers, sur une machine d’environ 8 Go. L’ancienne expérience Linux mesure un autre périmètre. Nous ne revendiquons pas une scalabilité multi-nœuds.

## 56. Le benchmark compare-t-il les mêmes traitements ?
Les moteurs appliquent la même extraction et une écriture Parquet côté driver. L’égalité exacte est vérifiée sur 16 archives réelles ; ce pilote n’est pas une vérification exhaustive de toutes les fractions chronométrées.

## 57. Comment garantissez-vous l’inférence servie ?
Manifestes, empreintes, versions, poids CLIP épinglés, contrôle des métriques du bundle et parité sur captures. Le pack utilise un processus isolé pour ne pas mélanger versions sklearn/torch et prétraitements.

## 58. Quelle est votre contribution scientifique ?
Une comparaison multimodale reproductible, l’analyse des fuites et biais, des contrôles OOF et de parité, des résultats négatifs conservés et une mesure du coût. Nous ne revendiquons ni nouvel état de l’art universel ni fiabilité opérationnelle établie.

## 59. Quel modèle retenez-vous finalement ?
Une architecture de recherche traçable : V2 neuronale comme référence pédagogique, modèles URL autonomes identifiés, pack CLIP/stacking comme complément validé techniquement. Aucun champion de production n’est sélectionné sur les tests déjà consultés. Les choix et limites sont dans FINAL_ARCHITECTURE_DECISION.md.

## 60. Que reste-t-il avant la production ?
Nouvelle collecte équilibrée, annotations indépendantes, audit des familles restantes, tests multimodaux externes, répétitions, politique de coût FP/FN et évaluation prospective après gel. Pour l’oral : répétition humaine chronométrée, archives locales et secours PDF/HTML.
