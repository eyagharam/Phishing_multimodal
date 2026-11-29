"""Review a concrete Git payload locally, without adding files or publishing anything."""
from pathlib import Path
import csv,gzip,hashlib,json,os,re,subprocess,sys,zipfile,html
import numpy as np
ROOT=Path(os.environ.get('PHISHARK_PUBLICATION_ROOT',str(Path(__file__).resolve().parents[1])))
sys.path.insert(0,str(ROOT))
PRIVATE=Path(os.environ.get('PHISHARK_PUBLICATION_OUT',str(ROOT/'artifacts/final_publication')));PRIVATE.mkdir(parents=True,exist_ok=True)
RUNTIME=Path('C:/Users/pc/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')

def object_strings(value,seen=None):
    seen=set() if seen is None else seen
    if id(value) in seen:return []
    seen.add(id(value))
    if isinstance(value,str):return [value]
    if isinstance(value,dict):return [s for k,v in value.items() for x in (k,v) for s in object_strings(x,seen)]
    if isinstance(value,(list,tuple,set)):return [s for x in value for s in object_strings(x,seen)]
    if type(value).__module__.startswith(('sklearn','scipy','numpy')):
        if isinstance(value,np.ndarray) and value.dtype.kind in 'USO':return [s for x in value.ravel() for s in object_strings(x,seen)]
        if hasattr(value,'__dict__'):return object_strings(vars(value),seen)
    return []

def main():
    metadata=Path(os.environ.get('PHISHARK_PUBLICATION_METADATA',str(ROOT/'data/raw/phishark2026_public_metadata.csv')))
    with metadata.open(encoding='utf-8-sig',newline='') as stream:rows=list(csv.DictReader(stream))
    ids={r['scan_id'].casefold() for r in rows};urls={r.get('target_url','') for r in rows}
    public={'https://www.facebook.com/','https://www.google.com/','https://github.com/','https://www.wikipedia.org/'}
    sanity=ROOT/'extensions/binome_v2/resources/sanity_urls.csv'
    if sanity.exists():
        with sanity.open(encoding='utf-8-sig',newline='') as stream:public.update(r['url'] for r in csv.DictReader(stream))
    raw=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=ROOT).decode('utf8')
    names=sorted(set(raw.rstrip('\0').split('\0')));accepted=[];blocked=[]
    for name in names:
        file=ROOT/name
        if not file.is_file():continue
        suffix=file.suffix.lower();reasons=[];text=''
        if suffix in ['.md','.txt','.py','.mjs','.json','.csv','.html','.tex','.bib','.ipynb','.ps1','.toml','.yml','.yaml','.ini','.cfg'] or file.name.startswith('.') or file.name=='Dockerfile':
            try:text=file.read_text(encoding='utf-8-sig')
            except UnicodeDecodeError:reasons.append('TEXT_ENCODING_REVIEW')
        elif suffix=='.pdf':
            p=subprocess.run([str(RUNTIME),'-c',"import sys; from pypdf import PdfReader; print('\\n'.join(p.extract_text() or '' for p in PdfReader(sys.argv[1]).pages))",str(file)],capture_output=True,encoding='utf8',env=dict(os.environ,PYTHONIOENCODING='utf-8'))
            if p.returncode:reasons.append('PDF_EXTRACTION_FAILED')
            else:text=p.stdout
        elif suffix=='.pptx':
            with zipfile.ZipFile(file) as archive:text='\n'.join(archive.read(n).decode('utf8') for n in archive.namelist() if n.endswith('.xml'))
        elif suffix=='.joblib':
            import joblib
            try:text='\n'.join(object_strings(joblib.load(file)))
            except Exception:reasons.append('SERIALIZED_MODEL_REVIEW_REQUIRED')
        elif suffix=='.gz':
            try:text=gzip.decompress(file.read_bytes()).decode('utf8')
            except (UnicodeDecodeError,OSError):reasons.append('COMPRESSED_FILE_REVIEW_REQUIRED')
        elif suffix in ['.pt','.pth']:
            try:
                import torch
                content=torch.load(file,map_location='cpu',weights_only=True)
                text='\n'.join(object_strings(content))
            except Exception:reasons.append('WEIGHTS_REVIEW_REQUIRED')
        elif suffix in ['.png','.jpg','.jpeg','.svg']:
            # Figures require provenance/visual review; never infer privacy from pixels.
            if suffix=='.svg':text=file.read_text(encoding='utf8')
        else:reasons.append('UNSUPPORTED_FILE_TYPE')
        tokens={x.casefold() for x in re.findall(r'[A-Za-z0-9_-]{16,}',text)}
        if tokens&ids:reasons.append('PRIVATE_SCAN_IDENTIFIER')
        found={html.unescape(x).rstrip('.,;)') for x in re.findall(r'https?://[^\s<>"\x27]+',text)}
        if (found&urls)-public:reasons.append('PRIVATE_CORPUS_URL')
        if re.search(r'\b(?:gh[pousr]_[A-Za-z0-9]{25,}|AKIA[A-Z0-9]{16}|sk-[A-Za-z0-9]{32,})\b',text):reasons.append('SECRET_PATTERN')
        record=dict(file=name,bytes=file.stat().st_size,sha256=hashlib.sha256(file.read_bytes()).hexdigest())
        if reasons:blocked.append(dict(**record,reasons=reasons))
        else:accepted.append(record)
    result=dict(status='PASS_CONTENT_REVIEW' if not blocked else 'PARTIAL_EXCLUSIONS_REQUIRED',
        files=accepted,blocked=blocked,push_performed=False,
        limitations=['Image figures require human provenance review.','This scan does not prove absence of every possible secret or indirect identifier.'])
    (PRIVATE/'content_review.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(json.dumps({'status':result['status'],'accepted':len(accepted),'blocked':blocked},ensure_ascii=False))
if __name__=='__main__':main()
