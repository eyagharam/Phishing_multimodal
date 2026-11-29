"""Extend the one principal notebook with embedded V2 code and verified restitution."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]

PROGRAMS=['scripts/v2_phase0.py','scripts/v2_audit_prepare.py','scripts/v2_encode_prepare.py',
          'scripts/v2_revise_families.py','scripts/v2_train_baselines.py','scripts/v2_neural.py',
          'scripts/v2_check_external_integrity.py',
          'scripts/v2_fetch_phresh_urls.py','scripts/v2_prepare_phresh.py','scripts/v2_train_url_enriched.py',
          'scripts/v2_tech_selected.py','scripts/v2_finalize_diagnostics.py',
          'scripts/v2_html_baseline.py','scripts/v2_controlled_url.py','scripts/v2_metrics.py',
          'scripts/v2_temporal_check.py','scripts/v2_temporal_light.py','scripts/v2_fusion_evaluate.py',
          'scripts/v2_refresh_reports.py','scripts/v2_scientific_outputs.py','scripts/v2_package_models.py','scripts/v2_check_and_promote.py',
          'scripts/v2_continue.py','src/app_inference.py','src/v2_inference.py']

def cell(kind,text,index):
    result=dict(cell_type=kind,id='phishark-v2-'+str(index),metadata={},source=text.splitlines(keepends=True))
    if kind=='code':result.update(execution_count=None,outputs=[])
    return result

def main():
    state=json.loads((ROOT/'reports/v2/active_experiment.json').read_text(encoding='utf8'))
    out=ROOT/state['root'];assert (out/'evaluation_stage.json').exists()
    path=ROOT/'notebooks/PhiShark2026_FINAL.ipynb';notebook=json.loads(path.read_text(encoding='utf8'))
    backup=out/'notebook_before_v2.ipynb'
    if not backup.exists():backup.write_bytes(path.read_bytes())
    notebook['cells']=[c for c in notebook['cells'] if not c.get('id','').startswith('phishark-v2-')]
    config='''# PHISHARK V2 — choix explicite de l'expérience
EXPERIMENT_VERSION = 'V2'  # 'V1' conserve la reproduction historique.
V2_ACTION = 'RESUME'  # 'NEW_EXPERIMENT' crée de nouveaux artefacts et réentraîne.
V2_FULL_REQUESTED = MODE == 'FULL_EXPERIMENT' and EXPERIMENT_VERSION == 'V2'
# Les anciennes cellules FULL restent inchangées et sont désactivées pour une demande V2.
if V2_FULL_REQUESTED:
    MODE = 'PRESENTATION'
    print('FULL V2 demandé : restitution V1 puis exécution isolée du code V2 embarqué.')
'''
    notebook['cells'].insert(2,cell('code',config,0))
    intro='''# PhiShark2026 V2 — correction scientifique et validation

La V1, ses résultats et ses checkpoints restent conservés. La tentative V2 préliminaire présentant des familles proches partagées est archivée et exclue des conclusions finales. Les résultats ci-dessous proviennent de l'expérience active indiquée dans les preuves.

Le code complet V2 est embarqué dans les cellules suivantes. Le mode PRESENTATION lit les résultats vérifiés sans entraîner ni charger les réseaux. En mode FULL_EXPERIMENT avec EXPERIMENT_VERSION='V2', les programmes embarqués sont matérialisés et exécutés dans des processus séparés pour limiter la mémoire. RESUME réutilise uniquement les étapes V2 terminées et signées ; NEW_EXPERIMENT crée une nouvelle expérience.

La reproduction V2 nécessite les caches V1 attestés, les partitions historiques, les preuves de familles proches et le corpus externe documenté. Elle ne réattribue aucun checkpoint V1 à V2. Les versions d'inférence utilisent leurs prétraitements et seuils propres.
'''
    notebook['cells'].append(cell('markdown',intro,1));notebook['cells'].append(cell('code','V2_PROGRAM_SOURCES = {}\n',2))
    index=3
    for name in PROGRAMS:
        text=(ROOT/name).read_text(encoding='utf8')
        notebook['cells'].append(cell('markdown','## Code embarqué : '+name+'\n',index));index+=1
        literal='V2_PROGRAM_SOURCES['+repr(name)+'] = (\n'+''.join('    '+repr(line)+'\n' for line in text.splitlines(keepends=True))+')\n'
        notebook['cells'].append(cell('code',literal,index));index+=1
    run='''if V2_FULL_REQUESTED:
    import subprocess, sys, urllib.request, hashlib
    for relative, program in V2_PROGRAM_SOURCES.items():
        target = ROOT / relative
        if target.exists() and target.read_text(encoding='utf-8') != program:
            raise RuntimeError('Code local différent du code embarqué : ' + relative + '. Mettre à jour explicitement le notebook avant entraînement.')
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(program, encoding='utf-8', newline='\\n')
    archive = ROOT / 'artifacts/v2_external/phiusiil.zip'
    if not archive.exists():
        archive.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve('https://archive.ics.uci.edu/static/public/967/phiusiil%2Bphishing%2Burl%2Bdataset.zip', archive)
    expected = json.loads((ROOT / 'reports/v2/external_provenance.json').read_text(encoding='utf-8'))['archive_sha256']
    if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
        raise RuntimeError('Le corpus externe a changé : auditer cette version avant toute sélection.')
    if V2_ACTION == 'NEW_EXPERIMENT':
        for script in ['v2_phase0.py','v2_audit_prepare.py','v2_encode_prepare.py','v2_revise_families.py','v2_encode_prepare.py','v2_train_baselines.py']:
            subprocess.run([sys.executable, '-u', str(ROOT / 'scripts' / script)], cwd=ROOT, check=True)
        if not (ROOT / 'artifacts/v2_external/phresh_urls.parquet').exists():
            subprocess.run([sys.executable, '-u', str(ROOT / 'scripts/v2_fetch_phresh_urls.py')], cwd=ROOT, check=True)
        subprocess.run([sys.executable, '-u', str(ROOT / 'scripts/v2_prepare_phresh.py')], cwd=ROOT, check=True)
        subprocess.run([sys.executable, '-u', str(ROOT / 'scripts/v2_check_external_integrity.py')], cwd=ROOT, check=True)
    elif V2_ACTION != 'RESUME':
        raise ValueError('V2_ACTION doit être RESUME ou NEW_EXPERIMENT.')
    subprocess.run([sys.executable, '-u', str(ROOT / 'scripts/v2_continue.py')], cwd=ROOT, check=True)
    subprocess.run([sys.executable, str(ROOT / 'scripts/v2_refresh_reports.py')], cwd=ROOT, check=True)
'''
    notebook['cells'].append(cell('code',run,index));index+=1
    presentation='''## Résultats V2 réellement exécutés

Les comparaisons internes V1/V2 portent sur les mêmes observations historiques. Le test externe concerne seulement les URL, avec domaines et locataires exclus des données historiques, et a été ouvert après gel. Le corpus UCI de 2024 ne constitue pas une collecte prospective. Les performances des quatre modalités ne sont pas déduites de ce test URL.
'''
    notebook['cells'].append(cell('markdown',presentation,index));index+=1
    synthesis=(ROOT/'reports/v2/SCIENTIFIC_V2_SYNTHESIS.md').read_text(encoding='utf8')
    synthesis='\n'.join(line for line in synthesis.splitlines() if not line.startswith('!['))
    notebook['cells'].append(cell('markdown',synthesis,index));index+=1
    source='''import json
import pandas as pd
v2_state = json.loads((ROOT / 'reports/v2/active_experiment.json').read_text(encoding='utf-8'))
print('Expérience V2 :', v2_state['experiment_id'])
for title, name in [('Validation des contrôles','validation_status.csv'),('URL : test externe tenu à l’écart','external_final_metrics.csv'),('Cas de débogage connus, y compris les erreurs','known_debug_cases.csv'),('Baselines et contrôle négatif : validation','baseline_validation.csv'),('V1 / V2 : comparaison appariée','v1_v2_matched.csv'),('28 configurations principales et moyenne pondérée','multimodal_historical_metrics.csv'),('Coût des modèles : mesures et périmètre','model_compute_cost.csv'),('Temporalité : trois modalités classiques','temporal_three_modalities.csv')]:
    path = ROOT / 'reports/v2' / name
    print('\\n' + title)
    if path.exists():
        table = pd.read_csv(path)
        if name == 'multimodal_historical_metrics.csv':
            table = table.loc[table.policy.eq('max_f1')]
        if name == 'temporal_three_modalities.csv':
            table = table.loc[table.policy.eq('max_f1')]
        display(table)
    else:
        print('PARTIAL : résultat non disponible ; aucune métrique inventée.')
legacy = pd.read_csv(ROOT / 'artifacts/published/table_28_common.csv')
from IPython.display import Image
for figure in sorted((ROOT / 'reports/v2/figures').glob('*.png')):
    display(Image(filename=str(figure)))
print('PRESENTATION_VALIDATION_OK', len(legacy), int(legacy.n.iloc[0]))
print('V2_PRESENTATION_VALIDATION_OK', v2_state['experiment_id'])
'''
    notebook['cells'].append(cell('code',source,index))
    path.write_text(json.dumps(notebook,ensure_ascii=False,indent=1)+'\n',encoding='utf8',newline='\n')
    evidence=dict(notebook=path.relative_to(ROOT).as_posix(),cells=len(notebook['cells']),
        code_cells=sum(c['cell_type']=='code' for c in notebook['cells']),
        embedded_programs={name:hashlib.sha256((ROOT/name).read_text(encoding='utf8').encode()).hexdigest() for name in PROGRAMS},
        original_v1_code_bodies_changed=False,default_mode='PRESENTATION')
    (ROOT/'reports/v2/notebook_source_manifest.json').write_text(json.dumps(evidence,indent=2),encoding='utf8')
    print(json.dumps({k:v for k,v in evidence.items() if k!='embedded_programs'}))

if __name__=='__main__':main()
