# Interface, inférence et démonstration

Actualisé en UTC : 2026-11-29T10:13:54.343550+00:00. Résultats FULL contrôlés : **PASS** ; validation scientifique : **PARTIAL**.

Application commune : `app.py`. V1/V2/V3 gardent leurs contrats ; le pack est disponible après contrôle FULL via `CompanionInferenceEngine` et un processus isolé. Le score appris reste visible, la règle est informative, les contributions sont celles du logit du stacking. Les ensembles conformes ne sont pas prétendus exportés. Aucune navigation de l’URL saisie, aucune capture live. Archives locales seulement pour le phishing.

Lancement Windows : `powershell -File scripts/launch_final_app.ps1 -Python CHEMIN/python.exe`. Port par défaut 8504, adresse 127.0.0.1. Configurer `PHISHARK_COMPANION_PYTHON` sur une autre machine. Tests : `tests/test_interface.py`, `tests/test_companion_bridge.py`, contrôles de parité du pack. [Guide de démonstration](../../presentation/DEMONSTRATION_FINALE.md).
