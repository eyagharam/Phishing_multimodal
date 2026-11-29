# Test externe URL tenu à l’écart

Candidat autonome sélectionné sur validation : `U1_char_tfidf_C2p0`. Les modèles et seuils ont été gelés avant l’ouverture du test. Le marqueur et son empreinte sont conservés. Aucun choix n’est révisé en fonction de ces résultats.

| dataset | model | policy | n | AP | ROC_AUC | precision | recall | FPR | FNR | FP | FN |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UCI967 | U1_char_tfidf_C2p0 | fpr05 | 32652 | 0.893075 | 0.899979 | 0.931186 | 0.661590 | 0.031540 | 0.338410 | 626 | 4333 |
| UCI967 | U1_V1 | historical_primary | 32652 | 0.711671 | 0.735293 | 0.437934 | 0.895501 | 0.741435 | 0.104499 | 14716 | 1338 |
| PhreshPhish | U1_char_tfidf_C2p0 | fpr05 | 7407 | 0.950612 | 0.942143 | 0.942803 | 0.735681 | 0.053349 | 0.264319 | 180 | 1066 |
| PhreshPhish | U1_V1 | historical_primary | 7407 | 0.718724 | 0.652376 | 0.554199 | 0.934292 | 0.898340 | 0.065708 | 3031 | 265 |

[UCI PhiUSIIL 967](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset), Prasad & Chandra (2024), CC BY 4.0. Les labels natifs sont inversés pour adopter 1=phishing. Les domaines historiques et les adresses de débogage connues sont exclus ; les suffixes privés préservent les locataires. UCI présente seulement des racines HTTPS parmi ses bénins : sa bonne performance ne suffit pas pour les chemins légitimes profonds.

[PhreshPhish](https://huggingface.co/datasets/phreshphish/phreshphish), CC BY 4.0 pour la recherche anti-phishing, apporte des URL profondes réelles. Les trois premiers shards de chaque split natif constituent un échantillon de convenance, pas un tirage représentatif global. URL/labels/dates sont lus par plages Parquet ; aucun site n’est visité. Les domaines et préfixes de tout PhiShark et de tout UCI sont exclus ; le test natif exclut aussi tout groupe du développement Phresh. Sa calibration est séparée ; les deux tests sont ouverts après le même gel.

L’enrichissement et la pondération racine/profondeur ont été décidés sur la composition du train avant les nouveaux fits et avant les scores finaux. Ces tests ne sont ni prospectifs ni des vérités terrain revérifiées en ligne. Les gains ne sont pas attribués à l’architecture seule.

**Multimodal externe : BLOCKED_DATA pour les quatre modalités.** Aucune capture n’est simulée.
