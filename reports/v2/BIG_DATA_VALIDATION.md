# RQ3 — preuves effectivement disponibles

L’échec Windows initial et le microtest JVM sont historiques. Une comparaison locale Linux est déjà exécutée avec 48 mesures : 24 pandas/PyArrow et 24 Spark, quatre fractions, deux scénarios, trois répétitions et égalité exacte après relecture. Le démarrage JVM est mesuré séparément.

À 67 501 lignes, les médianes sont 0,5236 s contre 2,2456 s sans partitionnement, et 0,9439 s contre 8,5762 s avec partitionnement. Les temps Windows ne sont pas appariés aux temps Linux. Les caches OS et l’ordre des moteurs ne sont pas contrôlés. Le corpus/cache tabulaire est identique ; cette preuve reste valable pour ce périmètre de traitement et n’est pas un coût de capture multimodale ni une preuve multi-nœuds. Voir reports/validation_soutenance/spark_pandas_measurements.csv et spark_status.json.

Cluster multi-exécuteurs : BLOCKED_RESOURCE. La réexécution inutile du benchmark n’est pas prioritaire sur la correction des modèles.
