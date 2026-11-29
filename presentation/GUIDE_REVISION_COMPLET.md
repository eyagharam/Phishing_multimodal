# Révision de PhiShark2026 pour le 2 décembre 2026

Ce guide relie les notions au code livré. Lire le mémoire pour les tableaux complets et `reports/final/FINAL_PROJECT_STATUS.md` pour l’état de validation. Les chiffres du smoke ne remplacent jamais ceux du FULL. Le projet est une étude expérimentale, avec des limites de généralisation documentées.

## 1. Phishing : cible et vérité terrain

Le phishing cherche à tromper un utilisateur pour obtenir une action ou une information sensible. La réputation d’une URL et le contenu capturé sont deux objets différents : une URL signalée peut désormais afficher une erreur 404. Le label hérité décrit l’annotation du corpus, pas une certification actuelle du site.

Exemple : un domaine compromis peut héberger une page de connexion frauduleuse, même si sa page d’accueil est connue. Dans notre code, `label_id=1` signifie phishing. On conserve les contradictions pour revue humaine et on ne change pas le label à partir d’un score. Voir `scripts/v2_audit_prepare.py`, les rapports d’audit et le manifest privé de l’expérience.

Révision : une page 404 prouve-t-elle une erreur de label ? Réponse : non ; il faut distinguer date du signalement et date de capture, puis vérifier les preuves.

## 2. Structure d’une URL

Une URL contient schéma, hôte, port éventuel, chemin, query et fragment. Dans `https://login.example.org/a?x=1#b`, l’hôte est `login.example.org`, le domaine enregistré `example.org`, le chemin `/a` et la query `x=1`. La Public Suffix List et les suffixes privés évitent de confondre plateforme et locataire.

Les anciens textes CNN sont normalisés par `url_model_text` dans le notebook. Les expériences V2/V3 comparent n-grammes globaux et composants séparés, avec `scripts/v2_neural.py:url_array` et `src/url_features.py`. Le modèle autonome URL servi en V2 peut être TF-IDF/logistique alors que l’encodeur URL des fusions reste un CNN. Dire systématiquement lequel est utilisé.

Révision : pourquoi un sous-domaine n’est-il pas toujours un site indépendant ? Réponse : les propriétaires et locataires dépendent de la plateforme ; une séparation naïve par chaîne d’hôte peut laisser des entités proches dans deux partitions.

## 3. HTTP, HTTPS, DNS et TLS

HTTP décrit les échanges, DNS résout les noms, TLS protège le canal et authentifie le serveur selon le certificat. HTTPS ne garantit pas l’honnêteté du contenu. Un code 200 indique une réponse réussie, pas une page bénigne. DNS, certificat et dates peuvent aussi être manquants ou indisponibles.

Les archives fournissent ces observations sans navigation pendant l’inférence. `src/app_inference.py:validate_url` contrôle l’entrée ; les extracteurs du notebook et `extensions/binome_v2/src/v2/features.py` lisent les captures. Le protocole HTTP/HTTPS peut devenir un raccourci de collecte : l’analyser ne suffit pas à démontrer une causalité.

Révision : TLS suffit-il pour détecter le phishing ? Réponse : non ; c’est une modalité technique parmi d’autres.

## 4. Dataset et provenance

PhiShark contient 67 502 scans bruts, 33 387 phishing et 34 115 bénins selon le sujet. Une archive est mise en quarantaine dans notre contrat ; les expériences corrigées utilisent 67 501 observations. Le CSV associe les scans aux archives ZIP, qui contiennent métadonnées, HTML, image et JSON techniques.

`data/raw/` est une jonction vers le corpus original, jamais une copie à publier. Les extractions, partitions et poids ont des manifestes SHA-256. `reports/v2/active_experiment.json` désigne la V2 neuronale réellement active ; le pack du binôme possède son propre `experiment_identity.json`.

Révision : pourquoi 67 502 et 67 501 apparaissent-ils tous deux ? Réponse : corpus brut et contrat admissible sont deux effectifs différents ; toujours préciser le périmètre.

## 5. CRISP-DM

Les six phases sont compréhension métier, compréhension des données, préparation, modélisation, évaluation et déploiement. Ce processus est itératif : le faux positif Facebook a conduit à examiner représentations et biais, puis à comparer de nouveaux candidats avec des rôles de données explicites.

Le notebook `notebooks/PhiShark2026_FINAL.ipynb` raconte ces phases. En `PRESENTATION`, il recharge les preuves sans fitting ; `FULL_EXPERIMENT` autorise la reproduction coûteuse. L’interface illustre le déploiement académique, pas une validation en production.

Révision : pourquoi l’évaluation ne suffit-elle pas à finir CRISP-DM ? Réponse : il faut aussi rendre l’inférence reproductible, documenter les limites et organiser la surveillance future.

## 6. EDA et biais

L’EDA mesure classes, sources, dates, disponibilités, dimensions, erreurs et groupes. Notre source de collecte est parfaitement associée à la classe : le modèle peut apprendre les conditions de collecte plutôt que le phénomène recherché. Des AP historiques élevées restent compatibles avec ce biais.

Les distributions par rôle sont dans les rapports V2 et les fichiers `audited_partition_summary.csv` et `audited_partition_sources.csv` du pack. Exemple : si une source bénigne a davantage de captures manquantes, un masque seul peut être prédictif. Cela établit une association ; l’effet causal demande une collecte croisée.

Révision : une AP de 0,99 démontre-t-elle une fuite ? Réponse : non ; cela motive des contrôles de fuite, composition, labels et raccourcis.

## 7. Préparation des données

Extraire ne signifie pas inventer les absences. On conserve les états de disponibilité, distingue vide/invalide/manquant et apprend imputations et scalers dans le train autorisé. Une médiane calculée sur tout le corpus transmettrait de l’information de validation/test.

Voir `extract`, `fit_preprocessing`, `ModalDataset` dans le notebook et `features.py:extract_one` dans le pack. Les dates sont converties en UTC ; la correction documentée `format='mixed'` restaure le parsing sans changer labels ou embeddings. Les caractéristiques de collecte peuvent être utiles et biaisées simultanément.

Révision : peut-on calculer une empreinte de doublon sur tout le corpus ? Réponse : oui pour constituer des groupes et auditer le split, sans ajuster un prédicteur sur les labels du test.

## 8. Partitions et Data Leakage

Les rôles locaux sont `train_encoder`, `train_fusion`, `validation`, `calibration`, `test_historical_diagnostic`. Les encoders, les têtes, les choix, les seuils et l’évaluation utilisent des rôles distincts. Les composantes relient domaines, locataires et familles vérifiées avant partition.

La V2 active est `v2_familyclosure_20261128T101910523945Z`. Les 1 653 paires de proximité vérifiées restent dans un seul rôle. Cela ne démontre pas une absence exhaustive de fuite sémantique. La V1 conserve des chevauchements connus et devient une référence diagnostique. `scripts/v2_revise_families.py` et `scripts/v2_check_and_promote.py` assurent la traçabilité.

Révision : pourquoi une collision après encodage est-elle importante ? Réponse : deux entrées différentes pour l’humain peuvent produire exactement le même tenseur ; les séparer peut rendre l’évaluation trop facile.

## 9. Prétraitements et dimensions

Un CNN traite des indices entiers puis des embeddings de caractères/tokens ; un HGB traite des features numériques ; TF-IDF transforme le texte en matrice sparse. Chaque représentation exige son vocabulaire, ses longueurs et son ordre de colonnes gelés.

Dans la V2 neuronale, chaque encodeur produit 32 dimensions. Quatre encodeurs donnent 128 valeurs ; quatre indicateurs de présence donnent 132 valeurs pour la fusion complète. Les 416 valeurs d’une expérience antérieure ne décrivent pas cette architecture corrigée. Vérifier la version avant de citer une dimension. CLIP du pack produit 512 valeurs visuelles, sans confusion avec les 32 du CNN compact.

Révision : peut-on charger un ancien scaler avec de nouveaux poids ? Réponse : non, même si les dimensions coïncident.

## 10. Machine Learning classique

Une régression logistique calcule `p=1/(1+exp(-(wᵀx+b)))`. HGB additionne des arbres construits sur des gradients, avec binning des variables. Ces méthodes fournissent des baselines utiles, souvent rapides pour des caractéristiques structurées ou TF-IDF.

Le pack utilise HGB pour URL/HTML/technique, une logistique TEXT et une logistique sur CLIP. Voir `extensions/binome_v2/src/v2/modeling.py`. Les modèles structurés ne remplacent pas les contributions Deep Learning du sujet. Leur intérêt est de tester le coût, les représentations et les fusions sous contrôles communs.

Révision : pourquoi HGB ? Réponse : baseline adaptée aux variables hétérogènes et aux non-linéarités ; sa rapidité ou une bonne AP interne ne prouve pas sa robustesse.

## 11. Deep Learning et optimisation

Un réseau apprend une représentation à partir d’une loss. En binaire, la cross-entropy vaut `L=-[y log p +(1-y) log(1-p)]`. Adam ajuste les poids par mini-batch. L’époque parcourt le train ; le checkpoint est choisi sur validation, jamais selon la performance future.

`scripts/v2_neural.py:fit` entraîne les encodeurs corrigés avec budget explicite. L’early stopping réduit le coût mais dépend de la validation. Le CLIP préentraîné gelé n’est pas un nouvel entraînement de 151 millions de paramètres : seule sa tête locale apprend dans ce pack.

Révision : loss train plus faible signifie-t-elle meilleure généralisation ? Réponse : non ; observer validation, erreurs et décalages de distribution.

## 12. CNN et MLP

CNN1D détecte des motifs locaux dans une séquence ; CNN2D détecte des motifs spatiaux dans l’image ; MLP applique des couches denses aux mesures techniques ou représentations concaténées. Le pooling masqué empêche le padding de gagner artificiellement un maximum.

Classes V2 : `MaskedSequenceCNN`, `CompactImageCNN`, `DenseEncoder` dans `scripts/v2_neural.py`. Le screenshot historique est redimensionné à 96×96 ; le CNN compact et le CLIP n’utilisent pas le même prétraitement. Un MLP n’est ni une moyenne de scores ni un arbre de boosting.

Révision : pourquoi conserver un masque ? Réponse : signaler qu’une modalité est absente et éviter de présenter un vecteur nul comme une observation réelle ; auditer aussi le biais de ce masque.

## 13. CLIP et Transformer visuel

CLIP rapproche images et textes dans un espace appris à grande échelle. ViT-B/32 découpe l’image en patches et applique un Transformer. Le pack utilise `laion2b_s34b_b79k`, une représentation de 512 dimensions et des prompts de marques/pages génériques.

`vision.py:encode` extrait les vecteurs, puis une logistique locale apprend IMAGE. Les poids publics, leur révision et SHA-256 sont épinglés dans `bundle_manifest.json`. Les 55 indices de marque ne sont pas 55 nouvelles modalités. L’officialité du domaine reste une hypothèse vérifiée par règles, pas une vérité automatique.

Révision : gelé signifie-t-il sans Deep Learning ? Réponse : non ; l’extraction est profonde mais le backbone n’est pas ajusté sur PhiShark.

## 14. Fusions multimodales

M1 moyenne les probabilités disponibles. M2 apprend sur embeddings concaténés et masques. Les 11 sous-ensembles d’au moins deux parmi quatre modalités donnent 6 paires, 4 triplets et 1 quadruplet ; deux méthodes produisent 22 combinaisons. Avec 4 unimodaux et M1/M2, on obtient 28 configurations principales locales.

Le pack compare moyenne, stacking OOF, stacking sans TEXT, stacking avec popularité et fusion précoce HGB. Les têtes TEXT et HTML partagent une source physique ; URL et URL+POP aussi. Voir `run_combo_study` dans le notebook, `scripts/v2_fusion_evaluate.py` et `modeling.py:meta_matrix`.

Révision : pourquoi des prédictions hors pli pour le stacking ? Réponse : la tête ne doit pas apprendre sur des scores produits par un modèle ayant vu le même exemple pendant son fitting.

## 15. Entraînement et reproductibilité

Une graine fixe certaines sources d’aléa, pas l’indépendance du protocole. Dans le pack, P1 varie à la fois split et apprentissage ; la graine 0 utilise trois plis OOF et les autres deux. Il faut annoncer cette différence et les tailles réelles, pas parler uniquement de variance d’initialisation.

Le cache lie corpus, commit de base, configuration et empreintes des sources corrigées. Le smoke porte sur 2 000 scans et le FULL sur 67 501 : ils ont des chemins séparés. Voir `integration_integrity.py`, `experiment_identity.json` et `requirements_integration_freeze.txt`.

Révision : pourquoi ne pas relancer tout pour une faute de présentation ? Réponse : conserver les calculs vérifiés et régénérer uniquement les artefacts de restitution.

## 16. Métriques

`Precision=TP/(TP+FP)`, `Recall=TP/(TP+FN)`, `FPR=FP/(FP+TN)`, `FNR=FN/(FN+TP)`, `F1=2PR/(P+R)`. Accuracy utilise `(TP+TN)/N`, balanced accuracy moyenne sensibilité et spécificité. AP résume la precision-recall par incréments de rappel ; notre convention sklearn est average precision, pas une intégrale trapézoïdale rebaptisée.

La baseline AP d’un classement aléatoire est approximativement la prévalence positive. ROC-AUC et AP n’ont pas les mêmes sensibilités aux classes. Comparer sur la même cohorte avant de commenter un gain. Les CSV sources sont `multimodal_historical_metrics.csv`, `metrics_all.csv` et les comparaisons appariées.

Exemple : 10 FP sur 100 bénins donnent FPR 10 %, indépendamment du nombre de phishing. Révision : AP élevée impose-t-elle FPR faible au seuil choisi ? Réponse : non.

## 17. Calibration et décision

Un score entre 0 et 1 n’est pas une probabilité certifiée. Choisir un seuil pour F1 et calibrer une probabilité sont deux opérations distinctes. Les objectifs FPR≤5 % et rappel≥90 % sont des contraintes souhaitées ; ne pas les annoncer atteintes sans vérifier les deux sur une validation autorisée.

La prédiction conforme construit des ensembles `{bénin}`, `{phishing}`, `{bénin,phishing}` ou vide selon des non-conformités de calibration. Le pack agrège au niveau des groupes. Sans échangeabilité crédible, alpha ne garantit pas un risque opérationnel futur. `conformal_abstention.csv` rapporte couverture, taille et erreur empirique.

Révision : abstention signifie-t-elle phishing ? Réponse : non ; elle signifie décision non tranchée selon la politique explicitement étudiée.

## 18. Bootstrap et incertitude

Le bootstrap rééchantillonne des unités pour approximer une distribution de métrique. Ici l’unité pertinente est la famille, pas nécessairement le scan. Dans une comparaison appariée, les deux modèles sont évalués sur les mêmes groupes rééchantillonnés : `ΔAP=AP_A-AP_B`.

Le pack effectue 200 réplications ; la comparaison stricte entre versions utilise 500 tirages par groupes. Les intervalles sont conditionnels aux checkpoints et populations. Ils ne couvrent pas à eux seuls l’incertitude d’une future collecte ni celle de tous les réentraînements possibles.

Révision : un intervalle contenant zéro prouve-t-il l’équivalence ? Réponse : non ; il n’établit pas une différence nette dans ce cadre.

## 19. Généralisation et RQ2

Un test historique groupé mesure de nouvelles entités de la même collecte. Un test chronologique examine une période ultérieure ; un test externe change aussi de corpus. Ces trois objets ne sont pas interchangeables. Le protocole V1 temporel strict était non faisable après purge faute de deux classes en calibration.

P2 du pack entraîne avant le 1er août 2026 et teste les nouveaux groupes d’août. La source bénigne d’août est nouvelle : temps et source changent ensemble. Les tests UCI et Phresh déjà consultés sont diagnostiques ; aucun n’est rebaptisé nouveau test vierge.

Révision : une bonne AP d’août démontre-t-elle une robustesse temporelle générale ? Réponse : non ; analyser aussi FP/FN, source, prévalence et plusieurs fenêtres indépendantes.

## 20. Big Data et périmètre

Le Big Data concerne volumes, coût de traitement et organisation des calculs, pas seulement un nom d’outil. Une solution distribuée peut perdre sur un petit volume à cause du démarrage, de la sérialisation et des transferts. Le coût des embeddings CLIP est distinct du benchmark d’extraction.

RQ3 du pack compare extraction des archives et écriture Parquet : mêmes fractions 5/10/25/50 %, trois répétitions, ordre fixe. Le benchmark Linux historique traite un autre périmètre tabulaire ; ses 48 mesures ne sont pas fusionnées avec les nouvelles mesures Windows. Lire `rq3_benchmark.csv` et `rq3_memory_scope.json`.

Révision : comment calculer speedup ? Réponse : `T_sequentiel/T_moteur`, à volume et opération identiques.

## 21. Spark et multiprocessing

Multiprocessing répartit des tâches entre processus Python. Spark planifie des partitions avec une JVM et des workers ; `local[2]` utilise cette même machine. Ce n’est pas un cluster de plusieurs serveurs. Le pack récupère les résultats au driver et écrit le Parquet avec pandas, limite importante à signaler.

`scripts/v2/run_pack.py:step_spark` compare trois moteurs ; `check_rq3_equivalence.py` vérifie l’égalité exacte sur 16 archives réelles. Ce pilote n’est pas un checksum de chacune des 36 mesures. La mémoire est une somme RSS échantillonnée pouvant compter plusieurs fois des pages partagées.

Révision : pourquoi Spark peut-il être moins rapide ? Réponse : overhead JVM/worker, petit volume, I/O local, sérialisation, collecte au driver et RAM limitée.

## 22. Inférence et parité

L’inférence applique des transformations et poids gelés ; elle ne choisit ni vocabulaire ni seuil. La parité compare une probabilité recalculée à celle de l’évaluation, en conservant date, ordre des features, image et quantification.

Classes : `InferenceEngine`, `V2InferenceEngine`, `FinalInferenceEngine`, puis `CompanionInferenceEngine`. Le pack est appelé dans son environnement isolé par `scripts/companion_worker.py`, avec contrôle du bundle avant chargement. La parité sur deux captures vérifie une chaîne technique, pas une performance de généralisation.

Révision : pourquoi joblib exige-t-il une provenance de confiance ? Réponse : la désérialisation peut exécuter du code ; SHA et manifeste ne rendent pas un fichier inconnu sûr.

## 23. Streamlit et démonstration

Streamlit relance le script à chaque interaction. Les ressources cachées chargent les modèles à la demande ; les résultats en session sont effacés lors d’un changement de version. Le pont isolé ne retombe jamais silencieusement sur V1/V2 s’il échoue.

`app.py` présente URL, ZIP, exemples, résultats scientifiques et architecture. Pour les URL, aucune navigation n’a lieu. Pour les ZIP, bornes de taille et validation des entrées précèdent l’analyse. La capture live reste désactivée. Le garde-fou, quand disponible, est affiché séparément de la classe apprise.

Révision : que montrer en deux minutes ? Réponse : version/provenance, ZIP bénin, ZIP phishing, désaccords des modalités, puis limite Facebook sans changer le seuil.

## 24. Résultats à savoir expliquer

La V2 neuronale historique commune utilise 13 208 scans complets : AP M1≈0,953295, M2≈0,964884. La V1 utilise 13 212 scans et des chevauchements connus : ses valeurs ne sont pas une preuve indépendante. Les tableaux appariés constituent la comparaison correcte lorsqu’ils sont disponibles.

V3 URL sur 10 533 nouveaux cas réservés du même corpus Phresh : AP 0,937169 contre 0,943440 pour V2, 56 FP évités mais 361 FN ajoutés aux seuils gelés. Facebook reste un FP : score V2≈0,899218, V3≈0,860103. Le 98/100 du système hybride sur exemples connus résulte aussi des règles ; les poids du CNN ne sont pas corrigés par cela.

Les chiffres FULL du pack sont à lire dans `reports/final/RQ1_FINAL.md` et `RQ2_FINAL.md` après contrôles. Ne jamais réciter les scores smoke comme des résultats FULL. Révision : quel est le meilleur modèle ? Réponse : préciser objectif, cohorte, coût et compromis ; aucun champion universel n’est démontré.

Le HGB URL du FULL a aussi sa propre batterie de cas connus. Lire les sorties vérifiées dans `reports/final/ROBUSTNESS_VALIDATION.md` : ne pas attribuer les erreurs TF-IDF V2/V3 à tous les modèles, ni généraliser la réussite d’un nouveau modèle sur un seul site.

## 25. Limites, contributions et organisation de la révision

Contributions : pipeline multimodal, entraînements CNN/MLP, étude des 28 configurations, fermeture des familles vérifiées, diagnostics externes, extraction CLIP/stacking OOF auditée, benchmark local et restitution reproductible. Limites : confusion source/classe, familles sémantiques non exhaustives, labels hérités, absence de lot externe multimodal indépendant et fiabilité opérationnelle non établie.

Dimanche 29 : comprendre dataset, splits et architectures, puis expliquer RQ1 avec les CSV. Lundi 30 : métriques, RQ2/RQ3, faux positifs, garde-fou et 50 questions. Mardi 1er : deux répétitions chronométrées complètes, démonstration hors ligne et vérification de secours PDF/HTML. Mercredi 2 : aucun entraînement, vérifier uniquement le lancement et les captures déjà préparées.

Répartition proposée, sans attribuer une contribution historique non documentée : une personne présente contexte/données/protocole, l’autre modèles/résultats ; partager démonstration et discussion. Inverser les rôles pendant la révision pour que chacun maîtrise l’ensemble. Noter la durée réelle dans `TIMING_15_MINUTES.json` seulement après une répétition humaine.

Question finale : pouvez-vous affirmer que le projet protège réellement tous les utilisateurs ? Réponse : non. Nous pouvons défendre une étude reproductible, ses résultats observés et les conditions nécessaires à une nouvelle validation prospective.
