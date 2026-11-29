# Validation temporelle

Le protocole initial reste NOT_FEASIBLE. Deux calendriers historiques de juin, définis avant leurs scores et purgés par groupes V2, sont examinés.

| calendar | seed | model | n | coverage | AP | recall | FPR | FP | FN |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | 42 | URL | 2662 | 0.981202 | 0.342953 | 0.772321 | 0.823848 | 1824 | 102 |
| 2 | 42 | HTML | 2662 | 0.981202 | 0.852547 | 0.821429 | 0.085818 | 190 | 80 |
| 2 | 42 | TECH | 2662 | 0.981202 | 0.635988 | 0.843750 | 0.227642 | 504 | 70 |
| 2 | 42 | FUSION_URL_HTML_TECH | 2662 | 0.981202 | 0.803559 | 0.908482 | 0.429088 | 950 | 41 |
| 2 | 43 | URL | 2662 | 0.981202 | 0.342953 | 0.772321 | 0.823848 | 1824 | 102 |
| 2 | 43 | HTML | 2662 | 0.981202 | 0.852547 | 0.821429 | 0.085818 | 190 | 80 |
| 2 | 43 | TECH | 2662 | 0.981202 | 0.635988 | 0.843750 | 0.227642 | 504 | 70 |
| 2 | 43 | FUSION_URL_HTML_TECH | 2662 | 0.981202 | 0.803559 | 0.908482 | 0.429088 | 950 | 41 |
| 5 | 42 | URL | 3075 | 0.984630 | 0.246113 | 0.198492 | 0.036608 | 98 | 319 |
| 5 | 42 | HTML | 3075 | 0.984630 | 0.927896 | 0.660804 | 0.004856 | 13 | 135 |
| 5 | 42 | TECH | 3075 | 0.984630 | 0.754087 | 0.560302 | 0.011207 | 30 | 175 |
| 5 | 42 | FUSION_URL_HTML_TECH | 3075 | 0.984630 | 0.842886 | 0.580402 | 0.005230 | 14 | 167 |
| 5 | 43 | URL | 3075 | 0.984630 | 0.246113 | 0.198492 | 0.036608 | 98 | 319 |
| 5 | 43 | HTML | 3075 | 0.984630 | 0.927896 | 0.660804 | 0.004856 | 13 | 135 |
| 5 | 43 | TECH | 3075 | 0.984630 | 0.762160 | 0.494975 | 0.013821 | 37 | 201 |
| 5 | 43 | FUSION_URL_HTML_TECH | 3075 | 0.984630 | 0.842598 | 0.635678 | 0.008218 | 22 | 145 |

RQ2 reste PARTIAL : l’expérience légère compare trois modalités classiques réelles, pas les quatre encodeurs et M2 temporels. Les fenêtres se chevauchent et ne sont pas deux réplications indépendantes. Les horodatages natifs et les durées négatives demandent clarification.
