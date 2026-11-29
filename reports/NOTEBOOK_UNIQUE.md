# Notebook final unique — V1 et V2

La finalisation courante conserve les sorties d’une exécution PRESENTATION en noyau propre dans le notebook principal. Les identifiants et URL privés éventuels sont retirés des seules sorties avant publication ; le code scientifique est conservé. La copie locale exacte et son export de contrôle restent archivés sous `artifacts/finalization/`. L’export public courant est `reports/PhiShark2026_RESTITUTION.html`.

**Version courante : 311 cellules, dont 167 de code.** Le notebook principal réunit la V1 conservée, les programmes V2/V3 complets embarqués et le pack complémentaire CLIP/stacking. Les 106 corps de calcul V1 restent structurellement inchangés. Le mode PRESENTATION restitue les résultats sauvegardés ; le texte ci-dessous conserve l’organisation historique.

En `PRESENTATION`, les résultats et erreurs V2 sont aussi affichés sans importer les réseaux. En FULL V2, les programmes embarqués sont matérialisés et exécutés dans des processus séparés pour libérer la mémoire. Configurer `EXPERIMENT_VERSION='V2'` et `V2_ACTION='RESUME'` ou `NEW_EXPERIMENT` ; voir [les prérequis et le guide V2](v2/PRESENTATION_AND_REPRODUCTION.md). La reproduction comparative exige les caches, partitions et preuves privés V1 : un clone public seul ne suffit pas.

La copie exécutée du jury est `artifacts/finalization/presentation_executed.ipynb` et l’export autonome `reports/v2/PHISHARK2026_V2_JURY.html`. Ce sont des exports, pas des notebooks de travail supplémentaires. La V2 distingue son candidat URL autonome TF-IDF du CNN URL des fusions. Facebook et Google restent des faux positifs ; la validation scientifique globale demeure PARTIAL.

## Organisation historique V1 préservée

Le seul fichier de travail à utiliser est `notebooks/PhiShark2026_FINAL.ipynb`.

Il contient 225 cellules, dont 122 de code, en trois parties :

1. **Pipeline FULL CRISP-DM** : extraction, contrôle, partitions, quatre réseaux unimodaux, deux fusions, 22 combinaisons, calibration, test, inférence, diagnostics et benchmark.
2. **Analyse finale intégrée** : recalcul des métriques, cohortes, bootstrap par groupes, contribution des modalités, erreurs, figures et rapport d'analyse.
3. **Restitution** : rechargement des résultats déjà exécutés, tableaux, graphiques et démonstration enregistrée.

En `PRESENTATION`, les cellules de calcul FULL sont ignorées automatiquement. Tout exécuter affiche les résultats sans charger les réseaux. Les fonctions de lecture sont intégrées : aucun import de `src/` et aucun appel à un autre notebook.

En `FULL_EXPERIMENT`, le code du pipeline et de l'analyse s'exécute directement dans les cellules. La signature est celle de cette nouvelle version. Les anciens résultats ne sont pas rebaptisés ni réattribués à un nouveau code ; ce mode peut créer une nouvelle extraction et de nouveaux entraînements. Il n'est pas nécessaire pour consulter ou défendre l'expérience déjà terminée.

Les anciens notebooks restent des sauvegardes. Les données, checkpoints, figures et CSV sont naturellement des fichiers d'entrée/sortie du projet, pas des dépendances à un autre code de notebook.

Validation : présentation exécutée avec tous les imports de code projet et de modèles interdits ; analyse du notebook exécutée sur une copie des résultats, sans réseaux ; équivalence structurelle des 106 cellules de calcul d'origine vérifiée ; 12 tests légers réussis. Aucun FULL relancé lors de cette préparation.

Recharger le fichier depuis le disque, sélectionner `my_env`, redémarrer le noyau puis Tout exécuter. Éviter d'enregistrer une ancienne copie ouverte par-dessus la version unifiée.
