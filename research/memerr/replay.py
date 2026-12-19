"""Dry runs from the repo root. Never write the ledger or catalog."""
import sys
from pathlib import Path
from lane import cc, copies, dest, stage_review
from common import load_json, dump_json, sha256_file
import symbols, gate, promote, object_data

cases = {
    "baseline": [],
    "only": ["mem"],
    "menu": ["mem","optdispl","opthelp"],
    "display": ["mem","probes/optdispl","opthelp"],
    "block": ["mem","probes/memblock","optdispl","opthelp"],
    "local": ["mem","probes/message","optdispl","opthelp"],
    "video": ["mem","video/message","optdispl","opthelp"],
    "heap": ["probes/mem","optdispl","opthelp"],
}

def interval():
    src = load_json("research/idata1/inputs.json")["sources"]
    keys = sorted(src,key=lambda k: src[k]["first"])
    return keys[keys.index("src/main/mem.c"):keys.index("src/main/optsave.c")+1]

def summary(seen, old, passed):
    results = dict(strict=len(seen),bytes=sum(r["size"] for _,r in seen.rows.values()),
                   certificates=seen.certificates)
    if passed:
        results["pending"] = [f"{v:08x}" for v in sorted(seen.pending)]
        results["closed"] = len(seen)-len(seen.pending)
    if seen.d39:
        fresh = seen.d39["records"]
        results.update(d39=len(fresh),lost=sorted(old.keys()-fresh.keys()),
                       changed=sorted(k for k in old.keys() & fresh.keys() if old[k]!=fresh[k]),
                       gained=sorted(fresh.keys()-old.keys()))
        parts = seen.d39["placements"]
        results["walk"] = {Path(t).stem: {k:v for k,v in parts[t].items()
                                        if k not in ("fields","users","span")}
                           for t in interval() if t in parts}
        results["foreign"] = [dict(tu=t,**f) for t in interval() if t in parts
                              for f in parts[t]["fields"] if f["site"]==0x425806]
    return results

def run(case):
    before = promote.baseline()
    state,cat = symbols.ledger(),symbols.load()
    old = state["D39"]
    if case!="baseline":
        stage_review()
    ctx = gate.context(state,cat)
    cc.install(cc.profile()["install"])
    out = dict(case=case,**symbols.hashes(),copies={},omf={})
    sources = {}
    try:
        for unit in cases[case]:
            path = copies/(unit+".c")
            tu = "src/main/"+path.name
            sources[tu] = path
            entry = state["tus"][tu]
            build = gate.compile_checked(path,tu,entry["profile"])
            m = build[0]
            out["copies"][tu] = dict(path=path.as_posix(),sha256=sha256_file(path))
            out["omf"][tu] = [dict(size=s.size,align=object_data.OMF_ALIGNMENT[s.align],
                                    publics=[(n,o,local) for n,i,o,local in m.publics if i==si])
                              for si,s in enumerate(m.segments) if s and s.name=="_BSS"]
            at = {n:int(r["va"],16) for n,r in entry["functions"].items()}
            if tu=="src/main/mem.c":
                at["MemError_"] = 0x424540
            out["stage"] = "prepare "+tu
            state,rows,cat = promote.prepare(state,tu,build,at,ctx,cat)
            ctx = (*ctx[:2],symbols.bindings(*ctx[:2],state,catalog=cat))
            if tu=="src/main/mem.c":
                r = next(r for r in rows if r["name"]=="MemError_")
                out["mem"] = {k:r.get(k) for k in ("name","status","size","closure","resolved","held-boundary")}
        out["stage"] = "verify_proposal"
        _,seen,normalized = promote.verify_proposal(state,sources,cat)
        out.update(passed=True,normalized=sorted(normalized),**summary(seen,old,True))
        if case!="baseline":
            base = load_json(dest/"baseline.json")
            assert base["ledger"]==out["ledger"]
            out["new_pending"] = sorted(set(out["pending"])-set(base["pending"]))
            out["new_closed_from_pending"] = sorted(set(base["pending"])-set(out["pending"]))
    except ValueError as exc:
        out.update(passed=False,error=str(exc))
        # Inspect the failed gate after it stops. Never intercept a protection check.
        tb = exc.__traceback__
        while tb:
            if tb.tb_frame.f_code is gate.verify.__code__:
                seen = tb.tb_frame.f_locals["seen"]
                out["before_refusal"] = summary(seen,old,False)
            tb = tb.tb_next
    assert before==promote.baseline()
    dump_json(dest/(case+".json"),out)
    print(case, out.get("error","PASS"), out.get("strict"),len(out.get("pending",[])),
          out.get("d39"),out.get("new_pending"),flush=True)
    print(out.get("before_refusal",out).get("walk",{}).get("options"),flush=True)

if __name__=="__main__":
    for case in sys.argv[1:]:
        run(case)
