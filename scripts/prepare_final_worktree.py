"""Create a local release candidate. Originals remain untouched; never push."""
from pathlib import Path
import hashlib,json,os,shutil,subprocess,sys
ROOT=Path(__file__).resolve().parents[1];DEST=ROOT.parent/'PhiShark-Final-Soutenance'
PRIVATE=ROOT/'artifacts/final_publication'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def git(*args,cwd=ROOT):return subprocess.check_output(['git',*args],cwd=cwd,text=True,encoding='utf8',stderr=subprocess.STDOUT).strip()
def main():
    status=json.loads((ROOT/'reports/final/status.json').read_text(encoding='utf8'))
    if status['status']!='READY_WITH_LIMITATIONS':raise RuntimeError('Delivery checks and visual review must precede release preparation.')
    review=json.loads((PRIVATE/'content_review.json').read_text(encoding='utf8'))
    transforms={'models/preprocess.json','models/fusion_scaling.json'}
    if {x['file'] for x in review['blocked']}!=transforms:raise RuntimeError('Unexpected exclusions: inspect publication review first.')
    if any(x['reasons']!=['PRIVATE_SCAN_IDENTIFIER'] for x in review['blocked']):raise RuntimeError('Unknown exclusion reason.')
    branch='final-soutenance'
    if DEST.exists() or git('branch','--list',branch):raise RuntimeError('Final branch/worktree already exists; inspect and reuse without overwriting.')
    source_commit=git('rev-parse','HEAD')
    # An independent public snapshot avoids carrying the old fitted_ids through
    # ancestor commits. Existing branches/history are neither rewritten nor deleted.
    git('worktree','add','--orphan','-b',branch,str(DEST))
    files=[]
    for item in review['files']+review['blocked']:
        source=ROOT/item['file']
        if sha(source)!=item['sha256']:raise RuntimeError('Reviewed source changed: '+item['file'])
        target=DEST/item['file'];target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target);files.append(item['file'])
    receipt=[]
    for name in sorted(transforms):
        source=ROOT/name;payload=json.loads(source.read_text(encoding='utf8'));old=dict(payload)
        ids=payload.pop('fitted_ids')
        # Every inference input is unchanged. Only private membership lists are removed.
        assert payload=={key:value for key,value in old.items() if key!='fitted_ids'}
        payload['private_training_membership']=dict(omitted=True,count=len(ids),sha256=hashlib.sha256(json.dumps(ids,separators=(',',':')).encode()).hexdigest())
        target=DEST/name;target.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf8')
        receipt.append(dict(file=name,original_sha256=sha(source),public_sha256=sha(target),omitted_field='fitted_ids',count=len(ids),numerical_inference_parameters_unchanged=True))
    manifest=DEST/'models/manifest.json';payload=json.loads(manifest.read_text(encoding='utf8'))
    for name in transforms:payload['files'][name.removeprefix('models/')]=sha(DEST/name)
    payload['privacy_transform']='Private fitted_ids omitted; numerical preprocessing and checkpoint weights unchanged.'
    manifest.write_text(json.dumps(payload,indent=2),encoding='utf8')
    note=DEST/'reports/final/PUBLIC_RELEASE_TRANSFORMS.json'
    note.write_text(json.dumps(dict(status='PRIVATE_MEMBERSHIP_REMOVED',files=receipt,originals_preserved=True,
        source_commit=source_commit,
        note='Independent public snapshot, with no parent commit containing the old private membership lists. Original branches and their histories remain untouched locally. No force push or history rewrite performed.'),indent=2),encoding='utf8');files.append(note.relative_to(DEST).as_posix())
    audit=PRIVATE/'release_review';audit.mkdir(exist_ok=True)
    environment=dict(os.environ,PHISHARK_PUBLICATION_ROOT=str(DEST),PHISHARK_PUBLICATION_OUT=str(audit),
        PHISHARK_PUBLICATION_METADATA=str(ROOT/'data/raw/phishark2026_public_metadata.csv'))
    subprocess.run([sys.executable,str(ROOT/'scripts/audit_final_publication.py')],cwd=DEST,env=environment,check=True)
    public=json.loads((audit/'content_review.json').read_text(encoding='utf8'))
    if public['blocked']:raise RuntimeError('Public tree still has exclusions; nothing staged or committed.')
    pathspec=PRIVATE/'release_pathspec.nul';pathspec.write_bytes(b'\0'.join(name.encode('utf8') for name in sorted(set(files)))+b'\0')
    # Commit is deliberately a separate final step after inference parity in this tree.
    (PRIVATE/'candidate.json').write_text(json.dumps(dict(status='LOCAL_RELEASE_CANDIDATE',worktree=str(DEST),branch=branch,
        files=len(set(files)),pathspec=str(pathspec),privacy_review='PASS_CONTENT_REVIEW',source_commit=source_commit,
        independent_snapshot=True,commit_created=False,push_performed=False),indent=2),encoding='utf8')
    print('FINAL_WORKTREE_PREPARED',DEST)
if __name__=='__main__':main()
