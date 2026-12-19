"""Which units compile to the same object with an extra compiler option?

  python -B research/final1/cleanup/flagsweep.py -on [--jobs 12]

For every accepted Watcom C unit: compile with its ledger profile plus the option and compare the object with the
saved snapshot (tools/keep.py). Prints kept / changed per unit and, for changed units, the functions whose bytes differ.
"""
import argparse, sys, json, hashlib, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"tools"))
import cc, compare, gate, keep, symbols

ap = argparse.ArgumentParser()
ap.add_argument("flag")
ap.add_argument("--jobs", type=int, default=12)
a = ap.parse_args()
state = symbols.ledger()
cc.install(cc.profile()["install"])

def one(tu):
    e = state["tus"][tu]
    prof = cc.profile(e["profile"])
    if prof["tool"] != "wcc386":
        return tu, None
    with tempfile.TemporaryDirectory(dir=ROOT/"build"/"keep") as d:
        obj = Path(d)/"u.obj"
        rc, log = cc.compile_one(gate.tu_path(tu), obj, prof["flags"]+[a.flag], prof["install"], prof["tool"],
                                 as_name=tu.removeprefix("src/"))
        if rc:
            return tu, ["does not build"]
        sig = keep.signature(compare.object_module(obj))
    saved = json.loads(keep.store(tu).read_text())["signature"]
    return tu, keep.differences(saved, sig)

with ThreadPoolExecutor(a.jobs) as pool:
    res = list(pool.map(one, state["tus"]))
kept = [t for t, r in res if r == []]
changed = [(t, r) for t, r in res if r]
print(f"{a.flag}: {len(kept)} units identical, {len(changed)} changed")
for t, r in changed:
    print(" ", t, "|", "; ".join(x for x in r if "bytes differ" in x or "segments" in x)[:300])
