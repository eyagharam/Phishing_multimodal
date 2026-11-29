"""Fit HTML vocabulary on encoder-train only and close encoded collisions monotonically."""
from pathlib import Path
from collections import Counter
from itertools import islice
import hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'))
sys.path.insert(0,str(ROOT/'scripts'))
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from v2_audit_prepare import ACTIVE,OUT,PUB,connected,assign_groups,save,sha

def tokens(value):return [m[0] for m in islice(re.finditer(r'\w+|[^\w\s]',str(value).lower()),513)]

def main():
    frame=pd.read_parquet(OUT/'audit_metadata.parquet');manifest=pd.read_parquet(OUT/'internal_manifest.parquet')
    assert frame.scan_id.is_unique and len(frame)==len(manifest)
    frame=frame.merge(manifest.rename(columns={'split':'v2_split','group_id':'v2_group'}),on=['scan_id','label_id'],validate='one_to_one')
    lookup={v:i for i,v in enumerate(frame.scan_id)}
    parquet=pq.ParquetFile(ROOT/ACTIVE['canonical_cache']);old_test_ids=set(frame.loc[frame.split.eq('test'),'scan_id'])
    revisions=[]
    for iteration in range(len(frame)):
        training=set(frame.loc[frame.v2_split.eq('train_encoder'),'scan_id']);counter=Counter()
        for batch in parquet.iter_batches(batch_size=256,columns=['scan_id','html_text']):
            values=batch.to_pydict()
            for scan,text in zip(values['scan_id'],values['html_text']):
                if scan in training:counter.update(tokens(text)[:512])
        vocabulary={word:i+2 for i,(word,_) in enumerate(sorted(counter.items(),key=lambda item:(-item[1],item[0]))[:16000])}
        encoded=np.lib.format.open_memmap(OUT/'html_encoded.npy',mode='w+',dtype='uint16',shape=(len(frame),512))
        encoded[:]=0;fingerprints=['']*len(frame);lengths=np.zeros(len(frame),np.int32)
        for batch in parquet.iter_batches(batch_size=256,columns=['scan_id','html_text']):
            values=batch.to_pydict()
            for scan,text in zip(values['scan_id'],values['html_text']):
                if scan not in lookup:continue
                i=lookup[scan];words=tokens(text);lengths[i]=len(words)
                if not words:continue
                ids=[vocabulary.get(word,1) for word in words[:512]];encoded[i,:len(ids)]=ids
                fingerprints[i]=hashlib.sha256(encoded[i].tobytes()).hexdigest()
        encoded.flush();del encoded
        frame['v2_encoded_html_hash']=fingerprints
        merged=connected(frame,['v2_group','v2_encoded_html_hash'])
        previous=frame.v2_group.nunique();current=len(np.unique(merged))
        revisions.append(dict(iteration=iteration,groups_before=previous,groups_after=current,vocabulary=len(vocabulary)))
        if previous==current:break
        assert current<previous,'Refinement must monotonically reduce components'
        frame['v2_group']=merged
        locked=set(frame.loc[frame.scan_id.isin(old_test_ids),'v2_group'])
        dev=frame.loc[~frame.v2_group.isin(locked)].copy()
        dev['d_n']=1.;dev['d_benign']=dev.label_id.eq(0).astype(float);dev['d_phish']=dev.label_id.eq(1).astype(float)
        dims=['d_n','d_benign','d_phish']
        for name in ['period','provider','root_url','html_state','image_state']:
            for value in dev[name].fillna('missing').astype(str).value_counts().index[:8]:
                key='d_'+str(len(dims));dev[key]=dev[name].fillna('missing').astype(str).eq(value).astype(float);dims.append(key)
        frame['v2_split']='test_historical_diagnostic'
        frame.loc[dev.index,'v2_split']=assign_groups(dev,['train_encoder','train_fusion','validation','calibration'],[.625,.1875,.125,.0625],dims)
    result=frame[['scan_id','label_id','v2_group','v2_split']].rename(columns={'v2_group':'group_id','v2_split':'split'})
    assert result.groupby('group_id').split.nunique().max()==1
    populated=frame.v2_encoded_html_hash.ne('')
    assert frame.loc[populated].groupby('v2_encoded_html_hash').v2_split.nunique().max()==1
    assert frame.loc[frame.scan_id.isin(old_test_ids),'v2_split'].eq('test_historical_diagnostic').all()
    for role in ['train_encoder','train_fusion','validation','calibration']:
        assert frame.loc[frame.v2_split.eq(role),'label_id'].nunique()==2,role
    result.to_parquet(OUT/'internal_manifest.parquet',index=False)
    save(OUT/'html_vocab.json',vocabulary)
    save(OUT/'encoded_row_order.json',frame.scan_id.tolist())
    coverage=[]
    encoded=np.load(OUT/'html_encoded.npy',mmap_mode='r')
    for role,subset in frame.groupby('v2_split'):
        idx=subset.index.to_numpy();values=encoded[idx]
        coverage.append(dict(split=role,n=len(idx),unknown_rate=float((values==1).sum()/max((values!=0).sum(),1)),
            truncated_fraction=float((lengths[idx]>512).mean()),empty_fraction=float((lengths[idx]==0).mean())))
    pd.DataFrame(coverage).to_csv(PUB/'html_encoding_quality.csv',index=False)
    result.groupby(['split','label_id']).size().unstack(fill_value=0).to_csv(PUB/'v2_partition_counts.csv')
    frozen=dict(status='PASS',revisions=revisions,group_overlaps=0,encoded_html_overlaps=0,
        vocab_train_only=True,html_length=512,url_byte_length=256,
        manifest_sha256=sha(OUT/'internal_manifest.parquet'),html_vocabulary_sha256=sha(OUT/'html_vocab.json'),
        row_order_sha256=sha(OUT/'encoded_row_order.json'),labels_changed=False,models_fitted=False)
    save(PUB/'encoding_and_split_checks.json',frozen)
    with (PUB/'EXECUTION_PROGRESS.md').open('a',encoding='utf8') as f:
        f.write(f"\n| 2 — collisions après encodage | PASS | {len(revisions)} itérations monotones, vocabulaire HTML train seul, aucun chevauchement encodé contrôlé |\n")
    print(json.dumps(frozen,ensure_ascii=False))

if __name__=='__main__':main()
