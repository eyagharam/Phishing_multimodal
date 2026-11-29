# Résultats PhiShark2026 v2 (agrégés)

## P1_groupe (test_commun)

| model | AP | ROC_AUC | F1 | recall | FPR | mean_score | coverage | n | AP_std | F1_std |
|---|---|---|---|---|---|---|---|---|---|---|
| FUSION_STACK | 0.9976 | 0.9965 | 0.9756 | 0.9730 | 0.0255 | 0.4828 | 1.0000 | 12183.3333 | 0.0009 | 0.0096 |
| FUSION_STACK_POP | 0.9976 | 0.9965 | 0.9753 | 0.9760 | 0.0273 | 0.4824 | 1.0000 | 12183.3333 | 0.0009 | 0.0073 |
| FUSION_EARLY | 0.9973 | 0.9962 | 0.9759 | 0.9746 | 0.0313 | 0.4682 | 1.0000 | 12183.3333 | 0.0008 | 0.0073 |
| FUSION_STACK_NOTEXT | 0.9961 | 0.9949 | 0.9689 | 0.9689 | 0.0346 | 0.4895 | 1.0000 | 12183.3333 | 0.0011 | 0.0040 |
| FUSION_MEAN | 0.9959 | 0.9946 | 0.9626 | 0.9551 | 0.0306 | 0.4484 | 1.0000 | 12183.3333 | 0.0003 | 0.0058 |
| TECH | 0.9923 | 0.9897 | 0.9513 | 0.9560 | 0.0531 | 0.4632 | 1.0000 | 12183.3333 | 0.0022 | 0.0111 |
| TEXT | 0.9726 | 0.9685 | 0.9021 | 0.8990 | 0.0701 | 0.4392 | 1.0000 | 12183.3333 | 0.0081 | 0.0023 |
| URL+POP | 0.9538 | 0.9474 | 0.8726 | 0.8249 | 0.0712 | 0.4612 | 1.0000 | 12183.3333 | 0.0137 | 0.0106 |
| URL | 0.9505 | 0.9432 | 0.8688 | 0.8308 | 0.0853 | 0.4590 | 1.0000 | 12183.3333 | 0.0149 | 0.0129 |
| HTML | 0.9448 | 0.9387 | 0.8507 | 0.8290 | 0.0981 | 0.4289 | 1.0000 | 12183.3333 | 0.0214 | 0.0136 |
| IMAGE | 0.8352 | 0.8405 | 0.6978 | 0.8477 | 0.4453 | 0.4518 | 1.0000 | 12183.3333 | 0.0620 | 0.1199 |

## P2_temporel (test_commun)

| model | AP | ROC_AUC | F1 | recall | FPR | mean_score | coverage | n |
|---|---|---|---|---|---|---|---|---|
| FUSION_EARLY | 0.9479 | 0.9688 | 0.7708 | 0.9751 | 0.2269 | 0.4991 | 1.0000 | 5538.0000 |
| TEXT | 0.8826 | 0.9402 | 0.7677 | 0.9110 | 0.1890 | 0.3944 | 1.0000 | 5538.0000 |
| FUSION_MEAN | 0.8639 | 0.9303 | 0.6648 | 0.9676 | 0.3857 | 0.5199 | 1.0000 | 5538.0000 |
| HTML | 0.8488 | 0.8908 | 0.6597 | 0.8619 | 0.3070 | 0.4543 | 1.0000 | 5538.0000 |
| FUSION_STACK | 0.8382 | 0.9268 | 0.6450 | 0.9826 | 0.4350 | 0.6242 | 1.0000 | 5538.0000 |
| FUSION_STACK_NOTEXT | 0.8154 | 0.9011 | 0.5679 | 0.9782 | 0.5996 | 0.7129 | 1.0000 | 5538.0000 |
| TECH | 0.6356 | 0.7964 | 0.5274 | 0.9726 | 0.7013 | 0.7584 | 1.0000 | 5538.0000 |
| IMAGE | 0.6057 | 0.7828 | 0.5389 | 0.9179 | 0.6085 | 0.4832 | 1.0000 | 5538.0000 |
| URL | 0.5860 | 0.6932 | 0.4508 | 0.7119 | 0.5912 | 0.5092 | 1.0000 | 5538.0000 |

## P3_sans_benign_combined (test_disponible)

| model | AP | ROC_AUC | F1 | recall | FPR | mean_score | coverage | n |
|---|---|---|---|---|---|---|---|---|
| FUSION_EARLY | nan | nan | 0.0000 | nan | 1.0000 | 0.9998 | 1.0000 | 18752.0000 |
| FUSION_MEAN | nan | nan | 0.0000 | nan | 0.9802 | 0.6684 | 1.0000 | 18752.0000 |
| FUSION_STACK | nan | nan | 0.0000 | nan | 0.9955 | 0.9780 | 1.0000 | 18752.0000 |
| FUSION_STACK_NOTEXT | nan | nan | 0.0000 | nan | 0.9996 | 0.9937 | 1.0000 | 18752.0000 |
| FUSION_STACK_POP | nan | nan | 0.0000 | nan | 0.9956 | 0.9770 | 1.0000 | 18752.0000 |
| HTML | nan | nan | 0.0000 | nan | 0.7361 | 0.5243 | 0.9784 | 18347.0000 |
| IMAGE | nan | nan | 0.0000 | nan | 0.4943 | 0.4874 | 1.0000 | 18752.0000 |
| TECH | nan | nan | 0.0000 | nan | 1.0000 | 0.9999 | 1.0000 | 18752.0000 |
| TEXT | nan | nan | 0.0000 | nan | 0.6700 | 0.4296 | 0.9784 | 18347.0000 |
| URL | nan | nan | 0.0000 | nan | 0.9225 | 0.8854 | 1.0000 | 18752.0000 |
| URL+POP | nan | nan | 0.0000 | nan | 0.8847 | 0.8671 | 1.0000 | 18752.0000 |

## P3_sans_benign_domains_6616 (test_disponible)

| model | AP | ROC_AUC | F1 | recall | FPR | mean_score | coverage | n |
|---|---|---|---|---|---|---|---|---|
| FUSION_EARLY | nan | nan | 0.0000 | nan | 0.3172 | 0.3244 | 1.0000 | 3947.0000 |
| FUSION_MEAN | nan | nan | 0.0000 | nan | 0.4806 | 0.4401 | 1.0000 | 3947.0000 |
| FUSION_STACK | nan | nan | 0.0000 | nan | 0.4816 | 0.5441 | 1.0000 | 3947.0000 |
| FUSION_STACK_NOTEXT | nan | nan | 0.0000 | nan | 0.5024 | 0.7019 | 1.0000 | 3947.0000 |
| FUSION_STACK_POP | nan | nan | 0.0000 | nan | 0.4750 | 0.5447 | 1.0000 | 3947.0000 |
| HTML | nan | nan | 0.0000 | nan | 0.4140 | 0.3300 | 0.9952 | 3928.0000 |
| IMAGE | nan | nan | 0.0000 | nan | 0.5427 | 0.3904 | 1.0000 | 3947.0000 |
| TECH | nan | nan | 0.0000 | nan | 0.8168 | 0.7749 | 1.0000 | 3947.0000 |
| TEXT | nan | nan | 0.0000 | nan | 0.1953 | 0.2274 | 0.9952 | 3928.0000 |
| URL | nan | nan | 0.0000 | nan | 0.6790 | 0.4748 | 1.0000 | 3947.0000 |
| URL+POP | nan | nan | 0.0000 | nan | 0.4847 | 0.4758 | 1.0000 | 3947.0000 |

## P3_sans_benign_platform_strict (test_disponible)

| model | AP | ROC_AUC | F1 | recall | FPR | mean_score | coverage | n |
|---|---|---|---|---|---|---|---|---|
| FUSION_EARLY | nan | nan | 0.0000 | nan | 0.0972 | 0.0383 | 1.0000 | 4938.0000 |
| FUSION_MEAN | nan | nan | 0.0000 | nan | 0.0932 | 0.2086 | 1.0000 | 4938.0000 |
| FUSION_STACK | nan | nan | 0.0000 | nan | 0.1979 | 0.1206 | 1.0000 | 4938.0000 |
| FUSION_STACK_NOTEXT | nan | nan | 0.0000 | nan | 0.1912 | 0.2289 | 1.0000 | 4938.0000 |
| FUSION_STACK_POP | nan | nan | 0.0000 | nan | 0.1383 | 0.1200 | 1.0000 | 4938.0000 |
| HTML | nan | nan | 0.0000 | nan | 0.2247 | 0.1181 | 0.9824 | 4851.0000 |
| IMAGE | nan | nan | 0.0000 | nan | 0.5792 | 0.2331 | 1.0000 | 4938.0000 |
| TECH | nan | nan | 0.0000 | nan | 0.8406 | 0.5118 | 1.0000 | 4938.0000 |
| TEXT | nan | nan | 0.0000 | nan | 0.0427 | 0.0478 | 0.9824 | 4851.0000 |
| URL | nan | nan | 0.0000 | nan | 0.0310 | 0.1248 | 1.0000 | 4938.0000 |
| URL+POP | nan | nan | 0.0000 | nan | 0.0338 | 0.1248 | 1.0000 | 4938.0000 |

## P3_sans_openphish (test_disponible)

| model | AP | ROC_AUC | F1 | recall | FPR | mean_score | coverage | n |
|---|---|---|---|---|---|---|---|---|
| FUSION_EARLY | nan | nan | 0.2314 | 0.1308 | nan | 0.2345 | 1.0000 | 18713.0000 |
| FUSION_MEAN | nan | nan | 0.1719 | 0.0941 | nan | 0.2192 | 1.0000 | 18713.0000 |
| FUSION_STACK | nan | nan | 0.3115 | 0.1845 | nan | 0.3939 | 1.0000 | 18713.0000 |
| FUSION_STACK_NOTEXT | nan | nan | 0.2459 | 0.1402 | nan | 0.4803 | 1.0000 | 18713.0000 |
| FUSION_STACK_POP | nan | nan | 0.3228 | 0.1924 | nan | 0.4048 | 1.0000 | 18713.0000 |
| HTML | nan | nan | 0.2848 | 0.1661 | nan | 0.2789 | 0.9870 | 18470.0000 |
| IMAGE | nan | nan | 0.3128 | 0.1854 | nan | 0.2955 | 1.0000 | 18713.0000 |
| TECH | nan | nan | 0.3215 | 0.1915 | nan | 0.2819 | 1.0000 | 18713.0000 |
| TEXT | nan | nan | 0.2415 | 0.1374 | nan | 0.0973 | 0.9870 | 18470.0000 |
| URL | nan | nan | 0.0859 | 0.0449 | nan | 0.1385 | 1.0000 | 18713.0000 |
| URL+POP | nan | nan | 0.0907 | 0.0475 | nan | 0.1453 | 1.0000 | 18713.0000 |

## P3_sans_usom (test_disponible)

| model | AP | ROC_AUC | F1 | recall | FPR | mean_score | coverage | n |
|---|---|---|---|---|---|---|---|---|
| FUSION_EARLY | nan | nan | 0.9258 | 0.8619 | nan | 0.8011 | 1.0000 | 2006.0000 |
| FUSION_MEAN | nan | nan | 0.7875 | 0.6496 | nan | 0.5075 | 1.0000 | 2006.0000 |
| FUSION_STACK | nan | nan | 0.8504 | 0.7398 | nan | 0.7803 | 1.0000 | 2006.0000 |
| FUSION_STACK_NOTEXT | nan | nan | 0.8411 | 0.7258 | nan | 0.7808 | 1.0000 | 2006.0000 |
| FUSION_STACK_POP | nan | nan | 0.8481 | 0.7363 | nan | 0.7779 | 1.0000 | 2006.0000 |
| HTML | nan | nan | 0.6511 | 0.4827 | nan | 0.4747 | 0.8913 | 1788.0000 |
| IMAGE | nan | nan | 0.8024 | 0.6700 | nan | 0.4203 | 1.0000 | 2006.0000 |
| TECH | nan | nan | 0.9511 | 0.9068 | nan | 0.8451 | 1.0000 | 2006.0000 |
| TEXT | nan | nan | 0.7006 | 0.5391 | nan | 0.4810 | 0.8913 | 1788.0000 |
| URL | nan | nan | 0.3591 | 0.2188 | nan | 0.3174 | 1.0000 | 2006.0000 |
| URL+POP | nan | nan | 0.3624 | 0.2213 | nan | 0.3192 | 1.0000 | 2006.0000 |

## Différences d’AP (FUSION_STACK − modèle), bootstrap groupé

| protocol | reference | compared | AP_difference | lower95 | upper95 | replicates | groups |
|---|---|---|---|---|---|---|---|
| P1_groupe | FUSION_STACK | URL | 0.0291 | 0.0207 | 0.0683 | 200 | 4820 |
| P1_groupe | FUSION_STACK | URL+POP | 0.0271 | 0.0187 | 0.0665 | 200 | 4820 |
| P1_groupe | FUSION_STACK | HTML | 0.0308 | 0.0240 | 0.0488 | 200 | 4820 |
| P1_groupe | FUSION_STACK | TEXT | 0.0185 | 0.0144 | 0.0229 | 200 | 4820 |
| P1_groupe | FUSION_STACK | TECH | 0.0061 | 0.0028 | 0.0066 | 200 | 4820 |
| P1_groupe | FUSION_STACK | IMAGE | 0.0901 | 0.0613 | 0.1744 | 200 | 4820 |
| P1_groupe | FUSION_STACK | FUSION_MEAN | 0.0011 | 0.0006 | 0.0035 | 200 | 4820 |
| P1_groupe | FUSION_STACK | FUSION_EARLY | 0.0002 | -0.0001 | 0.0006 | 200 | 4820 |
| P1_groupe | FUSION_STACK | FUSION_STACK_NOTEXT | 0.0009 | 0.0006 | 0.0028 | 200 | 4820 |
| P2_temporel | FUSION_STACK | URL | 0.2523 | 0.1837 | 0.3070 | 200 | 4362 |
| P2_temporel | FUSION_STACK | HTML | -0.0106 | -0.0939 | 0.0914 | 200 | 4362 |
| P2_temporel | FUSION_STACK | TEXT | -0.0444 | -0.0920 | 0.0088 | 200 | 4362 |
| P2_temporel | FUSION_STACK | TECH | 0.2027 | 0.1325 | 0.2433 | 200 | 4362 |
| P2_temporel | FUSION_STACK | IMAGE | 0.2326 | 0.1387 | 0.3009 | 200 | 4362 |
| P2_temporel | FUSION_STACK | FUSION_MEAN | -0.0257 | -0.0719 | 0.0212 | 200 | 4362 |
| P2_temporel | FUSION_STACK | FUSION_EARLY | -0.1097 | -0.1682 | -0.0562 | 200 | 4362 |
| P2_temporel | FUSION_STACK | FUSION_STACK_NOTEXT | 0.0229 | -0.0129 | 0.0506 | 200 | 4362 |

## Ensembles conformes : couverture empirique, hypothèses à vérifier

| protocol | model | alpha | calibration_groups | coverage_guarantee_established | mean_set_size | empty_sets | decided_fraction | error_when_decided | set_coverage | abstentions | n |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P1_groupe | FUSION_STACK | 0.0500 | 2456 | False | 0.9043 | 1850 | 0.9043 | 0.0139 | 0.8917 | 1850 | 19333 |
| P1_groupe | FUSION_STACK | 0.0200 | 2456 | False | 0.9861 | 269 | 0.9861 | 0.0444 | 0.9423 | 269 | 19333 |
| P2_temporel | FUSION_STACK | 0.0500 | 2125 | False | 0.7332 | 1491 | 0.7332 | 0.2927 | 0.5186 | 1491 | 5588 |
| P2_temporel | FUSION_STACK | 0.0200 | 2125 | False | 0.9970 | 17 | 0.9970 | 0.3353 | 0.6627 | 17 | 5588 |

## Batterie de cohérence URL (modèles v2)

| model | category | n | correct |
|---|---|---|---|
| URL | site_connu_accueil | 50 | 45 |
| URL | site_connu_connexion | 23 | 23 |
| URL | usurpation_marque | 15 | 15 |
| URL | usurpation_hebergement | 4 | 4 |
| URL | raccourcisseur | 2 | 2 |
| URL | sans_regle | 6 | 4 |
| URL+POP | site_connu_accueil | 50 | 50 |
| URL+POP | site_connu_connexion | 23 | 23 |
| URL+POP | usurpation_marque | 15 | 15 |
| URL+POP | usurpation_hebergement | 4 | 4 |
| URL+POP | raccourcisseur | 2 | 2 |
| URL+POP | sans_regle | 6 | 4 |

## Poids de la fusion apprise

| variable | coefficient |
|---|---|
| URL:score | 1.7936 |
| URL:disponible | 0.0000 |
| HTML:score | 0.3116 |
| HTML:disponible | 0.0476 |
| TEXT:score | 2.6608 |
| TEXT:disponible | 0.0476 |
| TECH:score | 3.6219 |
| TECH:disponible | 0.0000 |
| IMAGE:score | 0.2592 |
| IMAGE:disponible | 0.0000 |
| url__brand_impersonation | -0.1450 |
| html__title_brand_mismatch | 0.4406 |
| html__login_form_brand_mismatch | 0.3831 |
| vis__brand_mismatch | -0.1774 |
| vis__brand_prob | 0.2611 |
| vis__generic_prob | -0.0284 |
| url__brand_impersonation:disponible | 0.0000 |
| html__title_brand_mismatch:disponible | -0.0116 |
| html__login_form_brand_mismatch:disponible | -0.0116 |
| vis__brand_mismatch:disponible | 0.0000 |
| vis__brand_prob:disponible | 0.0000 |
| vis__generic_prob:disponible | 0.0000 |

## RQ3 — temps d’extraction

| engine | fraction | n | workers | repeat | seconds | throughput |
|---|---|---|---|---|---|---|
| python_sequential | 0.0500 | 3375 | 1 | 0 | 61.2148 | 55.1337 |
| python_sequential | 0.0500 | 3375 | 1 | 1 | 46.5161 | 72.5555 |
| python_sequential | 0.0500 | 3375 | 1 | 2 | 46.2386 | 72.9910 |
| python_sequential | 0.1000 | 6750 | 1 | 0 | 103.5639 | 65.1772 |
| python_sequential | 0.1000 | 6750 | 1 | 1 | 116.1148 | 58.1321 |
| python_sequential | 0.1000 | 6750 | 1 | 2 | 116.4048 | 57.9873 |
| python_sequential | 0.2500 | 16875 | 1 | 0 | 294.4277 | 57.3146 |
| python_sequential | 0.2500 | 16875 | 1 | 1 | 288.5603 | 58.4800 |
| python_sequential | 0.2500 | 16875 | 1 | 2 | 290.8668 | 58.0162 |
| python_sequential | 0.5000 | 33750 | 1 | 0 | 589.8309 | 57.2198 |
| python_sequential | 0.5000 | 33750 | 1 | 1 | 598.1633 | 56.4227 |
| python_sequential | 0.5000 | 33750 | 1 | 2 | 598.5780 | 56.3836 |
| python_multiprocessing | 0.0500 | 3375 | 2 | 0 | 30.9996 | 108.8725 |
| python_multiprocessing | 0.0500 | 3375 | 2 | 1 | 30.9214 | 109.1478 |
| python_multiprocessing | 0.0500 | 3375 | 2 | 2 | 33.0717 | 102.0511 |
| python_multiprocessing | 0.1000 | 6750 | 2 | 0 | 63.6606 | 106.0311 |
| python_multiprocessing | 0.1000 | 6750 | 2 | 1 | 64.4435 | 104.7429 |
| python_multiprocessing | 0.1000 | 6750 | 2 | 2 | 63.8617 | 105.6972 |
| python_multiprocessing | 0.2500 | 16875 | 2 | 0 | 163.6143 | 103.1389 |
| python_multiprocessing | 0.2500 | 16875 | 2 | 1 | 158.3024 | 106.5998 |
| python_multiprocessing | 0.2500 | 16875 | 2 | 2 | 157.9292 | 106.8517 |
| python_multiprocessing | 0.5000 | 33750 | 2 | 0 | 316.2469 | 106.7204 |
| python_multiprocessing | 0.5000 | 33750 | 2 | 1 | 352.0126 | 95.8772 |
| python_multiprocessing | 0.5000 | 33750 | 2 | 2 | 449.8643 | 75.0226 |
| spark_local | 0.0500 | 3375 | 2 | 0 | 40.2901 | 83.7675 |
| spark_local | 0.0500 | 3375 | 2 | 1 | 40.2985 | 83.7501 |
| spark_local | 0.0500 | 3375 | 2 | 2 | 45.8233 | 73.6525 |
| spark_local | 0.1000 | 6750 | 2 | 0 | 70.1565 | 96.2135 |
| spark_local | 0.1000 | 6750 | 2 | 1 | 72.3499 | 93.2966 |
| spark_local | 0.1000 | 6750 | 2 | 2 | 64.3178 | 104.9476 |
| spark_local | 0.2500 | 16875 | 2 | 0 | 174.2389 | 96.8498 |
| spark_local | 0.2500 | 16875 | 2 | 1 | 185.0441 | 91.1945 |
| spark_local | 0.2500 | 16875 | 2 | 2 | 181.2424 | 93.1074 |
| spark_local | 0.5000 | 33750 | 2 | 0 | 352.8100 | 95.6605 |
| spark_local | 0.5000 | 33750 | 2 | 1 | 321.5914 | 104.9468 |
| spark_local | 0.5000 | 33750 | 2 | 2 | 326.5597 | 103.3502 |

## Importance des caractéristiques (permutation, validation)

| index | model | feature | importance | std |
|---|---|---|---|---|
| 0 | URL | url__host_length | 0.3898 | 0.0049 |
| 1 | URL | url__path_length | 0.2837 | 0.0038 |
| 2 | URL | url__length | 0.1444 | 0.0057 |
| 3 | URL | url__digit_ratio | 0.0339 | 0.0034 |
| 4 | URL | url__tld_length | 0.0155 | 0.0013 |
| 5 | URL | url__hosting_platform | 0.0113 | 0.0005 |
| 6 | URL | url__host_dots | 0.0107 | 0.0014 |
| 7 | URL | url__brand_impersonation | 0.0081 | 0.0008 |
| 8 | URL | url__host_hyphens | 0.0074 | 0.0016 |
| 9 | URL | url__brand_in_path | 0.0073 | 0.0005 |
| 22 | URL+POP | url__host_length | 0.3602 | 0.0052 |
| 23 | URL+POP | url__path_length | 0.2785 | 0.0037 |
| 24 | URL+POP | url__length | 0.1341 | 0.0048 |
| 25 | URL+POP | url__digit_ratio | 0.0323 | 0.0030 |
| 26 | URL+POP | url__tld_length | 0.0153 | 0.0012 |
| 27 | URL+POP | url__hosting_platform | 0.0135 | 0.0006 |
| 28 | URL+POP | url__host_dots | 0.0109 | 0.0009 |
| 29 | URL+POP | url__brand_impersonation | 0.0091 | 0.0008 |
| 30 | URL+POP | url__host_hyphens | 0.0084 | 0.0014 |
| 31 | URL+POP | url__host_entropy | 0.0070 | 0.0005 |
| 45 | HTML | html__title_brand_mismatch | 0.1264 | 0.0043 |
| 46 | HTML | html__links | 0.0363 | 0.0022 |
| 47 | HTML | html__scripts | 0.0266 | 0.0011 |
| 48 | HTML | html__title_length | 0.0214 | 0.0009 |
| 49 | HTML | html__tags | 0.0188 | 0.0008 |
| 50 | HTML | html__links_external | 0.0187 | 0.0014 |
| 51 | HTML | html__links_null_ratio | 0.0160 | 0.0011 |
| 52 | HTML | html__bytes | 0.0134 | 0.0003 |
| 53 | HTML | html__suspicious_words | 0.0102 | 0.0004 |
| 54 | HTML | html__links_external_ratio | 0.0085 | 0.0010 |
| 70 | TECH | auto__redirection__original_url__len | 0.0549 | 0.0013 |
| 71 | TECH | tech__domain_age_days | 0.0207 | 0.0020 |
| 72 | TECH | tech__cert_age_days | 0.0193 | 0.0008 |
| 73 | TECH | tech__redirection_chain_count | 0.0080 | 0.0005 |
| 74 | TECH | auto__dns__records.TXT__len | 0.0021 | 0.0000 |
| 75 | TECH | auto__web_page__outgoing_links.domains__len | 0.0016 | 0.0001 |
| 76 | TECH | auto__dns__domain__len | 0.0015 | 0.0002 |
| 77 | TECH | tech__web_page_total_url_count_number | 0.0012 | 0.0001 |
| 78 | TECH | tech__tls_certificate_subject_alternative_names_count | 0.0011 | 0.0001 |
| 79 | TECH | auto__ip_geo__longitude | 0.0009 | 0.0001 |

## rq3_spark_status.json

```json
{
  "spark": "OK",
  "jvm_startup_seconds": 10.483175200002734,
  "version": "4.0.5",
  "master": "local[2]",
  "memory": "1g"
}
```

## machine.json

```json
{
  "python": "3.12.11 | packaged by Anaconda, Inc. | (main, Jun  5 2025, 12:58:53) [MSC v.1929 64 bit (AMD64)]",
  "platform": "Windows-11-10.0.26300-SP0",
  "cpu_logical": 8,
  "ram_total_gb": 8.36,
  "ram_available_gb": 1.29,
  "disk_free_gb": 5.44,
  "java": true,
  "torch": "2.15.0+cpu",
  "sklearn": "1.8.0",
  "open_clip": "4.2.2",
  "pyspark": "4.0.5",
  "pyarrow": "26.0.1"
}
```

## status.json

```json
{
  "machine": {
    "status": "OK",
    "seconds": 8.5
  },
  "extract": {
    "status": "OK",
    "seconds": 814.1
  },
  "clip": {
    "status": "OK",
    "seconds": 8904.1
  },
  "train": {
    "status": "OK",
    "seconds": 2148.1
  },
  "spark": {
    "status": "OK",
    "seconds": 6925.4
  }
}
```
