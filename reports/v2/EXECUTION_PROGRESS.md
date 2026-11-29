# V2 — reprise avec fermeture des familles vérifiées

Expérience active `v2_familyclosure_20261128T101910523945Z`. La tentative `v2_20261127T232754237782Z` est conservée mais exclue des conclusions finales : 376 paires proches vérifiées traversaient ses rôles. Aucun test externe n’avait été ouvert.

| Phase | Statut | Preuve |
|---|---|---|
| 0 — V1 | PASS | Sauvegardes et 297 empreintes initiales inchangées |
| 1 — audits | PARTIAL | Statistiques V1 conservées ; candidats HTML non vérifiés toujours en revue |
| 2 — familles vérifiées | PASS | 1 653 paires réunies sans traversée ; réencodage à reprendre |

| 2 — collisions après encodage | PASS | 2 itérations monotones, vocabulaire HTML train seul, aucun chevauchement encodé contrôlé |

| 3/6 — baselines et diagnostics | PASS | TF-IDF, HGB lexical, hôte/chemin/query, contrôle négatif, U4 valeurs/masques et qualité ; validation seulement |

| 10 — audit des fenêtres temporelles | PARTIAL | Voir temporal_v2_counts.csv ; aucune fenêtre choisie par ses scores |

| 3/4/5/6 — nouvelles branches neuronales | PASS | U1/U2/U3/U4 depuis zéro et ablation U4 valeurs ; checkpoints choisis sur validation |

| 3 — correction URL enrichie avant test | PASS | Candidats réentraînés avec de vrais chemins bénins profonds ; 3 validations ; anciens poids URL archivés ; autres branches conservées |

| 4 — baseline HTML TF-IDF | PASS | Texte réel, vocabulaire train seul, pages d’erreur non réétiquetées |

| 10 — exécution temporelle légère | PARTIAL | 3 modalités réelles, 2 calendriers prédéfinis, 2 graines ; ne valide pas les quatre CNN ni M2 temporel |

| 7/8/9 — fusion, gel et évaluation | PASS exécution / PARTIAL validation globale | 28 configurations + moyenne pondérée ; test externe URL ouvert après gel ; aucune capture externe fabriquée |

| 12 — interface V2 | PASS technique / PARTIAL scientifique | Parité sur vraie capture et URL externe ; mode historique conservé ; aucune certification de sécurité |

<!-- final_delivery -->

| Phase finale | Statut | Preuve |
|---|---|---|
| 13 — notebook et HTML | PASS restitution | 282 cellules ; noyau propre sans imports de réseaux ; images intégrées ; FULL V2 RESUME sans nouvel apprentissage |
| 14 — mémoire et soutenance | PASS restitution | 76 pages LaTeX ; 38 tableaux ; 14 figures ; 12 références ; 17 diapositives éditables, 5 graphiques natifs |
| 15 — tests logiciels | PASS technique | 29 tests, aucune erreur ni exclusion ; capture réelle, comparaison V1/V2 et cas Facebook conservé |
| Validation scientifique globale | PARTIAL | Captures externes à quatre modalités absentes ; RQ2 neuronale ouverte ; répétitions profondes limitées ; Facebook/Google toujours FP ; objectifs conjoints NON_ATTAINED |

Les tests externes sont désormais consommés. Aucun nouveau modèle, seuil ou feature n’est choisi à partir de leurs résultats. Prochaine confirmation sur un autre lot indépendant. Voir `delivery_manifest.json` et `PRESENTATION_AND_REPRODUCTION.md`.
