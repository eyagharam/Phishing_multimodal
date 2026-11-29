# Résultats v2.1 (agrégés)

Variants : BASE (v2), REWEIGHT (sources rééquilibrées), DEBIAS_REWEIGHT (sonde de source + rééquilibrage).

## P1_groupe (test_commun)

| index | variant | model | AP | ROC_AUC | F1 | recall | FPR | mean_score | n |
|---|---|---|---|---|---|---|---|---|---|
| 219 | BASE | FUSION_EARLY | 0.9964 | 0.9919 | 0.9654 | 0.9616 | 0.0677 | 0.6526 | 18944 |
| 263 | DEBIAS_REWEIGHT | FUSION_EARLY | 0.9915 | 0.9798 | 0.9445 | 0.9236 | 0.0713 | 0.6354 | 18944 |
| 241 | REWEIGHT | FUSION_EARLY | 0.9965 | 0.9921 | 0.9582 | 0.9366 | 0.0405 | 0.6442 | 18944 |
| 217 | BASE | FUSION_MEAN | 0.9950 | 0.9881 | 0.9645 | 0.9581 | 0.0640 | 0.5834 | 18944 |
| 261 | DEBIAS_REWEIGHT | FUSION_MEAN | 0.9908 | 0.9784 | 0.9503 | 0.9435 | 0.0938 | 0.5698 | 18944 |
| 239 | REWEIGHT | FUSION_MEAN | 0.9946 | 0.9870 | 0.9592 | 0.9418 | 0.0489 | 0.5717 | 18944 |
| 211 | BASE | FUSION_STACK | 0.9962 | 0.9912 | 0.9555 | 0.9299 | 0.0366 | 0.6626 | 18944 |
| 255 | DEBIAS_REWEIGHT | FUSION_STACK | 0.9921 | 0.9816 | 0.9499 | 0.9447 | 0.0986 | 0.6701 | 18944 |
| 233 | REWEIGHT | FUSION_STACK | 0.9965 | 0.9921 | 0.9599 | 0.9424 | 0.0468 | 0.6630 | 18944 |
| 213 | BASE | FUSION_STACK_NOTEXT | 0.9958 | 0.9902 | 0.9645 | 0.9596 | 0.0672 | 0.6609 | 18944 |
| 257 | DEBIAS_REWEIGHT | FUSION_STACK_NOTEXT | 0.9875 | 0.9713 | 0.9326 | 0.9029 | 0.0744 | 0.6620 | 18944 |
| 235 | REWEIGHT | FUSION_STACK_NOTEXT | 0.9960 | 0.9909 | 0.9631 | 0.9595 | 0.0734 | 0.6621 | 18944 |
| 203 | BASE | HTML | 0.9659 | 0.9215 | 0.8554 | 0.7815 | 0.1018 | 0.5589 | 18944 |
| 247 | DEBIAS_REWEIGHT | HTML | 0.9589 | 0.9101 | 0.7981 | 0.6980 | 0.1135 | 0.5418 | 18944 |
| 225 | REWEIGHT | HTML | 0.9642 | 0.9213 | 0.8515 | 0.7774 | 0.1081 | 0.5392 | 18944 |
| 209 | BASE | IMAGE | 0.9066 | 0.8283 | 0.8070 | 0.7617 | 0.2803 | 0.5302 | 18944 |
| 253 | DEBIAS_REWEIGHT | IMAGE | 0.8772 | 0.7795 | 0.8088 | 0.7975 | 0.3884 | 0.4888 | 18944 |
| 231 | REWEIGHT | IMAGE | 0.8772 | 0.7795 | 0.8088 | 0.7975 | 0.3884 | 0.4888 | 18944 |
| 207 | BASE | TECH | 0.9906 | 0.9787 | 0.9392 | 0.9191 | 0.0848 | 0.6297 | 18944 |
| 251 | DEBIAS_REWEIGHT | TECH | 0.9664 | 0.9283 | 0.8601 | 0.7828 | 0.0834 | 0.5856 | 18944 |
| 229 | REWEIGHT | TECH | 0.9923 | 0.9826 | 0.9478 | 0.9328 | 0.0793 | 0.6224 | 18944 |
| 205 | BASE | TEXT | 0.9714 | 0.9390 | 0.8908 | 0.8444 | 0.1144 | 0.5941 | 18944 |
| 249 | DEBIAS_REWEIGHT | TEXT | 0.9692 | 0.9355 | 0.8617 | 0.7879 | 0.0907 | 0.5820 | 18944 |
| 227 | REWEIGHT | TEXT | 0.9692 | 0.9355 | 0.8617 | 0.7879 | 0.0907 | 0.5820 | 18944 |
| 199 | BASE | URL | 0.9676 | 0.9242 | 0.8837 | 0.8428 | 0.1438 | 0.6042 | 18944 |
| 243 | DEBIAS_REWEIGHT | URL | 0.9546 | 0.8929 | 0.8518 | 0.7853 | 0.1304 | 0.6508 | 18944 |
| 221 | REWEIGHT | URL | 0.9573 | 0.9047 | 0.8375 | 0.7517 | 0.0963 | 0.6261 | 18944 |

## P2_temporel (test_commun)

| index | variant | model | AP | ROC_AUC | F1 | recall | FPR | mean_score | n |
|---|---|---|---|---|---|---|---|---|---|
| 281 | BASE | FUSION_EARLY | 0.9348 | 0.9626 | 0.7087 | 0.9782 | 0.3198 | 0.5304 | 5538 |
| 317 | DEBIAS_REWEIGHT | FUSION_EARLY | 0.9500 | 0.9711 | 0.8354 | 0.9303 | 0.1213 | 0.4126 | 5538 |
| 299 | REWEIGHT | FUSION_EARLY | 0.9338 | 0.9638 | 0.7099 | 0.9807 | 0.3198 | 0.5164 | 5538 |
| 279 | BASE | FUSION_MEAN | 0.8597 | 0.9284 | 0.6421 | 0.9739 | 0.4332 | 0.5230 | 5538 |
| 315 | DEBIAS_REWEIGHT | FUSION_MEAN | 0.8750 | 0.9353 | 0.7274 | 0.9266 | 0.2539 | 0.4714 | 5538 |
| 297 | REWEIGHT | FUSION_MEAN | 0.8994 | 0.9508 | 0.6622 | 0.9782 | 0.3991 | 0.5284 | 5538 |
| 275 | BASE | FUSION_STACK | 0.8299 | 0.9196 | 0.6119 | 0.9820 | 0.5019 | 0.6432 | 5538 |
| 311 | DEBIAS_REWEIGHT | FUSION_STACK | 0.8637 | 0.9363 | 0.7914 | 0.9042 | 0.1557 | 0.5126 | 5538 |
| 293 | REWEIGHT | FUSION_STACK | 0.8672 | 0.9342 | 0.5992 | 0.9857 | 0.5332 | 0.6549 | 5538 |
| 277 | BASE | FUSION_STACK_NOTEXT | 0.8154 | 0.9011 | 0.5679 | 0.9782 | 0.5996 | 0.7129 | 5538 |
| 313 | DEBIAS_REWEIGHT | FUSION_STACK_NOTEXT | 0.8357 | 0.8900 | 0.6639 | 0.8494 | 0.2900 | 0.5719 | 5538 |
| 295 | REWEIGHT | FUSION_STACK_NOTEXT | 0.8257 | 0.9063 | 0.5598 | 0.9826 | 0.6245 | 0.7475 | 5538 |
| 267 | BASE | HTML | 0.8488 | 0.8908 | 0.6597 | 0.8619 | 0.3070 | 0.4543 | 5538 |
| 303 | DEBIAS_REWEIGHT | HTML | 0.8390 | 0.8843 | 0.6435 | 0.8587 | 0.3312 | 0.4484 | 5538 |
| 285 | REWEIGHT | HTML | 0.8651 | 0.9037 | 0.6634 | 0.8855 | 0.3205 | 0.4438 | 5538 |
| 273 | BASE | IMAGE | 0.6057 | 0.7828 | 0.5389 | 0.9179 | 0.6085 | 0.4832 | 5538 |
| 309 | DEBIAS_REWEIGHT | IMAGE | 0.6526 | 0.8176 | 0.5518 | 0.9459 | 0.6060 | 0.4882 | 5538 |
| 291 | REWEIGHT | IMAGE | 0.6526 | 0.8176 | 0.5518 | 0.9459 | 0.6060 | 0.4882 | 5538 |
| 271 | BASE | TECH | 0.6356 | 0.7964 | 0.5274 | 0.9726 | 0.7013 | 0.7584 | 5538 |
| 307 | DEBIAS_REWEIGHT | TECH | 0.7882 | 0.8682 | 0.6274 | 0.8818 | 0.3798 | 0.4924 | 5538 |
| 289 | REWEIGHT | TECH | 0.6397 | 0.7668 | 0.5105 | 0.9714 | 0.7499 | 0.7742 | 5538 |
| 269 | BASE | TEXT | 0.8554 | 0.9283 | 0.7331 | 0.8948 | 0.2234 | 0.4102 | 5538 |
| 305 | DEBIAS_REWEIGHT | TEXT | 0.8719 | 0.9360 | 0.7386 | 0.9110 | 0.2272 | 0.3959 | 5538 |
| 287 | REWEIGHT | TEXT | 0.8719 | 0.9360 | 0.7386 | 0.9110 | 0.2272 | 0.3959 | 5538 |
| 265 | BASE | URL | 0.5860 | 0.6932 | 0.4508 | 0.7119 | 0.5912 | 0.5092 | 5538 |
| 301 | DEBIAS_REWEIGHT | URL | 0.4714 | 0.5878 | 0.4222 | 0.5451 | 0.4241 | 0.5320 | 5538 |
| 283 | REWEIGHT | URL | 0.6094 | 0.7385 | 0.4995 | 0.7075 | 0.4602 | 0.5398 | 5538 |

## P3_sans_benign_combined (test_commun)

| index | variant | model | AP | ROC_AUC | F1 | recall | FPR | mean_score | n |
|---|---|---|---|---|---|---|---|---|---|
| 43 | DEBIAS_REWEIGHT | FUSION_EARLY | nan | nan | 0.0000 | nan | 1.0000 | 0.9999 | 18347 |
| 21 | REWEIGHT | FUSION_EARLY | nan | nan | 0.0000 | nan | 1.0000 | 0.9999 | 18347 |
| 41 | DEBIAS_REWEIGHT | FUSION_MEAN | nan | nan | 0.0000 | nan | 0.9630 | 0.6687 | 18347 |
| 19 | REWEIGHT | FUSION_MEAN | nan | nan | 0.0000 | nan | 0.9695 | 0.6674 | 18347 |
| 35 | DEBIAS_REWEIGHT | FUSION_STACK | nan | nan | 0.0000 | nan | 0.9773 | 0.9303 | 18347 |
| 13 | REWEIGHT | FUSION_STACK | nan | nan | 0.0000 | nan | 0.9896 | 0.9788 | 18347 |
| 37 | DEBIAS_REWEIGHT | FUSION_STACK_NOTEXT | nan | nan | 0.0000 | nan | 0.9929 | 0.9702 | 18347 |
| 15 | REWEIGHT | FUSION_STACK_NOTEXT | nan | nan | 0.0000 | nan | 1.0000 | 0.9967 | 18347 |
| 27 | DEBIAS_REWEIGHT | HTML | nan | nan | 0.0000 | nan | 0.7092 | 0.5273 | 18347 |
| 5 | REWEIGHT | HTML | nan | nan | 0.0000 | nan | 0.7590 | 0.5308 | 18347 |
| 33 | DEBIAS_REWEIGHT | IMAGE | nan | nan | 0.0000 | nan | 0.5821 | 0.4961 | 18347 |
| 11 | REWEIGHT | IMAGE | nan | nan | 0.0000 | nan | 0.5821 | 0.4961 | 18347 |
| 31 | DEBIAS_REWEIGHT | TECH | nan | nan | 0.0000 | nan | 1.0000 | 1.0000 | 18347 |
| 9 | REWEIGHT | TECH | nan | nan | 0.0000 | nan | 1.0000 | 1.0000 | 18347 |
| 29 | DEBIAS_REWEIGHT | TEXT | nan | nan | 0.0000 | nan | 0.6040 | 0.4144 | 18347 |
| 7 | REWEIGHT | TEXT | nan | nan | 0.0000 | nan | 0.6040 | 0.4144 | 18347 |
| 23 | DEBIAS_REWEIGHT | URL | nan | nan | 0.0000 | nan | 0.9400 | 0.9059 | 18347 |
| 1 | REWEIGHT | URL | nan | nan | 0.0000 | nan | 0.8909 | 0.8960 | 18347 |

## P3_sans_benign_domains_6616 (test_commun)

| index | variant | model | AP | ROC_AUC | F1 | recall | FPR | mean_score | n |
|---|---|---|---|---|---|---|---|---|---|
| 87 | DEBIAS_REWEIGHT | FUSION_EARLY | nan | nan | 0.0000 | nan | 0.2383 | 0.2124 | 3928 |
| 65 | REWEIGHT | FUSION_EARLY | nan | nan | 0.0000 | nan | 0.3320 | 0.3770 | 3928 |
| 85 | DEBIAS_REWEIGHT | FUSION_MEAN | nan | nan | 0.0000 | nan | 0.3607 | 0.3719 | 3928 |
| 63 | REWEIGHT | FUSION_MEAN | nan | nan | 0.0000 | nan | 0.5227 | 0.4563 | 3928 |
| 79 | DEBIAS_REWEIGHT | FUSION_STACK | nan | nan | 0.0000 | nan | 0.2979 | 0.3524 | 3928 |
| 57 | REWEIGHT | FUSION_STACK | nan | nan | 0.0000 | nan | 0.4847 | 0.5935 | 3928 |
| 81 | DEBIAS_REWEIGHT | FUSION_STACK_NOTEXT | nan | nan | 0.0000 | nan | 0.3821 | 0.4847 | 3928 |
| 59 | REWEIGHT | FUSION_STACK_NOTEXT | nan | nan | 0.0000 | nan | 0.5850 | 0.7562 | 3928 |
| 71 | DEBIAS_REWEIGHT | HTML | nan | nan | 0.0000 | nan | 0.4715 | 0.3361 | 3928 |
| 49 | REWEIGHT | HTML | nan | nan | 0.0000 | nan | 0.4799 | 0.3237 | 3928 |
| 77 | DEBIAS_REWEIGHT | IMAGE | nan | nan | 0.0000 | nan | 0.3259 | 0.3891 | 3928 |
| 55 | REWEIGHT | IMAGE | nan | nan | 0.0000 | nan | 0.3259 | 0.3891 | 3928 |
| 75 | DEBIAS_REWEIGHT | TECH | nan | nan | 0.0000 | nan | 0.4193 | 0.3889 | 3928 |
| 53 | REWEIGHT | TECH | nan | nan | 0.0000 | nan | 0.8816 | 0.8289 | 3928 |
| 73 | DEBIAS_REWEIGHT | TEXT | nan | nan | 0.0000 | nan | 0.2001 | 0.2349 | 3928 |
| 51 | REWEIGHT | TEXT | nan | nan | 0.0000 | nan | 0.2001 | 0.2349 | 3928 |
| 67 | DEBIAS_REWEIGHT | URL | nan | nan | 0.0000 | nan | 0.4302 | 0.5104 | 3928 |
| 45 | REWEIGHT | URL | nan | nan | 0.0000 | nan | 0.4697 | 0.5050 | 3928 |

## P3_sans_benign_platform_strict (test_commun)

| index | variant | model | AP | ROC_AUC | F1 | recall | FPR | mean_score | n |
|---|---|---|---|---|---|---|---|---|---|
| 131 | DEBIAS_REWEIGHT | FUSION_EARLY | nan | nan | 0.0000 | nan | 0.0505 | 0.0323 | 4851 |
| 109 | REWEIGHT | FUSION_EARLY | nan | nan | 0.0000 | nan | 0.1161 | 0.0352 | 4851 |
| 129 | DEBIAS_REWEIGHT | FUSION_MEAN | nan | nan | 0.0000 | nan | 0.1144 | 0.2177 | 4851 |
| 107 | REWEIGHT | FUSION_MEAN | nan | nan | 0.0000 | nan | 0.0785 | 0.1656 | 4851 |
| 123 | DEBIAS_REWEIGHT | FUSION_STACK | nan | nan | 0.0000 | nan | 0.0505 | 0.0969 | 4851 |
| 101 | REWEIGHT | FUSION_STACK | nan | nan | 0.0000 | nan | 0.1268 | 0.1088 | 4851 |
| 125 | DEBIAS_REWEIGHT | FUSION_STACK_NOTEXT | nan | nan | 0.0000 | nan | 0.1538 | 0.2107 | 4851 |
| 103 | REWEIGHT | FUSION_STACK_NOTEXT | nan | nan | 0.0000 | nan | 0.1804 | 0.1878 | 4851 |
| 115 | DEBIAS_REWEIGHT | HTML | nan | nan | 0.0000 | nan | 0.2371 | 0.1096 | 4851 |
| 93 | REWEIGHT | HTML | nan | nan | 0.0000 | nan | 0.2371 | 0.1096 | 4851 |
| 121 | DEBIAS_REWEIGHT | IMAGE | nan | nan | 0.0000 | nan | 0.5224 | 0.2148 | 4851 |
| 99 | REWEIGHT | IMAGE | nan | nan | 0.0000 | nan | 0.5224 | 0.2148 | 4851 |
| 119 | DEBIAS_REWEIGHT | TECH | nan | nan | 0.0000 | nan | 0.4366 | 0.2543 | 4851 |
| 97 | REWEIGHT | TECH | nan | nan | 0.0000 | nan | 0.5854 | 0.3404 | 4851 |
| 117 | DEBIAS_REWEIGHT | TEXT | nan | nan | 0.0000 | nan | 0.0287 | 0.0432 | 4851 |
| 95 | REWEIGHT | TEXT | nan | nan | 0.0000 | nan | 0.0287 | 0.0432 | 4851 |
| 111 | DEBIAS_REWEIGHT | URL | nan | nan | 0.0000 | nan | 0.1088 | 0.4668 | 4851 |
| 89 | REWEIGHT | URL | nan | nan | 0.0000 | nan | 0.0489 | 0.1200 | 4851 |

## P3_sans_openphish (test_commun)

| index | variant | model | AP | ROC_AUC | F1 | recall | FPR | mean_score | n |
|---|---|---|---|---|---|---|---|---|---|
| 175 | DEBIAS_REWEIGHT | FUSION_EARLY | nan | nan | 0.1873 | 0.1033 | nan | 0.0731 | 18470 |
| 153 | REWEIGHT | FUSION_EARLY | nan | nan | 0.3058 | 0.1805 | nan | 0.2353 | 18470 |
| 173 | DEBIAS_REWEIGHT | FUSION_MEAN | nan | nan | 0.0276 | 0.0140 | nan | 0.2378 | 18470 |
| 151 | REWEIGHT | FUSION_MEAN | nan | nan | 0.1634 | 0.0890 | nan | 0.2294 | 18470 |
| 167 | DEBIAS_REWEIGHT | FUSION_STACK | nan | nan | 0.1090 | 0.0577 | nan | 0.3440 | 18470 |
| 145 | REWEIGHT | FUSION_STACK | nan | nan | 0.2170 | 0.1217 | nan | 0.4311 | 18470 |
| 169 | DEBIAS_REWEIGHT | FUSION_STACK_NOTEXT | nan | nan | 0.3562 | 0.2167 | nan | 0.5386 | 18470 |
| 147 | REWEIGHT | FUSION_STACK_NOTEXT | nan | nan | 0.2385 | 0.1354 | nan | 0.5141 | 18470 |
| 159 | DEBIAS_REWEIGHT | HTML | nan | nan | 0.3551 | 0.2159 | nan | 0.3018 | 18470 |
| 137 | REWEIGHT | HTML | nan | nan | 0.2742 | 0.1589 | nan | 0.2638 | 18470 |
| 165 | DEBIAS_REWEIGHT | IMAGE | nan | nan | 0.3764 | 0.2318 | nan | 0.3192 | 18470 |
| 143 | REWEIGHT | IMAGE | nan | nan | 0.3764 | 0.2318 | nan | 0.3192 | 18470 |
| 163 | DEBIAS_REWEIGHT | TECH | nan | nan | 0.2847 | 0.1659 | nan | 0.2587 | 18470 |
| 141 | REWEIGHT | TECH | nan | nan | 0.3238 | 0.1932 | nan | 0.2890 | 18470 |
| 161 | DEBIAS_REWEIGHT | TEXT | nan | nan | 0.2349 | 0.1331 | nan | 0.1204 | 18470 |
| 139 | REWEIGHT | TEXT | nan | nan | 0.2349 | 0.1331 | nan | 0.1204 | 18470 |
| 155 | DEBIAS_REWEIGHT | URL | nan | nan | 0.1118 | 0.0592 | nan | 0.1887 | 18470 |
| 133 | REWEIGHT | URL | nan | nan | 0.0745 | 0.0387 | nan | 0.1548 | 18470 |

## P3_sans_usom (test_commun)

| index | variant | model | AP | ROC_AUC | F1 | recall | FPR | mean_score | n |
|---|---|---|---|---|---|---|---|---|---|
| 339 | DEBIAS_REWEIGHT | FUSION_EARLY | nan | nan | 0.5826 | 0.4111 | nan | 0.4991 | 1788 |
| 197 | REWEIGHT | FUSION_EARLY | nan | nan | 0.8963 | 0.8121 | nan | 0.7982 | 1788 |
| 337 | DEBIAS_REWEIGHT | FUSION_MEAN | nan | nan | 0.4652 | 0.3031 | nan | 0.4172 | 1788 |
| 195 | REWEIGHT | FUSION_MEAN | nan | nan | 0.7766 | 0.6348 | nan | 0.5414 | 1788 |
| 331 | DEBIAS_REWEIGHT | FUSION_STACK | nan | nan | 0.3760 | 0.2315 | nan | 0.4132 | 1788 |
| 189 | REWEIGHT | FUSION_STACK | nan | nan | 0.8159 | 0.6890 | nan | 0.8206 | 1788 |
| 333 | DEBIAS_REWEIGHT | FUSION_STACK_NOTEXT | nan | nan | 0.3797 | 0.2343 | nan | 0.4092 | 1788 |
| 191 | REWEIGHT | FUSION_STACK_NOTEXT | nan | nan | 0.8112 | 0.6823 | nan | 0.8196 | 1788 |
| 323 | DEBIAS_REWEIGHT | HTML | nan | nan | 0.7833 | 0.6437 | nan | 0.4826 | 1788 |
| 181 | REWEIGHT | HTML | nan | nan | 0.6455 | 0.4765 | nan | 0.4868 | 1788 |
| 329 | DEBIAS_REWEIGHT | IMAGE | nan | nan | 0.7652 | 0.6197 | nan | 0.4643 | 1788 |
| 187 | REWEIGHT | IMAGE | nan | nan | 0.7652 | 0.6197 | nan | 0.4643 | 1788 |
| 327 | DEBIAS_REWEIGHT | TECH | nan | nan | 0.5932 | 0.4217 | nan | 0.4188 | 1788 |
| 185 | REWEIGHT | TECH | nan | nan | 0.9344 | 0.8770 | nan | 0.8580 | 1788 |
| 325 | DEBIAS_REWEIGHT | TEXT | nan | nan | 0.6765 | 0.5112 | nan | 0.5234 | 1788 |
| 183 | REWEIGHT | TEXT | nan | nan | 0.6765 | 0.5112 | nan | 0.5234 | 1788 |
| 319 | DEBIAS_REWEIGHT | URL | nan | nan | 0.1238 | 0.0660 | nan | 0.1970 | 1788 |
| 177 | REWEIGHT | URL | nan | nan | 0.4288 | 0.2729 | nan | 0.3743 | 1788 |

## Différences appariées d’AP (variant − BASE), bootstrap par groupes

| protocol | variant | reference | model | AP_difference | lower95 | upper95 | replicates | n |
|---|---|---|---|---|---|---|---|---|
| P1_groupe | REWEIGHT | BASE | FUSION_STACK | 0.0003 | -0.0006 | 0.0007 | 200 | 19333 |
| P1_groupe | REWEIGHT | BASE | FUSION_EARLY | 0.0001 | -0.0006 | 0.0003 | 200 | 19333 |
| P1_groupe | REWEIGHT | BASE | URL | -0.0102 | -0.0324 | -0.0034 | 200 | 19333 |
| P1_groupe | REWEIGHT | BASE | TECH | 0.0016 | -0.0010 | 0.0023 | 200 | 19333 |
| P1_groupe | DEBIAS_REWEIGHT | BASE | FUSION_STACK | -0.0043 | -0.0152 | -0.0026 | 200 | 19333 |
| P1_groupe | DEBIAS_REWEIGHT | BASE | FUSION_EARLY | -0.0051 | -0.0086 | -0.0036 | 200 | 19333 |
| P1_groupe | DEBIAS_REWEIGHT | BASE | URL | -0.0129 | -0.0778 | -0.0060 | 200 | 19333 |
| P1_groupe | DEBIAS_REWEIGHT | BASE | TECH | -0.0244 | -0.0692 | -0.0160 | 200 | 19333 |
| P2_temporel | REWEIGHT | BASE | FUSION_STACK | 0.0393 | 0.0028 | 0.0853 | 200 | 5588 |
| P2_temporel | REWEIGHT | BASE | FUSION_EARLY | -0.0005 | -0.0098 | 0.0101 | 200 | 5588 |
| P2_temporel | REWEIGHT | BASE | URL | 0.0262 | 0.0010 | 0.0621 | 200 | 5588 |
| P2_temporel | REWEIGHT | BASE | TECH | 0.0043 | -0.0416 | 0.0486 | 200 | 5588 |
| P2_temporel | DEBIAS_REWEIGHT | BASE | FUSION_STACK | 0.0336 | 0.0116 | 0.0488 | 200 | 5588 |
| P2_temporel | DEBIAS_REWEIGHT | BASE | FUSION_EARLY | 0.0134 | -0.0108 | 0.0284 | 200 | 5588 |
| P2_temporel | DEBIAS_REWEIGHT | BASE | URL | -0.1124 | -0.1307 | -0.0924 | 200 | 5588 |
| P2_temporel | DEBIAS_REWEIGHT | BASE | TECH | 0.1471 | 0.0239 | 0.2477 | 200 | 5588 |

## Prédiction conforme de Mondrian (couverture par classe)

| protocol | variant | model | alpha | classe | n | coverage | target | quantile | decided_fraction | error_when_decided | empty_sets |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P1_groupe | BASE | FUSION_STACK | 0.0500 | 0 | 5972 | 0.8984 | 0.9500 | 0.1365 | nan | nan | nan |
| P1_groupe | BASE | FUSION_STACK | 0.0500 | 1 | 13361 | 0.8893 | 0.9500 | 0.1453 | nan | nan | nan |
| P1_groupe | BASE | FUSION_STACK | 0.0500 | toutes | 19333 | 0.8921 | 0.9500 | nan | 0.9103 | 0.0200 | 1734.0000 |
| P1_groupe | BASE | FUSION_STACK | 0.1000 | 0 | 5972 | 0.8138 | 0.9000 | 0.0467 | nan | nan | nan |
| P1_groupe | BASE | FUSION_STACK | 0.1000 | 1 | 13361 | 0.8139 | 0.9000 | 0.0281 | nan | nan | nan |
| P1_groupe | BASE | FUSION_STACK | 0.1000 | toutes | 19333 | 0.8139 | 0.9000 | nan | 0.8195 | 0.0069 | 3489.0000 |
| P1_groupe | REWEIGHT | FUSION_STACK | 0.0500 | 0 | 5972 | 0.8876 | 0.9500 | 0.1347 | nan | nan | nan |
| P1_groupe | REWEIGHT | FUSION_STACK | 0.0500 | 1 | 13361 | 0.8985 | 0.9500 | 0.1661 | nan | nan | nan |
| P1_groupe | REWEIGHT | FUSION_STACK | 0.0500 | toutes | 19333 | 0.8952 | 0.9500 | nan | 0.9110 | 0.0174 | 1721.0000 |
| P1_groupe | REWEIGHT | FUSION_STACK | 0.1000 | 0 | 5972 | 0.8336 | 0.9000 | 0.0523 | nan | nan | nan |
| P1_groupe | REWEIGHT | FUSION_STACK | 0.1000 | 1 | 13361 | 0.8097 | 0.9000 | 0.0235 | nan | nan | nan |
| P1_groupe | REWEIGHT | FUSION_STACK | 0.1000 | toutes | 19333 | 0.8171 | 0.9000 | nan | 0.8236 | 0.0079 | 3411.0000 |
| P1_groupe | DEBIAS_REWEIGHT | FUSION_STACK | 0.0500 | 0 | 5972 | 0.9161 | 0.9500 | 0.5557 | nan | nan | nan |
| P1_groupe | DEBIAS_REWEIGHT | FUSION_STACK | 0.0500 | 1 | 13361 | 0.9354 | 0.9500 | 0.4733 | nan | nan | nan |
| P1_groupe | DEBIAS_REWEIGHT | FUSION_STACK | 0.0500 | toutes | 19333 | 0.9294 | 0.9500 | nan | 0.9959 | 0.0708 | 0.0000 |
| P1_groupe | DEBIAS_REWEIGHT | FUSION_STACK | 0.1000 | 0 | 5972 | 0.8634 | 0.9000 | 0.3037 | nan | nan | nan |
| P1_groupe | DEBIAS_REWEIGHT | FUSION_STACK | 0.1000 | 1 | 13361 | 0.8609 | 0.9000 | 0.1370 | nan | nan | nan |
| P1_groupe | DEBIAS_REWEIGHT | FUSION_STACK | 0.1000 | toutes | 19333 | 0.8616 | 0.9000 | nan | 0.8935 | 0.0357 | 2058.0000 |
| P2_temporel | BASE | FUSION_STACK | 0.0500 | 0 | 3950 | 0.2985 | 0.9500 | 0.1738 | nan | nan | nan |
| P2_temporel | BASE | FUSION_STACK | 0.0500 | 1 | 1638 | 0.9701 | 0.9500 | 0.2706 | nan | nan | nan |
| P2_temporel | BASE | FUSION_STACK | 0.0500 | toutes | 5588 | 0.4953 | 0.9500 | nan | 0.7634 | 0.3511 | 1322.0000 |
| P2_temporel | BASE | FUSION_STACK | 0.1000 | 0 | 3950 | 0.1668 | 0.9000 | 0.0623 | nan | nan | nan |
| P2_temporel | BASE | FUSION_STACK | 0.1000 | 1 | 1638 | 0.9322 | 0.9000 | 0.0683 | nan | nan | nan |
| P2_temporel | BASE | FUSION_STACK | 0.1000 | toutes | 5588 | 0.3912 | 0.9000 | nan | 0.5512 | 0.2903 | 2508.0000 |
| P2_temporel | REWEIGHT | FUSION_STACK | 0.0500 | 0 | 3950 | 0.3395 | 0.9500 | 0.2267 | nan | nan | nan |
| P2_temporel | REWEIGHT | FUSION_STACK | 0.0500 | 1 | 1638 | 0.9768 | 0.9500 | 0.2244 | nan | nan | nan |
| P2_temporel | REWEIGHT | FUSION_STACK | 0.0500 | toutes | 5588 | 0.5263 | 0.9500 | nan | 0.7946 | 0.3376 | 1148.0000 |
| P2_temporel | REWEIGHT | FUSION_STACK | 0.1000 | 0 | 3950 | 0.1749 | 0.9000 | 0.0714 | nan | nan | nan |
| P2_temporel | REWEIGHT | FUSION_STACK | 0.1000 | 1 | 1638 | 0.9469 | 0.9000 | 0.0493 | nan | nan | nan |
| P2_temporel | REWEIGHT | FUSION_STACK | 0.1000 | toutes | 5588 | 0.4012 | 0.9000 | nan | 0.5628 | 0.2871 | 2443.0000 |
| P2_temporel | DEBIAS_REWEIGHT | FUSION_STACK | 0.0500 | 0 | 3950 | 0.7304 | 0.9500 | 0.5863 | nan | nan | nan |
| P2_temporel | DEBIAS_REWEIGHT | FUSION_STACK | 0.0500 | 1 | 1638 | 0.9621 | 0.9500 | 0.5553 | nan | nan | nan |
| P2_temporel | DEBIAS_REWEIGHT | FUSION_STACK | 0.0500 | toutes | 5588 | 0.7983 | 0.9500 | nan | 0.9551 | 0.2112 | 0.0000 |
| P2_temporel | DEBIAS_REWEIGHT | FUSION_STACK | 0.1000 | 0 | 3950 | 0.6273 | 0.9000 | 0.3594 | nan | nan | nan |
| P2_temporel | DEBIAS_REWEIGHT | FUSION_STACK | 0.1000 | 1 | 1638 | 0.9335 | 0.9000 | 0.2827 | nan | nan | nan |
| P2_temporel | DEBIAS_REWEIGHT | FUSION_STACK | 0.1000 | toutes | 5588 | 0.7171 | 0.9000 | nan | 0.8801 | 0.1852 | 670.0000 |

## Choix du modèle servi

```json
{
 "rule": "DEBIAS_REWEIGHT si AP validation P1 >= BASE - 0.01, sinon BASE",
 "validation_ap": {
  "BASE": 0.9987202302520394,
  "REWEIGHT": 0.9986075416433398,
  "DEBIAS_REWEIGHT": 0.993659081703328
 },
 "served": "DEBIAS_REWEIGHT"
}
```

## Batterie de cohérence URL

| model | category | n | correct |
|---|---|---|---|
| URL | site_connu_accueil | 50 | 4 |
| URL | site_connu_connexion | 23 | 22 |
| URL | usurpation_marque | 15 | 15 |
| URL | usurpation_hebergement | 4 | 4 |
| URL | raccourcisseur | 2 | 2 |
| URL | sans_regle | 6 | 3 |
| URL+POP | site_connu_accueil | 50 | 50 |
| URL+POP | site_connu_connexion | 23 | 23 |
| URL+POP | usurpation_marque | 15 | 15 |
| URL+POP | usurpation_hebergement | 4 | 4 |
| URL+POP | raccourcisseur | 2 | 2 |
| URL+POP | sans_regle | 6 | 3 |

## Caractéristiques les plus liées à la source (P1, train)

| feature | nmi_benign | nmi_phishing | source_score |
|---|---|---|---|
| url__hosting_platform | 0.6694 | 0.0431 | 0.6694 |
| auto__ip_whois__network.country__len | 0.5769 | 0.0233 | 0.5769 |
| auto__dns__records__len | 0.5757 | 0.0235 | 0.5757 |
| tech__dns_records_count | 0.5757 | 0.0235 | 0.5757 |
| auto__ip_geo__continent__len | 0.5597 | 0.0243 | 0.5597 |
| auto__dns__records.NS__len | 0.5406 | 0.0309 | 0.5406 |
| auto__ip_whois__network__len | 0.5375 | 0.0122 | 0.5375 |
| auto__dns__records.A__len | 0.5262 | 0.0225 | 0.5262 |
| tech__whois_creation_date_present | 0.5239 | 0.0092 | 0.5239 |
| url__tld_length | 0.5184 | 0.0441 | 0.5184 |
| tech__whois_registrar_present | 0.5170 | 0.0082 | 0.5170 |
| tech__whois_expiration_date_present | 0.5124 | 0.0099 | 0.5124 |
| auto__ip_geo__zip__len | 0.4941 | 0.0241 | 0.4941 |
| auto__ip_geo__country__len | 0.4887 | 0.0161 | 0.4887 |
| tech__ports_open_ports_count | 0.4867 | 0.0500 | 0.4867 |
| auto__ports__open_ports__len | 0.4867 | 0.0500 | 0.4867 |
| auto__ports__resolved_ip__len | 0.4746 | 0.0145 | 0.4746 |
| auto__ip_whois__resolved_ip__len | 0.4715 | 0.0162 | 0.4715 |
| auto__whois__registrant_country__len | 0.4678 | 0.0072 | 0.4678 |
| auto__whois__dnssec__len | 0.4583 | 0.0102 | 0.4583 |
| auto__ip_whois__network.created__len | 0.4577 | 0.0263 | 0.4577 |
| auto__dns__domain__len | 0.4492 | 0.0054 | 0.4492 |
| auto__ip_geo__city__len | 0.4451 | 0.0262 | 0.4451 |
| auto__ip_geo__asn_text__len | 0.4386 | 0.0182 | 0.4386 |
| auto__ip_geo__region_name__len | 0.4356 | 0.0323 | 0.4356 |
