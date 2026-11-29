"""Isolated engine failures must not silently fall back to a different model."""
import json, subprocess
from types import SimpleNamespace
import pytest
import src.companion_inference as module

@pytest.fixture
def bridge(monkeypatch):
    monkeypatch.setattr(module,'available',lambda:True)
    monkeypatch.setattr(module,'interpreter',lambda:module.Path('isolated-python.exe'))
    return module.CompanionInferenceEngine()

def test_protocol_uses_stdin_and_explicit_isolated_interpreter(bridge,monkeypatch):
    calls=[]
    def run(command,**kwargs):
        calls.append((command,kwargs))
        return SimpleNamespace(returncode=0,stdout=json.dumps({'model_version':'BINOME_FULL'}))
    monkeypatch.setattr(module.subprocess,'run',run)
    assert bridge.predict_url('https://example.org/')['model_version']=='BINOME_FULL'
    command,kwargs=calls[0]
    assert command[0]=='isolated-python.exe' and not kwargs.get('shell')
    assert json.loads(kwargs['input'])=={'kind':'url','url':'https://example.org/'}

@pytest.mark.parametrize('stdout,code',[('bad json',0),('{"error":"bundle incompatible"}',1)])
def test_worker_error_never_returns_a_prediction(bridge,monkeypatch,stdout,code):
    monkeypatch.setattr(module.subprocess,'run',lambda *a,**k:SimpleNamespace(returncode=code,stdout=stdout))
    with pytest.raises(RuntimeError):bridge.predict_url('https://example.org/')

def test_temporary_uploaded_archive_is_removed(bridge,monkeypatch):
    seen=[]
    def call(request):
        file=module.Path(request['path']);assert file.read_bytes()==b'zip payload';seen.append(file)
        return {'warnings':[]}
    monkeypatch.setattr(bridge,'_call',call)
    bridge.predict_bytes(b'zip payload')
    assert not seen[0].exists()

def test_timeout_cannot_use_an_old_or_other_prediction(bridge,monkeypatch):
    def fail(*args,**kwargs):raise subprocess.TimeoutExpired(args[0],240)
    monkeypatch.setattr(module.subprocess,'run',fail)
    with pytest.raises(RuntimeError,match='dépassé'):bridge.predict_url('https://example.org/')
