# Démonstration technique — deux minutes incluses dans les quinze minutes

Les deux ZIP sont des captures réelles conservées dans `artifacts/v3/demo/benign.zip` et `artifacts/v3/demo/phishing.zip`. Leurs empreintes et la parité des 28 sorties sont vérifiées. Ils sont choisis pour illustrer un résultat connu, pas pour constituer une évaluation indépendante. Ils restent privés et ne sont pas poussés dans Git.

Avant l’oral : lancer `LANCER_INTERFACE.ps1` dans my_env, ouvrir http://127.0.0.1:8502, sélectionner V2, activer les combinaisons et précharger les modèles. Garder le HTML autonome ouvert comme secours. Ne lancer aucun entraînement et ne visiter aucune URL.

| Temps | Action | Message à dire |
|---|---|---|
| 0–20 s | Montrer la version et les modalités | Les modèles et seuils sont figés ; l’analyse reste locale. |
| 20–65 s | Charger benign.zip et analyser | Les quatre branches produisent des scores ; M1 moyenne et M2 utilise les embeddings. Montrer score, seuil et label historique distinct de la prédiction. |
| 65–95 s | Charger phishing.zip et afficher les combinaisons | Il s’agit des mêmes encodeurs, avec des paires et triplets différents ; ces exemples ne prouvent pas la généralisation. |
| 95–120 s | Montrer le cas Facebook et la limite | Facebook reste un faux positif. La conformité du logiciel ne garantit pas la justesse du modèle ; l’URL seule n’est pas un verdict de sécurité. |

Secours : si la navigation ralentit, montrer les tableaux du HTML autonome et les résultats de `demo_verified_results.json`. Dire explicitement qu’il s’agit de résultats enregistrés, sans simuler un calcul en direct. La durée réelle de navigation dépend de l’orateur et de la machine ; répéter une fois avec un chronomètre avant la soutenance.
