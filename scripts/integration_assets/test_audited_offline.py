"""Offline serving gates, upload validation and integrity before model loading."""
from pathlib import Path
import io,json,zipfile
import pytest
from app_offline_audited import inspect_archive

def archive(entries):
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w') as z:
        for name,data in entries:z.writestr(name,data)
    return stream.getvalue()

def test_offline_archive_validation_and_metadata():
    data=archive([('metadata.json',json.dumps({'target_url':'https://example.org/'}))])
    assert inspect_archive(data)['target_url']=='https://example.org/'
    with pytest.raises(ValueError,match='absent'):inspect_archive(archive([('x','x')]))
    with pytest.raises(ValueError,match='invalides'):inspect_archive(archive([('metadata.json','[]')]))
    with pytest.warns(UserWarning):data=archive([('metadata.json','{}'),('metadata.json','{}')])
    with pytest.raises(ValueError,match='ambigus'):inspect_archive(data)

def test_bundle_tamper_is_rejected_before_joblib(tmp_path,monkeypatch):
    import src.v2.inference as inference
    bundle=tmp_path/'model.joblib';bundle.write_bytes(b'not-a-pickle')
    (tmp_path/'bundle_manifest.json').write_text(json.dumps({'bundle_sha256':'0'*64}),encoding='utf8')
    monkeypatch.setattr(inference,'bundle_path',lambda:bundle)
    import joblib
    monkeypatch.setattr(joblib,'load',lambda *a,**k:pytest.fail('Unverified pickle must not be loaded'))
    with pytest.raises(RuntimeError,match='Empreinte'):inference.V2Engine(use_clip=False)

def test_learned_url_scores_do_not_apply_guard_override(monkeypatch):
    from src.v2.inference import V2Engine,ROOT
    import socket
    monkeypatch.setattr(socket,'getaddrinfo',lambda *a,**k:pytest.fail('No URL visit allowed'))
    path=ROOT/'resultats_smoke_binome/models/phishark_v2_bundle.joblib'
    if not path.is_file():pytest.skip('Real smoke bundle not installed')
    monkeypatch.setenv('PHISHARK_V2_BUNDLE',str(path))
    engine=V2Engine(use_clip=False);results=engine.predict_url('https://www.facebook.com/')
    assert set(results)=={'URL','URL+POP'}
    for key,result in results.items():
        assert result['rule_override'] is False
        assert result['threshold']==engine.bundle['thresholds'][key]
        assert result['decision']==('Phishing' if result['score']>=result['threshold'] else 'Bénin')

def test_encoder_version_mismatch_is_rejected_before_deserialization(tmp_path,monkeypatch):
    import hashlib,importlib.metadata,joblib
    import src.v2.inference as inference
    bundle=tmp_path/'model.joblib';bundle.write_bytes(b'not-a-pickle')
    sources={name:hashlib.sha256((inference.ROOT/name).read_bytes()).hexdigest() for name in ['src/v2/features.py','src/v2/modeling.py','src/url_guard.py','src/v2/vision.py']}
    manifest=dict(bundle_sha256=hashlib.sha256(bundle.read_bytes()).hexdigest(),source_sha256=sources,
        sklearn_version=importlib.metadata.version('scikit-learn'),open_clip_version='999.0.0')
    (tmp_path/'bundle_manifest.json').write_text(json.dumps(manifest),encoding='utf8')
    monkeypatch.setattr(inference,'bundle_path',lambda:bundle)
    monkeypatch.setattr(joblib,'load',lambda *a,**k:pytest.fail('Incompatible encoder must not load a model'))
    with pytest.raises(RuntimeError,match='open_clip_torch'):inference.V2Engine(use_clip=True)

def test_offline_interface_renders_without_site_network(monkeypatch):
    import socket
    monkeypatch.setattr(socket,'create_connection',lambda *a,**k:pytest.fail('No site network allowed'))
    from streamlit.testing.v1 import AppTest
    at=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app_offline_audited.py')).run(timeout=25)
    assert not at.exception
    assert 'CLIP' in at.title[0].value
