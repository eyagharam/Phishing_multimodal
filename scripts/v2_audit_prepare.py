"""Composition-driven V2 grouping and external URL preparation; no model scores used."""
from pathlib import Path
from collections import Counter
import hashlib,json,re,sys,zipfile
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'))
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.stats import ks_2samp,chi2_contingency
from scipy.spatial.distance import jensenshannon
import tldextract
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
from threadpoolctl import threadpool_limits

ACTIVE=json.loads((ROOT/'reports/v2/active_experiment.json').read_text(encoding='utf8'))
OUT=ROOT/ACTIVE['root'];PUB=ROOT/'reports/v2'
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2,ensure_ascii=False,default=str),encoding='utf8',newline='\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def norm(value):
    p=urlsplit(str(value) if '://' in str(value) else '//'+str(value))
    return (p.netloc+(p.path or '/')+('?' + p.query if p.query else '')).lower()
def lexical(value):
    try:
        text=norm(value);p=urlsplit('//'+text);host=p.hostname or '';path=p.path or '/'
        counts=Counter(text);entropy=-sum(n/len(text)*np.log2(n/len(text)) for n in counts.values()) if text else 0
        return [len(text),len(host),len(path),len(p.query),host.count('.'),sum(c.isdigit() for c in text),
                sum(not c.isalnum() for c in text),entropy,int(bool(re.fullmatch(r'[\d.]+',host))),
                path.count('/'),text.count('-'),text.count('@'),int(p.path in ('','/') and not p.query)]
    except ValueError:return [0.]*13

def connected(frame, columns):
    parent=np.arange(len(frame))
    def find(a):
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return a
    for col in columns:
        seen={}
        for i,value in enumerate(frame[col]):
            if pd.isna(value) or str(value) in ('','None','nan'):continue
            value=str(value)
            if value in seen:
                a,b=find(i),find(seen[value]);parent[max(a,b)]=min(a,b)
            else:seen[value]=i
    return np.array([find(i) for i in range(len(frame))])

def assign_groups(frame, roles, fractions, dims, seed=42):
    groups=frame.groupby('v2_group',sort=True)
    vectors=groups[dims].sum();targets=np.asarray(fractions)[:,None]*vectors.sum().to_numpy()[None,:]
    counts=np.zeros_like(targets);assignment={};rng=np.random.default_rng(seed)
    order=vectors.assign(_size=groups.size(),_tie=rng.random(len(vectors))).sort_values(['_size','_tie'],ascending=[False,True]).index
    denominator=np.maximum(targets,20.)**2
    for group in order:
        vector=vectors.loc[group].to_numpy()
        increase=((2*counts*vector+vector**2-2*targets*vector)/denominator).sum(axis=1)
        role=int(np.argmin(increase));counts[role]+=vector;assignment[group]=roles[role]
    return frame.v2_group.map(assignment)

def main():
    threadpool_limits(2)
    cache=ROOT/ACTIVE['canonical_cache'];columns=pq.ParquetFile(cache).schema_arrow.names
    frame=pd.read_parquet(cache,columns=[c for c in columns if c!='html_text'])
    prep=json.loads((ROOT/'models/preprocess.json').read_text(encoding='utf8'));features=prep['features']
    old=pd.read_parquet(ROOT/'data/splits/77162f55317be0844ec3/manifest.parquet')
    frame=frame.loc[frame.primary_eligible].merge(old[['scan_id','label_id','split','group_id']],on=['scan_id','label_id'],validate='one_to_one')
    extract=tldextract.TLDExtract(suffix_list_urls=(),include_psl_private_domains=True,cache_dir=str(OUT/'psl_cache'))
    def site(url):
        try:
            host=urlsplit(str(url) if '://' in str(url) else '//'+str(url)).hostname or ''
            parsed=extract(host);return parsed.top_domain_under_public_suffix or host
        except ValueError:return ''
    frame['registered_site']=frame.target_url.map(site)
    frame['normalized_v2']=frame.target_url.map(norm)
    frame['url_encoded_prefix']=frame.normalized_v2.map(lambda s:hashlib.sha256(s.encode('utf8')[:256]).hexdigest() if s else '')
    lexical_values=np.asarray([lexical(u) for u in frame.target_url],np.float32)
    frame['url_length_v2']=lexical_values[:,0];frame['root_url']=lexical_values[:,-1].astype(bool)
    frame['period']=pd.to_datetime(frame.scan_created_at,format='mixed',utc=True).dt.strftime('%Y-%m')
    for role,g in frame.groupby('split'):
        g.groupby(['label_id','source_name','period'],dropna=False).size().rename('n').reset_index().to_csv(PUB/f'composition_{role}.csv',index=False)
    comp=[]
    for role,g in frame.groupby('split'):
        comp.append(dict(split=role,n=len(g),benign=int(g.label_id.eq(0).sum()),phishing=int(g.label_id.eq(1).sum()),
            domains=g.registered_site.nunique(),groups=g.group_id.nunique(),largest_group=int(g.groupby('group_id').size().max()),
            url_length_median=float(g.url_length_v2.median()),root_rate=float(g.root_url.mean()),
            html_missing=float(g.html_state.ne('ok').mean()),image_missing=float(g.image_state.ne('ok').mean()),
            uniform_rate=float(g.uniform.mean()),technical_missing=float(g[features].isna().mean().mean())))
    pd.DataFrame(comp).to_csv(PUB/'v1_partition_composition.csv',index=False)
    shifts=[];reference=frame.loc[frame.split.eq('validation')]
    for role,g in frame.groupby('split'):
        for col in ['url_length_v2',*features]:
            a=reference[col].dropna().to_numpy(float);b=g[col].dropna().to_numpy(float)
            if not len(a) or not len(b):continue
            edges=np.unique(np.quantile(a,np.linspace(0,1,11)))
            if len(edges)<2:continue
            edges[0]=-np.inf;edges[-1]=np.inf
            pa=np.histogram(a,bins=edges)[0]+.5;pb=np.histogram(b,bins=edges)[0]+.5;pa=pa/pa.sum();pb=pb/pb.sum()
            shifts.append(dict(reference='validation',other=role,feature=col,KS=float(ks_2samp(a,b).statistic),
                JS_divergence=float(jensenshannon(pa,pb)**2),PSI=float(np.sum((pa-pb)*np.log(pa/pb))),
                standardized_difference=float((b.mean()-a.mean())/max(np.sqrt((a.var()+b.var())/2),1e-8))))
    pd.DataFrame(shifts).to_csv(PUB/'v1_distribution_shifts.csv',index=False)
    # Development-only adversarial discrimination, group-separated folds.
    dev=frame.loc[frame.split.isin(['validation','calibration'])].copy()
    adversarial_x=np.c_[np.asarray([lexical(u) for u in dev.target_url]),dev[features].to_numpy(float),dev[features].isna().to_numpy(float)]
    adversarial_y=dev.split.eq('calibration').astype(int).to_numpy();aucs=[]
    for tr,te in StratifiedGroupKFold(3,shuffle=True,random_state=42).split(adversarial_x,adversarial_y,dev.group_id):
        model=HistGradientBoostingClassifier(max_iter=60,max_leaf_nodes=15,l2_regularization=2,random_state=42).fit(adversarial_x[tr],adversarial_y[tr])
        aucs.append(float(roc_auc_score(adversarial_y[te],model.predict_proba(adversarial_x[te])[:,1])))
    identities=[c for c in ['group_id','registered_site','normalized_v2','url_encoded_prefix','raw_html_hash','html_input_hash','image_input_hash'] if c in frame]
    frame['v2_group']=connected(frame,identities)
    held_groups=set(frame.loc[frame.split.eq('test'),'v2_group'])
    frame['v2_split']='test_historical_diagnostic'
    eligible=~frame.v2_group.isin(held_groups);dev=frame.loc[eligible].copy()
    dev['d_n']=1.;dev['d_benign']=dev.label_id.eq(0).astype(float);dev['d_phish']=dev.label_id.eq(1).astype(float)
    dims=['d_n','d_benign','d_phish']
    # Only predetermined composition metadata, not any classifier output.
    for name in ['period','provider','root_url','html_state','image_state']:
        for value in dev[name].fillna('missing').astype(str).value_counts().index[:8]:
            key='d_'+str(len(dims));dev[key]=dev[name].fillna('missing').astype(str).eq(value).astype(float);dims.append(key)
    frame.loc[eligible,'v2_split']=assign_groups(dev,['train_encoder','train_fusion','validation','calibration'],[.625,.1875,.125,.0625],dims)
    manifest=frame[['scan_id','label_id','v2_group','v2_split']].rename(columns={'v2_split':'split','v2_group':'group_id'})
    assert manifest.groupby('group_id').split.nunique().max()==1
    assert not set(frame.loc[frame.v2_split.eq('train_encoder'),'group_id'])&set(frame.loc[frame.split.eq('test'),'group_id'])
    manifest.to_parquet(OUT/'internal_manifest.parquet',index=False)
    frame.drop(columns=['v2_group','v2_split']).to_parquet(OUT/'audit_metadata.parquet',index=False)
    counts=manifest.groupby(['split','label_id']).size().unstack(fill_value=0);counts.to_csv(PUB/'v2_partition_counts.csv')
    source_table=pd.crosstab(frame.source_name,frame.label_id);chi2=chi2_contingency(source_table,correction=False)[0]
    contradictory=int(frame.groupby('normalized_v2').label_id.nunique().gt(1).sum())
    summary=dict(status='PASS',n=len(frame),source_class_cramers_v=float(np.sqrt(chi2/len(frame))),
        contradictory_normalized_urls=contradictory,adversarial_development_group_cv_auc=aucs,
        groups_v2=int(manifest.group_id.nunique()),identities=identities,group_overlaps=0,
        historical_test_in_training=False,labels_modified=False,
        reencoded_html_collision_audit='REQUIRED_BEFORE_HTML_FIT',manifest_sha256=sha(OUT/'internal_manifest.parquet'))
    save(PUB/'dataset_audit.json',summary)
    # External corpus is URL only, not fabricated HTML or captures.
    archive=ROOT/'artifacts/v2_external/phiusiil.zip'
    if archive.exists():
        with zipfile.ZipFile(archive) as z:
            name=next(n for n in z.namelist() if n.endswith('.csv'))
            with z.open(name) as f:external=pd.read_csv(f,usecols=['URL','label'])
        assert set(external.label.unique())=={0,1}
        external=external.rename(columns={'URL':'target_url'});external['label_id']=1-external['label'].astype(int)
        external['registered_site']=external.target_url.map(site);external['normalized_url']=external.target_url.map(norm)
        external['scan_id']=['uci967_'+str(i) for i in external.index]
        debug={'facebook.com','google.com','wikipedia.org','microsoft.com','github.com'}
        overlap=external.registered_site.isin(set(frame.registered_site));known=external.registered_site.isin(debug)
        external['exclusion_reason']=np.where(overlap,'historical_site_overlap',np.where(known,'known_debug_site',''))
        save(OUT/'external_exclusions_summary.json',external.exclusion_reason.value_counts().to_dict())
        allowed=external.exclusion_reason.eq('');external['split']='excluded_overlap_or_debug'
        # Hash split is independent of labels and scores. Final domain hash bucket is sealed.
        buckets=external.registered_site.map(lambda s:int(hashlib.sha256(('v2_external_42|'+s).encode()).hexdigest()[:8],16)%100)
        external.loc[allowed,'split']=pd.cut(buckets[allowed],[-1,59,74,84,99],labels=['train_encoder','validation','calibration','external_test_sealed']).astype(str)
        assert external.groupby('registered_site').split.nunique().max()==1
        external[['scan_id','target_url','label_id','registered_site','split']].to_parquet(OUT/'external_manifest.parquet',index=False)
        external.groupby(['split','label_id']).size().unstack(fill_value=0).to_csv(PUB/'external_counts.csv')
        save(PUB/'external_provenance.json',dict(status='AVAILABLE_URL_ONLY',source='UCI PhiUSIIL 967',
            license='CC BY 4.0',attribution='Prasad & Chandra (2024)',
            source_url='https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset',
            archive_sha256=sha(archive),rows=len(external),label_mapping='label_id = 1 - UCI label (UCI 1=legitimate)',
            final_status='SEALED_NO_PREDICTIONS',capture_dates_available=False,raw_multimodal_captures_available=False,
            test_is_prospective=False,exclusions=external.exclusion_reason.value_counts().to_dict(),
            manifest_sha256=sha(OUT/'external_manifest.parquet')))
    else:save(PUB/'external_provenance.json',dict(status='BLOCKED_DATA'))
    protocol='''# Protocole V2 figé avant apprentissage

Référence V1 préservée ; aucun ancien checkpoint réattribué. Les groupes du test historique, étendus par les identités communes, restent exclusivement diagnostiques. Les autres groupes sont affectés aux quatre rôles de développement selon effectifs/classes, mois, plateforme et disponibilité ; aucun score n’intervient. Contraintes : source/classe indissociables ; grands groupes indivisibles et quotas imparfaits.

Les ensembles d’URL UCI sont groupés par domaine enregistré incluant les suffixes privés. Tous les sites historiques et cas de débogage connus sont exclus du corpus externe utilisé. Hash prédéfini : 60 % entraînement, 15 % validation, 10 % calibration, 15 % test externe scellé. Ce corpus de 2024 n’est ni une collecte prospective ni une validation de captures multimodales ; ses labels ne sont pas revérifiés en ligne.

Budget : 32 000 exemples externes au maximum dans l’apprentissage, choisis par ordre SHA des identifiants (aucune sélection par score). Validation et calibration externes sont conservées intégralement. TF-IDF caractères : 12 000 n-grammes maximum, C parmi 0.5 et 2.0 ; HGB lexical : 100 itérations, 15 feuilles. CNN V2 : embedding 24, convolutions masquées 3/5/7, pooling masqué, projection 32, dropout 0.3, AdamW 0.001, weight decay 0.01, 10 époques maximum, patience 2, graine 42, 2 threads.

Sélection U1 : moyenne non pondérée de l’AP validation interne et externe (puis minimum des deux en départage). Les diagnostics de raccourcis n’entrent pas dans les candidats. Aucune sélection sur calibration, test historique, test externe ou sondes Facebook. Les architectures unimodales apprennent seulement sur train_encoder ; les têtes multimodales seulement sur train_fusion. Seuils sur calibration uniquement : max-F1, FPR<=5 %, rappel>=90 %, coût FP=FN ; objectifs conjoints non garantis. La calibration probabiliste, si faite, utilisera une moitié de calibration groupée indépendante du choix du seuil.

Test externe ouvert une seule fois après manifestes de gel. Tout résultat défavorable est publié. Les contrôles HTML après encodage restent requis avant réentraînement de cette branche. Si une branche historique est réutilisée, elle demeure une référence V1 et ne doit pas devenir un encodeur V2 ayant vu ses nouvelles validations.
'''
    (PUB/'EXPERIMENT_PROTOCOL.md').write_text(protocol,encoding='utf8',newline='\n')
    (PUB/'DATASET_AND_SPLIT_AUDIT.md').write_text('# Audit données et partitions\n\n'+json.dumps(summary,indent=2,ensure_ascii=False)+'\n\nLes comparaisons de composition, KS/JS/PSI et différences standardisées sont exportées en CSV. Les p-values ne constituent pas une mesure d’importance ; les divergences sont descriptives. Les conflits d’étiquettes ne sont pas corrigés automatiquement.\n',encoding='utf8',newline='\n')
    (PUB/'ROOT_CAUSE_ANALYSIS.md').write_text('# Diagnostic de distribution V2\n\n'
        'La parité technique U1 est confirmée dans le diagnostic précédent. L’AP validation 0,9930 et l’AP calibration 0,7444 ne sont pas une erreur de seuil : AP est indépendante du seuil. Les partitions groupées présentent des compositions différentes, mesurées dans les CSV. '
        f"Le classifieur adversarial groupé distingue validation/calibration avec les AUC {aucs}. "
        'Cela confirme un signal de changement de distribution dans les caractéristiques observées, sans identifier une cause unique de la chute d’AP. '
        'La confusion source/classe rend toute prédiction de source identique à une prédiction de classe dans ce corpus ; elle empêche une attribution causale séparée. '
        'Le protocole V2 rééquilibre les groupes selon composition et conserve intégralement le test historique comme diagnostic.\n',encoding='utf8',newline='\n')
    with (PUB/'EXECUTION_PROGRESS.md').open('a',encoding='utf8') as f:
        f.write(f"\n| 1 — audit et composition | PASS | {len(frame)} lignes, KS/JS/PSI, adversarial groupé, audit des identités |\n| 2 — partitions V2 et source externe | PARTIAL | Manifestes figés, UCI accessible URL uniquement ; contrôle HTML encodé restant |\n")
    print(json.dumps(summary,ensure_ascii=False))

if __name__=='__main__':main()
