# Comparaison des candidats unimodaux V2

Validation uniquement ; les populations interne et externe sont indiquées séparément. Les diagnostics ne sont pas des candidats de sélection.

| model | population | n | AP | prevalence | inference_seconds | training_seconds | candidate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| diagnostic_length_only | internal | 6023 | 0.756244 | 0.437822 | 0.850320 | 0.739082 | False |
| diagnostic_length_only | external | 33076 | 0.728954 | 0.407456 | 3.884854 | 0.739082 | False |
| diagnostic_host | internal | 6023 | 0.854950 | 0.437822 | 0.727315 | 10.934362 | False |
| diagnostic_host | external | 33076 | 0.884514 | 0.407456 | 3.616659 | 10.934362 | False |
| diagnostic_path | internal | 6023 | 0.704558 | 0.437822 | 0.224793 | 2.838241 | False |
| diagnostic_path | external | 33076 | 0.559282 | 0.407456 | 1.871466 | 2.838241 | False |
| diagnostic_query | internal | 6023 | 0.469739 | 0.437822 | 0.564280 | 5.771038 | False |
| diagnostic_query | external | 33076 | 0.435837 | 0.407456 | 3.017596 | 5.771038 | False |
| negative_shuffled_train_labels | internal | 6023 | 0.376981 | 0.437822 | 1.239636 | 26.568066 | False |
| negative_shuffled_train_labels | external | 33076 | 0.384424 | 0.407456 | 7.061306 | 26.568066 | False |
| U4_hgb_values | internal | 6023 | 0.984281 | 0.437822 | 0.171735 | 1.861255 | True |
| U4_lr_values | internal | 6023 | 0.844535 | 0.437822 | 0.013459 | 0.335670 | True |
| diagnostic_technical_masks | internal | 6023 | 0.692502 | 0.437822 | 0.012045 | 0.274077 | False |
| diagnostic_capture_quality | internal | 6023 | 0.742736 | 0.437822 | 0.055607 | 0.599064 | False |
| U1_char_tfidf_C0p5 | internal | 6023 | 0.942271 | 0.437822 | nan | 17.494247 | True |
| U1_char_tfidf_C0p5 | external | 33076 | 0.899132 | 0.407456 | nan | 17.494247 | True |
| U1_char_tfidf_C0p5 | phresh | 1225 | 0.959534 | 0.498776 | nan | 17.494247 | True |
| U1_char_tfidf_C2p0 | internal | 6023 | 0.952974 | 0.437822 | nan | 17.090269 | True |
| U1_char_tfidf_C2p0 | external | 33076 | 0.898793 | 0.407456 | nan | 17.090269 | True |
| U1_char_tfidf_C2p0 | phresh | 1225 | 0.960257 | 0.498776 | nan | 17.090269 | True |
| U1_lexical_hgb | internal | 6023 | 0.796449 | 0.437822 | nan | 11.960598 | True |
| U1_lexical_hgb | external | 33076 | 0.787316 | 0.407456 | nan | 11.960598 | True |
| U1_lexical_hgb | phresh | 1225 | 0.847978 | 0.498776 | nan | 11.960598 | True |
| negative_shuffled_train_labels_enriched | internal | 6023 | 0.410653 | 0.437822 | nan | 19.092960 | False |
| negative_shuffled_train_labels_enriched | external | 33076 | 0.424096 | 0.407456 | nan | 19.092960 | False |
| negative_shuffled_train_labels_enriched | phresh | 1225 | 0.498050 | 0.498776 | nan | 19.092960 | False |

## Entraînements neuronaux

| model | best_epoch | validation_selection_AP | training_seconds | parameters |
| --- | --- | --- | --- | --- |
| U1 | 5 | 0.932964 | 393.058616 | 15113 |
| U2 | 8 | 0.963072 | 653.763295 | 392993 |
| U4 | 3 | 0.959585 | 12.997817 | 4865 |
| U4_values_mlp | 10 | 0.954767 | 24.732532 | 3521 |
| U3 | 8 | 0.559638 | 1499.430032 | 11561 |

La branche CNN URL de la fusion et le candidat URL autonome sélectionné ne sont pas confondus. Une baseline classique peut être retenue pour l’URL seule sans être rebaptisée CNN. U3 préentraîné et le cache 128px sont conditionnés au budget mesuré dans image_pilot.json.
