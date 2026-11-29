"""Verify external domain/encoded identities without opening any test predictions."""
from pathlib import Path
import hashlib,json,sys
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'))
import pandas as pd
from v2_audit_prepare import OUT,PUB,norm,save,sha

def main():
    external=pd.read_parquet(OUT/'external_manifest.parquet');data=external.loc[external.split.ne('excluded_overlap_or_debug')].copy()
    data['encoded_identity']=data.target_url.map(lambda u:hashlib.sha256(norm(u).encode('utf8')[:256]).hexdigest())
    groups=data.groupby('encoded_identity').split.nunique();cross=int(groups.gt(1).sum())
    historical=pd.read_parquet(OUT/'audit_metadata.parquet',columns=['url_encoded_prefix'])
    historical_overlap=int(data.encoded_identity.isin(set(historical.url_encoded_prefix)).sum())
    def idna_host(u):
        try:return (urlsplit(str(u) if '://' in str(u) else '//'+str(u)).hostname or '').encode('idna').decode('ascii')
        except (UnicodeError,ValueError):return ''
    data['idna_host']=data.target_url.map(idna_host)
    canonical_cross=int(data.loc[data.idna_host.ne('')].groupby('idna_host').split.nunique().gt(1).sum())
    data['normalized_url']=data.target_url.map(norm)
    contradictions=int(data.groupby('normalized_url').label_id.nunique().gt(1).sum())
    exact_contradictions=int(data.groupby('target_url').label_id.nunique().gt(1).sum())
    def structure(url):
        try:
            p=urlsplit(str(url) if '://' in str(url) else '//'+str(url))
            return (p.path in ('','/') and not p.query,len(str(url)),p.scheme.lower()=='https')
        except ValueError:return (False,len(str(url)),False)
    dimensions=[structure(u) for u in data.target_url]
    data['root_no_query']=[r[0] for r in dimensions];data['url_characters']=[r[1] for r in dimensions];data['https']=[r[2] for r in dimensions]
    data.groupby(['split','label_id']).agg(n=('scan_id','size'),root_rate=('root_no_query','mean'),
        median_url_length=('url_characters','median'),https_rate=('https','mean')).to_csv(PUB/'external_composition.csv')
    conflicting=set(data.groupby('normalized_url').label_id.nunique().loc[lambda s:s.gt(1)].index)
    data.loc[data.normalized_url.isin(conflicting)].to_parquet(OUT/'external_label_review_queue.parquet',index=False)
    proof=dict(status='PASS' if cross==historical_overlap==canonical_cross==0 else 'FAIL',
        encoded_prefix_cross_role_groups=cross,historical_encoded_prefix_overlap_rows=historical_overlap,
        idna_host_cross_role_groups=canonical_cross,contradictory_normalized_url_groups=contradictions,
        contradictory_exact_raw_url_groups=exact_contradictions,label_quality_status='PARTIAL' if contradictions else 'PASS',
        external_manifest_sha256=sha(OUT/'external_manifest.parquet'),source_sha256=sha(Path(__file__)),
        labels_changed=False,conflicting_rows_removed=False,test_predictions_opened=False)
    save(PUB/'external_identity_checks.json',proof)
    save(OUT/'external_identity_checks.json',proof)
    print(json.dumps(proof));assert proof['status']=='PASS','External identity leakage must be resolved before frozen test opening'

if __name__=='__main__':main()
