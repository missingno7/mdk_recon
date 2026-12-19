"""Per-function proof snapshot from one fresh verification, and a strict comparison of two snapshots.

    python tools/baseline.py save build/final/base0.json
    python tools/baseline.py diff build/final/base0.json            # fresh run against a saved snapshot
    python tools/baseline.py diff OLD.json NEW.json                 # two saved snapshots

A snapshot lists every inventory entry with its class, unit, public, extent, closure and unproven
dependencies, the D32 certificates by scope, the D37 runtime entries, the D39 discharges and the D34 coverage.
`diff` returns nonzero when anything is lost: a STRICT function, a closed binding, a certificate or a discharge.
Gains are listed but do not fail. The snapshot is evidence of one run, never an input of the gate.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import libscan
import pe
import verify
from common import ROOT, dump_json, load_json


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode()).hexdigest()[:16]


def snapshot():
    state, catalog, funcs, strict, normalized, coverage = verify.replay()
    normalized = set(normalized) | set(libscan.normalized_functions(pe.load(), funcs))
    runtime_strict = {int(v, 16) for v in strict.runtime.get("STRICT", {})}
    rows = {}
    for va, f in sorted(funcs.items()):
        row = dict(kind=f["kind"], size=f["size"], end=f"{va+f['size']:08x}")
        if f.get("provenance"):
            row["provenance"] = f["provenance"]
        if va in strict:
            tu, r = strict.rows[va]
            row.update(status="STRICT", tu=tu, name=r["name"],
                       closure="pending-binding" if va in strict.pending else "closed")
            unproven = sorted({f"{d['source']}:{d['name']}" for d in r["dependencies"]
                               if d["source"] in ("hypothesis", "object-bss")})
            if unproven:
                row["unproven"] = unproven
            if va in strict.held:
                row["held-boundary"] = True
        elif va in runtime_strict:
            row.update(status="STRICT", tu="runtime-library", closure="closed")
        elif va in normalized:
            row["status"] = "RELOC_NORMALIZED"
        else:
            row["status"] = "other"
        rows[f"{va:08x}"] = row
    units = {tu: dict(profile=e["profile"], functions=len(e["functions"]),
                      stamp=digest({k: v for k, v in e.items() if k not in ("functions", "data", "data_map", "peers")}),
                      data=digest(e.get("data")))
             for tu, e in state["tus"].items()}
    audit = strict.audit or {}
    return dict(version=1, functions=rows, units=units,
                certificates=dict(strict.certificates), audit=audit,
                runtime={k: sorted(v) if isinstance(v, dict) else v for k, v in strict.runtime.items()},
                d39=dict(records=sorted(strict.d39.get("records", {})), passed=strict.d39.get("passed"),
                         discharged=strict.d39.get("discharged"),
                         newly_closed=sorted(f"{v:08x}" if isinstance(v, int) else v
                                             for v in strict.d39.get("newly_closed", ()))),
                coverage=coverage, restored=sorted(f"{v:08x}" for v in strict.restored-strict),
                hypotheses=sorted(n for n, r in catalog.items() if r["status"] == "hypothesis"))


def scopes(audit):
    """Flatten the D32 audit into {scope name: status} without assuming more than nested dicts and lists."""
    out = {}
    def walk(x, path):
        if isinstance(x, dict):
            status = x.get("status") or x.get("certificate")
            if isinstance(status, str):
                out["/".join(path)] = status
            for k, v in x.items():
                walk(v, path+[str(k)])
        elif isinstance(x, list):
            for i, v in enumerate(x):
                key = v.get("name") or v.get("tu") or v.get("segment") if isinstance(v, dict) else None
                walk(v, path+[str(key if key is not None else i)])
    walk(audit, [])
    return out


def compare(old, new):
    lost, gained = [], []
    for va, o in old["functions"].items():
        n = new["functions"].get(va)
        if n is None:
            lost.append(f"{va} left the inventory")
            continue
        if (o["kind"], o["size"]) != (n["kind"], n["size"]):
            lost.append(f"{va} inventory row changed {o['kind']}/{o['size']} -> {n['kind']}/{n['size']}")
        if o["status"] == "STRICT" and n["status"] != "STRICT":
            lost.append(f"{va} {o.get('name','')} STRICT -> {n['status']}")
        elif o["status"] != "STRICT" and n["status"] == "STRICT":
            gained.append(f"{va} {n.get('name','')} {o['status']} -> STRICT ({n['closure']})")
        elif o["status"] == n["status"] == "STRICT":
            if o["closure"] == "closed" and n["closure"] != "closed":
                lost.append(f"{va} {o.get('name','')} closed -> {n['closure']} {n.get('unproven')}")
            elif o["closure"] != "closed" and n["closure"] == "closed":
                gained.append(f"{va} {n.get('name','')} pending-binding -> closed")
            if o.get("tu") != n.get("tu"):
                lost.append(f"{va} unit {o.get('tu')} -> {n.get('tu')}")
    for va in new["functions"].keys() - old["functions"].keys():
        lost.append(f"{va} entered the inventory")
    for k, v in old["certificates"].items():
        w = new["certificates"].get(k, 0)
        (lost if w < v else gained if w > v else []).append(f"certificate {k} {v} -> {w}")
    so, sn = scopes(old["audit"]), scopes(new["audit"])
    for k, v in so.items():
        if sn.get(k) != v:
            (lost if "STRICT" in v else gained).append(f"scope {k} {v} -> {sn.get(k)}")
    for k in sorted(set(old["d39"]["records"]) - set(new["d39"]["records"])):
        lost.append(f"D39 discharge {k} lost")
    for k in sorted(set(new["d39"]["records"]) - set(old["d39"]["records"])):
        gained.append(f"D39 discharge {k} new")
    was, now = (set(s["runtime"].get("STRICT", [])) for s in (old, new))
    lost += [f"runtime STRICT {k} lost" for k in sorted(was-now)]
    gained += [f"runtime STRICT {k} new" for k in sorted(now-was)]
    was, now = (set(s.get("restored", [])) for s in (old, new))
    lost += [f"STRICT_RESTORED {k} lost" for k in sorted(was-now)]
    gained += [f"STRICT_RESTORED (separate class, not STRICT) {k} new" for k in sorted(now-was)]
    for h in sorted(set(new["hypotheses"]) - set(old["hypotheses"])):
        lost.append(f"new hypothesis binding {h}")
    for h in sorted(set(old["hypotheses"]) - set(new["hypotheses"])):
        gained.append(f"hypothesis binding {h} resolved or removed")
    oc, nc = old["coverage"]["certificates"], new["coverage"]["certificates"]
    for k, v in oc.items():
        if isinstance(v, int) and nc.get(k, 0) < v:
            lost.append(f"coverage {k} {v} -> {nc.get(k)}")
    return lost, gained


def totals(snap):
    out = {}
    for row in snap["functions"].values():
        key = (row["kind"], row["status"] if row["status"] != "STRICT" else row["closure"])
        n, b = out.get(key, (0, 0))
        out[key] = (n+1, b+row["size"])
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("save", "diff"))
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    if args.command == "save":
        snap = snapshot()
        dump_json(args.paths[0], snap)
        for key, (n, b) in sorted(totals(snap).items()):
            print(f"{key[0]:16s} {key[1]:18s} {n:5d} functions {b:8d} bytes")
        print("saved", args.paths[0])
        raise SystemExit(0)
    old = load_json(args.paths[0])
    new = load_json(args.paths[1]) if len(args.paths) > 1 else snapshot()
    lost, gained = compare(old, new)
    for line in gained:
        print("GAIN", line)
    for line in lost:
        print("LOST", line)
    print(f"{len(gained)} gains, {len(lost)} losses")
    raise SystemExit(int(bool(lost)))
