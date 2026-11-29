"""Pre-score enrichment of URL development with genuine deep benign URLs."""
from pathlib import Path
from urllib.parse import urlsplit
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'))
import numpy as np
import pandas as pd
import tldextract
from v2_audit_prepare import OUT,PUB,save,sha,norm,connected

def main():
    path=ROOT/'artifacts/v2_external/phresh_urls.parquet';raw=pd.read_parquet(path)
    assert set(raw.label.unique())=={'benign','phish'}
    data=raw.rename(columns={'url':'target_url'}).copy();data['label_id']=data.label.eq('phish').astype(int)
    data['scan_id']=['phresh_'+str(i)+'_'+str(s) for i,s in enumerate(data.sha256)]
    extract=tldextract.TLDExtract(suffix_list_urls=(),include_psl_private_domains=True,cache_dir=str(OUT/'psl_cache'))
    def site(u):
        try:
            host=urlsplit(str(u) if '://' in str(u) else '//'+str(u)).hostname or ''
            parsed=extract(host);return parsed.top_domain_under_public_suffix or host
        except ValueError:return ''
    data['registered_site']=data.target_url.map(site)
    data['encoded_prefix']=data.target_url.map(lambda u:hashlib.sha256(norm(u).encode('utf8')[:256]).hexdigest())
    historical=pd.read_parquet(OUT/'audit_metadata.parquet',columns=['registered_site','url_encoded_prefix'])
    uci=pd.read_parquet(OUT/'external_manifest.parquet',columns=['registered_site','target_url'])
    forbidden=set(historical.registered_site)|set(uci.registered_site)|{'facebook.com','google.com','wikipedia.org','microsoft.com','github.com'}
    prefix_forbidden=set(historical.url_encoded_prefix)|set(uci.target_url.map(lambda u:hashlib.sha256(norm(u).encode('utf8')[:256]).hexdigest()))
    data['exclusion_reason']=np.where(data.registered_site.eq(''),'invalid_host',np.where(data.registered_site.isin(forbidden),'overlap_or_known_debug',np.where(data.encoded_prefix.isin(prefix_forbidden),'encoded_overlap','')))
    train=data.loc[data.original_split.eq('train')&data.exclusion_reason.eq('')].copy()
    groups=connected(train.reset_index(drop=True),['registered_site','encoded_prefix'])
    train['component']=groups;keys=train.groupby('component').registered_site.min()
    bucket=train.component.map(keys).map(lambda s:int(hashlib.sha256(('phresh_development_42|'+s).encode()).hexdigest()[:8],16)%100)
    train['split']=pd.cut(bucket,[-1,69,84,99],labels=['train_encoder','validation','calibration']).astype(str)
    test=data.loc[data.original_split.eq('test')&data.exclusion_reason.eq('')].copy()
    repeated=test.registered_site.isin(set(train.registered_site))|test.encoded_prefix.isin(set(train.encoded_prefix))
    test.loc[repeated,'exclusion_reason']='native_train_test_overlap';test=test.loc[~repeated].copy();test['split']='external_test_sealed'
    result=pd.concat([train,test],ignore_index=True)
    assert result.groupby('registered_site').split.nunique().max()==1
    assert result.groupby('encoded_prefix').split.nunique().max()==1
    assert result.groupby('sha256').split.nunique().max()==1,'Native sample identity crosses roles'
    idna_host=result.target_url.map(lambda u:(urlsplit(str(u) if '://' in str(u) else '//'+str(u)).hostname or '').encode('idna').decode('ascii'))
    assert result.assign(idna_host=idna_host).groupby('idna_host').split.nunique().max()==1,'IDNA hostname crosses roles'
    for role in ['train_encoder','validation','calibration','external_test_sealed']:
        assert result.loc[result.split.eq(role),'label_id'].nunique()==2,role
    result.to_parquet(OUT/'phresh_manifest.parquet',index=False)
    def root(u):
        p=urlsplit(str(u) if '://' in str(u) else '//'+str(u));return p.path in ('','/') and not p.query
    result['root_url']=result.target_url.map(root)
    counts=result.groupby(['split','label_id']).agg(n=('scan_id','size'),root_rate=('root_url','mean'));counts.to_csv(PUB/'phresh_composition.csv')
    proof=dict(status='PASS',raw_rows=len(data),retained=len(result),exclusions=data.exclusion_reason.value_counts().to_dict(),
        native_test_overlap_removed=int(repeated.sum()),source='https://huggingface.co/datasets/phreshphish/phreshphish',
        license='CC BY 4.0 anti-phishing research',manifest_sha256=sha(OUT/'phresh_manifest.parquet'),
        scores_consulted=False,malicious_sites_visited=False,labels_changed=False,registered_domain_overlaps=0,encoded_overlaps=0,
        selection='First three native shards per split; group hash development roles; all retained rows used, no score-based filtering')
    save(PUB/'phresh_preparation.json',proof)
    with (PUB/'EXPERIMENT_PROTOCOL.md').open('a',encoding='utf8') as f:
        f.write('\n## Révision URL motivée par la composition externe, avant ouverture des tests\n\n'
            'UCI présente 100 % de racines HTTPS parmi ses bénins. PhreshPhish ajoute des URL profondes réelles, avec exclusion des domaines et préfixes encodés de tout PhiShark et de tout UCI. Les trois premiers shards natifs train/test sont un échantillon de convenance documenté. Le train natif est partagé par groupes en 70 % train_encoder / 15 % validation / 15 % calibration. Le test natif reste fermé et exclut tout groupe de développement. Aucun contenu HTML ou screenshot n’est fabriqué.\n\n'
            'Les candidats URL sont réentraînés depuis zéro sur train interne + au plus 32 000 URL UCI d’apprentissage + le train Phresh retenu. La sélection utilise la moyenne non pondérée des AP des TROIS validations, puis leur minimum en départage. Les anciens candidats limités aux racines sont archivés. Pour la politique URL FPR≤5 %, le seuil est le maximum des seuils calculés séparément sur calibration UCI et Phresh, afin de respecter le budget sur chacune ; le rappel souhaité reste non garanti et NON_ATTAINED si nécessaire. Les autres politiques sont également calculées hors test. Les branches HTML, image et technique restent inchangées, car leurs données et partitions n’ont pas changé.\n')
        f.write('\nRééquilibrage train URL uniquement : poids inverses des effectifs label × racine/profondeur, moyenne un ; aucun retrait d’observations. Validation, calibration et tests restent non pondérés. Les poids du contrôle négatif sont recalculés avec ses labels mélangés.\n')
    print(json.dumps(proof));print(counts.to_string())

if __name__=='__main__':main()
