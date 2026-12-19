"""Run with python -B from the repo root. Keep both compiler and proof scratch private."""
import os, sys, tempfile
from pathlib import Path
from types import SimpleNamespace
os.environ["MDK_SCRATCH"] = "build/tables"
sys.path.insert(0,"tools")
import common
work = common.scratch()
dest = Path("research/tables")
copies = Path("candidates/tables")
common.INFRA = work
import cc

def private(prefix,dir):
    return tempfile.TemporaryDirectory(prefix="",dir=dir)

cc.tempfile = SimpleNamespace(TemporaryDirectory=private)
if "baseline" not in sys.argv:
    sys.path.insert(0,str(dest/"tools"))
    import gate
    assert Path(gate.__file__).resolve().parent == (dest/"tools").resolve()
import idata
idata.BUILD_DIR = work

def proposed():
    import symbols
    return {tu:copies/Path(tu).name for tu in symbols.ledger()["tus"] if (copies/Path(tu).name).exists()}

if __name__=="__main__":
    if sys.argv[1]=="baseline":
        import baseline, promote, symbols
        frozen = promote.baseline()
        snap = baseline.snapshot()
        assert frozen == promote.baseline()
        snap.update(symbols.hashes())
        common.dump_json(work/"before.json",snap)
        print(snap["ledger"],baseline.totals(snap),snap["coverage"])
    if sys.argv[1]=="stable":
        import stable
        for tu,p in sorted(proposed().items()):
            sys.argv=["stable.py",tu,str(p),"--runs","40","--jobs","4"]
            if stable.main(): raise SystemExit(1)
