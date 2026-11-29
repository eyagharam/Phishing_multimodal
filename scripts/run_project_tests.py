"""Use the existing project-local test dependencies without changing my_env."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'))
sys.path.insert(0,str(ROOT))
import pytest
if __name__=='__main__':raise SystemExit(pytest.main(sys.argv[1:] or ['tests','-q']))
