# Audit des données et des partitions V2

67 502 scans bruts, 67 501 admissibles ; cache canonique inchangé et signé. La source est parfaitement associée au label dans ce corpus (V de Cramér = 1). Aucun label n’est corrigé automatiquement. Les champs de cohérence CSV/archives et la quarantaine sont ceux de l’extraction V1 attestée ; les nouvelles expériences réutilisent ces données réelles.

## Familles et corrections du protocole

La tentative préliminaire est exclue des résultats finaux : 376 paires vérifiées traversaient ses rôles. Le protocole actif unit 1653 paires multimodales proches et ferme les collisions après encodage. Les groupes de l’ancien test restent hors apprentissage et sélection. La nouvelle population diagnostique peut être plus grande, donc les comparaisons V1/V2 sont restreintes aux mêmes scans de l’ancien test.

| split | 0 | 1 |
| --- | --- | --- |
| calibration | 1722 | 1543 |
| test_historical_diagnostic | 8136 | 14164 |
| train_encoder | 16446 | 10675 |
| train_fusion | 4425 | 4367 |
| validation | 3386 | 2637 |

Les quasi-doublons non vérifiés ne sont pas considérés automatiquement comme erreurs de labels. La file privée de revue contient les paires, leurs classes et la priorité ; les tableaux publiés restent agrégés. L’archive retrouvée contient 4 712 candidats et 154 paires à labels différents ; ces effectifs ne doivent pas être confondus avec le sous-ensemble de 201 cité dans un état d’audit antérieur.
