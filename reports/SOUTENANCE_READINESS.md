# État réel des livrables de soutenance

Le projet est un prototype académique. La validation scientifique reste **PARTIAL** : captures multimodales externes et répétitions profondes indépendantes restent à réaliser. Les faux positifs connus, notamment Facebook, ne sont pas masqués par un nouveau seuil.

| Livrable | État vérifié |
|---|---|
| Notebook unique | 311 cellules, dont 167 de code ; restitution en noyau propre : PASS |
| Mémoire LaTeX | 95 pages, 57 tableaux, 17 figures, 18 références ; validation : PASS |
| Présentation | 12 diapositives, 3 graphiques natifs ; budget 14 minutes dont 2 de démonstration, 1 minute de marge |
| Pack du binôme | FULL PASS ; étape terminée si PASS |
| Finalisation du pack | PASS_AUTOMATED_DELIVERY ; étape automated_delivery_completed |
| Publication distante | Aucun push automatique : refus de validation automatique ; commit local dédié à préparer puis confirmation précise requise |

Le rapport est `reports/PHISHARK2026_RAPPORT_FINAL.pdf`, ses sources sont `reports/latex/` et l’archive Overleaf est `reports/PHISHARK2026_LATEX_SOURCE.zip` (XeLaTeX). Le notebook est `notebooks/PhiShark2026_FINAL.ipynb`. Le PowerPoint est `presentation/PHISHARK2026_SOUTENANCE.pptx` et le texte oral est `presentation/SCRIPT_ORAL.md`.

Le PDF et la présentation ne doivent inclure les résultats FULL du binôme qu’après leurs contrôles. La variante CLIP/stacking reste séparée des CNN/MLP et ses propres populations sont indiquées. L’interface hors ligne complémentaire est disponible dans le worktree voisin ; sa copie finale sous `extensions/binome_v2/` est préparée après les contrôles FULL.

## Contrôles logiciels de la finalisation

- primary_tests : 34 réussites, 0 ignorés, 0 échecs.
- partner_tests : 43 réussites, 1 ignorés, 0 échecs.

Les comptes sont ceux des fichiers de preuves, pas une affirmation que toute expérience scientifique est validée. Les diapositives ou pages régénérées après ajout du pack demandent une nouvelle inspection visuelle ; le débit oral exige une répétition humaine. Aucun entraînement ni visite de site suspect n’est nécessaire pendant l’oral.
