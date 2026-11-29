# Étude complémentaire CLIP / stacking

Cette extension conserve le pack audité dans son propre espace. Elle ne remplace ni les CNN/MLP V1/V2, ni leurs seuils. Le bundle livré est celui de P1 graine 0, avec manifeste et contrôle de parité. Les métriques et poids sont des résultats FULL, pas ceux du smoke.

## Démonstration hors ligne

Depuis ce dossier, utiliser un environnement Python 3.12 compatible avec `requirements_integration_freeze.txt`. L'environnement isolé existant du worktree voisin convient. Installer PyTorch/torchvision CPU depuis leur index officiel si nécessaire, puis `requirements_v2.txt`. `my_env` n'est pas modifié par ce livrable.

```powershell
python -m streamlit run app_offline_audited.py --server.address 127.0.0.1 --server.port 8503
```

Seuls les modèles locaux scellés sont chargés. URL et ZIP sont traités hors ligne. L'encodeur CLIP utilise les poids publics OpenCLIP ; copier/configurer les caches locaux du worktree pour éviter un téléchargement initial. Le garde-fou est affiché séparément des scores. Aucun verdict de sécurité n'est garanti. Les ensembles conformes restent une expérience du rapport, pas une politique exportée.

## Reproduction scientifique

Les sources de features et modèles correspondent aux empreintes du bundle. Les caches privés ne sont pas livrés. Une nouvelle exécution FULL requiert le corpus original et le contrat privé des identités/familles reconstruit par le pipeline principal. Définir `PHISHARK_IDENTITY_MAP`, `PHISHARK_V2_WORK` et `PHISHARK_V2_OUT` vers de nouveaux chemins avant `python scripts/v2/run_pack.py all`. Ne pas exécuter sans ce contrat : le regroupement enregistré dans cette étude ne serait plus reproduit. Un autre commit ou configuration demande un cache distinct. Le notebook principal contient également l'instantané complet des sources du pack.

Les résultats historiques des autres versions portent sur d'autres populations. Voir `../../reports/integration_binome/FINAL_SCIENTIFIC_SYNTHESIS.md` pour l'analyse et la comparaison appariée. Les résultats défavorables restent publiés.
