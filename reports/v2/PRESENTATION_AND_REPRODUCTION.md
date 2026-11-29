# Exécuter, présenter et reproduire la V2

Le notebook principal est `notebooks/PhiShark2026_FINAL.ipynb`. Il conserve les 106 cellules de calcul V1 et embarque le code complet des programmes V2. Les anciens checkpoints gardent leur provenance originale.

## Pour consulter les résultats

Choisir le noyau `my_env`, laisser `MODE='PRESENTATION'`, enregistrer et faire **Tout exécuter**. Ce mode lit les résultats publiés sans entraîner ni importer les réseaux. Il affiche les deux versions, les tests externes, les erreurs connues et les figures V2. Il ne faut pas relancer un FULL pour retrouver les résultats.

La copie réellement exécutée est `artifacts/finalization/presentation_executed.ipynb`. Elle est un export pour le jury, pas un second notebook de travail. Le HTML autonome est `reports/v2/PHISHARK2026_V2_JURY.html` : tableaux et images intégrés, sans script externe nécessaire à leur lecture. Les liens bibliographiques restent consultables en ligne si on les ouvre.

## Pour reprendre l'expérience locale

Installer `requirements_full.txt`, garder Python 3.12 et les versions exactes du manifeste d'environnement. Mettre `MODE='FULL_EXPERIMENT'`, `EXPERIMENT_VERSION='V2'` et `V2_ACTION='RESUME'`, enregistrer puis redémarrer le noyau avant **Tout exécuter**. Les étapes locales terminées sont conservées. Une reprise d'évaluation déjà ouverte n'effectue aucune nouvelle sélection ; si une étape a échoué après le gel, examiner ses preuves avant de la reprendre.

## Pour reproduire une nouvelle expérience

Utiliser `V2_ACTION='NEW_EXPERIMENT'` uniquement si un réentraînement est voulu. Le notebook matérialise ses programmes embarqués ; un fichier local différent provoque une erreur explicite, pour éviter un mélange silencieux de versions. Les étapes sont lancées dans des processus Python séparés pour libérer leur mémoire. Les calculs restent sur CPU si aucun GPU n'est disponible.

Cette reproduction comparative nécessite les éléments privés attestés : corpus original `data/raw`, cache canonique V1, partition V1 `77162f55317be0844ec3`, résultats V1, preuves vérifiées de familles dans `data/splits/v2_identity_evidence`, et les caches externes ou leur téléchargement documenté. Un clone public seul ne contient pas ces données ; il permet la restitution et l'inférence avec les modèles livrés. Le mode V1 reste disponible pour reconstruire son extraction historique. La V2 ne prétend pas recréer les preuves de quasi-doublons à partir d'une simple liste d'URL.

Les sources externes sont UCI PhiUSIIL et un échantillon PhreshPhish documenté. Les labels ne sont pas revérifiés en ligne. Une nouvelle expérience conserve les lots déjà consommés comme diagnostics : il faut un nouveau lot jamais consulté pour une autre confirmation scientifique. Les scripts ne créent ni whitelist ni captures artificielles.

## Pour tester l'interface

Activer `my_env`, puis lancer `python -m streamlit run app.py --server.port 8502`. La sélection permet V1/V2 et une comparaison sur la même entrée. Une URL seule utilise la baseline retenue en V2 ; une capture ZIP utilise les quatre encodeurs neuronaux V2 et leurs fusions. Le prototype n'effectue aucune visite du site saisi.

Les objectifs FPR≤5 % et rappel≥90 % restent NON_ATTAINED conjointement. Facebook et Google restent des faux positifs connus. La parité logiciel/expérience ne transforme pas ces prédictions en verdict de sécurité. La validation multimodale externe, les répétitions profondes et le cluster distribué restent ouverts.
