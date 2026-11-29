# Smoke test réel isolé

État courant : **PASS**.

```json
{
  "status": "PASS",
  "phase": "smoke",
  "n": 2000,
  "elapsed_seconds": 166.10768866539001
}
```

Le test synthétique n’est pas une preuve scientifique. Les tests préliminaires corrigés donnent 38 PASS et un test optionnel ignoré, auxquels s’ajoutent cinq tests hors ligne réussis ; le split temporel synthétique devient correctement infaisable sous les familles renforcées (une seule observation future), sans affaiblir ces familles pour satisfaire l’ancien test.

Données/cache : `data/processed/smoke_binome`. Résultats : `resultats_smoke_binome`. CSV, images et modèles réels restent séparés du FULL. La barrière FULL exige toutes les étapes OK, une représentation CLIP non vide et les modèles attendus.

## Mesures réellement disponibles

| protocol | seed | model | n | AP | precision | recall | FPR | FNR | TP | FP | FN | TN |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1_groupe | 0 | URL | 274 | 0.9300496022162105 | 0.8888888888888888 | 0.759493670886076 | 0.12931034482758622 | 0.240506329113924 | 120 | 15 | 38 | 101 |
| P1_groupe | 0 | URL+POP | 274 | 0.9303173124474722 | 0.9090909090909091 | 0.759493670886076 | 0.10344827586206896 | 0.240506329113924 | 120 | 12 | 38 | 104 |
| P1_groupe | 0 | HTML | 274 | 0.9270441709252593 | 0.8701298701298701 | 0.8481012658227848 | 0.1724137931034483 | 0.15189873417721522 | 134 | 20 | 24 | 96 |
| P1_groupe | 0 | TEXT | 274 | 0.9298781912458414 | 0.8633540372670807 | 0.879746835443038 | 0.1896551724137931 | 0.120253164556962 | 139 | 22 | 19 | 94 |
| P1_groupe | 0 | TECH | 274 | 0.9775388665621032 | 0.9696969696969697 | 0.810126582278481 | 0.034482758620689655 | 0.189873417721519 | 128 | 4 | 30 | 112 |
| P1_groupe | 0 | IMAGE | 274 | 0.7376621601986261 | 0.6887417218543046 | 0.6582278481012658 | 0.4051724137931034 | 0.3417721518987342 | 104 | 47 | 54 | 69 |
| P1_groupe | 0 | FUSION_STACK | 274 | 0.9906692325145487 | 0.9655172413793104 | 0.8860759493670886 | 0.04310344827586207 | 0.11392405063291144 | 140 | 5 | 18 | 111 |
| P1_groupe | 0 | FUSION_STACK_NOTEXT | 274 | 0.9874257936204492 | 0.9657534246575342 | 0.8924050632911392 | 0.04310344827586207 | 0.10759493670886078 | 141 | 5 | 17 | 111 |
| P1_groupe | 0 | FUSION_STACK_POP | 274 | 0.9903019200791073 | 0.9605263157894737 | 0.9240506329113924 | 0.05172413793103448 | 0.07594936708860756 | 146 | 6 | 12 | 110 |
| P1_groupe | 0 | FUSION_MEAN | 274 | 0.9857869018639198 | 0.934640522875817 | 0.9050632911392406 | 0.08620689655172414 | 0.09493670886075944 | 143 | 10 | 15 | 106 |
| P1_groupe | 0 | FUSION_EARLY | 274 | 0.98988208893271 | 0.95625 | 0.9683544303797469 | 0.0603448275862069 | 0.03164556962025311 | 153 | 7 | 5 | 109 |
| P2_temporel | 0 | URL | 182 | 0.39652424747991355 | 0.3684210526315789 | 0.8166666666666667 | 0.6885245901639344 | 0.18333333333333335 | 49 | 84 | 11 | 38 |
| P2_temporel | 0 | HTML | 182 | 0.747490566066478 | 0.408 | 0.85 | 0.6065573770491803 | 0.15000000000000002 | 51 | 74 | 9 | 48 |
| P2_temporel | 0 | TEXT | 182 | 0.7609424162132628 | 0.6025641025641025 | 0.7833333333333333 | 0.2540983606557377 | 0.21666666666666667 | 47 | 31 | 13 | 91 |
| P2_temporel | 0 | TECH | 182 | 0.6746199313969546 | 0.46956521739130436 | 0.9 | 0.5 | 0.09999999999999998 | 54 | 61 | 6 | 61 |
| P2_temporel | 0 | IMAGE | 182 | 0.524034780736512 | 0.3669064748201439 | 0.85 | 0.7213114754098361 | 0.15000000000000002 | 51 | 88 | 9 | 34 |
| P2_temporel | 0 | FUSION_STACK | 182 | 0.7722645578934416 | 0.4461538461538462 | 0.9666666666666667 | 0.5901639344262295 | 0.033333333333333326 | 58 | 72 | 2 | 50 |
| P2_temporel | 0 | FUSION_STACK_NOTEXT | 182 | 0.7467404478037362 | 0.48623853211009177 | 0.8833333333333333 | 0.45901639344262296 | 0.1166666666666667 | 53 | 56 | 7 | 66 |
| P2_temporel | 0 | FUSION_MEAN | 182 | 0.676772127749297 | 0.46153846153846156 | 0.9 | 0.5163934426229508 | 0.09999999999999998 | 54 | 63 | 6 | 59 |
| P2_temporel | 0 | FUSION_EARLY | 182 | 0.7432104801250542 | 0.4830508474576271 | 0.95 | 0.5 | 0.050000000000000044 | 57 | 61 | 3 | 61 |

Les lignes P1 et P2 peuvent concerner des populations différentes. La cohorte commune aligne les modalités à l’intérieur de chaque protocole ; elle ne rend pas les versions ou protocoles directement comparables. Les graines 0/1/2 changent à la fois les partitions et le modèle ; la graine 0 utilise trois plis OOF, les autres deux. Leur dispersion ne mesure donc pas uniquement l’aléa d’initialisation.

completed_validation.json : **PASS_TECHNICAL_CHECKS**.

inference_parity.json : **PASS_TECHNICAL_PARITY**.

served_bundle_verification.json : **PASS_SERVED_BUNDLE_MATCHES_P1**.

share_review.json : **PASS_SHARE_REVIEW**.
