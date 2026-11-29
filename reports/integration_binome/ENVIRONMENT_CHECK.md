# Environnement isolé vérifié

Python utilisé : `PhiShark-Binome-V2/.venv/Scripts/python.exe`, **Python 3.12.11**. Python 3.14 n’est pas requis et n’est pas validé localement. `my_env` n’est pas modifié. `pip check` : PASS. Imports réels : torch 2.15.0+cpu, torchvision 0.29.2+cpu, OpenCLIP 4.2.2, PySpark 4.0.5, scikit-learn 1.8.0, pandas 3.1.1, PyArrow 26.0.1. Java 17 est présent. Les versions exactes sont dans le freeze du worktree.

Les poids publics laion/CLIP-ViT-B-32-laion2B-s34B-b79K sont chargés : 151 277 313 paramètres ; 71 vecteurs de prompts de 512 valeurs. CPU seulement. Le corpus est connecté par jonction vers le répertoire original, sans copie ni mutation. L’inventaire de 600 archives (300 par classe) ne signale aucune erreur.

Machine mesurée au lancement :

```json
{
  "python": "3.12.11 | packaged by Anaconda, Inc. | (main, Jun  5 2025, 12:58:53) [MSC v.1929 64 bit (AMD64)]",
  "platform": "Windows-11-10.0.26300-SP0",
  "cpu_logical": 8,
  "ram_total_gb": 8.36,
  "ram_available_gb": 0.77,
  "disk_free_gb": 5.59,
  "java": true,
  "torch": "2.15.0+cpu",
  "sklearn": "1.8.0",
  "open_clip": "4.2.2",
  "pyspark": "4.0.5",
  "pyarrow": "26.0.1"
}
```

Paramètres adaptés : deux workers, lots CLIP de quatre, deux threads, mémoire Spark 1g. Les processus d’extraction, CLIP, entraînement et Spark sont séparés. Le superviseur empêche seulement la veille automatique pendant son exécution ; aucun réglage permanent n’est changé.
