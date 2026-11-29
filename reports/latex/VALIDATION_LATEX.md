# Validation de l'édition LaTeX — 28 novembre 2026

## Livrable

Le mémoire est compilé depuis `main.tex` avec Tectonic/XeTeX et BibTeX. Le PDF final est `reports/PHISHARK2026_RAPPORT_FINAL.pdf` : **95 pages**, huit chapitres, 57 tableaux, 17 figures et 18 références bibliographiques. Le sommaire, les listes et la numérotation sont générés automatiquement par LaTeX. Les fiches critiques de l'étude de l'existant sont incluses dans le document. L'annexe V2, lorsqu'elle est présente, distingue les nouvelles expériences de la V1.

## Contrôles exécutés

| Contrôle | Résultat |
|---|---|
| Compilation native LaTeX | PASS — PDF produit par Tectonic, références BibTeX résolues |
| Références et caractères | PASS — pas de citation indéfinie ni de caractère manquant signalé par TeX |
| Valeurs scientifiques | PASS — les sept métriques et les matrices/seuils des 28 configurations concordent avec les CSV, à la précision d'affichage de six décimales |
| Illustrations | PASS — 17 empreintes identiques aux figures sources |
| Préservation | PASS — 89 empreintes V1 vérifiées ; le notebook V1 est archivé si le principal a reçu l'extension V2 ; Markdown et bibliographie scientifiques sources préservés |
| Mise en page | PASS — aucune boîte débordante ; toutes les pages rendues et contrôlées par planches, avec inspection détaillée des pages de graphiques et d'annexes |
| Limites scientifiques | Conservées — test historique diagnostique ; validation multimodale externe ouverte ; RQ2 partielle ; Spark local mesuré, cluster non testé |

Des avertissements LaTeX `Underfull` d'espacement subsistent dans quelques paragraphes ou cellules ; ils ne correspondent pas à un débordement ou à une perte de contenu. Les informations de couverture fournies par les auteurs sont reprises dans `metadata.tex` ; la date est facultative.

## Provenance et reproduction

Les résultats du run `77162f55317be0844ec3` sont conservés. Les formules explicitent imputation/standardisation, perte sur logits, M1, M2 et métriques. L'annexe V2 reprend les nouveaux entraînements et évaluations réellement exécutés séparément ; cette compilation ne réalise aucun fitting ni réglage de seuil.

Le PDF précédent est sauvegardé dans `artifacts/latex_build/before_latex/`. Les sources LaTeX sont autonomes pour la compilation ; les PDF bibliographiques, caches et journaux restent locaux. L'archive `reports/PHISHARK2026_LATEX_SOURCE.zip` facilite l'import dans Overleaf avec XeLaTeX ; le dossier `reports/latex/` est la source à versionner.

La vérification ne remplace pas une nouvelle évaluation indépendante. Les objets scientifiques V1 sont préservés ; les nouvelles partitions et poids V2 sont versionnés séparément. Le notebook principal intègre leur restitution avec une sauvegarde exacte de sa version V1.
