# Mémoire final en LaTeX — PhiShark2026

Le fichier principal est **`main.tex`**. Le dossier contient toutes les sources nécessaires à la mise en page : chapitres rédigés, annexes, bibliographie et figures. Les tables de résultats sont intégrées en texte LaTeX, sans capture d'écran ni calcul caché à l'ouverture.

## Structure et contenu

```text
main.tex              Document principal
preamble.tex          Typographie, tableaux, citations et mise en page
metadata.tex          Auteur, établissement, encadrement et année à renseigner
frontmatter/          Périmètre scientifique, résumés FR/EN et sigles
chapters/             Huit chapitres scientifiques
annexes.tex           Features, résultats complets, cas anonymisés et preuves
references.bib        Bibliographie BibTeX vérifiée
figures/              Neuf figures réellement issues des résultats
source_manifest.json  Origine des figures et structure du document
VALIDATION_LATEX.md   Compte rendu de compilation et de vérification
```

Les huit chapitres couvrent : introduction ; étude de l'existant ; compréhension des données ; préparation ; choix techniques ; expérimentations et analyse ; passage à l'échelle, généralisation et limites ; démonstration, conclusion et perspectives. Les fiches critiques des publications sont intégrées à l'état de l'art. Le sommaire, les listes de figures et de tableaux, les références et la numérotation sont produits par LaTeX.

Les métadonnées institutionnelles inconnues portent « À renseigner ». Aucun nom d'auteur, d'enseignante ou de jury n'est inventé. Modifier `metadata.tex` avant le dépôt académique. Le générateur conserve ce fichier lorsqu'il existe.

## Compilation dans Overleaf

1. Importer le contenu de ce dossier, avec ses sous-dossiers.
2. Définir `main.tex` comme document principal.
3. Sélectionner **XeLaTeX**, puis recompiler jusqu'à résolution des références.

BibTeX est pris en charge par la compilation automatique. Le document ne demande ni Python, ni dataset, ni réseau neuronal pour produire son PDF. L'archive locale `reports/PHISHARK2026_LATEX_SOURCE.zip`, si présente, contient ce dossier prêt à importer ; le dossier de sources demeure la version à conserver dans Git.

## Compilation locale

Avec Tectonic installé, depuis la racine du dépôt sous PowerShell :

```powershell
.\scripts\compile_latex_report.ps1
```

Le moteur portable téléchargé localement est reconnu s'il est présent dans les artefacts ignorés. Lors d'une première compilation, Tectonic peut télécharger des paquets typographiques ; ceux-ci ne sont pas des dépendances de l'entraînement. Le cache et les auxiliaires restent dans `artifacts/latex_build/`. Le script met à jour le PDF final uniquement après une compilation réussie.

Avec une installation TeX Live ou MiKTeX et latexmk, depuis ce dossier :

```text
latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex
```

La classe utilise `fontspec` : **pdfLaTeX n'est pas le moteur prévu**. Les polices TeX Gyre sont chargées par leurs fichiers OpenType standards, sans dépendre des polices propres à Windows. Les outils officiels sont décrits dans la [documentation de Tectonic](https://tectonic-typesetting.github.io/book/latest/getting-started/install.html).

## Données scientifiques et régénération

Les chiffres des modèles proviennent des artefacts vérifiés du run `77162f55317be0844ec3`. Ils restent inchangés : 28 configurations, 13 212 scans communs, U4 à 42 entrées et M2 à 132 entrées. Le complément `complement_validation.tex` présente les vérifications du 27 novembre : deux calendriers temporels candidats, sans nouvel entraînement, et 48 mesures locales pandas/Spark réussies sous Linux. Le blocage Spark initial reste documenté comme historique. La robustesse temporelle des réseaux et la scalabilité multi-nœuds restent non démontrées.

`python scripts/build_latex_report.py` régénère les chapitres depuis le Markdown scientifique et la revue critique. **Les modifications manuelles d'un chapitre généré seront remplacées par cette commande** : pour les conserver durablement, modifier d'abord les sources Markdown correspondantes ou arrêter d'utiliser la régénération et maintenir directement la version LaTeX. Une compilation seule ne réécrit pas les sources.

Les versions précédentes du rapport sont préservées localement dans `artifacts/latex_build/before_latex/`. Les datasets, checkpoints, partitions et notebooks ne sont jamais modifiés par la conversion ou la compilation.
