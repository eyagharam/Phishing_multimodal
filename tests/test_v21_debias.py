"""Tests unitaires du pack v2.1, exécutés dans l'espace de l'extension (son paquet src est distinct)."""
from pathlib import Path
import os
import subprocess
import sys

EXTENSION=Path(__file__).resolve().parents[1]/'extensions/binome_v2'
RUNNER=('import runpy,sys;sys.path.insert(0,".");'
        'm=runpy.run_path("tests/test_debias_unit.py");'
        'names=[n for n in m if n.startswith("test_")];[m[n]() for n in names];print("OK",len(names))')


def test_v21_debias_unit_tests_pass_in_extension_space():
    done=subprocess.run([sys.executable,'-c',RUNNER],cwd=EXTENSION,capture_output=True,text=True,encoding='utf-8',
                        errors='replace',timeout=600,env=dict(os.environ,PYTHONUTF8='1',PYTHONPATH=''))
    assert done.returncode==0 and done.stdout.strip().startswith('OK 4'),done.stdout[-3000:]+done.stderr[-3000:]
