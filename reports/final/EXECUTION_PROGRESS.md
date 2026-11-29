# Finalisation : preuves et étapes

Actualisé en UTC : 2026-11-29T10:13:54.343550+00:00. Résultats FULL contrôlés : **PASS** ; validation scientifique : **PARTIAL**.

Le FULL existant est conservé ; aucun second FULL n’est lancé.

Registre disponible : 139 lignes de métriques. Mesures RQ3 écrites : 36 / 36. Ces compteurs ne remplacent pas les contrôles finaux.

```json
{
  "full": {
    "status": "PASS",
    "phase": "full",
    "n": 67501,
    "elapsed_seconds": 18879.962748527527
  },
  "completion": {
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
}
```

Les étapes lourdes et leurs durées sont dans le status du pack. Les logs détaillés restent privés dans le worktree. Les autres rapports de ce dossier synthétisent les preuves existantes ; un état PARTIAL ne devient pas PASS par rédaction.

Voir [suivi détaillé](../integration_binome/EXECUTION_PROGRESS.md), [état des livrables](../SOUTENANCE_READINESS.md) et [synthèse FULL](../integration_binome/FINAL_SCIENTIFIC_SYNTHESIS.md).
