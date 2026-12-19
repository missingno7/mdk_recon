"""Reproduce the individual decisions independently of the snapshot totals."""
import csv
from collections import Counter
import dry_run as dry
root = dry.setup(True)
import verify
from common import load_json


def main():
    before = load_json(dry.base/"recovery.json")
    state,_,_,strict,_,_ = verify.replay()
    detail = strict.d39
    assert detail["records"]==state["D39"]
    gains = state["D39"].keys()-before["D39"].keys()
    rows = []
    for va in sorted(strict.pending | {int(v,16) for v in gains}):
        key = f"{va:08x}"
        tu,e = strict.rows[va]
        r = detail["placements"].get(tu,{}).get("users",{}).get(key)
        if key in gains:
            assert va not in strict.pending
            why = state["D39"][key]["proof"]
            sites = " ".join(f["site"] for f in state["D39"][key]["witnesses"])
        elif r:
            why,sites = r["failure"],""
        else:
            why = " ".join(d["name"] for d in e["dependencies"] if d["source"]=="hypothesis")
            assert why
            sites = ""
        rows.append([key,e["name"],tu,e["size"],"closed" if key in gains else "pending",why,sites])
    assert len(rows)==65 and len(gains)==26
    with (dry.output_dir/"bindings.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(["va","public","tu","bytes","after","evidence_or_failure","surviving_sites"])
        writer.writerows(rows)
    print(Counter(r[5] for r in rows))


if __name__=="__main__":
    main()
