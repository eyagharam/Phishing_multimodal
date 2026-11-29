"""Publish offline restitution and experiment-local stage evidence; never fit a model."""
from pathlib import Path
import hashlib,json,re,sys,zipfile
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'))
import nbformat
from nbconvert import HTMLExporter

def main():
    pub=ROOT/'reports/v2';state=json.loads((pub/'active_experiment.json').read_text(encoding='utf8'));out=ROOT/state['root']
    assert json.loads((out/'continuation_status.json').read_text())['status']=='PASS_EXECUTION'
    migrations={}
    for name in ['controlled_url_design.json','temporal_v2_status.json','temporal_light_execution.json','external_identity_checks.json']:
        source=pub/name;destination=out/name
        if not destination.exists():destination.write_bytes(source.read_bytes())
        assert destination.read_bytes()==source.read_bytes()
        migrations[name]=hashlib.sha256(source.read_bytes()).hexdigest()
    executed=ROOT/'artifacts/finalization/presentation_executed.ipynb'
    notebook=nbformat.read(executed,as_version=4);assert all(not any(o.output_type=='error' for o in c.get('outputs',[])) for c in notebook.cells)
    exporter=HTMLExporter();exporter.embed_images=True;exporter.exclude_input_prompt=True;exporter.exclude_output_prompt=True
    body,_=exporter.from_notebook_node(notebook)
    # Tables, code and inline PNGs remain readable without a CDN or network.
    body=re.sub(r'<script\b[^>]*\bsrc=["\'](?:https?:)?//[^>]*>.*?</script>','',body,flags=re.I|re.S)
    body=re.sub(r'<link\b[^>]*href=["\'](?:https?:)?//[^>]*>','',body,flags=re.I)
    assert not re.search(r'<(?:script|img)\b[^>]*(?:src)=["\'](?:https?:)?//',body,re.I)
    html=pub/'PHISHARK2026_V2_JURY.html';html.write_text(body,encoding='utf8',newline='\n')
    proof=dict(status='PASS_EXECUTION',notebook_cells=len(notebook.cells),models_trained_by_export=False,
               html_sha256=hashlib.sha256(html.read_bytes()).hexdigest(),inline_pngs=body.count('data:image/png;base64,'),
               external_script_dependencies=0,stage_evidence_copied_without_changes=migrations)
    (pub/'offline_export.json').write_text(json.dumps(proof,indent=2),encoding='utf8')
    junit=ET.parse(ROOT/'artifacts/v2/final_tests.xml').getroot().find('testsuite')
    tests={key:int(junit.get(key)) for key in ['tests','failures','errors','skipped']}
    assert tests['failures']==tests['errors']==tests['skipped']==0
    (pub/'software_test_results.json').write_text(json.dumps(dict(status='PASS',**tests,scope='Software invariants and actual offline V1/V2 UI integration; not security certification'),indent=2),encoding='utf8')
    parity=json.loads((pub/'interface_parity.json').read_text(encoding='utf8'))
    assert parity['status']=='PASS_TECHNICAL_PARITY'
    pdf=json.loads((ROOT/'reports/latex/validation.json').read_text(encoding='utf8'))
    assert pdf['status']=='PASS' and pdf['v2_annex_included']
    with zipfile.ZipFile(ROOT/'presentation/PHISHARK2026_SOUTENANCE.pptx') as package:
        names=package.namelist();slides=[n for n in names if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)]
        charts=[n for n in names if re.fullmatch(r'ppt/(?:slides/)?charts/chart\d+\.xml',n)]
        assert len(slides)==17 and len(charts)==5
        assert all(ET.fromstring(package.read(n)) is not None for n in slides+charts)
    artifacts=['notebooks/PhiShark2026_FINAL.ipynb','reports/v2/PHISHARK2026_V2_JURY.html','reports/PHISHARK2026_RAPPORT_FINAL.pdf','reports/PHISHARK2026_LATEX_SOURCE.zip','presentation/PHISHARK2026_SOUTENANCE.pptx','models/manifest.json','models/v2/manifest.json']
    signatures={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in artifacts}
    (pub/'delivery_manifest.json').write_text(json.dumps(dict(experiment=state['experiment_id'],scientific_status='PARTIAL',files=signatures),indent=2),encoding='utf8')
    progress=pub/'EXECUTION_PROGRESS.md';text=progress.read_text(encoding='utf8');marker='<!-- final_delivery -->'
    text=text.split(marker)[0].rstrip()+'\n\n'+marker+f'''\n
| Phase finale | Statut | Preuve |
|---|---|---|
| 13 — notebook et HTML | PASS restitution | {len(notebook.cells)} cellules ; noyau propre sans imports de réseaux ; images intégrées ; FULL V2 RESUME sans nouvel apprentissage |
| 14 — mémoire et soutenance | PASS restitution | {pdf['pdf_pages']} pages LaTeX ; {pdf['tables']} tableaux ; {pdf['figures']} figures ; 12 références ; 17 diapositives éditables, 5 graphiques natifs |
| 15 — tests logiciels | PASS technique | {tests['tests']} tests, aucune erreur ni exclusion ; capture réelle, comparaison V1/V2 et cas Facebook conservé |
| Validation scientifique globale | PARTIAL | Captures externes à quatre modalités absentes ; RQ2 neuronale ouverte ; répétitions profondes limitées ; Facebook/Google toujours FP ; objectifs conjoints NON_ATTAINED |

Les tests externes sont désormais consommés. Aucun nouveau modèle, seuil ou feature n’est choisi à partir de leurs résultats. Prochaine confirmation sur un autre lot indépendant. Voir `delivery_manifest.json` et `PRESENTATION_AND_REPRODUCTION.md`.
'''
    progress.write_text(text,encoding='utf8',newline='\n')
    print(json.dumps(proof))

if __name__=='__main__':main()
