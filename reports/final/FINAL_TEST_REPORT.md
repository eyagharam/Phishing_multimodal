# Contrôles finaux et preuves

Actualisé en UTC : 2026-11-29T10:13:54.343550+00:00. Résultats FULL contrôlés : **PASS** ; validation scientifique : **PARTIAL**.

Les comptes effectifs sont dans [l’état des livrables](../SOUTENANCE_READINESS.md) et les reçus XML/JSON privés de finalisation. La syntaxe du notebook ne remplace pas son exécution dans un noyau propre. Les contrôles incluent intégrité des modèles, parité, modèles servis, nettoyage des exports et conservation des anciennes expériences.

Coordinateur :
```json
{
  "status": "PASS_AUTOMATED_DELIVERY",
  "stage": "automated_delivery_completed",
  "pid": 8804,
  "utc": "2026-11-29T10:08:11.060946+00:00",
  "coordinator_source_sha256": "86de2258ff3a283cd971df9d61344aec10042decf15bd54a6e223d0cc609ee02",
  "publication": {
    "status": "COMMITTED",
    "branch": "results-binome-v2-20261128",
    "commit": "a2380a9f43e540299b571e050c20e815000de01b",
    "files": 53,
    "results_directory": "resultats_a_renvoyer/v2_audite",
    "push_performed": false,
    "push_status": "BLOCKED_PERMISSION"
  },
  "scientific_validation": "PARTIAL",
  "human_rehearsal_measured": false,
  "final_new_PDF_pages_and_slides_need_agent_visual_review": true
}
```

Les tests synthétiques vérifient du logiciel, pas une généralisation réelle. Le FULL ne devient confirmé qu’après PASS des contrôles requis. Une répétition humaine de l’oral et l’inspection des nouvelles pages/diapositives restent des contrôles distincts.
