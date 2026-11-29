"""Report current artifact facts instead of retaining obsolete page/cell counts."""
from pathlib import Path
import hashlib,json,re,zipfile,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
def read(path):
    try:return json.loads(path.read_text(encoding='utf8'))
    except (FileNotFoundError,json.JSONDecodeError):return {}
def main():
    latex=read(ROOT/'reports/latex/validation.json');nb=read(ROOT/'artifacts/verification/presentation_test.json')
    notebook_file=ROOT/'notebooks/PhiShark2026_FINAL.ipynb';notebook=read(notebook_file)
    cells=len(notebook.get('cells',[]));code_cells=sum(c['cell_type']=='code' for c in notebook.get('cells',[]))
    current_proof=nb.get('cells')==cells and nb.get('code_cells')==code_cells
    if nb.get('notebook_sha256'):current_proof=current_proof and nb['notebook_sha256']==hashlib.sha256(notebook_file.read_bytes()).hexdigest()
    notebook_status=nb.get('status','À vérifier') if current_proof else 'À revérifier après modification'
    partner=read(ROOT.parent/'PhiShark-Binome-V2/integration_execution/full_supervisor.json')
    completed=read(ROOT/'artifacts/integration_binome/completion/status.json')
    presentation=ROOT/'presentation/PHISHARK2026_SOUTENANCE.pptx'
    with zipfile.ZipFile(presentation) as z:
        slides=sum(bool(re.fullmatch(r'ppt/slides/slide\d+\.xml',n)) for n in z.namelist())
        charts=sum(ET.fromstring(z.read(n)).tag=='{http://schemas.openxmlformats.org/drawingml/2006/chart}chartSpace'
            for n in z.namelist() if n.startswith('ppt/') and '/charts/' in n and n.endswith('.xml') and '/_rels/' not in n)
    tests=[]
    for name in ['primary_tests','partner_tests']:
        file=ROOT/'artifacts/integration_binome/completion'/(name+'.xml')
        if file.exists():
            tree=ET.parse(file);suites=tree.getroot().iter('testsuite');counts={k:0 for k in ['tests','failures','errors','skipped']}
            for suite in suites:
                for key in counts:counts[key]+=int(suite.get(key,0))
            tests.append((name,counts))
    if not tests:
        files=[('Projet actuel',ROOT/'artifacts/integration_binome/current_primary_tests.xml'),
            ('Intégrité de la livraison',ROOT/'artifacts/integration_binome/current_release_tests.xml'),
            ('Pack du binôme',ROOT.parent/'PhiShark-Binome-V2/integration_corrected_tests.xml'),
            ('Interface hors ligne du pack',ROOT.parent/'PhiShark-Binome-V2/integration_offline_tests.xml')]
        for name,file in files:
            if file.exists():
                counts={k:0 for k in ['tests','failures','errors','skipped']}
                for suite in ET.parse(file).getroot().iter('testsuite'):
                    for key in counts:counts[key]+=int(suite.get(key,0))
                tests.append((name,counts))
    report=f'''# État réel des livrables de soutenance

Le projet est un prototype académique. La validation scientifique reste **PARTIAL** : captures multimodales externes et répétitions profondes indépendantes restent à réaliser. Les faux positifs connus, notamment Facebook, ne sont pas masqués par un nouveau seuil.

| Livrable | État vérifié |
|---|---|
| Notebook unique | {cells} cellules, dont {code_cells} de code ; restitution en noyau propre : {notebook_status} |
| Mémoire LaTeX | {latex.get('pdf_pages','À vérifier')} pages, {latex.get('tables','À vérifier')} tableaux, {latex.get('figures','À vérifier')} figures, {latex.get('bibliography_entries','À vérifier')} références ; validation : {latex.get('status','À vérifier')} |
| Présentation | {slides} diapositives, {charts} graphiques natifs ; budget 14 minutes dont 2 de démonstration, 1 minute de marge |
| Pack du binôme | FULL {partner.get('status','NOT_STARTED')} ; étape {partner.get('stage','terminée si PASS')} |
| Finalisation du pack | {completed.get('status','NOT_STARTED')} ; étape {completed.get('stage','non commencée')} |
| Publication distante | Aucun push automatique : refus de validation automatique ; commit local dédié à préparer puis confirmation précise requise |

Le rapport est `reports/PHISHARK2026_RAPPORT_FINAL.pdf`, ses sources sont `reports/latex/` et l’archive Overleaf est `reports/PHISHARK2026_LATEX_SOURCE.zip` (XeLaTeX). Le notebook est `notebooks/PhiShark2026_FINAL.ipynb`. Le PowerPoint est `presentation/PHISHARK2026_SOUTENANCE.pptx` et le texte oral est `presentation/SCRIPT_ORAL.md`.

Le PDF et la présentation ne doivent inclure les résultats FULL du binôme qu’après leurs contrôles. La variante CLIP/stacking reste séparée des CNN/MLP et ses propres populations sont indiquées. L’interface hors ligne complémentaire est disponible dans le worktree voisin ; sa copie finale sous `extensions/binome_v2/` est préparée après les contrôles FULL.

## Contrôles logiciels de la finalisation

'''
    for name,count in tests:report+=f"- {name} : {count['tests']-count['failures']-count['errors']-count['skipped']} réussites, {count['skipped']} ignorés, {count['failures']+count['errors']} échecs.\n"
    report+='\nLes comptes sont ceux des fichiers de preuves, pas une affirmation que toute expérience scientifique est validée. Les diapositives ou pages régénérées après ajout du pack demandent une nouvelle inspection visuelle ; le débit oral exige une répétition humaine. Aucun entraînement ni visite de site suspect n’est nécessaire pendant l’oral.\n'
    (ROOT/'reports/SOUTENANCE_READINESS.md').write_text(report,encoding='utf8')
    guide=ROOT/'reports/NOTEBOOK_UNIQUE.md'
    text=guide.read_text(encoding='utf8')
    extension=' et le pack complémentaire CLIP/stacking' if any(c.get('metadata',{}).get('phishark_section')=='companion_full' for c in notebook.get('cells',[])) else ''
    current=f'**Version courante : {cells} cellules, dont {code_cells} de code.** Le notebook principal réunit la V1 conservée, les programmes V2/V3 complets embarqués{extension}. Les 106 corps de calcul V1 restent structurellement inchangés. Le mode PRESENTATION restitue les résultats sauvegardés ; le texte ci-dessous conserve l’organisation historique.'
    text=re.sub(r'^\*\*Version courante :.*$',lambda _:current,text,count=1,flags=re.M)
    guide.write_text(text,encoding='utf8')
    print('DELIVERY_STATUS_REFRESHED',slides,'slides;',latex.get('pdf_pages'),'pages')
if __name__=='__main__':main()
