"""Count fresh ledger proofs and separate remaining AUTO bytes."""
import argparse
import json

import gate
import libscan
import pe
import symbols


def metrics(funcs, strict, normalized):
    categories = {"function":"game", "runtime-library":"library", "asm":"asm", "asm-candidate":"asm-candidate", "import thunk":"import thunk"}
    out = {k: {s:dict(functions=0,bytes=0) for s in ("STRICT","closed","pending-binding","RELOC_NORMALIZED","other","total")}
           for k in categories.values()}
    for va, f in funcs.items():
        group = out[categories[f["kind"]]]
        status = "STRICT" if va in strict else "RELOC_NORMALIZED" if va in normalized else "other"
        cols = [group[status],group["total"]]
        if status=="STRICT":
            cols.append(group["pending-binding" if va in getattr(strict,"pending",()) else "closed"])
        for col in cols:
            col["functions"] += 1
            col["bytes"] += f["size"]
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json",action="store_true")
    parser.add_argument("--proposed",action="store_true",help="unaccepted inventory preview only")
    args = parser.parse_args()
    if args.proposed:
        import funcmap
        funcs, strict, normalized = funcmap.inventory(pe.load(),funcmap.PROPOSED), set(), set()
    else:
        funcs, strict, normalized = gate.verify(symbols.ledger())
    normalized.update(libscan.normalized_functions(pe.load(),funcs))
    runtime = {int(v,16) for v in getattr(strict,"runtime",{}).get("STRICT",{})}
    groups = metrics(funcs, strict, normalized)
    if runtime:
        groups["library"] = metrics(funcs,runtime,normalized)["library"]
    if args.json:
        print(json.dumps(groups,indent=2))
    else:
        print("functions/bytes", *(f"{s:>18}" for s in groups["game"]))
        for group, values in groups.items():
            print(f"{group:15s}",*(f"{r['functions']:7d}/{r['bytes']:<10d}" for r in values.values()))
