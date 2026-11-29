# Seuils, calibration et abstention

Actualisé en UTC : 2026-11-29T10:13:54.343550+00:00. Résultats FULL contrôlés : **PASS** ; validation scientifique : **PARTIAL**.

Trois notions séparées : seuil de décision, calibration probabiliste et ensemble conforme. Les scores restent bruts dans l’application. Objectifs FPR≤5 % et rappel≥90 % : souhaités, non garantis ; la politique n’est pas retouchée à partir des erreurs de test. La calibration conforme du pack est distincte et utilise des maxima par groupe. L’échangeabilité n’est pas établie sous changement de source. Les taux sont empiriques, sans promesse inconditionnelle de sécurité.

| protocol | model | alpha | calibration_groups | coverage_guarantee_established | mean_set_size | empty_sets | decided_fraction | error_when_decided | set_coverage | abstentions | n |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P1_groupe | FUSION_STACK | 0.050000 | 2456 | False | 0.904309 | 1850 | 0.904309 | 0.013899 | 0.891740 | 1850 | 19333 |
| P1_groupe | FUSION_STACK | 0.020000 | 2456 | False | 0.986086 | 269 | 0.986086 | 0.044429 | 0.942275 | 269 | 19333 |
| P2_temporel | FUSION_STACK | 0.050000 | 2125 | False | 0.733178 | 1491 | 0.733178 | 0.292653 | 0.518611 | 1491 | 5588 |
| P2_temporel | FUSION_STACK | 0.020000 | 2125 | False | 0.996958 | 17 | 0.996958 | 0.335308 | 0.662670 | 17 | 5588 |

