"""Scientific/security invariants added during partner integration."""
import numpy as np
import pandas as pd
import pytest

def test_mixed_iso_capture_dates_are_all_preserved(tmp_path,monkeypatch):
    monkeypatch.delenv('PHISHARK_IDENTITY_MAP',raising=False)
    from scripts.v2.run_pack import load_meta
    pd.DataFrame(dict(scan_id=['a','b'],label_id=[0,1],target_url=['https://example.org/','https://example.net/'],
        scan_created_at=['2026-04-23T12:45:34.342745+00:00','2026-08-15T15:05:42+00:00'])).to_csv(tmp_path/'phishark2026_public_metadata.csv',index=False)
    data=load_meta(tmp_path)
    assert data.date.notna().all() and set(data.date.dt.month)=={4,8}

def test_threshold_ties_are_evaluated_as_actual_decisions():
    from src.v2.modeling import best_threshold
    y=np.array([1,0,0,0,1]);score=np.array([.9,.9,.9,.9,.8])
    assert best_threshold(y,score)==.8

def test_conformal_uses_heldout_groups_and_publishes_non_guarantee():
    from src.v2.modeling import conformal
    frame=pd.DataFrame({'label':[0,1,0,1,0,1],'group':['v0','v1','cal','cal','t0','t1']})
    run={'idx':{'val':np.array([0,1]),'cal':np.array([2,3]),'test':np.array([4,5])},
         'scores':{'val':{'M':np.array([0.,1.])},'cal':{'M':np.array([.9,.1])},'test':{'M':np.array([.2,.8])}}}
    row=conformal(frame,run,'M',alphas=(.05,))[0]
    assert row['calibration_groups']==1 and row['decided_fraction']==0
    assert row['mean_set_size']==2 and row['coverage_guarantee_established'] is False

def test_popularity_is_optional_and_not_a_site_safety_certificate():
    from src.url_guard import check_url
    from src.v2.features import url_features
    root='https://www.wikipedia.org/'
    a=check_url(root);b=check_url(root,use_tranco=False)
    assert a['verdict']=='trusted' and b['verdict']=='neutral'
    # Popularity only changes its own feature; the learned base representation stays identical.
    features,_=url_features(root)
    assert features['pop__trusted_domain']==1 and features['url__brand_impersonation']==0

def test_live_capture_is_disabled_before_any_network_or_browser(monkeypatch,tmp_path):
    monkeypatch.delenv('PHISHARK_ENABLE_LIVE_CAPTURE',raising=False)
    import socket
    monkeypatch.setattr(socket,'getaddrinfo',lambda *a,**k:pytest.fail('No network allowed'))
    from src.live_capture import capture
    with pytest.raises(ValueError,match='désactivée'):capture('https://example.org/',tmp_path/'x.zip')

def test_technical_feature_filter_is_fitted_on_training_only():
    from src.v2.modeling import Modality
    frame=pd.DataFrame({'label':[0,1]*20+[0]*5000,'avail__tech':[1.]*5040,'tech__training_signal':[0.,1.]*20+[np.nan]*5000})
    model=Modality('TECH',['tech__training_signal'],0).fit(frame,np.arange(40))
    assert model.cols==['tech__training_signal'] and model.model is not None
