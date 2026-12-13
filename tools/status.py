"""Fresh, read-only gate dashboard. Historical receipts never authorize claims."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
import progress
import verify
from common import ROOT, load_json


def records(name):
    with (ROOT/"research"/name).open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))


def costs():
    # The historical efficiency export has names, not UUIDs. A lane can
    # cover multiple sessions and a single session can have several names.
    sessions = records("process/sessions.csv")
    by_usage = defaultdict(set)
    by_id = {}
    def signature(r):
        return tuple(r[k] for k in ("input","cached","output"))
    for r in sessions:
        sid = r["session"]
        by_usage[signature(r)].add(sid)
        by_id[sid] = dict(lane=r["lane"],usd=float(r["usd"]),aliases=[],
                          snapshot=r["end"])
    unmatched = []
    for r in records("efficiency/usd_by_session.csv"):
        ids = {r["session"]} if r.get("session") else by_usage[signature(r)]
        if len(ids)!=1:
            unmatched.append(dict(label=r["name"],usd=float(r["usd"])))
            continue
        sid, = ids
        row = by_id.setdefault(sid,dict(lane=r["name"],usd=float(r["usd"]),aliases=[]))
        row["aliases"].append(r["name"])
    return dict(sessions=by_id,unassigned_efficiency_rows=unmatched,
                efficiency_unique_usd=round(sum(r["usd"] for r in by_id.values() if r["aliases"]),6),
                estimated_usd=round(sum(r["usd"] for r in by_id.values()),6))


def mve_subtotal(funcs, strict, normalized):
    subset = {v:f for v,f in funcs.items() if f.get("provenance") == "third-party-mve"}
    return progress.metrics(subset,strict,normalized)["game"]


def summary(funcs, strict, normalized, catalog, dry):
    units = {int(r["va"],16):r["lane"].replace("-","") for r in records("tumap/functions.csv")}
    lanes = defaultdict(Counter)
    blockers = defaultdict(list)
    groups = Counter()
    identities = {int(r["va"],16):(r["kind"],n) for n,r in catalog.items()
                  if r["status"]=="hypothesis"}
    for v,(tu,r) in strict.rows.items():
        lanes[units.get(v) or "unassigned"]["published"] += r["size"]
        needs = set()
        for d in r["dependencies"]:
            p = d["va"]
            if d["source"]=="object-bss":
                needs.add(("BSS",tu,p))
            elif d["source"]=="hypothesis":
                kind,name = identities[p]
                needs.add((kind,name,p))
        group = "+".join(sorted({k for k,_,_ in needs})) or "closed"
        groups[group] += r["size"]
        for dep in needs:
            blockers[dep].append((r["size"],len(needs)==1))
    for lane,vas in dry.items():
        for v in set(int(a,16) for a in vas):
            if funcs[v]["kind"]!="function" or units.get(v)!=lane:
                raise ValueError(f"wrong lane or extent {lane} {v:x}")
            lanes[lane]["dry"] += funcs[v]["size"]
            if v not in strict:
                lanes[lane]["dry_unpublished"] += funcs[v]["size"]
    for row in records("efficiency/lanes.csv"):
        if row["lane_strict_bytes"].isdigit():
            lanes[row["lane"]]["historical_worker_report"] = int(row["lane_strict_bytes"])
            if "dry" in row["note"].lower():
                lanes[row["lane"]]["reported_dry"] = int(row["lane_strict_bytes"])
    for lane,counts in lanes.items():
        counts.setdefault("published",0)
        if lane in dry:
            counts.setdefault("dry_unpublished",0)
    if groups["closed"] != sum(funcs[v]["size"] for v in strict-strict.pending):
        raise ValueError("dashboard dependency totals disagree with fresh closure")
    targets = [dict(kind=k,name=n,va=f"{v:08x}",users=len(users),
                    exposed=sum(b for b,_ in users),sole_users=sum(s for _,s in users),
                    sole_bytes=sum(b for b,s in users if s))
               for (k,n,v),users in blockers.items()]
    held = [dict(va=f"{v:08x}",size=f["size"],accepted=v in strict,
                 evidence=strict.rows[v][1].get("held-boundary") if v in strict else f.get("held_evidence"),
                 conflicts=f.get("range_conflicts",[]))
            for v,f in funcs.items() if f["kind"]=="function" and not f["eligible"]]
    return dict(accepted=progress.metrics(funcs,strict,normalized)["game"],
                subtotals={"third-party-mve":mve_subtotal(funcs,strict,normalized)},
                restored_separate=sorted(f"{v:08x}" for v in strict.restored-strict),
                lanes=dict(sorted(lanes.items())),closure_bytes=groups,
                targets=sorted(targets,key=lambda r:(-r["sole_bytes"],-r["users"],r["va"])),
                held=held,cost=costs())


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry",type=Path,help="optional reviewed dry VAs by tumap lane, JSON")
    args = parser.parse_args()
    _, db, funcs, strict, normalized, coverage = verify.replay()
    result = summary(funcs,strict,normalized,db,
                     load_json(args.dry) if args.dry else {})
    result.update(coverage)
    print(json.dumps(result,indent=2))

