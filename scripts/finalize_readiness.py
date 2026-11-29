"""Publish aggregate readiness evidence without changing trained scientific results."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf8', newline='\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--temporal-dir', type=Path, required=True)
    parser.add_argument('--spark-dir', type=Path, required=True)
    args = parser.parse_args()
    temporal = read(args.temporal_dir / 'summary.json')
    spark = read(args.spark_dir / 'status.json')
    suite = ET.parse(ROOT / 'artifacts/soutenance_readiness/tests.xml').getroot().find('testsuite')
    assert suite is not None and int(suite.attrib['failures']) == int(suite.attrib['errors']) == 0
    tests = int(suite.attrib['tests'])
    notebook = ROOT / 'notebooks/PhiShark2026_FINAL.ipynb'
    presentation = read(ROOT / 'artifacts/verification/presentation_test.json')
    assert presentation['status'] == 'PASS' and presentation['notebook'] == notebook.relative_to(ROOT).as_posix()
    with urllib.request.urlopen('http://127.0.0.1:8502/_stcore/health', timeout=10) as response:
        health = response.read().decode().strip()
    assert health == 'ok'
    target = ROOT / 'reports/validation_soutenance'
    target.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(args.temporal_dir / 'class_counts.csv', target / 'temporal_class_counts.csv')
    write(target / 'temporal_summary.json', json.dumps(temporal, ensure_ascii=False, indent=2))
    # Do not publish local process IDs or process inventories.
    safe_spark = {k: v for k, v in spark.items() if k != 'resources'}
    safe_spark['resources'] = {k: v for k, v in spark.get('resources', {}).items() if k != 'processes'}
    write(target / 'spark_status.json', json.dumps(safe_spark, ensure_ascii=False, indent=2))
    candidates = [p for p in temporal['protocols'] if p['status'] == 'POTENTIALLY_FEASIBLE']
    with (args.spark_dir / 'measurements.csv').open(encoding='utf8', newline='') as stream:
        measures = list(csv.DictReader(stream))
    measured = [r for r in measures if r.get('status') == 'MEASURED']
    spark_measured = [r for r in measured if r['engine'] == 'spark_local']
    complete = spark['status'] == 'PASS' and len(spark_measured) == 24 and len(measured) == 48
    if complete:
        shutil.copyfile(args.spark_dir / 'measurements.csv', target / 'spark_pandas_measurements.csv')
    status = dict(date='2026-11-27', tests_passed=tests, interface_health=health,
                  presentation= presentation['status'], notebook=notebook.relative_to(ROOT).as_posix(),
                  notebook_sha256=hashlib.sha256(notebook.read_bytes()).hexdigest(),
                  temporal_original_reproduced=temporal['original_reproduced'],
                  temporal_candidates=[p['protocol'] for p in candidates],
                  temporal_models_trained=False, temporal_generalization_demonstrated=False,
                  paired_spark_benchmark_complete=complete, spark_status=spark['status'],
                  model_changes=False, threshold_changes=False, label_changes=False)
    write(target / 'readiness.json', json.dumps(status, ensure_ascii=False, indent=2))
    windows = '\n'.join(f"| {p['protocol']} | {p['retained']} | {p['purged']} | {p['status']} |" for p in temporal['protocols'])
    spark_text = ('La comparaison Linux locale comporte **48 mesures**, soit 24 par moteur, '
                  'avec relecture et égalité exacte des tables. Les versions et le périmètre sont consignés dans les fichiers joints. '
                  'Le démarrage JVM est séparé ; il ne s’agit ni d’un cluster ni du coût de capture/extraction des archives.'
                  if complete else
                  'Le démarrage de Spark et un calcul synthétique ont réussi sous Windows. Le benchmark réel a ensuite échoué '
                  'lors de l’écriture Parquet : `HADOOP_HOME` / `winutils.exe` absent. Aucun ratio de vitesse n’est déduit de cette tentative. '
                  'Le statut de la tentative complémentaire est `' + spark['status'] + '`.')
    document = f'''# Préparation de la soutenance — vérifications du 27 novembre 2026

## Corrections et contrôles terminés

- L’unique notebook actif est `notebooks/PhiShark2026_FINAL.ipynb`. L’interface, les tests et les guides suivent ce nom.
- **{tests} tests passent** : inférence URL, capture réelle, 22 combinaisons, modalités absentes, fichiers invalides, cohérence des sorties et intégrité des poids.
- Le mode `PRESENTATION` s’exécute en noyau neuf : 225 cellules, 122 de code, 28 configurations et 13 212 scans communs. L’import des réseaux est interdit pendant cette vérification.
- L’interface locale répond sur `http://127.0.0.1:8502`. Les tests vérifient aussi la soumission d’une URL et la concordance d’une capture avec le FULL sauvegardé.
- Les résultats, labels, seuils, checkpoints et partitions du FULL initial sont conservés.

## RQ1 — apport multimodal établi sur le benchmark interne

Sur les mêmes 13 212 scans, M1 a une AP de 0,972201 et M2 de 0,978963. M1 produit 807 FP / 390 FN ; M2 141 FP / 1 006 FN. M2 évite donc 666 fausses alertes mais manque 616 phishing supplémentaires au seuil figé. L’intervalle de différence d’AP contient zéro : aucune supériorité universelle de M2 n’est affirmée. Ces valeurs ne sont pas changées par les corrections de présentation.

## RQ2 — protocole initial reproduit, fenêtres candidates identifiées

L’audit reproduit exactement le protocole initial : 22 064 scans purgés et une calibration avec 0 bénin / 1 511 phishing. Il reste `NOT_FEASIBLE` pour le compromis binaire prévu. Cela ne signifie pas que toute expérience temporelle est impossible.

Cinq calendriers fixés sans score de modèle ont été examinés : entraînement encodeurs avant une date de juin, puis quatre rôles successifs de trois jours. Les composantes d’identités brutes traversant les rôles sont purgées. Le statut candidat exige au moins 50 observations de chaque classe dans chaque rôle.

| Calendrier | Conservés | Purgés | Faisabilité de composition |
|---|---:|---:|---|
{windows}

`calendar_2` utilise les frontières du 2, 5, 8 et 11 juin UTC, avec une fin exclusive le 14 juin. `calendar_5` utilise les 5, 8, 11 et 14 juin, avec fin exclusive le 17 juin. Ces deux calendriers sont **des candidats, pas des modèles validés**. Ils se chevauchent et ne constituent pas deux réplications indépendantes. Les prévalences changent fortement ; consulter `validation_soutenance/temporal_class_counts.csv`.

Avant entraînement : clarifier la signification des dates avec le producteur, contrôler les familles quasi identiques et les collisions après encodage, figer les fenêtres et refaire les vocabulaires/prétraitements sur le train seulement. Les embeddings groupés existants ne prouvent pas une généralisation temporelle. Aucun réseau n’a été réentraîné par cet audit et aucun test ne sélectionne un seuil ou une fenêtre.

La source reste entièrement associée à la classe et toutes les durées calculées fin−début restent négatives. Une séparation chronologique à elle seule ne corrige pas ces biais.

## RQ3 — coût tabulaire et limites d’environnement

Le résultat initial `BLOCKED_RESOURCE` est conservé comme historique. Une tentative séparée a permis de démarrer la JVM ; sous Windows, l’écriture réelle a ensuite révélé la dépendance native Hadoop manquante. Le microtest synthétique de 10 000 lignes est un diagnostic d’environnement, pas une mesure du dataset.

{spark_text}

Le détail de l’expérience complémentaire est dans `validation_soutenance/spark_status.json`. Les mesures comparables, lorsqu’elles existent, sont dans `spark_pandas_measurements.csv`. Les anciens temps Windows pandas ne doivent pas être appariés à des temps Linux : chaque comparaison utilise les deux moteurs dans le même environnement.

## Démonstration à préparer

1. Lancer `LANCER_INTERFACE.ps1`, puis ouvrir `http://127.0.0.1:8502`.
2. Montrer l’inférence URL, puis une capture locale et M1/M2 ; préciser les modalités disponibles et les seuils figés.
3. Montrer le tableau des 28 configurations et le compromis FP/FN.
4. Garder le PDF et le notebook `PRESENTATION` comme support hors entraînement.

## Conditions restantes pour la validation scientifique

- Valider avec l’enseignante le périmètre attendu pour RQ2 et RQ3 ; la décision académique lui appartient.
- Confirmer le sens des timestamps et revoir humainement les captures litigieuses, sans modifier automatiquement les labels.
- Réaliser les expériences temporelles candidates uniquement après les contrôles d’indépendance et avec de nouveaux apprentissages historiques.
- Définir à l’avance les coûts d’erreur et le rappel visé ; sélectionner modèles et seuils sur historique, puis évaluer une collecte indépendante scellée.
- Préparer l’oral à deux, répéter la démonstration et vérifier les métadonnées institutionnelles de la couverture.

Ces points sont des limites et des travaux futurs explicites ; une correction documentaire ne peut pas remplacer une nouvelle collecte ou une expérience non exécutée.
'''
    write(ROOT / 'reports/SOUTENANCE_READINESS.md', document)
    print(json.dumps(status, ensure_ascii=False))


if __name__ == '__main__':
    main()
