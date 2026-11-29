# Inventaire des 29 changements du binôme

Commit distant vérifié : `6c09074f95d607ba7bc5539ab08ef99d8c1220b6`. Comparaison main / correction-v2 HEAD / branche distante ; les modifications locales non committées sont sauvegardées séparément.

| Fichier | Modification | Objectif | Impact | Risque | Compatibilité |
|---|---|---|---|---|---|
| FEUILLE_DE_ROUTE.md | A | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| POUR_LE_BINOME.md | A | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| README.md | M | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| app.py | M | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| docs/DATA_AND_MODELS.md | M | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| pyproject.toml | M | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| reports/coherence_urls/resultats.csv | A | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| reports/coherence_urls/resume.csv | A | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| requirements.txt | M | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| requirements_live.txt | A | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| requirements_v2.txt | A | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| resources/sanity_urls.csv | A | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| resources/tranco_top10k.txt | A | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| resources/url_guard_lists.json | A | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| scripts/inventaire_format.py | A | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| scripts/sanity_check_urls.py | A | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| scripts/v2/make_synthetic.py | A | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| scripts/v2/run_pack.py | A | Orchestration, reprise et coûts | Branche isolée | HIGH — pas de contrat cache, images par 2000 et erreurs cachées | Contrat d’expérience, streaming et codes d’échec ajoutés |
| src/app_inference.py | M | AST compatible et politique hybride | Branche isolée | HIGH — règles prioritaires sur les scores CNN | Poids historiques préservés ; règles et modèle distingués |
| src/live_capture.py | A | Capture réseau et navigateur | Branche isolée | CRITICAL — contrôle initial limité aux navigations, requêtes secondaires et rebinding non isolés | Désactivée par défaut ; tests sur archives locales |
| src/url_guard.py | A | Politique de règles : reconnaissance de domaine et marque | Branche isolée | HIGH — domaine populaire compromis, contenus utilisateurs et règles adaptées aux cas connus | À garder séparé des modèles, jamais garantie de bénignité |
| src/v2/__init__.py | A | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| src/v2/features.py | A | Features explicites et extraction archives | Branche isolée | HIGH — proxys de source et valeurs manquantes | Ablation Tranco rendue indépendante ; familles historiques conservées |
| src/v2/inference.py | A | Nouveau bundle et attribution logistique | Branche isolée | HIGH — bundle chargé sans manifeste ; âge calculé avec maintenant | Ne pas servir le bundle avant validation de provenance et parité |
| src/v2/modeling.py | A | Nouveaux modèles, stacking et protocoles | Branche isolée | CRITICAL — vocabulaire OOF, sélection TECH globale et calibration réutilisée | Corrigés dans le worktree ; empilement et conformal restent à évaluer |
| src/v2/vision.py | A | CLIP ViT-B/32 gelé et prompts de marques | Branche isolée | HIGH — ressources et scores de marque non calibrés | Poids publics effectivement chargés ; tête image à entraîner |
| tests/test_interface.py | M | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| tests/test_url_guard.py | A | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
| tests/test_v2_pack.py | A | Documentation, ressources ou tests du pack | Branche isolée | MEDIUM — vérifier portée et cohérence | Pas de fusion automatique avec les artefacts locaux |
