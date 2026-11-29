# RQ3 : coût et scalabilité locale

Actualisé en UTC : 2026-11-29T10:13:54.343550+00:00. Résultats FULL contrôlés : **PASS** ; validation scientifique : **PARTIAL**.

Trois moteurs, fractions 5/10/25/50 %, trois répétitions prévues. JVM séparée, même extraction et écriture Parquet driver, ordre fixe, caches non purgés. 

| engine | fraction | n | mean | std | count | speedup_descriptif |
|---|---|---|---|---|---|---|
| python_multiprocessing | 0.050000 | 3375 | 31.664195 | 1.219525 | 3 | 1.620858 |
| python_multiprocessing | 0.100000 | 6750 | 63.988599 | 0.406615 | 3 | 1.750747 |
| python_multiprocessing | 0.250000 | 16875 | 159.948624 | 3.180012 | 3 | 1.821115 |
| python_multiprocessing | 0.500000 | 33750 | 372.707924 | 69.170957 | 3 | 1.597830 |
| python_sequential | 0.050000 | 3375 | 51.323159 | 8.567535 | 3 | 1.000000 |
| python_sequential | 0.100000 | 6750 | 112.027860 | 7.331443 | 3 | 1.000000 |
| python_sequential | 0.250000 | 16875 | 291.284917 | 2.955940 | 3 | 1.000000 |
| python_sequential | 0.500000 | 33750 | 595.524076 | 4.934798 | 3 | 1.000000 |
| spark_local | 0.050000 | 3375 | 42.137276 | 3.192194 | 3 | 1.217999 |
| spark_local | 0.100000 | 6750 | 68.941377 | 4.151607 | 3 | 1.624973 |
| spark_local | 0.250000 | 16875 | 180.175132 | 5.481100 | 3 | 1.616677 |
| spark_local | 0.500000 | 33750 | 333.653727 | 16.774804 | 3 | 1.784857 |


![Temps et débit selon volume](RQ3_scalability.png)

L’équivalence exacte est vérifiée sur un pilote de 16 archives, pas chaque fraction. La mémoire RSS échantillonnée peut compter des pages partagées plusieurs fois. Le benchmark Linux historique de 48 mesures porte sur un autre périmètre ; ne pas fusionner ces séries. Aucune preuve de scalabilité multi-nœuds.
