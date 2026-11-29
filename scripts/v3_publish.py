"""Publish the preselected URL experiment without replacing the V2 encoders."""
from pathlib import Path
import json,hashlib,shutil,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT))
import joblib
import pandas as pd
OUT=ROOT/'artifacts/v3/url_correction';PUB=ROOT/'reports/v3'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False,default=str),encoding='utf8')

def main():
    frozen=json.loads((OUT/'frozen.json').read_text(encoding='utf8'));assert (OUT/'evaluation.json').exists()
    target=ROOT/'models/v3';target.mkdir(exist_ok=True)
    name=frozen['selected'];source=OUT/'candidates'/name/'model.joblib'
    assert sha(source)==frozen['model_hashes'][name]
    if (target/'url_selected.joblib').exists():assert sha(target/'url_selected.joblib')==sha(source)
    else:shutil.copy2(source,target/'url_selected.joblib')
    shutil.copy2(OUT/'frozen.json',target/'frozen.json');shutil.copy2(ROOT/'src/url_features.py',target/'feature_source.py')
    metrics=pd.read_csv(PUB/'new_test_metrics.csv');point=metrics.loc[metrics.model.eq(name)&metrics.policy.eq('fpr05')].iloc[0].to_dict()
    save(target/'release.json',dict(version='V3',selected=name,threshold=frozen['policies'][name]['thresholds']['fpr05'],
        joint_target_status=frozen['policies'][name]['joint_target_status'],new_test=point,
        multimodal_encoder_version='V2 unchanged',security_validation=False,features_source_sha256=sha(ROOT/'src/url_features.py'),
        selection='Four validation AP means, frozen before independent test; no test-based reselection',
        interpretation='Experimental standalone URL branch; not evidence of an improvement in multimodal fusion'))
    save(target/'manifest.json',dict(version='V3',files={p.relative_to(target).as_posix():sha(p) for p in target.iterdir() if p.is_file() and p.name!='manifest.json'}))
    convergence=[]
    for candidate in frozen['model_hashes']:
        model=joblib.load(OUT/'candidates'/candidate/'model.joblib');classifier=model[-1]
        convergence.append(dict(model=candidate,n_iter=int(classifier.n_iter_.max()),max_iter=classifier.max_iter,iteration_limit_reached=bool(classifier.n_iter_.max()>=classifier.max_iter)))
    pd.DataFrame(convergence).to_csv(PUB/'solver_diagnostics.csv',index=False)
    # Preserve all V2 deployed weights exactly; intentionally updated documents have physical backups.
    protected=json.loads((OUT/'protected_before.json').read_text(encoding='utf8'));failures=[]
    for name,expected in protected.items():
        actual=ROOT/name
        if sha(actual)==expected:continue
        backup=OUT/'before'/name
        if not name.startswith('models/v2/') and backup.exists() and sha(backup)==expected:continue
        failures.append(name)
    assert not failures,failures
    save(PUB/'preservation.json',dict(status='PASS',protected_files=len(protected),changed_v2_weights=False,document_backups='artifacts/v3/url_correction/before'))
    print('V3_EXPERIMENT_PACKAGED',frozen['selected'])

if __name__=='__main__':main()
