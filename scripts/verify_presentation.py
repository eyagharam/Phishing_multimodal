"""Execute PRESENTATION in a fresh kernel with DL imports prohibited."""
import json
import hashlib
from pathlib import Path
import os
import sys
import csv,re,html,shutil
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'))
import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager
from jupyter_client.kernelspec import KernelSpecManager


def main():
    target=ROOT/'notebooks/PhiShark2026_FINAL.ipynb';notebook=nbformat.read(target,as_version=4);nbformat.validate(notebook)
    guard=nbformat.v4.new_code_cell('''import importlib.abc,sys
class ForbidTrainingImports(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname in ('torch','src') or fullname.startswith(('torch.','src.')):
            raise AssertionError('Presentation must not import training/inference model code')
sys.meta_path.insert(0,ForbidTrainingImports())
''')
    notebook.cells.insert(0,guard)
    folder=ROOT/'artifacts/finalization/presentation_kernel';folder.mkdir(parents=True,exist_ok=True)
    (folder/'kernel.json').write_text(json.dumps(dict(argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],display_name='my_env presentation test',language='python')),encoding='utf-8')
    manager=KernelSpecManager(kernel_dirs=[str(folder.parent)])
    client=NotebookClient(notebook,timeout=180,kernel_name=folder.name,resources={'metadata':{'path':str(ROOT)}})
    client.km=KernelManager(kernel_name=folder.name,kernel_spec_manager=manager)
    try:client.execute(env=dict(os.environ,PYTHONPATH='',PHISHARK_NOTEBOOK_FILE=str(target)))
    except Exception:
        nbformat.write(notebook,ROOT/'artifacts/finalization/failed_presentation.ipynb');raise
    finally:
        if client.km is not None and client.km.has_kernel:client.km.shutdown_kernel(now=True)
        if client.kc is not None:client.kc.stop_channels()
    text=''.join(o.get('text','') for o in notebook.cells[-1].outputs)
    assert 'PRESENTATION_VALIDATION_OK 28 13212' in text
    notebook.cells.pop(0);nbformat.write(notebook,ROOT/'artifacts/finalization/presentation_executed.ipynb')
    # Keep executed public outputs in the single final notebook. Preserve the exact
    # local run separately; redact only corpus identifiers/URLs in output strings.
    raw=ROOT/'data/raw/phishark2026_public_metadata.csv'
    if not raw.is_file():raise RuntimeError('Le contrat privé est requis pour contrôler les sorties avant publication.')
    with raw.open(encoding='utf-8-sig',newline='') as stream:rows=list(csv.DictReader(stream))
    ids={r['scan_id'].casefold() for r in rows};urls={r.get('target_url','') for r in rows}
    public={'https://www.facebook.com/','https://www.google.com/','https://github.com/','https://www.wikipedia.org/'}
    sanity=ROOT/'extensions/binome_v2/resources/sanity_urls.csv'
    if sanity.is_file():
        with sanity.open(encoding='utf-8-sig',newline='') as stream:public.update(r['url'] for r in csv.DictReader(stream))
    redactions={'identifiers':0,'urls':0}
    def sanitize(value):
        if isinstance(value,list):return [sanitize(x) for x in value]
        if isinstance(value,dict):return {k:sanitize(v) for k,v in value.items()}
        if not isinstance(value,str):return value
        def identifier(match):
            if match.group().casefold() in ids:
                redactions['identifiers']+=1;return '[identifiant privé retiré]'
            return match.group()
        def address(match):
            token=match.group();decoded=html.unescape(token).rstrip('.,;)')
            if decoded in urls and decoded not in public:
                redactions['urls']+=1;return '[URL privée retirée]'
            return token
        return re.sub(r'https?://[^\s<>"\x27]+',address,re.sub(r'[A-Za-z0-9_-]{16,}',identifier,value))
    for cell in notebook.cells:
        if cell.cell_type=='code':cell.outputs=[nbformat.from_dict(output) for output in sanitize(cell.outputs)]
    backup=ROOT/'artifacts/finalization/before_executed_outputs.ipynb'
    if not backup.exists():shutil.copy2(target,backup)
    nbformat.write(notebook,target)
    status=dict(status='PASS',cells=len(notebook.cells),code_cells=sum(c.cell_type=='code' for c in notebook.cells),
        model_imports_prohibited=True,networks_trained=False,full_replay_executed=False,common_models=28,common_n=13212)
    status['notebook']=target.relative_to(ROOT).as_posix()
    status['notebook_sha256']=hashlib.sha256(target.read_bytes()).hexdigest()
    status['canonical_presentation_executed']=True
    status['output_redactions']=redactions
    status['project_code_imports_prohibited']=True
    (ROOT/'artifacts/finalization/presentation_test.json').write_text(json.dumps(status,indent=2),encoding='utf-8');print(json.dumps(status))
    (ROOT/'artifacts/verification/presentation_test.json').write_text(json.dumps(status,indent=2),encoding='utf-8')


if __name__=='__main__':main()
