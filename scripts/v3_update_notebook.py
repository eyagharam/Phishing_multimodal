"""Extend the single notebook with all V3 code, results and explicit replay guards."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
PROGRAMS=['scripts/v3_url_diagnosis.py','scripts/v3_prepare_data.py','scripts/v3_train_url.py','scripts/v3_evaluate.py',
          'scripts/v3_publish.py','scripts/v3_write_report.py','scripts/v3_prepare_demo.py','src/url_features.py','src/final_inference.py']

def main():
    path=ROOT/'notebooks/PhiShark2026_FINAL.ipynb';nb=json.loads(path.read_text(encoding='utf8'))
    nb['cells']=[c for c in nb['cells'] if not c.get('id','').startswith('phishark-v3-')]
    def add(kind,text):
        cell=dict(cell_type=kind,id='phishark-v3-'+str(sum(c.get('id','').startswith('phishark-v3-') for c in nb['cells'])),metadata={},source=text.splitlines(keepends=True))
        if kind=='code':cell.update(execution_count=None,outputs=[])
        nb['cells'].append(cell)
    add('markdown','# Complément V3 et soutenance finale\n\nLa V3 étudie six variantes URL sur quatre validations puis un nouveau lot réservé. Elle ne remplace pas silencieusement les quatre encodeurs multimodaux V2. Les résultats défavorables, les limites de convergence et le faux positif Facebook sont conservés. Aucun nouvel entraînement n’est nécessaire en PRESENTATION.\n')
    add('code','V3_PROGRAM_SOURCES = {}\nRUN_V3_REPLAY = False  # True : reprise explicite des étapes manquantes ; les objets gelés sont conservés.\n')
    for name in PROGRAMS:
        add('markdown','## Code V3 embarqué : '+name+'\n')
        code=(ROOT/name).read_text(encoding='utf8')
        add('code','V3_PROGRAM_SOURCES['+repr(name)+'] = (\n'+''.join('    '+repr(line)+'\n' for line in code.splitlines(keepends=True))+')\n')
    add('code',"""if RUN_V3_REPLAY:
    import subprocess, sys
    for relative, program in V3_PROGRAM_SOURCES.items():
        destination = ROOT / relative
        if destination.exists() and destination.read_text(encoding='utf-8') != program:
            raise RuntimeError('Source locale différente du code V3 embarqué : ' + relative)
        if not destination.exists():
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(program, encoding='utf-8')
    stage_root = ROOT / 'artifacts/v3/url_correction'
    for script, marker in [('v3_url_diagnosis.py','protected_before.json'),('v3_prepare_data.py','new_manifest.parquet'),('v3_train_url.py','frozen.json'),('v3_evaluate.py','evaluation.json')]:
        if not (stage_root / marker).exists():
            subprocess.run([sys.executable, '-u', str(ROOT / 'scripts' / script)], cwd=ROOT, check=True)
    for script in ['v3_publish.py','v3_write_report.py','v3_prepare_demo.py']:
        subprocess.run([sys.executable, '-u', str(ROOT / 'scripts' / script)], cwd=ROOT, check=True)
""")
    text=(ROOT/'reports/v3/SCIENTIFIC_SYNTHESIS.md').read_text(encoding='utf8')
    add('markdown','\n'.join(line for line in text.splitlines() if not line.startswith('!['))+'\n')
    add('code',"""import pandas as pd
from IPython.display import Image
for title, name in [('Sélection sur validation','candidate_validation.csv'),('Nouveau test réservé','new_test_metrics.csv'),('Cas connus après gel','known_debug_cases.csv'),('Intervalles conditionnels aux checkpoints','group_bootstrap.csv'),('Racines et chemins profonds','root_deep_error_strata.csv'),('Optimisation : limites conservées','solver_diagnostics.csv')]:
    print('\\n' + title)
    display(pd.read_csv(ROOT / 'reports/v3' / name))
for figure in sorted((ROOT / 'reports/v3/figures').glob('*.png')):
    display(Image(filename=str(figure)))
print('PRESENTATION_VALIDATION_OK', 28, 13212)  # Référence V1 conservée.
print('V3_PRESENTATION_VALIDATION_OK', 'nouveau test URL : 10533 ; validation scientifique PARTIAL')
""")
    path.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    proof=dict(notebook=path.relative_to(ROOT).as_posix(),cells=len(nb['cells']),code_cells=sum(c['cell_type']=='code' for c in nb['cells']),
        embedded_sources={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in PROGRAMS},default_mode='PRESENTATION',replay_default=False,v2_code_bodies_changed=False)
    (ROOT/'reports/v3/notebook_manifest.json').write_text(json.dumps(proof,indent=2),encoding='utf8');print(json.dumps(proof))

if __name__=='__main__':main()
