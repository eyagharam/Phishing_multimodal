# Comparaison des générations

Actualisé en UTC : 2026-11-29T10:13:54.343550+00:00. Résultats FULL contrôlés : **PASS** ; validation scientifique : **PARTIAL**.

| Version | Architecture | Population | Limites |
|---|---|---|---|
| V1 | CNN URL/HTML/image + MLP technique ; M1/M2 + 22 combinaisons | 13 212 complets historiques | Chevauchements familiaux connus ; diagnostique |
| Correction V2 | Quatre encodeurs corrigés 32D ; TF-IDF URL autonome ; 28 configurations | 13 208 complets historiques | Familles vérifiées fermées ; externe multimodal absent |
| Pack audité | HGB URL/HTML/TECH ; TEXT TF-IDF ; CLIP gelé + logistique ; cinq fusions | P1/P2/P3 propres au pack | Sources/classes confondues ; priors rétrospectifs |
| V3 URL | Six candidats légers ; whole_natural choisi hors test | 10 533 nouveaux cas Phresh réservés | 56 FP évités, 361 FN ajoutés ; aucun gain universel |

La V2 conserve ses rôles train_encoder/train_fusion/validation/calibration/test historique. Le pack conserve ses propres splits. La comparaison interversions exige l’intersection réellement hors entraînement et exclut les familles du pack touchant un rôle local non-test. Les différences de quantité d’apprentissage et de représentations persistent ; ne pas attribuer causalement un gain à CLIP.

| version | model | n | coverage | prevalence | threshold | TP | FP | FN | TN | precision | recall | FPR | F1 | mean_score | FNR | AP | ROC_AUC |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PARTNER | URL | 1988 | 1.000000 | 0.551308 | 0.412544 | 913 | 132 | 183 | 760 | 0.873684 | 0.833029 | 0.147982 | 0.852872 | 0.539539 | 0.166971 | 0.945967 | 0.919997 |
| PARTNER | HTML | 1988 | 1.000000 | 0.551308 | 0.476847 | 882 | 54 | 214 | 838 | 0.942308 | 0.804745 | 0.060538 | 0.868110 | 0.497395 | 0.195255 | 0.966143 | 0.955225 |
| PARTNER | TECH | 1988 | 1.000000 | 0.551308 | 0.323414 | 1041 | 56 | 55 | 836 | 0.948952 | 0.949818 | 0.062780 | 0.949384 | 0.534011 | 0.050182 | 0.992851 | 0.991128 |
| PARTNER | IMAGE | 1988 | 1.000000 | 0.551308 | 0.429242 | 890 | 236 | 206 | 656 | 0.790409 | 0.812044 | 0.264574 | 0.801080 | 0.511563 | 0.187956 | 0.867687 | 0.843835 |
| PARTNER | FUSION_STACK_NOTEXT | 1988 | 1.000000 | 0.551308 | 0.326673 | 1074 | 52 | 22 | 840 | 0.953819 | 0.979927 | 0.058296 | 0.966697 | 0.555623 | 0.020073 | 0.995921 | 0.994502 |
| LOCAL_NEURAL_V2 | U1 | 1988 | 1.000000 | 0.551308 | 0.524469 | 1006 | 261 | 90 | 631 | 0.794002 | 0.917883 | 0.292601 | 0.851460 | 0.652284 | 0.082117 | 0.934225 | 0.916842 |
| LOCAL_NEURAL_V2 | U2 | 1988 | 1.000000 | 0.551308 | 0.268236 | 658 | 122 | 438 | 770 | 0.843590 | 0.600365 | 0.136771 | 0.701493 | 0.373044 | 0.399635 | 0.909664 | 0.894261 |
| LOCAL_NEURAL_V2 | U3 | 1988 | 1.000000 | 0.551308 | 0.258814 | 1059 | 788 | 37 | 104 | 0.573362 | 0.966241 | 0.883408 | 0.719674 | 0.427651 | 0.033759 | 0.677781 | 0.626033 |
| LOCAL_NEURAL_V2 | U4 | 1988 | 1.000000 | 0.551308 | 0.184122 | 972 | 339 | 124 | 553 | 0.741419 | 0.886861 | 0.380045 | 0.807644 | 0.458942 | 0.113139 | 0.896645 | 0.870777 |
| LOCAL_NEURAL_V2 | M1 | 1988 | 1.000000 | 0.551308 | 0.429090 | 1011 | 83 | 85 | 809 | 0.924132 | 0.922445 | 0.093049 | 0.923288 | 0.477980 | 0.077555 | 0.973569 | 0.968652 |
| LOCAL_NEURAL_V2 | M2 | 1988 | 1.000000 | 0.551308 | 0.672295 | 997 | 33 | 99 | 859 | 0.967961 | 0.909672 | 0.036996 | 0.937912 | 0.544482 | 0.090328 | 0.985754 | 0.979462 |

[Catalogue des métriques](MODEL_METRICS_CATALOG.csv) : accuracy et balanced accuracy sont recalculées à partir des matrices ; les temps, tailles ou paramètres non mesurés restent vides. Les coûts V2 proviennent de model_compute_cost.csv, avec checkpoints des quatre encodeurs vérifiés contre neural_training.csv. Ils incluent les encodeurs nécessaires à chaque fusion : ne pas sommer les lignes comme des entraînements indépendants. La latence V2 est une estimation chaude par scan sur lots de 64, cinq répétitions, hors extraction ; elle ne représente pas la latence du pont CLIP avec démarrage de processus. [Comparaison et coûts détaillés](../integration_binome/V1_V2_COMPARISON.md).
