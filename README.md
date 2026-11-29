# PhiShark2026 — détection multimodale du phishing

L’état des livrables et leurs limites sont dans [le bilan final](reports/final/FINAL_PROJECT_STATUS.md). Le [guide de révision](presentation/GUIDE_REVISION_COMPLET.md) et les [60 questions du jury](presentation/QUESTIONS_JURY_COMPLETES.md) accompagnent le mémoire et le PowerPoint.

Sous Windows : `powershell -File scripts/launch_final_app.ps1 -Python CHEMIN/python.exe` (localhost, port 8504). Les onglets présentent URL, ZIP multimodal, exemples, résultats scientifiques et architecture. Les versions V1/V2/V3 restent identifiées. Le pack CLIP/stacking devient disponible après contrôle FULL et utilise son Python isolé via `PHISHARK_COMPANION_PYTHON` ou l’environnement voisin détecté. Aucune visite de l’URL saisie ; le garde-fou reste informatif et ne remplace pas la classe du modèle. Voir [la démonstration de deux minutes](presentation/DEMONSTRATION_FINALE.md).

Projet académique CRISP-DM : URL, HTML, screenshot et caractéristiques techniques ; quatre modèles unimodaux, deux fusions principales et 22 combinaisons sur encodeurs gelés.

Le notebook scientifique complet est **[PhiShark2026_FINAL.ipynb](notebooks/PhiShark2026_FINAL.ipynb)**. C'est l'unique notebook actif ; il réunit la V1 conservée et le code complet de la correction V2 réellement exécutée. L'interface permet la comparaison des deux versions avec leurs poids et seuils propres.

**État V2 — 28 novembre 2026 :** quatre encodeurs réentraînés, 28 configurations principales et une moyenne pondérée évaluées. La baseline URL TF-IDF/logistique est retenue sur trois validations. Les tests URL externes donnent AP 0,8931 / 0,9506 (UCI / PhreshPhish), FPR 3,15 % / 5,33 % et rappel 66,16 % / 73,57 %. Les objectifs conjoints ne sont pas atteints. Facebook et Google restent des faux positifs connus. La validation scientifique globale reste **PARTIAL**, notamment pour les captures multimodales externes. Voir [la synthèse V2](reports/v2/SCIENTIFIC_V2_SYNTHESIS.md).

## Démarrage

Python **3.12**, dans un environnement isolé, depuis la racine du dépôt :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Ouvrir **http://127.0.0.1:8502**. Le lanceur `LANCER_INTERFACE.ps1` utilise le Python de l'environnement actif. Sur Linux/macOS, activer `.venv/bin/activate`.

- **Analyse complète d'un site** (nouvel onglet) : capture live dans un navigateur isolé (pas de téléchargement ni d'envoi de formulaire, adresses privées refusées), puis pack FULL (HGB, CLIP gelé, stacking) dans son processus vérifié. Décision finale selon une politique annoncée : règle de domaine (Tranco / domaine officiel / marque usurpée), sinon classe du stacking. Affiche indices, marque reconnue par CLIP, contributions et carte d'occlusion de la capture. Installation : `python -m pip install -r requirements_live.txt`, `python -m playwright install chromium`, `python scripts/prepare_companion_cache.py`.
- **URL seule** : CNN historique en V1, candidat TF-IDF/logistique sélectionné en V2 ; aucune visite du site.
- **Capture ZIP** : branches disponibles, fusions M1/M2 et, en option, 22 combinaisons.
- **Résultats** : tableaux vérifiés des expériences historiques.
- **Exemples locaux** : disponibles si le corpus et les artefacts privés sont installés ; facultatifs pour les autres fonctions.

Les scores sont des sorties du prototype, pas une garantie de sécurité ni une probabilité de risque externe validée.

**Limite importante de l’URL seule :** U1 produit 41,14 % de faux positifs sur les URLs annotées bénignes du test commun. Le cas Facebook est reproduit et analysé dans le [diagnostic du CNN URL](reports/URL_FALSE_POSITIVE_DIAGNOSIS.md). La conformité de l’inférence ne valide pas son usage comme détecteur de sécurité sur des sites nouveaux.

## Notebook et reproduction

Ouvrir le notebook, sélectionner le noyau Python 3.12, puis **Tout exécuter**. Le mode par défaut `PRESENTATION` lit les preuves publiées, sans données originales, sans charger les réseaux et sans entraînement. Dans VS Code, le chemin réel du fichier est détecté ; avec un autre client, renseigner `NOTEBOOK_PATH` ou `PHISHARK_NOTEBOOK_FILE` comme expliqué dans le [guide de reproduction](docs/DATA_AND_MODELS.md).

Pour le **FULL V2**, installer `requirements_full.txt` et suivre [le guide V2](reports/v2/PRESENTATION_AND_REPRODUCTION.md). `EXPERIMENT_VERSION='V2'`, `V2_ACTION='RESUME'` reprend l'expérience locale ; `NEW_EXPERIMENT` crée de nouveaux artefacts et réentraîne. La comparaison V1/V2 exige aussi les caches, partitions V1 et preuves de familles attestés. Ils restent privés : un clone seul permet la présentation et l'inférence, pas une reproduction complète de l'audit. Les programmes V2 sont entièrement embarqués dans le notebook et s'exécutent dans des processus séparés pour libérer la RAM entre étapes.

## Organisation

```text
notebooks/                 Un seul notebook scientifique autonome
src/app_inference.py       Adaptateur d'inférence vérifié pour l'interface
app.py                     Interface Streamlit locale
models/                    Poids, prétraitements et seuils gelés + manifeste
artifacts/published/       Résultats agrégés vérifiés et démonstration anonymisée
artifacts/provenance/      Source exacte ayant produit les poids existants
artifacts/interface/       Empreintes des définitions d'inférence
artifacts/verification/    Preuves compactes de vérification
data/                      Corpus, caches et partitions locaux, hors Git
docs/                      Reproduction, sujet et nettoyage
reports/                   Rapport final, analyses et figures
presentation/              Soutenance, script oral et questions du jury
scripts/                   Publication, contrôle et restitution des résultats
tests/                     Invariants scientifiques et tests de l'interface
```

Les anciennes générations sont archivées localement dans `.local_archive/`, exclu de Git. Les données originales, environnements, caches, partitions et sorties privées ne sont pas publiés. Les modèles compacts et les résultats agrégés nécessaires à la démonstration sont inclus. Voir [données et provenance](docs/DATA_AND_MODELS.md).

## Validation

```powershell
python -m pip install -r requirements_dev.txt
python -m pytest -q
python scripts/check_repository.py
python scripts/verify_presentation.py
```

Le test de parité sur une capture réelle est facultatif et ignoré si le corpus privé est absent. Le vérificateur de présentation écrit sa copie exécutée dans les artefacts locaux ; le notebook livré conserve des sorties vides pour des différences Git lisibles. Les versions de l'environnement validé sont enregistrées dans `requirements_validated.txt` ; scikit-learn est fixé pour les têtes sérialisées.

## Résultats et limites

Les 28 configurations sont comparées sur **13 212 scans communs**, soit 98,31 % du test complet de 13 439 scans. Les comparaisons internes sont exploratoires : aucun gagnant final indépendant n'est sélectionné sur ce test déjà examiné. Les 22 combinaisons représentent 11 sous-ensembles × deux méthodes, et non 22 nouveaux CNN.

La validation temporelle RQ2 reste non démontrée. L’audit complémentaire reproduit le blocage initial et identifie deux calendriers candidats avec les deux classes dans chaque rôle. Ils se chevauchent et ne sont pas deux réplications indépendantes. Aucun nouveau modèle temporel n’est validé ; quasi-doublons, dates et nouveaux apprentissages historiques restent à contrôler. Une nouvelle comparaison locale Linux pandas/Spark a réussi : 48 mesures, 24 par moteur, avec relecture et égalité exacte. Le démarrage JVM est séparé. La comparaison distribuée multi-nœuds reste à réaliser. La généralisation externe demande un nouveau lot indépendant.

- [Rapport final actualisé — PDF](reports/PHISHARK2026_RAPPORT_FINAL.pdf) · [Source Markdown de l’étude initiale](reports/PHISHARK2026_RAPPORT_FINAL.md)
- [Sources LaTeX du mémoire](reports/latex/main.tex) · [Compilation et personnalisation](reports/latex/README.md)
- [Cadrage scientifique](reports/scientific/01_REVUE_CRITIQUE_LITTERATURE.md) · [Hypothèses et preuves](reports/scientific/02_HYPOTHESES_ET_PREUVES.md) · [Vérification scientifique](reports/VERIFICATION_SCIENTIFIQUE.md)
- [Argumentaire de soutenance](presentation/ARGUMENTAIRE_SOUTENANCE.md) · [Bibliographie](reports/BIBLIOGRAPHIE.bib) · [Tables et figures sources](reports/FIGURES_ET_RESULTATS/)
- [Soutenance](presentation/PHISHARK2026_SOUTENANCE.pptx)
- [Script oral](presentation/SCRIPT_ORAL.md) · [Questions du jury](presentation/QUESTIONS_JURY.md)
- [Vérifications de préparation de la soutenance](reports/SOUTENANCE_READINESS.md)
- [Guide de test de l'interface](reports/TESTER_INTERFACE.md)
- [Bilan du nettoyage](docs/CLEANUP_REPORT.md)


## Pack v2.1 : réduction du biais de source

Le pack FULL a montré un biais de source fort (P3). [extensions/binome_v2/scripts/v2/run_v21.py](extensions/binome_v2/scripts/v2/run_v21.py) réentraîne à partir des caches FULL trois variants — BASE, REWEIGHT (poids égaux par classe et source), DEBIAS_REWEIGHT (retrait des caractéristiques qui identifient la source au sein d'une classe, sonde NMI sur le train de chaque protocole) — et exporte un TEXT à vocabulaire public (termes présents dans ≥ 50 familles) et des quantiles conformes par classe. Règle de service fixée avant mesure sur la validation P1. Instructions : [extensions/binome_v2/POUR_LE_BINOME_V21.md](extensions/binome_v2/POUR_LE_BINOME_V21.md).

## Pack complémentaire CLIP et stacking audité

L’[extension du binôme](extensions/binome_v2/README.md) conserve séparément CLIP gelé, les têtes classiques et le stacking. Elle ne remplace pas les CNN/MLP V1/V2. Le [rapport de cette étude](reports/integration_binome/FINAL_SCIENTIFIC_SYNTHESIS.md) précise les cohortes, les corrections, la comparaison appariée et les limites.

Le notebook unique contient les sources complètes et une cellule facultative de reproduction coûteuse (`RUN_COMPANION_FULL`). Sa restitution habituelle recharge les mesures sauvegardées. Les résultats du pack et ceux des réseaux ont leurs propres splits, seuils et provenances. La validation scientifique reste partielle ; aucun domaine connu n’est déclaré sûr par le seul score d’un modèle ou une liste de popularité.
