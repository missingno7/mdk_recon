"""Where is each `hypothesis` data symbol defined? (lane bind1)

  python research/bind1/crosspub.py [TU=COPY.c ...] [--amend OUT.json]

A hypothesis is an address known only from the reference that uses it. An independent address exists when some
accepted unit DEFINES the name: a non-local PUBDEF at an offset of a data segment whose base the gate derives from
that unit's own incoming references (initialised data: every byte and fixup of the segment compared; _BSS: zero
range, D39 per consumer). Then base + offset is the address, with no use of the reader's field.

The gate applies this inside one object. For a reader in ANOTHER unit it has no rule: the EXTDEF goes to the
catalog. This script lists, from fresh objects, every hypothesis that such a definition reaches, checks that
exactly one unit defines the name, that base + offset equals the catalog address, and names the readers. With
TU=COPY.c a candidate replaces a unit (its segment bases are derived anew). --amend writes the guarded catalog
changes (hypothesis -> confirmed) as a proposal; nothing is applied here.
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"tools"))
os.chdir(ROOT)

import cc            # noqa: E402
import compare       # noqa: E402
import gate          # noqa: E402
import object_data   # noqa: E402
import symbols       # noqa: E402


def main():
    args = sys.argv[1:]
    copies, amend = {}, None
    while args:
        a = args.pop(0)
        if a == "--amend":
            amend = Path(args.pop(0))
        else:
            tu, copy = a.split("=", 1)
            copies[tu] = Path(copy)
    state, catalog = symbols.ledger(), symbols.load()
    ctx = gate.context(state, catalog)
    img = ctx[0]
    cc.install(cc.profile()["install"])
    hyp = {symbols.external(n, r): n for n, r in catalog.items() if r["status"] == "hypothesis" and r["kind"] == "data"}

    def build(tu):
        entry = state["tus"][tu]
        if tu.endswith(".asm"):
            return tu, None
        try:
            mod, _ = gate.compile_checked(copies.get(tu, gate.tu_path(tu)), tu, entry["profile"])
        except ValueError as e:
            return tu, str(e).splitlines()[0][:200]
        return tu, mod

    with ThreadPoolExecutor(8) as pool:
        mods = dict(pool.map(build, state["tus"]))
    definers, readers = {}, {}
    for tu, mod in mods.items():
        if mod is None or isinstance(mod, str):
            if isinstance(mod, str):
                print("NOT BUILT", tu, mod)
            continue
        for name, si, off, local in mod.publics:
            if name in hyp and not local and si and not compare.code(mod.segments[si]):
                definers.setdefault(name, []).append((tu, si, off))
        used = {mod.externs[f.target[1]] for f in mod.fixups if f.target[0] & 3 == 2 and mod.externs[f.target[1]] in hyp}
        own = {n for n, i, o, l in mod.publics}
        for name in used - own:
            readers.setdefault(name, []).append(tu)
    rows, changes = [], []
    for ext, name in sorted(hyp.items(), key=lambda kv: catalog[kv[1]]["va"]):
        rec = catalog[name]
        va = int(rec["va"], 16)
        defs = definers.get(ext, [])
        row = dict(name=name, va=rec["va"], witness=rec["tu"], definers=[d[0] for d in defs], readers=sorted(readers.get(ext, [])))
        if len(defs) != 1:
            row["result"] = "no unit defines it" if not defs else "defined more than once"
            rows.append(row)
            continue
        tu, si, off = defs[0]
        entry = state["tus"][tu]
        mod = mods[tu]
        data_map = {n: int(v, 16) for n, v in entry.get("data_map", {}).items()}
        if tu == "src/movie/mve_setup.c" and tu in copies:
            data_map["_movie_timer_elapsed"] = 0x485ba0
        c = gate.GateComparison(mod, *ctx, {}, tu, False, data_map, "data_version" not in entry)
        reports = list(c.reports())
        seg = mod.segments[si]
        # The base must come from fields of the unit's own accepted functions, not from the catalog name itself.
        ob = c.obligations.get(si)
        row.update(owner=tu, segment=seg.name, offset=off)
        if not ob:
            row["result"] = f"{seg.name} of {tu} has no base from its own incoming references" + (
                f" ({c.data_errors[seg.name]})" if seg.name in getattr(c, "data_errors", {}) else "")
            rows.append(row)
            continue
        base = int(ob["va"], 16)
        row.update(base=ob["va"], size=seg.size, sites=len(ob["sites"]), address=f"{base+off:08x}")
        if base+off != va:
            row["result"] = f"definition lands at {base+off:08x}, catalog says {rec['va']}"
            rows.append(row)
            continue
        proven = c.data_proven(si)
        if object_data.bss(seg):
            users = [k for k, d in state.get("D39", {}).items() if d.get("tu") == tu]
            row["proof"] = f"_BSS zero range {'ok' if proven else 'FAILED'}, {len(users)} D39 consumers in the ledger"
            ok = False  # The full replay must discharge each BSS consumer independently.
        else:
            row["proof"] = f"whole segment {'STRICT' if proven else 'NOT proven'}" + (f", sha256 {ob.get('sha256', '')[:16]}" if proven else "")
            ok = proven
        own = [r["name"] for r in reports if r["name"] in entry["functions"] and r["status"] == "STRICT"
               and any(t == va for _, _, t in r.get("resolved", []))]
        row["own_readers"] = own
        row["result"] = "definition proven at the catalog address" if ok else "see D39 replay" if object_data.bss(seg) else "definition not proven"
        rows.append(row)
        if ok:
            changes.append(dict(
                name=name, expect="hypothesis", va=rec["va"], kind="data", status="confirmed",
                provenance="bind1 / definition in " + tu,
                evidence=f"PUBDEF {ext} at {seg.name}+{off:x} of {tu}; base {ob['va']} from {len(ob['sites'])} incoming "
                         f"fields of that unit, {row['proof']}; base+offset = {rec['va']}"))
    for r in rows:
        print(f"{r['name']:30} {r['va']}  {r['result']}")
        if "owner" in r:
            print(f"    {r['owner']} {r['segment']}+{r['offset']:x}" + (f", base {r['base']} ({r['sites']} sites), {r.get('proof', '')}" if "base" in r else ""))
            if r.get("own_readers"):
                print(f"    read in the owner by {', '.join(r['own_readers'])}")
        if r["readers"]:
            print(f"    EXTDEF readers: {', '.join(r['readers'])}")
    out = ROOT/"research"/"bind1"/"crosspub.json"
    out.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    if amend:
        amend.write_text(json.dumps(changes, indent=1) + "\n", encoding="utf-8")
        print(f"{len(changes)} guarded changes written to {amend} (proposal, not applied)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
