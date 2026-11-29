"""Optional V3 URL comparison; capture inference retains the frozen V2 encoders."""
from pathlib import Path
import json,hashlib
import joblib
from src.v2_inference import V2InferenceEngine
from src.app_inference import ROOT,validate_url

class FinalInferenceEngine(V2InferenceEngine):
    def __init__(self):
        super().__init__()
        self.url_folder=ROOT/'models/v3'
        manifest=json.loads((self.url_folder/'manifest.json').read_text(encoding='utf8'))
        for name,expected in manifest['files'].items():
            file=(self.url_folder/name).resolve()
            if not file.is_relative_to(self.url_folder.resolve()) or hashlib.sha256(file.read_bytes()).hexdigest()!=expected:raise RuntimeError('V3 integrity failure: '+name)
        self.url_release=json.loads((self.url_folder/'release.json').read_text(encoding='utf8'))
        if hashlib.sha256((ROOT/'src/url_features.py').read_bytes()).hexdigest()!=self.url_release['features_source_sha256']:raise RuntimeError('URL features differ from the frozen V3 source')
        self.url_final=joblib.load(self.url_folder/'url_selected.joblib')
    def predict_url(self,url):
        url=validate_url(url)
        with self.lock:
            p=float(self.url_final.predict_proba([url])[0,1]);cutoff=self.url_release['threshold']
            return dict(input_kind='url_only',url=url,model_version='V3',experiment_id='url_correction',
                models={'U1':self._decision(p,cutoff)},combinations={},modalities_present=['URL'],ground_truth=None,network_access=False,
                model_display_names={'U1':'URL V3 · TF-IDF/logistique'},target_status=self.url_release['joint_target_status'],
                warnings=['Branche URL expérimentale. La fusion utilise toujours les encodeurs V2. La prédiction ne certifie pas la sécurité du site.'])
