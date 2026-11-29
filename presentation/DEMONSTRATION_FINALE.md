# Démonstration hors ligne : deux minutes

Avant l’oral, lancer l’application avec `scripts/launch_final_app.ps1` et le Python contenant Streamlit. Ne lancer aucun entraînement. Le pack CLIP utilise son environnement séparé ; configurer `PHISHARK_COMPANION_PYTHON` si nécessaire. Garder le PDF, le PowerPoint et le HTML sur le disque local.

**0:00–0:20.** Afficher la version V2, rappeler quatre modalités et seuils gelés. Choisir les archives déjà préparées dans `artifacts/v3/demo/`. Ce sont des exemples de démonstration connus, pas un nouveau benchmark.

**0:20–1:05.** Importer la capture bénigne puis la capture phishing. Montrer présence des modalités, scores unimodaux, M1/M2 et classe expérimentale. Un désaccord entre branches est une information utile. Les 22 combinaisons sont facultatives pour tenir le temps.

**1:05–1:30.** Si le pack FULL est validé et que la durée réellement mesurée tient dans le budget, choisir « Binôme · FULL CLIP et stacking » et montrer le stacking de la même capture. Le pont commun démarre un processus par requête et recharge CLIP ; il ne faut pas annoncer une latence chaude. Les poids, représentations et seuils sont ceux de cette version, pas un mélange avec les CNN. Ne pas comparer deux AP de populations différentes à partir de ces deux exemples.

**1:30–2:00.** Afficher le cas connu Facebook : l’erreur reste visible. Expliquer que les règles ne remplacent pas le modèle et qu’une prochaine validation exige de nouvelles données indépendantes. Ne pas ajuster le seuil pendant la démonstration.

Si le chargement CLIP dépasse le budget, utiliser les résultats de démonstration enregistrés et annoncer clairement qu’il s’agit d’une restitution. Ne pas cliquer plusieurs fois ni relancer le FULL. Le HTML et le PDF de présentation sont les secours ; aucun accès à un site potentiellement malveillant n’est nécessaire.
