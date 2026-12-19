"""Only redirect tools/round.py's fixed state directory into the assigned lane."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"tools"))
import round as R

if __name__=='__main__':
    R.Path=lambda p:Path('build/f1_damp3/round') if str(p)=='build/lanes' else Path(p)
    R.Path.cwd=Path.cwd
    R.main()
