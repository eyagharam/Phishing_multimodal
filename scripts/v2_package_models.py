"""Package only genuinely trained V2 weights after frozen evaluation and parity checks."""
from pathlib import Path
import ast,hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT/'.runtime'))
from v2_audit_prepare import OUT,PUB,ACTIVE,save,sha

def main():
    state=json.loads((OUT/'evaluation_stage.json').read_text(encoding='utf8'));assert state['status']=='PASS_EXECUTION'
    frozen=json.loads((OUT/'frozen_v2.json').read_text(encoding='utf8'))
    for name,expected in frozen['model_hashes'].items():assert sha(OUT/name)==expected,name
    destination=ROOT/'models/v2_candidate'
    if destination.exists():raise FileExistsError('Preserve the existing V2 bundle; use a new explicit release directory')
    destination.mkdir()
    for name in ['U1','U2','U3','U4','M2']:
        folder=destination/name;folder.mkdir();shutil.copy2(OUT/'neural'/name/'best.pt',folder/'best.pt')
        shutil.copy2(OUT/'neural'/name/'complete.json',folder/'complete.json')
    (destination/'fusion').mkdir()
    for p in (OUT/'fusion').glob('*.joblib'):
        if p.name!='platt_diagnostic.joblib':shutil.copy2(p,destination/'fusion'/p.name)
    for name in ['html_vocab.json','technical_preprocess.json','frozen_v2.json']:
        shutil.copy2(OUT/name,destination/name)
    selected=frozen['selected_standalone_url']
    if selected!='U1_CNN_V2':shutil.copy2(OUT/'baselines'/selected/'model.joblib',destination/'url_selected.joblib')
    keep={'MaskedSequenceCNN','CompactImageCNN','DenseEncoder','ArrayDataset','url_array','predict'}
    nodes=[n for n in ast.parse((ROOT/'scripts/v2_neural.py').read_text(encoding='utf8')).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in keep]
    helpers=[n for n in ast.parse((ROOT/'scripts/v2_audit_prepare.py').read_text(encoding='utf8')).body if isinstance(n,ast.FunctionDef) and n.name in {'norm','lexical'}]
    source='from pathlib import Path\nfrom collections import Counter\nfrom urllib.parse import urlsplit\nimport re\nimport numpy as np\nimport torch\nfrom torch import nn\nfrom torch.utils.data import Dataset,DataLoader\nROOT=Path(__file__).resolve().parents[2]\n\n'
    source+='\n\n'.join(ast.unparse(n) for n in helpers+nodes)+'\n'
    (destination/'architecture.py').write_text(source,encoding='utf8',newline='\n')
    import pandas as pd
    metrics=pd.read_csv(PUB/'external_final_metrics.csv')
    point=metrics.loc[metrics.model.eq(selected)&metrics.policy.eq('fpr05')&metrics.dataset.eq('UCI967')].iloc[0].to_dict()
    deep_point=metrics.loc[metrics.model.eq(selected)&metrics.policy.eq('fpr05')&metrics.dataset.eq('PhreshPhish')].iloc[0].to_dict()
    save(destination/'release.json',dict(version='V2',experiment=ACTIVE['experiment_id'],url_selected=selected,
        external_default_policy='fpr05',external_url_metrics=point,external_phresh_metrics=deep_point,
        calibration_joint_target_status=frozen['external_url_policies'][selected]['joint_target_status'],
        external_multimodal_status='BLOCKED_DATA',production_security_validation=False,
        architectures='V2 fresh byte/word masked CNNs, fresh compact image CNN and fresh technical MLP'))
    save(destination/'manifest.json',dict(version='V2',experiment=ACTIVE['experiment_id'],
         files={p.relative_to(destination).as_posix():sha(p) for p in destination.rglob('*') if p.is_file()},
         source_files=dict(neural=sha(ROOT/'scripts/v2_neural.py'),preparation=sha(ROOT/'scripts/v2_audit_prepare.py'))))
    print('V2_BUNDLE_CREATED',selected,flush=True)

if __name__=='__main__':main()
