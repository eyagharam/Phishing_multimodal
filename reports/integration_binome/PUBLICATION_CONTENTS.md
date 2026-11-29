# Contenu du commit de résultats

Les résultats audités sont placés dans `resultats_a_renvoyer/v2_audite/`. Ce chemin distinct empêche leur chargement automatique par l’ancien adaptateur non corrigé de la branche de base. Le dossier FULL local original reste `resultats_a_renvoyer/v2/` dans le worktree d’exécution.

Le commit contient uniquement les résultats autorisés, le bundle contrôlé, son manifeste, un instantané des sources auditées et les rapports. Pour servir ce bundle, suivre `REPRODUCIBILITY.md` et reconstruire les sources exactes dans un dossier neuf. Aucun CNN historique ni code applicatif de la branche de base n’est remplacé silencieusement. Aucun corpus, HTML brut, screenshot, identifiant de scan ou log brut n’est inclus. La publication distante reste bloquée jusqu’à une autorisation spécifique.
