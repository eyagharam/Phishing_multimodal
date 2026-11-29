"""V2 invariants that matter for leakage and decision interpretation."""
from pathlib import Path
import json,sys
import numpy as np
import pytest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))

def test_url_masked_pooling_is_padding_invariant_and_empty_is_finite():
    import torch
    from v2_neural import MaskedSequenceCNN
    torch.manual_seed(42);model=MaskedSequenceCNN(257).eval()
    x=torch.tensor([[13,54,6,77,19]])
    with torch.inference_mode():
        a=model(x);b=model(torch.nn.functional.pad(x,(0,27)))
        assert torch.allclose(a,b,atol=1e-6)
        assert model.encode(x).shape==(1,32)
        assert torch.isfinite(model(torch.zeros((2,40),dtype=torch.long))).all()

def test_threshold_policies_respect_calibration_ties_and_report_infeasibility():
    from v2_metrics import policies,metrics
    y=np.array([0]*20+[1]*20);p=np.array([.7]*20+[.8]*10+[.6]*10)
    result=policies(y,p);threshold=result['thresholds']['fpr05']
    assert threshold>.7
    point=metrics(y,p,threshold)
    assert point['FPR']<=.05 and point['recall']==.5
    assert result['joint_target_status']=='NON_ATTAINED'
    assert result['selection_population']=='calibration_only'

def test_external_label_mapping_and_group_separation():
    import pandas as pd
    state=json.loads((ROOT/'reports/v2/active_experiment.json').read_text(encoding='utf8'))
    folder=ROOT/state['root']
    if not (folder/'external_manifest.parquet').exists():pytest.skip('Private V2 external corpus not installed')
    external=pd.read_parquet(folder/'external_manifest.parquet')
    internal=pd.read_parquet(folder/'audit_metadata.parquet',columns=['registered_site'])
    usable=external.loc[external.split.ne('excluded_overlap_or_debug')]
    assert usable.groupby('registered_site').split.nunique().max()==1
    assert not set(usable.registered_site)&set(internal.registered_site)
    assert not set(usable.registered_site)&{'facebook.com','google.com','wikipedia.org','github.com','microsoft.com'}
    assert set(usable.label_id.unique())=={0,1}
    phresh_path=folder/'phresh_manifest.parquet'
    if phresh_path.exists():
        phresh=pd.read_parquet(phresh_path)
        assert phresh.groupby('registered_site').split.nunique().max()==1
        assert phresh.groupby('encoded_prefix').split.nunique().max()==1
        assert phresh.groupby('sha256').split.nunique().max()==1
        assert not set(phresh.registered_site)&(set(external.registered_site)|set(internal.registered_site))

def test_internal_groups_and_encoded_inputs_are_closed_before_training():
    import pandas as pd
    state=json.loads((ROOT/'reports/v2/active_experiment.json').read_text(encoding='utf8'));folder=ROOT/state['root']
    if not (folder/'internal_manifest.parquet').exists():pytest.skip('Private V2 partitions not installed')
    manifest=pd.read_parquet(folder/'internal_manifest.parquet')
    assert manifest.groupby('group_id').split.nunique().max()==1
    check=json.loads((ROOT/'reports/v2/encoding_and_split_checks.json').read_text(encoding='utf8'))
    assert check['encoded_html_overlaps']==0 and check['vocab_train_only']
    original=pd.read_parquet(ROOT/'data/splits/77162f55317be0844ec3/manifest.parquet')
    test=set(original.loc[original.split.eq('test'),'scan_id'])
    assert manifest.loc[manifest.scan_id.isin(test),'split'].eq('test_historical_diagnostic').all()
    pairs_file=folder/'verified_near_pairs.csv'
    if pairs_file.exists():
        pairs=pd.read_csv(pairs_file);group=manifest.set_index('scan_id').group_id
        assert pairs.scan_a.map(group).eq(pairs.scan_b.map(group)).all()


def test_frozen_selection_precedes_final_test_opening():
    state=json.loads((ROOT/'reports/v2/active_experiment.json').read_text(encoding='utf8'));folder=ROOT/state['root']
    if not (folder/'final_test_opened.json').exists():pytest.skip('V2 test still sealed')
    import hashlib
    frozen=json.loads((folder/'frozen_v2.json').read_text(encoding='utf8'))
    opened=json.loads((folder/'final_test_opened.json').read_text(encoding='utf8'))
    assert frozen['frozen_utc']<=opened['opened_utc']
    assert hashlib.sha256((folder/'frozen_v2.json').read_bytes()).hexdigest()==opened['frozen_sha256']
    selected=max(frozen['candidate_validation_scores'],key=lambda n:(frozen['candidate_validation_scores'][n],frozen['candidate_validation_minima'][n],n))
    assert frozen['selected_standalone_url']==selected
    assert frozen['final_test_used_for_selection'] is False


def test_v2_inference_is_offline_and_uses_its_frozen_policy(monkeypatch):
    if not (ROOT/'models/v2/manifest.json').exists():pytest.skip('V2 release not activated yet')
    import socket
    from src.v2_inference import V2InferenceEngine
    monkeypatch.setattr(socket,'create_connection',lambda *a,**k:pytest.fail('Inference must remain offline'))
    engine=V2InferenceEngine();a=engine.predict_url('http://example.org/login');b=engine.predict_url('https://example.org/login')
    assert a['models']['U1']['score']==b['models']['U1']['score']
    name=engine.release['url_selected']
    assert a['models']['U1']['threshold']==engine.frozen['external_url_policies'][name]['thresholds']['fpr05']
    assert a['models']['U1']['security_verdict_established'] is False
    assert a['model_version']=='V2' and a['network_access'] is False


def test_actual_ui_v2_comparison_preserves_known_errors_and_clears_stale_version():
    if not (ROOT/'models/v2/manifest.json').exists():pytest.skip('V2 release not activated')
    import pandas as pd
    import streamlit as st
    from streamlit.testing.v1 import AppTest
    st.cache_resource.clear()
    app=AppTest.from_file(str(ROOT/'app.py'),default_timeout=45).run()
    assert not app.exception and app.selectbox(key='model_version').value.startswith('V2')
    app.checkbox(key='compare_versions').set_value(True).run()
    app.text_input(key='url_value').set_value('https://www.facebook.com/')
    app.button(key='url_submit').click().run()
    assert not app.exception
    result=app.session_state['url_result']
    expected=pd.read_csv(ROOT/'reports/v2/known_debug_cases.csv').iloc[0]
    assert result['model_version']=='V2'
    assert abs(result['models']['U1']['score']-expected.score)<1e-8
    assert result['models']['U1']['security_verdict_established'] is False
    assert set(result['comparison'])=={'V1','V2'}
    assert any('objectifs conjoints' in item.value for item in app.warning)
    app.selectbox(key='model_version').set_value('V1 · historique').run()
    assert not app.exception and 'url_result' not in app.session_state
    st.cache_resource.clear()
