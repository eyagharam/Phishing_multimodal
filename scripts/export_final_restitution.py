"""Export saved results from the clean presentation execution, without fitting."""
from pathlib import Path
import hashlib,json,sys,re
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'.runtime'))
import nbformat
from nbconvert import HTMLExporter
def main():
    source=ROOT/'notebooks/PhiShark2026_FINAL.ipynb'
    validation=json.loads((ROOT/'artifacts/verification/presentation_test.json').read_text(encoding='utf8'))
    if not validation.get('canonical_presentation_executed') or validation['notebook_sha256']!=hashlib.sha256(source.read_bytes()).hexdigest():
        raise RuntimeError('A verified executed notebook with controlled public outputs is required')
    notebook=nbformat.read(source,as_version=4)
    if any(o.output_type=='error' for c in notebook.cells for o in c.get('outputs',[])):
        raise RuntimeError('Cannot export a notebook with execution errors')
    exporter=HTMLExporter();exporter.embed_images=True;exporter.exclude_input=True
    body,_=exporter.from_notebook_node(notebook,resources={'metadata':{'path':str(ROOT/'notebooks')}})
    # Static fallback: tables and rendered figures require no remote JavaScript.
    body,count=re.subn(r'<script\b[^>]*>.*?</script\s*>','',body,flags=re.I|re.S)
    body=re.sub(r'<link\b(?=[^>]*\bhref=["\x27](?:https?:)?//)[^>]*>','',body,flags=re.I)
    class Assets(HTMLParser):
        def __init__(self):super().__init__();self.unresolved=[]
        def handle_starttag(self,tag,attrs):
            values=dict(attrs)
            if tag in ['img','iframe','script'] and values.get('src') and not values['src'].startswith('data:'):
                self.unresolved.append(values['src'])
    assets=Assets();assets.feed(body)
    if assets.unresolved:raise RuntimeError('Restitution must embed every active visual resource: '+str(assets.unresolved[:3]))
    target=ROOT/'reports/PhiShark2026_RESTITUTION.html';target.write_text(body,encoding='utf8')
    proof=dict(status='PASS_SAVED_RESULTS_EXPORT',cells=len(notebook.cells),notebook_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),html_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),new_fitting=False,
        static_offline=True,script_elements_removed=count,unresolved_active_resources=assets.unresolved)
    (ROOT/'reports/integration_binome/restitution_export.json').write_text(json.dumps(proof,indent=2),encoding='utf8');print(json.dumps(proof))
if __name__=='__main__':main()
