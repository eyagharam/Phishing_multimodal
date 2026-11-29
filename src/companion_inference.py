"""Call the sealed companion bundle in its own Python environment, never fit it."""
from pathlib import Path
import json, os, subprocess, tempfile
from src.app_inference import ROOT, validate_url

EXTENSION = ROOT / 'extensions/binome_v2'

def interpreter():
    configured = os.environ.get('PHISHARK_COMPANION_PYTHON')
    candidates = [Path(configured)] if configured else [EXTENSION/'.venv/Scripts/python.exe',
        ROOT.parent/'PhiShark-Binome-V2/.venv/Scripts/python.exe', ROOT/'.venv/Scripts/python.exe',
        ROOT/'.venv/bin/python']
    return next((p for p in candidates if p.is_file()), None)

def available():
    return interpreter() is not None and (EXTENSION/'resultats_a_renvoyer/v2/models/bundle_manifest.json').is_file()

class CompanionInferenceEngine:
    """Process isolation prevents mixing sklearn/torch versions or preprocessing."""
    def _call(self, request):
        executable = interpreter()
        if not available():
            raise RuntimeError('Le bundle FULL contrôlé ou son environnement isolé est indisponible.')
        environment = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8',
            OMP_NUM_THREADS='2', OPENBLAS_NUM_THREADS='2', MKL_NUM_THREADS='2')
        try:
            process = subprocess.run([str(executable), str(ROOT/'scripts/companion_worker.py'), str(EXTENSION)],
                input=json.dumps(request), text=True, encoding='utf8', capture_output=True,
                timeout=240, cwd=ROOT, env=environment,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        except subprocess.TimeoutExpired as error:
            raise RuntimeError('Le calcul du pack a dépassé quatre minutes ; aucun résultat conservé.') from error
        try: response = json.loads(process.stdout)
        except json.JSONDecodeError as error:
            raise RuntimeError('Réponse du moteur isolé invalide ; aucun verdict affiché.') from error
        if process.returncode or 'error' in response:
            raise RuntimeError(response.get('error', 'Échec du moteur isolé.'))
        return response

    def predict_url(self, url):
        return self._call(dict(kind='url', url=validate_url(url)))

    def predict_bytes(self, payload, url_if_missing='', include_combinations=False):
        if len(payload)>32*1024**2: raise ValueError('Archive limitée à 32 Mio.')
        with tempfile.TemporaryDirectory(prefix='phishark-companion-') as folder:
            file=Path(folder)/'capture.zip'; file.write_bytes(payload)
            result=self._call(dict(kind='archive', path=str(file), url=url_if_missing))
        if include_combinations:
            result['warnings'].append('Les 22 combinaisons appartiennent aux réseaux V1/V2 ; le pack sert son stacking gelé distinct.')
        return result

    def predict_live(self, path, url):
        """Capture live (src/live_capture.py) : scores, indices, marque CLIP et carte d'occlusion."""
        file=Path(path)
        if file.stat().st_size>32*1024**2: raise ValueError('Archive limitée à 32 Mio.')
        return self._call(dict(kind='live', path=str(file), url=validate_url(url)))

    def predict_archive(self, path, include_combinations=False):
        file=Path(path)
        if file.stat().st_size>32*1024**2: raise ValueError('Archive limitée à 32 Mio.')
        return self.predict_bytes(file.read_bytes(), include_combinations=include_combinations)
