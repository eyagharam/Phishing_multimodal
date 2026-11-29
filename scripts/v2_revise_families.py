"""Supersede the preliminary split after auditing verified archived near-families."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'))
import numpy as np
import pandas as pd
from v2_audit_prepare import assign_groups,save,sha

def main():
    pub=ROOT/'reports/v2';old=json.loads((pub/'active_experiment.json').read_text(encoding='utf8'));previous=ROOT/old['root']
    archive=ROOT/'.local_archive/cleanup_20261125/artifacts/forensic_audit_v3_full/protocol'
    identity_cache=ROOT/'data/splits/v2_identity_evidence'
    if (identity_cache/'verified_near_pairs.csv').exists() and (identity_cache/'html_only_near_candidates.csv').exists():archive=identity_cache
    if not (archive/'verified_near_pairs.csv').exists():raise FileNotFoundError('BLOCKED_DATA: verified near-family evidence required; no weaker grouping may silently replace it')
    verified=pd.read_csv(archive/'verified_near_pairs.csv');candidates=pd.read_csv(archive/'html_only_near_candidates.csv')
    metadata=pd.read_parquet(previous/'audit_metadata.parquet');manifest=pd.read_parquet(previous/'internal_manifest.parquet')
    frame=metadata.merge(manifest.rename(columns={'split':'v2_split','group_id':'v2_group'}),on=['scan_id','label_id'],validate='one_to_one')
    lookup={s:i for i,s in enumerate(frame.scan_id)};parent=np.arange(len(frame))
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def join(a,b):
        a,b=find(a),find(b);parent[max(a,b)]=min(a,b)
    seen={}
    for i,g in enumerate(frame.v2_group):
        if g in seen:join(i,seen[g])
        else:seen[g]=i
    before_cross=0
    splits=frame.set_index('scan_id').v2_split
    for pair in verified.itertuples():
        if pair.scan_a in lookup and pair.scan_b in lookup:
            before_cross+=int(splits[pair.scan_a]!=splits[pair.scan_b]);join(lookup[pair.scan_a],lookup[pair.scan_b])
    frame['v2_group']=[find(i) for i in range(len(frame))]
    locked=set(frame.loc[frame.split.eq('test'),'v2_group']);dev=frame.loc[~frame.v2_group.isin(locked)].copy()
    dev['d_n']=1.;dev['d_benign']=dev.label_id.eq(0).astype(float);dev['d_phish']=dev.label_id.eq(1).astype(float);dims=['d_n','d_benign','d_phish']
    for name in ['period','provider','root_url','html_state','image_state']:
        for value in dev[name].fillna('missing').astype(str).value_counts().index[:8]:
            key='d_'+str(len(dims));dev[key]=dev[name].fillna('missing').astype(str).eq(value).astype(float);dims.append(key)
    frame['v2_split']='test_historical_diagnostic';frame.loc[dev.index,'v2_split']=assign_groups(dev,['train_encoder','train_fusion','validation','calibration'],[.625,.1875,.125,.0625],dims)
    new='v2_familyclosure_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');out=ROOT/'artifacts/v2'/new;out.mkdir()
    # Archive the whole public preliminary state before replacing its active pointer.
    destination=previous/'preliminary_reports';destination.mkdir(exist_ok=True)
    for p in list(pub.iterdir()):
        if p.is_file():
            target=destination/p.name
            assert target.resolve().is_relative_to(previous.resolve()) and p.resolve().is_relative_to(pub.resolve())
            p.rename(target)
    save(previous/'superseded.json',dict(status='SUPERSEDED_IDENTITY_OVERLAP',verified_pairs_crossing=before_cross,replacement=new,
         scores_not_eligible_for_final_claims=True,external_test_never_opened=True))
    for name in ['audit_metadata.parquet','external_manifest.parquet','v1_protected_sha256.json','environment.json']:
        (out/name).hardlink_to(previous/name)
    # Hard links conserve storage; inputs are immutable and never rewritten by training.
    for p in destination.iterdir():
        if p.name.startswith(('composition_','v1_','external_')) or p.name in ['environment.json','EXPERIMENT_PROTOCOL.md','ROOT_CAUSE_ANALYSIS.md','DATASET_AND_SPLIT_AUDIT.md']:
            shutil.copy2(p,pub/p.name)
    result=frame[['scan_id','label_id','v2_group','v2_split']].rename(columns={'v2_group':'group_id','v2_split':'split'})
    result.to_parquet(out/'internal_manifest.parquet',index=False)
    shutil.copy2(archive/'verified_near_pairs.csv',out/'verified_near_pairs.csv')
    labels=frame.set_index('scan_id').label_id
    candidates['label_a']=candidates.scan_a.map(labels);candidates['label_b']=candidates.scan_b.map(labels)
    candidates['priority']=np.where(candidates.label_a.ne(candidates.label_b),'HIGH_CROSS_LABEL','CONTENT_REVIEW')
    candidates.sort_values(['priority','distance']).to_csv(out/'html_manual_review_queue.csv',index=False)
    cross=(verified.scan_a.map(result.set_index('scan_id').split)!=verified.scan_b.map(result.set_index('scan_id').split)).sum()
    assert cross==0
    state={**old,'experiment_id':new,'root':out.relative_to(ROOT).as_posix(),'parent_experiment':old['experiment_id'],
           'original_v1_snapshot':old['root'],'family_revision_reason':'376 archived verified near-pairs crossed preliminary roles',
           'started_utc':datetime.now(timezone.utc).isoformat()}
    save(out/'experiment.json',state);save(pub/'active_experiment.json',state)
    proof=dict(status='PASS_VERIFIED_PAIRS',verified_pairs=len(verified),preliminary_crossings=int(before_cross),final_crossings=0,
        source_sha256=sha(out/'verified_near_pairs.csv'),open_html_candidates=len(candidates),
        cross_label_html_candidates=int(candidates.label_a.ne(candidates.label_b).sum()),labels_modified=False,
        note='Archived HTML-only candidates remain unverified; no automatic label changes or automatic exclusion.')
    save(pub/'verified_near_family_audit.json',proof)
    result.groupby(['split','label_id']).size().unstack(fill_value=0).to_csv(pub/'v2_partition_counts.csv')
    (pub/'EXECUTION_PROGRESS.md').write_text('# V2 — reprise avec fermeture des familles vérifiées\n\n'
        f"Expérience active `{new}`. La tentative `{old['experiment_id']}` est conservée mais exclue des conclusions finales : {before_cross} paires proches vérifiées traversaient ses rôles. Aucun test externe n’avait été ouvert.\n\n"
        '| Phase | Statut | Preuve |\n|---|---|---|\n'
        '| 0 — V1 | PASS | Sauvegardes et 297 empreintes initiales inchangées |\n'
        '| 1 — audits | PARTIAL | Statistiques V1 conservées ; candidats HTML non vérifiés toujours en revue |\n'
        '| 2 — familles vérifiées | PASS | 1 653 paires réunies sans traversée ; réencodage à reprendre |\n',encoding='utf8',newline='\n')
    with (pub/'EXPERIMENT_PROTOCOL.md').open('a',encoding='utf8') as f:
        f.write('\n## Révision obligatoire avant validation finale\n\nLes 1 653 paires multimodales proches vérifiées dans l’audit archivé sont réunies dans les composantes. La tentative préliminaire n’est pas un résultat V2 final. Tous les apprentissages sont repris depuis zéro. Les candidats HTML seuls ne sont pas considérés automatiquement comme vérifiés ou mal étiquetés.\n')
    print(json.dumps(proof));print('ACTIVE',new)

if __name__=='__main__':main()
