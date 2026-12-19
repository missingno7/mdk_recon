"""python -B research/layout/dry_run.py from repo root. Scratch-only, no execution of game images."""
from concurrent.futures import ThreadPoolExecutor
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

if not __debug__:
    raise RuntimeError("Run without -O")
os.environ["MDK_SCRATCH"] = "build/layout"
sys.path.insert(0,"tools")
import common
from common import ROOT, dump_json, load_json, sha256_file

work = common.scratch()
tree = work/"tree"
bundle = ROOT/"candidates/layout"
common.INFRA = work
units = ("src/main/draw_effect.c", "src/main/gamevars.c", "src/share/loadbsp.c",
         "src/main/processor.c", "src/main/password_shift.c", "src/share/setupob.c", "src/main/strikean.c")


def sources():
    return {p.relative_to(ROOT).as_posix():sha256_file(p)
            for d in ("src","play","port","config","tools","research/idata1")
            for p in (ROOT/d).rglob("*") if p.is_file() and p.suffix != ".pyc" and "__pycache__" not in p.parts
            } | {"recovery.json":sha256_file(ROOT/"recovery.json")}


def stage(pin):
    manifest = load_json(bundle/"manifest.json")
    assert set(manifest["delete"]) == {"play/st1.c","play/st2.c"}
    for folder in ("src","play","port"):
        shutil.copytree(ROOT/folder,tree/folder,dirs_exist_ok=True)
    for t,old in manifest["delete"].items():
        assert pin[t] == old
        (tree/t).unlink()
    for t,record in manifest["files"].items():
        assert pin.get(t) == record["old"], f"candidate base changed: {t}"
        assert (tree/t).resolve().is_relative_to(tree) and sha256_file(bundle/t)==record["new"]
        (tree/t).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(bundle/t,tree/t)
    for folder in ("src","play","port"):
        expected = {k:v for k,v in pin.items() if k.startswith(folder+"/") and k not in manifest["delete"]}
        expected.update({k:v["new"] for k,v in manifest["files"].items() if k.startswith(folder+"/")})
        assert {p.relative_to(tree).as_posix():sha256_file(p)
                for p in (tree/folder).rglob("*") if p.is_file()} == expected
    # The only order changes allowed here are insertion, the new digest and the
    # rank permutation predicted by the earlier tolower request.
    ids = Path("research/idata1")
    spec = load_json(tree/ids/"inputs.json")
    for t in units:
        row = spec["sources"].pop(t)
        assert row["sha256"] == sha256_file(tree/t) and row["profile"] == "wcc386"
    assert spec == load_json(ROOT/ids/"inputs.json")
    old = load_json(ROOT/ids/"order.json")
    old["inputs"] = sha256_file(tree/ids/"inputs.json")
    for r in old["resolution"]:
        first = r["first"]
        rank = first["module_rank"]
        assert rank != 186
        first["module_rank"] += sum(rank >= i for i in (17,27,44,68,69,73,78)) + (150 <= rank < 186)
    assert old == load_json(tree/ids/"order.json")


def private(prefix,dir):
    # cc enforces the fixed 42-character absolute path.
    return tempfile.TemporaryDirectory(prefix="",dir=work/"cc")


def check_transition():
    """The two old local contributions have become confirmed external references.
    Check every site before accepting their removal in the private ledger.
    """
    import gate, symbols, promote
    initial = load_json(ROOT/"recovery.json")
    staged = symbols.ledger()
    catalog = symbols.load()
    prior = load_json(ROOT/"config/symbols.json")["symbols"]
    assert {k for k in prior.keys() | catalog.keys() if prior.get(k)!=catalog.get(k)}=={"streamers"}
    r = catalog["streamers"]
    assert r["previous"]==prior["streamers"] and r["status"]=="confirmed" and r["va"]=="00501574"
    assert initial["certificates"]==staged["certificates"]
    assert initial["runtime-library"]==staged["runtime-library"]
    assert initial["tus"].keys()==staged["tus"].keys()
    ctx = gate.context(initial,catalog)
    retained = {}
    for tu,entry in initial["tus"].items():
        if entry == staged["tus"][tu]:
            continue
        assert entry["functions"] == staged["tus"][tu]["functions"]
        build = gate.compile_checked(tree/tu,tu,entry["profile"])
        at = {n:int(r["va"],16) for n,r in entry["functions"].items()}
        old = None
        if tu in ("src/main/loading.c","src/main/streamer.c"):
            old = entry["data"].pop("_BSS")
        renewed,rows,cat = promote.prepare(initial,tu,build,at,ctx,catalog)
        assert renewed["tus"][tu]==staged["tus"][tu] and cat==catalog,tu
        if old is not None:
            key = "_loading" if tu.endswith("loading.c") else "_streamers"
            start = int(old["va"],16)
            assert ctx[2][key] == start
            sites = {f"{site:08x}" for row in rows for site,label,target in row["resolved"]
                     if label==key and start<=target<start+old["size"] and ctx[0].u32_va(site)==target
                     and site in ctx[0].reloc_sites()}
            assert sites==set(old["sites"]) and not old.get("excluded")
            retained[key] = sorted(sites)
    assert {k:len(v) for k,v in retained.items()}=={"_loading":26,"_streamers":5}
    for v,old in initial["D39"].items():
        new = staged["D39"][v]
        if new!=old:
            assert old["tu"]=="src/share/loadmats.c"
            assert dict(old,alignment=16,source_sha256=sha256_file(tree/old["tu"]))==new
    return retained


def phase(which):
    new = which=="after"
    # Several tool modules prepend tools/ on import. Load the reviewed copy first.
    if new:
        sys.path.insert(0,str(tree/"tools"))
    import object_data
    import baseline, cc, gate, idata, playbuild, promote, symbols
    import check_link
    root = tree if new else ROOT
    assert Path(object_data.__file__).resolve()==root/"tools/object_data.py"
    assert gate.object_data is object_data
    cc.INFRA = idata.BUILD_DIR = playbuild.OUT = work
    cc.tempfile = SimpleNamespace(TemporaryDirectory=private)
    playbuild.compiler_directory = private
    # Keep compiler installations, the inventory and the locked oracle at ROOT.
    if new:
        object_data.ROOT = gate.ROOT = idata.ROOT = root
        gate.SRC = promote.SRC = idata.SRC = root/"src"
        idata.RESEARCH = root/"research/idata1"
        symbols.LEDGER = root/"recovery.json"
        symbols.DATABASE = root/"config/symbols.json"
        assert cc.include_digest(root/"src/include")==cc.include_digest(cc.SRC/"include")
        dump_json(work/"retained.json",check_transition())
    print(which,"running verify.replay via baseline.snapshot",flush=True)
    snapshot = baseline.snapshot()
    dump_json(work/(which+".json"),snapshot)
    print(which,baseline.totals(snapshot),snapshot["coverage"],flush=True)
    directory = work/(which+"-link")
    spec = load_json(idata.RESEARCH/"inputs.json")
    assert playbuild.build(root,directory,spec)==0
    data = check_link.measure(directory)
    if new:
        data["audit"] = check_link.check(tree,directory)
        data["controls"] = check_link.controls(tree,directory,units)
        assert data["W1027"]==0 and data["highlow"]==18937 and data["regions"]["extra"]==0
    dump_json(work/(which+"-image.json"),data)
    print(which,data,flush=True)


def main():
    import baseline
    pin = sources()
    stage(pin)
    (work/"cc").mkdir(exist_ok=True)
    def replay(which):
        paths = [str(ROOT/"tools")]
        if which=="after":
            paths.insert(0,str(tree/"tools"))
        env = dict(os.environ,PYTHONPATH=os.pathsep.join(paths))
        subprocess.run([sys.executable,"-B","-u",__file__,which],env=env,check=True)
    # Each child uses its own ledger, random compiler directories and link outputs.
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(replay, ("before","after")))
    final = sources()
    changed = sorted(k for k in pin.keys() | final.keys() if pin.get(k)!=final.get(k))
    assert not changed, f"canonical inputs changed during dry run: {changed}"
    before,after = (load_json(work/(part+".json")) for part in ("before","after"))
    lost,gains = baseline.compare(before,after)
    assert not lost and before["runtime"]==after["runtime"] and before["certificates"]==after["certificates"],lost
    for field in ("certificates","import_thunks","runtime-library"):
        assert before["coverage"][field]==after["coverage"][field]
    def results(part,snap):
        pending = sum(r.get("closure")=="pending-binding" for r in snap["functions"].values())
        strict = [r for r in snap["functions"].values() if r["kind"] in ("function","asm") and r["status"]=="STRICT"]
        return dict(strict=len(strict),strict_bytes=sum(r["size"] for r in strict),pending=pending,
                    coverage=snap["coverage"],image=load_json(work/(part+"-image.json")))
    result = dict(ledger=pin["recovery.json"],old=results("before",before),new=results("after",after),
                  gained=gains,lost=lost,retained=load_json(work/"retained.json"))
    dump_json(work/"summary.json",result)
    print("losses",lost,"gains",gains,"summary",work/"summary.json")


if __name__=="__main__":
    if len(sys.argv)==1:
        main()
    elif sys.argv[1:] in (["before"],["after"]):
        phase(sys.argv[1])
    else:
        sys.exit(__doc__)
