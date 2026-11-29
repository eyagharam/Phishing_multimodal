# RQ2 : période future et source nouvelle

Actualisé en UTC : 2026-11-29T10:13:54.343550+00:00. Résultats FULL contrôlés : **PASS** ; validation scientifique : **PARTIAL**.

Apprentissage avant le 1er août 2026, test sur nouveaux groupes d’août, Tranco de novembre exclu. La source bénigne change aussi : diagnostic temporel exécuté ne signifie pas généralisation satisfaisante ni causalité du temps. 

| model | n | AP | ROC_AUC | threshold | precision | recall | FPR | FNR | TP | FP | FN | TN |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| URL | 5538 | 0.585957 | 0.693171 | 0.371378 | 0.329873 | 0.711886 | 0.591198 | 0.288114 | 1144 | 2324 | 463 | 1607 |
| HTML | 5538 | 0.848794 | 0.890782 | 0.475197 | 0.534336 | 0.861854 | 0.307047 | 0.138146 | 1385 | 1207 | 222 | 2724 |
| TEXT | 5538 | 0.882622 | 0.940158 | 0.436152 | 0.663344 | 0.911014 | 0.189010 | 0.088986 | 1464 | 743 | 143 | 3188 |
| TECH | 5538 | 0.635561 | 0.796409 | 0.502025 | 0.361806 | 0.972620 | 0.701348 | 0.027380 | 1563 | 2757 | 44 | 1174 |
| IMAGE | 5538 | 0.605670 | 0.782831 | 0.212947 | 0.381433 | 0.917859 | 0.608497 | 0.082141 | 1475 | 2392 | 132 | 1539 |
| FUSION_STACK | 5538 | 0.838240 | 0.926781 | 0.561505 | 0.480085 | 0.982576 | 0.435004 | 0.017424 | 1579 | 1710 | 28 | 2221 |
| FUSION_STACK_NOTEXT | 5538 | 0.815370 | 0.901120 | 0.511886 | 0.400102 | 0.978220 | 0.599593 | 0.021780 | 1572 | 2357 | 35 | 1574 |
| FUSION_MEAN | 5538 | 0.863909 | 0.930262 | 0.442441 | 0.506350 | 0.967642 | 0.385653 | 0.032358 | 1555 | 1516 | 52 | 2415 |
| FUSION_EARLY | 5538 | 0.947918 | 0.968846 | 0.724107 | 0.637251 | 0.975109 | 0.226914 | 0.024891 | 1567 | 892 | 40 | 3039 |


[Synthèse et interprétation conditionnelle](../integration_binome/FINAL_SCIENTIFIC_SYNTHESIS.md).
