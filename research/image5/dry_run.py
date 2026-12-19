"""Run with python -B research/image5/dry_run.py. Do not execute linked images."""
import os
import shutil
import sys
import tempfile
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

if not __debug__:
    raise RuntimeError("Run without -O")
os.environ["MDK_SCRATCH"] = "build/image5"
sys.path.insert(0,"tools")
import common
from common import ROOT, dump_json, load_json, sha256_file

work = common.INFRA = common.scratch()
tree = work/"final"
bundle = ROOT/"candidates/image5"
lane = ROOT/"research/image5"


base = work/"begin"
output_dir = work/"out"


def pins():
    result = {}
    for folder in ("src","play","port","config","research/idata1","tools"):
        for f in (ROOT/folder).rglob("*"):
            if f.is_file() and "__pycache__" not in f.parts and f.suffix!=".pyc":
                result[f.relative_to(ROOT).as_posix()] = sha256_file(f)
    result["recovery.json"] = sha256_file(ROOT/"recovery.json")
    return result


def snapshot_base(pin):
    proposed = load_json(bundle/"manifest.json")["files"]
    for t,h in pin.items():
        if t.startswith("tools/") and t not in proposed:
            continue
        dest = base/t
        assert dest.resolve().is_relative_to(base)
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/t,dest)
        assert sha256_file(dest)==h, t


def stage(pin):
    manifest = load_json(bundle/"manifest.json")
    assert manifest["base_inputs"]==pin["research/idata1/inputs.json"]
    assert set(manifest["delete"])=={"play/decoder_end.asm"}
    for folder in ("src","play","port","config","research/idata1"):
        shutil.copytree(base/folder,tree/folder,dirs_exist_ok=True)
    for t,old in manifest["delete"].items():
        assert pin[t]==old
        (tree/t).unlink()
    for t,h in manifest["files"].items():
        assert pin.get(t)==h["old"] and sha256_file(bundle/t)==h["new"], t
        assert (tree/t).resolve().is_relative_to(tree)
        (tree/t).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(bundle/t,tree/t)
    want = {t:h for t,h in pin.items() if not t.startswith("tools/") and t not in manifest["delete"]}
    want.update({t:h["new"] for t,h in manifest["files"].items()})
    assert {f.relative_to(tree).as_posix():sha256_file(f) for f in tree.rglob("*")
            if f.is_file() and "__pycache__" not in f.parts and f.suffix!=".pyc"} == want
    old = load_json(base/"recovery.json")
    new = load_json(tree/"recovery.json")
    assert old.keys()==new.keys() and old["tus"].keys()==new["tus"].keys()
    assert all(old[k]==new[k] for k in old if k not in ("tus","D39"))
    for t,e in old["tus"].items():
        assert e["functions"]==new["tus"][t]["functions"]
        if e!=new["tus"][t]:
            assert t in manifest["files"]
            for seg,rec in e.get("data",{}).items():
                assert set(rec["sites"])<=set(new["tus"][t]["data"][seg]["sites"])
    for k,e in old["D39"].items():
        assert dict(e,source_sha256=sha256_file(tree/e["tu"]))==new["D39"][k]


def short(prefix,dir):
    return tempfile.TemporaryDirectory(prefix="",dir=work/"cc")


def setup(after):
    root = tree if after else base
    # Some project modules prepend tools/ on import. Load proposals first.
    sys.path.insert(0,str(root/"tools"))
    import object_data, data_tables
    sys.path.insert(0,str(root/"tools"))
    import compare
    sys.path.insert(0,str(root/"tools"))
    import playbuild
    import gate, idata, cc, symbols, promote
    for m in (object_data,data_tables,compare,playbuild):
        assert Path(m.__file__).resolve().parent==root/"tools"
    assert (gate.compare,gate.data_tables,gate.object_data,compare.object_data)==(
        compare,data_tables,object_data,object_data)
    (work/"cc").mkdir(exist_ok=True)
    cc.INFRA = idata.BUILD_DIR = playbuild.OUT = work
    cc.tempfile = SimpleNamespace(TemporaryDirectory=short)
    playbuild.compiler_directory = short
    object_data.ROOT = gate.ROOT = idata.ROOT = root
    gate.SRC = promote.SRC = idata.SRC = root/"src"
    idata.RESEARCH = root/"research/idata1"
    symbols.LEDGER = root/"recovery.json"
    symbols.DATABASE = root/"config/symbols.json"
    cc.SRC = ROOT/"src"
    assert cc.include_digest(root/"src/include")==cc.include_digest(cc.SRC/"include")
    return root


def phase(which):
    new = which=="after"
    root = setup(new)
    import baseline, idata, playbuild
    print(which,"fresh replay",flush=True)
    snap = baseline.snapshot()
    dump_json(output_dir/(which+".json"),snap)
    print(which,baseline.totals(snap),flush=True)
    directory = output_dir/(which+"-link")
    spec = load_json(idata.RESEARCH/"inputs.json")
    assert playbuild.build(root,directory,spec)==0
    import measure
    result = measure.audit(directory,root,new)
    print(which,result,flush=True)
    dump_json(output_dir/(which+"-image.json"),result)


def summarize():
    import baseline
    old,new = (load_json(output_dir/(k+".json")) for k in ("before","after"))
    lost,gained = baseline.compare(old,new)
    assert not lost and old["runtime"]==new["runtime"] and old["certificates"]==new["certificates"],lost
    for name in ("import_thunks","runtime-library","certificates"):
        assert old["coverage"][name]==new["coverage"][name]
    def results(k,s):
        rows = [e for e in s["functions"].values() if e["kind"] in ("function","asm") and e["status"]=="STRICT"]
        pending = [e for e in rows if e["closure"]=="pending-binding"]
        return dict(strict=len(rows),strict_bytes=sum(e["size"] for e in rows),pending=len(pending),
                    pending_bytes=sum(e["size"] for e in pending),coverage=s["coverage"],
                    link=load_json(output_dir/(k+"-image.json")))
    output = dict(old=results("before",old),new=results("after",new),lost=lost,gained=gained)
    dump_json(output_dir/"summary.json",output)
    print("losses",lost,"pending",output["old"]["pending"],"->",output["new"]["pending"])


def main():
    pin = pins()
    snapshot_base(pin)
    stage(pin)
    def replay(which):
        subprocess.run([sys.executable,"-B","-u",__file__,which],check=True)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(replay, ("before","after")))
    final = pins()
    assert pin==final, sorted(t for t in pin.keys()|final.keys() if pin.get(t)!=final.get(t))
    summarize()


if __name__=="__main__":
    if len(sys.argv)==1:
        main()
    elif sys.argv[1:] in (["before"],["after"]):
        phase(sys.argv[1])
    else:
        sys.exit(__doc__)
