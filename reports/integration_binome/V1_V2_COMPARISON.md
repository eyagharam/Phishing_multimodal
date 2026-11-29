# Comparaison des versions : populations à respecter

| Version | Nature | Population | État |
|---|---|---|---|
| V1 77162f55317be0844ec3 | Quatre réseaux et fusions | 13 212 scans communs historiques | Conservée, benchmark diagnostique |
| Correction-v2 locale | Quatre encodeurs neufs, 28 configurations | 13 208 scans communs ; tests URL externes séparés | Conservée et non remplacée |
| V3 URL locale | Six variantes légères | 10 533 nouvelles URL réservées, désormais consommées | Résultat défavorable publié |
| Pack binôme | HGB, TF-IDF, CLIP gelé, stacking | Nouveaux splits P1/P2/P3 | Exécution isolée en cours |

Aucune comparaison directe de scores sur des populations différentes. Les 98/100 de la batterie de règles ne sont ni une AP externe ni une amélioration du CNN. Une comparaison appariée exige des scans réellement hors entraînement dans les deux versions, avec labels et disponibilité concordants.

## Faisabilité de la cohorte appariée, sans score de modèle

```json
{
  "status": "PASS_COMPOSITION",
  "local_test_role": "test_historical_diagnostic",
  "paired_before_stronger_family_purge": 11402,
  "strict_paired_rows_before_availability": 2015,
  "phishing": 1107,
  "groups": 789,
  "no_model_scored": true
}
```

Les groupes plus larges du pack sont exclus s’ils touchent un rôle local autre que test_historical_diagnostic. Le contrôle des disponibilités réduit encore cette population. Aucune comparaison numérique entre versions n’est annoncée avant le FULL et son contrôle.
