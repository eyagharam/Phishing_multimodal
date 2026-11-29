# Benchmark tabulaire local Linux

Cette alternative évite la dépendance native `winutils.exe` de Hadoop sous Windows. Elle emploie l’image Apache Spark officielle 4.0.1, figée par digest, Java 17 et Python 3.10. Les versions diffèrent de la tentative Windows ; aucune paire de temps ne mélange les deux environnements.

Depuis la racine sous PowerShell, avec Docker Desktop démarré :

```powershell
.\scripts\run_spark_linux.ps1
```

La commande utilise le cache canonique et le manifest du FULL déjà exécuté. Aucun poids ni réseau n’est chargé. Le projet est monté en lecture seule et seul un nouveau dossier de sortie est inscriptible. Le conteneur est limité à un CPU et 2 Gio de RAM ; Spark utilise `local[1]` et un heap de 512 Mio.

Le script réutilise les définitions immuables du benchmark : 4 fractions, 2 organisations Parquet et 3 répétitions pour chacun des 2 moteurs, soit 48 mesures. Lecture, contrôles, écriture Snappy et relecture avec égalité exacte sont chronométrés. Le démarrage de la JVM est enregistré séparément. Les caches OS ne sont pas contrôlés et l’ordre pandas puis Spark est fixe ; ce sont des limites à rapporter.

Une réussite ne prouve ni une scalabilité multi-nœuds, ni le débit de capture des sites, ni la supériorité de Spark sur de gros volumes. Les données privées restent locales. Conserver le `status.json`, les mesures et les empreintes de sortie de chaque tentative.

Image et définition officielle : [Apache Spark Docker](https://github.com/apache/spark-docker/blob/master/versions.json).
