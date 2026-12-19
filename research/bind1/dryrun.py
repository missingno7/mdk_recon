"""Dry run of several candidate units at once, with the catalog amendment the integrator would apply (lane bind1).

  python research/bind1/dryrun.py [--confirm NAME ...] [--restamp] [--no-policy] TU=COPY.c [TU=COPY.c ...]

Nothing is written outside the scratch directory (MDK_SCRATCH). The steps are promote.py's own: prepare each unit
in memory, then gate.verify over the whole ledger (every unit recompiled, certificates, runtime and D39 replayed).

--confirm NAME: a hypothesis whose only witness becomes a reference inside its own object has to leave the class
`hypothesis` (the gate refuses a hypothesis without an accepted reference). symbols.amend allows only `confirmed`;
the evidence text says where the definition is. The same amendment closes readers in other units, so the report
lists closures by the object proof and closures by the catalog separately.

--no-policy: DIAGNOSTIC ONLY. Skips the gate's text policy scan for the copies, to find out whether a data proof
would pass for a table that the scan refuses ("numeric array blob"). A result obtained this way is not acceptance.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"tools"))
os.chdir(ROOT)

import cc          # noqa: E402
import gate        # noqa: E402
import promote     # noqa: E402
import symbols     # noqa: E402


def closure(strict):
    return {va: (row["closure"], sorted({f"{d['source']}:{d['name']}" for d in row["dependencies"]
                                         if d["source"] in ("hypothesis", "object-bss")}))
            for va, (tu, row) in strict.rows.items()}


def main():
    args = sys.argv[1:]
    confirm, units, policy, restamp = [], {}, True, False
    while args:
        a = args.pop(0)
        if a == "--confirm":
            while args and "=" not in args[0] and not args[0].startswith("--"):
                confirm.append(args.pop(0))
        elif a == "--no-policy":
            policy = False
        elif a == "--restamp":
            restamp = True
        else:
            tu, copy = a.split("=", 1)
            units[tu] = Path(copy)
    if not policy:
        print("DIAGNOSTIC: text policy scan skipped for the copies; this is not acceptance")
        sys.path.insert(0, str(ROOT/"research"/"bind1"))
        import nopolicy
        real = nopolicy.install(gate, units.values())
        for tu, copy in units.items():
            print(f"  {copy}: text scan refuses {real(copy) or 'nothing'}")
    state, catalog = symbols.ledger(), symbols.load()
    # Another lane may have uncommitted, object-preserving edits in src/ (the ledger pins the text it verified).
    # --restamp refreshes those pins in memory, which is what the integrator's re-stamp does after such edits;
    # every other check of the replay still runs on the working tree as it is.
    if restamp:
        from concurrent.futures import ThreadPoolExecutor
        cc.install(cc.profile()["install"])

        def stamp(tu):
            return tu, gate.compile_checked(gate.tu_path(tu), tu, state["tus"][tu]["profile"])[1]
        with ThreadPoolExecutor(8) as pool:
            fresh = dict(pool.map(stamp, state["tus"]))
        changed = [tu for tu, st in fresh.items() if any(state["tus"][tu].get(k) != v for k, v in st.items() if k != "segments")]
        for tu in changed:
            state["tus"][tu] = dict(state["tus"][tu], **{k: v for k, v in fresh[tu].items() if k != "segments"})
        print(f"  --restamp: {len(changed)} units differ from the text the ledger pins; pins refreshed in memory")
    ctx = gate.context(state, catalog)
    cc.install(cc.profile()["install"])
    print("baseline replay ...", flush=True)
    if restamp:
        import copy as _copy
        base = _copy.deepcopy(state)
        _, before, _ = promote.verify_proposal(base, None, catalog)   # D39 records pin the text too: reissued in memory
        state["D39"] = base["D39"]
    else:
        _, before, _ = gate.verify(state, None, catalog)
    old = closure(before)
    names = {va: row["name"] for va, (tu, row) in before.rows.items()}
    if confirm:
        changes = [dict(name=n, expect="hypothesis", va=catalog[n]["va"], kind="data", status="confirmed",
                        provenance="bind1 dry run", evidence="defined in its owner's proven contribution")
                   for n in confirm]
        catalog = symbols.amend(catalog, changes, *ctx[:2], state)
        ctx = gate.context(state, catalog)
    proposed = state
    for tu, copy in units.items():
        build = gate.compile_checked(copy, tu, state["tus"][tu]["profile"])
        proposed, rows, catalog = promote.prepare(proposed, tu, build, {}, ctx, catalog)
        ctx = (*ctx[:2], symbols.bindings(*ctx[:2], proposed, catalog=catalog))
        e, o = proposed["tus"][tu], state["tus"][tu]
        for seg in sorted(e["data"].keys() | o.get("data", {}).keys()):
            a, b = o.get("data", {}).get(seg), e["data"].get(seg)
            if a != b:
                def show(r):
                    return "none" if not r else f"[{r['va']},{int(r['va'], 16)+r['size']:08x}) {len(r['sites'])} sites"
                print(f"  {tu} {seg}: {show(a)} -> {show(b)}")
    print("whole-ledger replay ...", flush=True)
    funcs, after, normalized = promote.verify_proposal(proposed, dict(units), catalog)
    new = closure(after)
    lost = [f"{va:08x} {names[va]}" for va in old if va not in new]
    for va in sorted(new):
        if va not in old:
            continue
        (c0, d0), (c1, d1) = old[va], new[va]
        if (c0, d0) != (c1, d1):
            gone, came = sorted(set(d0)-set(d1)), sorted(set(d1)-set(d0))
            print(f"  {va:08x} {names[va]}: {c0} -> {c1}" + (f"; resolved {gone}" if gone else "")
                  + (f"; NEW {came}" if came else ""))
    cert0, cert1 = before.certificates, after.certificates
    print(f"STRICT {len(before)} -> {len(after)}, pending {len(before.pending)} -> {len(after.pending)}, "
          f"D39 consumers {len(before.d39.get('records', {}))} -> {len(after.d39.get('records', {}))}, "
          f"certificates {'unchanged ' + json.dumps(cert1) if cert0 == cert1 else 'CHANGED ' + json.dumps(cert0) + ' -> ' + json.dumps(cert1)}")
    gone = sorted(set(before.d39.get("records", {})) - set(after.d39.get("records", {})))
    if gone:
        print("D39 consumers lost:", gone)
    if lost:
        print("LOST", lost)
    print("dry run OK" if not lost else "dry run FAILED")
    return int(bool(lost))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ValueError as e:
        print("REFUSED:", e)
        sys.exit(1)
