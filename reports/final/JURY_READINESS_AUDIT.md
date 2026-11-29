# Préparation de la soutenance

Actualisé en UTC : 2026-11-29T10:13:54.343550+00:00. Résultats FULL contrôlés : **PASS** ; validation scientifique : **PARTIAL**.

| Critère | Statut | Preuves | Limites |
|---|---|---|---|
| Respect du sujet | PASS | PDF, quatre modalités et RQ1/RQ2/RQ3 | Résultat de recherche, pas une certification |
| Dataset | PASS | Contrat admissible, quarantaine et sauvegardes | Accès contrôlé et labels hérités |
| EDA | PASS | Compositions par source, date, classe et disponibilité | Source/classe confondues |
| Prétraitement | PASS | Train-only y compris les plis OOF | Dépendance au contrat de chaque version |
| Fuites | PARTIAL | Familles vérifiées et transformations OOF | Fuites sémantiques non exhaustivement exclues |
| Deep Learning | PASS | CNN/MLP neufs et CLIP gelé | Backbone CLIP non fine-tuné |
| Machine Learning | PASS | TF-IDF/logistique et HGB | Baselines distinctes des réseaux |
| Fusion multimodale | PASS | 28 configurations locales et pack complémentaire | Cohortes propres à chaque étude |
| RQ1 | PASS | Test commun et intervalles groupés | Gain conditionnel au protocole |
| RQ2 | PASS | Avant août versus nouveaux groupes d’août | Temps et source changent ensemble |
| RQ3 | PASS | 36 mesures, 3 moteurs et mémoire | Spark local, ordre fixe et pilote de 16 scans |
| Généralisation | PARTIAL | Tests historiques et externes URL | Faux positifs futurs importants |
| Externe multimodal | BLOCKED_DATA | Lots externes disponibles URL seulement | Nouvelle collecte nécessaire |
| Calibration | PARTIAL | Politiques gelées, ensembles conformes | Pas de calibration probabiliste certifiée |
| Robustesse | PARTIAL | Cas connus, ablations et tests externes | Aucune certification opérationnelle |
| Reproductibilité | PARTIAL | Sources, SHA, freeze et contrats | Nouvelle reproduction intégrale indépendante non exécutée |
| Interface | PASS | AppTest et pont isolé, URL et deux archives réelles | Capture live désactivée ; aperçu navigateur assistant bloqué par ses outils, vérification humaine à la répétition |
| Notebook | PASS | Exécution PRESENTATION en noyau propre | FULL_EXPERIMENT explicitement coûteux |
| Rapport | PASS | PDF compilé, métriques et rendu vérifiés | Historique et annexes distingués |
| Présentation | PASS | 12 diapositives et rendus inspectés | Chronométrage humain à réaliser |
| Documentation | PASS | 17 synthèses, guide et 60 questions | Les limites restent visibles |
| Tests | PASS | XML/JSON et parités réelles | Tests de données privées distincts des tests synthétiques |
| GitHub | BLOCKED_PERMISSION | Commit local et contrôle de partage | Autorisation explicite avant push |
| Répétition humaine | PARTIAL | Budget 14 min, dont démo 2 min | Durée réellement prononcée à mesurer |

Le respect du sujet n’est pas une validation en production. READY_WITH_LIMITATIONS exige livrables automatiques contrôlés et revue visuelle ; la répétition reste à faire par les étudiants.
