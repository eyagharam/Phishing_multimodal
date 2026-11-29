# Calibration et politiques V2

Les seuils max-F1, FPR≤5 %, rappel≥90 % et coût FP=FN sont calculés uniquement sur calibration. Les objectifs conjoints sont marqués NON_ATTAINED lorsqu’ils sont incompatibles.

| model | joint_target | max_f1 | fpr05 | recall90 | cost_equal |
| --- | --- | --- | --- | --- | --- |
| U1_char_tfidf_C0p5 | NON_ATTAINED | 0.507830 | 0.606812 | 0.288800 | 0.545077 |
| U1_char_tfidf_C2p0 | NON_ATTAINED | 0.516069 | 0.661270 | 0.255218 | 0.577726 |
| U1_lexical_hgb | NON_ATTAINED | 0.374160 | 0.699004 | 0.300140 | 0.507297 |
| U1_CNN_V2 | NON_ATTAINED | 0.600556 | 0.815223 | 0.336962 | 0.633876 |

## Calibration probabiliste distincte

{
  "candidate": "U1_char_tfidf_C2p0",
  "fit_n": 12203,
  "assessment_n": 12086,
  "Brier_raw": 0.11584208188808566,
  "Brier_platt": 0.1148060564149224,
  "deployed": false,
  "scope": "Group-separated split of external calibration; diagnostic only"
}

Platt est ajusté sur une moitié groupée de calibration et évalué sur l’autre ; il reste diagnostique et n’est pas déployé comme probabilité certifiée. Une zone d’abstention n’est pas validée ; les erreurs restent dans les métriques globales.
