"""Run from repo root with python -B. Route all generated files to this lane."""
import os, sys, tempfile
from pathlib import Path
from types import SimpleNamespace
os.environ["MDK_SCRATCH"]="build/memerr2"
sys.path.insert(0,"tools")
import common
work=common.scratch()
dest=Path("research/memerr2")
copies=Path("candidates/memerr2")
common.INFRA=work
import cc
def private(prefix,dir):
    short=dir.parent/"c"
    short.mkdir(exist_ok=True)
    return tempfile.TemporaryDirectory(prefix="",dir=short)
cc.tempfile=SimpleNamespace(TemporaryDirectory=private)
if "baseline" not in sys.argv:
    for name in ("object_data","objcert"):
        sys.path.insert(0,str(dest/"tools"))
        if name=="objcert" and "--message-only" in sys.argv:
            control=work/"control"
            control.mkdir(exist_ok=True)
            code=(dest/"tools/objcert.py").read_text()
            point="    for v,name in consumers.items():\n"
            assert code.count(point)==1
            (control/"objcert.py").write_text(code.replace(point,point+'        if name!="_msg": continue\n'))
            sys.path.insert(0,str(control))
        __import__(name)
import funcmap, idata
idata.BUILD_DIR=work
if "baseline" not in sys.argv:
    funcmap.UNCALLED_REVIEWS=dest/"config/uncalled_reviews.json"
if __name__=="__main__":
    if sys.argv[1]=="baseline":
        import baseline, promote, symbols
        frozen=promote.baseline()
        snap=baseline.snapshot()
        assert frozen==promote.baseline()
        snap.update(symbols.hashes())
        common.dump_json(work/"before.json",snap)
        print(snap["ledger"],baseline.totals(snap),snap["coverage"])
    if sys.argv[1]=="stable":
        import stable
        for p in sorted(copies.glob("*.c")):
            sys.argv=["stable.py","src/main/"+p.name,str(p),"--runs","40","--jobs","4"]
            if stable.main(): raise SystemExit(1)
