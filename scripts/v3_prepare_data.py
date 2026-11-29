"""Acquire fixed unused official shards and audit new URL identities before fitting."""
from pathlib import Path
import sys,json,hashlib
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT))
import pandas as pd
import pyarrow.parquet as pq
import tldextract
from v2_fetch_phresh_urls import RangeFile
from v2_audit_prepare import OUT as V2OUT,connected
from src.url_features import normalized
OUT=ROOT/'artifacts/v3/url_correction';PUB=ROOT/'reports/v3'
def save(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False,default=str),encoding='utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    assert not (OUT/'test_opened.json').exists()
    metadata=json.loads((ROOT/'artifacts/v2_external/phresh_parquet_metadata.json').read_text(encoding='utf8'))
    rows=[];proof=[]
    for split in ['train','test']:
        selected=sorted([r for r in metadata['parquet_files'] if r['split']==split],key=lambda r:r['filename'])[3:6]
        assert len(selected)==3
        for record in selected:
            file=OUT/f"raw_{split}_{record['filename']}"
            if not file.exists():
                stream=RangeFile(record['url'],record['size']);data=pq.ParquetFile(stream).read(columns=['sha256','url','label','date'],use_threads=False).to_pandas()
                data['original_split']=split;data.to_parquet(file,index=False)
                print('NEW_SHARD',split,record['filename'],len(data),stream.transferred,flush=True)
            data=pd.read_parquet(file);rows.append(data);proof.append(dict(split=split,filename=record['filename'],rows=len(data),sha256=sha(file),source=record['url']))
    data=pd.concat(rows,ignore_index=True).rename(columns={'url':'target_url'});assert set(data.label.unique())=={'phish','benign'}
    data['label_id']=data.label.eq('phish').astype(int);data['scan_id']=['v3phresh_'+str(i)+'_'+str(h) for i,h in enumerate(data.sha256)]
    extractor=tldextract.TLDExtract(suffix_list_urls=(),include_psl_private_domains=True,cache_dir=str(OUT/'psl'))
    def site(u):
        host=(urlsplit(str(u) if '://' in str(u) else '//'+str(u)).hostname or '').encode('idna').decode('ascii')
        parsed=extractor(host);return parsed.top_domain_under_public_suffix or host
    def prefix(u):return hashlib.sha256(normalized(u,True).encode()[:256]).hexdigest()
    data['registered_site']=data.target_url.map(site);data['encoded_prefix']=data.target_url.map(prefix)
    old=[pd.read_parquet(V2OUT/'audit_metadata.parquet',columns=['target_url']),pd.read_parquet(V2OUT/'external_manifest.parquet',columns=['target_url']),
         pd.read_parquet(ROOT/'artifacts/v2_external/phresh_urls.parquet',columns=['url']).rename(columns={'url':'target_url'})]
    prior=pd.concat(old,ignore_index=True);forbidden_sites=set(prior.target_url.map(site))|{'facebook.com','google.com','wikipedia.org','github.com','microsoft.com'}
    forbidden_prefix=set(prior.target_url.map(prefix))
    excluded=data.registered_site.isin(forbidden_sites)|data.encoded_prefix.isin(forbidden_prefix)|data.registered_site.eq('')
    kept=data.loc[~excluded].copy()
    kept['component']=connected(kept.reset_index(drop=True),['registered_site','encoded_prefix','sha256'])
    # Components touching native train stay development-only; native-test counterparts are purged.
    native_train_groups=set(kept.loc[kept.original_split.eq('train'),'component'])
    overlap=kept.original_split.eq('test')&kept.component.isin(native_train_groups)
    purged=int(overlap.sum());kept=kept.loc[~overlap].copy()
    keys=kept.groupby('component').registered_site.min()
    bucket=kept.component.map(keys).map(lambda s:int(hashlib.sha256(('v3development|'+s).encode()).hexdigest()[:8],16)%100)
    kept['split']=pd.cut(bucket,[-1,69,84,99],labels=['train_encoder','validation','calibration']).astype(str)
    kept.loc[kept.original_split.eq('test'),'split']='test_sealed'
    for column in ['registered_site','encoded_prefix','sha256']:assert kept.groupby(column).split.nunique().max()==1,column
    for role in ['train_encoder','validation','calibration','test_sealed']:assert kept.loc[kept.split.eq(role),'label_id'].nunique()==2,role
    kept.to_parquet(OUT/'new_manifest.parquet',index=False)
    counts=kept.groupby(['split','label_id']).size().rename('n').reset_index();counts.to_csv(PUB/'new_partition_counts.csv',index=False)
    save(PUB/'acquisition.json',dict(status='PASS_URL_METADATA',files=proof,raw_rows=len(data),retained=len(kept),prior_identity_exclusions=int(excluded.sum()),native_overlap_purged=purged,
        manifest_sha256=sha(OUT/'new_manifest.parquet'),label_mapping='benign=0, phish=1',prior_domain_overlaps=0,cross_role_identity_overlaps=0,
        source='https://huggingface.co/datasets/phreshphish/phreshphish',license='CC BY 4.0 anti-phishing research',test_predictions_opened=False,
        limitations='Fixed convenience sample of same corpus, no new collection source, no multimodal external validation'))
    print(counts.to_string(index=False),flush=True)

if __name__=='__main__':main()
