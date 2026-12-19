"""Every fields.h name of a unit as a member at once: which accepted functions then differ in code?

  python -B research/final1/fields/allmember.py > build/fv/allmember.txt

A function counts as changed when its own bytes differ with relocation fields masked (compared at its own address
after the unit is rebuilt). Functions that only moved, or whose references are merely unbound, are not listed.
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"tools")); sys.path.insert(0, str(Path(__file__).parent))
import cc, keep, membertest, symbols
import bsearch as B

fields = membertest.mapping(); known = membertest.declared(""); fields = {n: e for n, e in fields.items() if n in known}
state = symbols.ledger()
cc.install(cc.profile()["install"])
out = {}
for tu, e in state["tus"].items():
    if not tu.endswith(".c") or cc.profile(e["profile"])["tool"] != "wcc386":
        continue
    text = (ROOT/tu).read_bytes().decode("latin-1")
    used = {n for n in fields if re.search(r"\b"+re.escape(n)+r"\b", text)}
    new, n = membertest.rewrite(text, used, fields)
    if not n:
        continue
    work = ROOT/"build/fv/am"/Path(tu).stem
    work.mkdir(parents=True, exist_ok=True)
    cand = work/Path(tu).name
    cand.write_bytes(new.encode("latin-1"))
    try:
        base = keep.build(tu)[0]
        got = keep.build(tu, cand)[0]
    except Exception as ex:
        out[tu] = dict(rewrites=n, error=str(ex).strip().splitlines()[-1][:160])
        print(tu, n, "does not build:", out[tu]["error"], flush=True)
        continue
    fo, fn = keep.functions(base), keep.functions(got)
    so = {s["index"]: bytes.fromhex(s["data"]) for s in base["segments"]}
    sn = {s["index"]: bytes.fromhex(s["data"]) for s in got["segments"]}
    def masked(sig, segs, name, table):
        i, a, b = table[name]
        data = bytearray(segs[i][a:b])
        for s, o, t, d, r, k in sig["fixups"]:
            if s == i and a <= o < b:
                data[o-a:o-a+4] = b"\0\0\0\0"
        return bytes(data)
    changed = [nm for nm in e["functions"] if nm in fo and nm in fn and masked(base, so, nm, fo) != masked(got, sn, nm, fn)]
    sizes = {nm: e["functions"][nm]["size"] for nm in changed}
    out[tu] = dict(rewrites=n, changed=sizes)
    print(tu, n, "rewrites;", len(changed), "functions change:", sizes, flush=True)
json.dump(out, open(ROOT/"build/fv/allmember.json", "w"), indent=1)
tot = sum(len(v.get("changed", {})) for v in out.values()); b = sum(sum(v.get("changed", {}).values()) for v in out.values())
print("TOTAL functions that change with every field as a member:", tot, "bytes", b)
