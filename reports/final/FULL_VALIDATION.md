# Validation de l’exécution FULL

Actualisé en UTC : 2026-11-29T10:13:54.343550+00:00. Résultats FULL contrôlés : **PASS** ; validation scientifique : **PARTIAL**.

Corpus : 67 502 scans bruts, une quarantaine, 67 501 admissibles. CLIP 512 dimensions et 55 indices de marque. Le FULL et le smoke 2 000 observations ont des chemins distincts. Les contrôles effectuent l’audit des effectifs, IDs, groupes, matrices, métriques, dates, sources, seuils et dimensions.

**audited_gate.json**
```json
{
  "status": "PASS",
  "phase": "full",
  "n": 67501,
  "clip_rows": 67501,
  "identity_groups": 32750,
  "all_stages_completed": true,
  "scientific_status": "PARTIAL",
  "note": "Execution gate only: not a security certificate; group families, source shift and conformal assumptions remain explicit"
}
```

**inference_parity.json**
```json
{
  "status": "PASS_TECHNICAL_PARITY",
  "real_captures": 2,
  "max_probability_difference": 1.5361046698417029e-09,
  "tolerance": 0.0001,
  "capture_timestamp_used": true,
  "clip_quantization_matched": true,
  "security_validation": false,
  "individual_identifiers_exported": false,
  "bundle_sha256": "111d0fafb80f5b89dcfb310196d0aef2298a25628482ee575479d2237282d252",
  "inference_adapter_sha256": "3859a109238cc8aa440cb0123039e41b393472225994a5f2ff0b1cef59b06dd1"
}
```

**served_bundle_verification.json**
```json
{
  "status": "PASS_SERVED_BUNDLE_MATCHES_P1",
  "phase": "full",
  "test_rows": 19333,
  "exported_heads": 6,
  "cohort_comparisons": 12,
  "max_metric_difference": 0.0,
  "bundle_sha256": "111d0fafb80f5b89dcfb310196d0aef2298a25628482ee575479d2237282d252",
  "inference_adapter_sha256": "3859a109238cc8aa440cb0123039e41b393472225994a5f2ff0b1cef59b06dd1",
  "metrics_sha256": "360cb8ada8d5e1036d8c125b20ef9a999d89471d9d35c32fbf6c680ee072b509",
  "individual_identifiers_exported": false,
  "common_plot_sha256": "9d8521a25dd902e3081446d39618bdbb58122ecf108fd46787c9579db20b172b"
}
```

**rq3_equivalence_pilot.json**
```json
{
  "status": "PASS_PILOT_EQUIVALENCE",
  "real_scans": 16,
  "engines": [
    "python_sequential",
    "python_multiprocessing",
    "spark_local"
  ],
  "all_columns_exactly_equal": true,
  "result_sha256": "abc8d5f64c893651dc885b9ab069d92d41a91e3bb0259143e0eabd6931491d83",
  "scope": "16 real scans only; not a checksum of every timed FULL fraction",
  "timing_scope": "Timed pack writes pandas Parquet on driver for all engines; Spark JVM startup reported separately; local machine, not distributed cluster",
  "experiment_signature": "e434849606e87950abc2a1755d57ae87d9086c7f4d7b8257684fe934cd254ac4"
}
```

**rq3_memory_scope.json**
```json
{
  "status": "PASS_SAMPLED_MEMORY",
  "expected_measurements": 36,
  "observed_measurements": 36,
  "scope": "Sum of process-tree RSS sampled about once per second, aligned using CSV write time minus measured duration. Shared pages may be counted twice. Observed peaks, not exact private-memory maxima.",
  "ambiguous_completion_intervals": false,
  "benchmark_code_unchanged": true,
  "sampler_sha256": "b49adfeb1eeb510f6c90c8a89d181866f9f5f830dd603a9401e5e681379a9c6a",
  "experiment_signature": "e434849606e87950abc2a1755d57ae87d9086c7f4d7b8257684fe934cd254ac4"
}
```

Le contrôle du bundle recalcule les métriques P1 des six têtes exportées. La parité de prétraitement porte sur deux captures réelles ; l’équivalence des moteurs sur 16. Ces contrôles techniques ne certifient pas la généralisation. Sources détaillées : [validation du pack](../integration_binome/FULL_EXECUTION_STATUS.md).
