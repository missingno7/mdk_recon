"""Rebuild a proposal. Publication is explicit and never copies source."""
import argparse
from copy import deepcopy
import json
import os
from pathlib import Path

import cc
import compare
import funcmap
import gate
import symbols
from common import dump_json, sha256_file, scratch


def imply(rows, catalog, ctx, tu, at):
    img,funcs,_ = ctx
    new = {}
    for r in rows:
        if r["name"] not in at or r["status"]!="RELOC_NORMALIZED":
            continue
        if not r["unbound"] or len(r["unbound"])!=len(r["missing"]):
            raise ValueError(f"{r['name']} has unproven object or import references")
        for field in r["unbound"]:
            name,va,target = field["name"],field["va"],field["target"]
            kind = "func" if field["relative"] or va in funcs else "data"
            if kind=="func" and (target!=va or va not in funcs):
                raise ValueError(f"{name} must address a function start")
            symbols.check_target(img,funcs,kind,target)
            if name in new:
                symbols.bind(new,name,va)
                continue
            witness = f"{tu} {r['name']} field {field['site']:08x}, addend {field['addend']:08x}"
            identifier = symbols.record(catalog,img,funcs,name,va,kind,"hypothesis",tu,witness)
            catalog[identifier]["witness"] = dict(public=r["name"],site=field["site"],target=target)
            new[name] = va
    return new


def proposal(state, src, tu, profile, at, infer=False, catalog=None, diagnostics=None, segments=False):
    gate.tu_path(tu)
    old = state["tus"].get(tu, {})
    catalog = symbols.load() if catalog is None else catalog
    draft = deepcopy(catalog)
    ctx = gate.context(state,draft)
    def rebuild(context):
        rows,stamp = gate.rebuild(src,tu,profile,context,at,segments=segments)
        if diagnostics is not None:
            diagnostics["rows"] = compare.receipt(rows)
            if segments:
                diagnostics["segments"] = stamp.pop("segments")
        return rows,stamp

    rows, stamp = rebuild(ctx)
    proposed = deepcopy(state)
    proposed.setdefault("inventory_sha256", sha256_file(funcmap.SNAPSHOT))
    names = {r["name"] for r in rows}
    at = {n if n in names else n+"_":v for n,v in at.items()}
    if infer and imply(rows,draft,ctx,tu,at):
        # Permit draft references during this replay only. The final pass
        # requires an actual accepted witness for every remaining hypothesis.
        proposed["tus"].setdefault(tu,dict(functions={}))
        rows, stamp = rebuild(gate.context(proposed,draft))
    claims = gate.accepted(rows)
    gate.protect(old.get("functions", {}), claims)
    if not claims:
        raise ValueError("no STRICT claims")
    if at.keys() - claims.keys():
        raise ValueError("requested placement did not pass STRICT: "+str(sorted(at.keys()-claims.keys())))
    for name,r in claims.items():
        symbols.record(draft,*ctx[:2],name,int(r["va"],16),"func","matched",tu,
                       f"{tu} {name} full extent {r['size']}",tu if r["local"] else "")
    proposed["tus"][tu] = dict(**stamp, functions=claims)
    gate.verify(proposed, {tu: src},draft)
    catalog.update(draft)
    return proposed, rows


def publish(state, catalog):
    """Writer lock held. Restore the prior DB on a ledger write error."""
    previous = symbols.load()
    symbols.save(catalog)
    try:
        dump_json(symbols.LEDGER,state)
    except BaseException:
        symbols.save(previous)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src",type=Path)
    parser.add_argument("--tu", required=True, help="src/dir/file.c")
    parser.add_argument("--profile")
    parser.add_argument("--at",action="append",default=[])
    parser.add_argument("--placements",type=Path)
    parser.add_argument("--scratch")
    parser.add_argument("--imply",action="store_true")
    parser.add_argument("--json",action="store_true")
    parser.add_argument("--segments","--segment-bytes",action="store_true")
    parser.add_argument("--publish",action="store_true")
    args = parser.parse_args()
    if args.scratch:
        os.environ["MDK_SCRATCH"]=args.scratch
    args.profile = args.profile or cc.default_profile(args.tu)
    if args.publish and args.src.resolve() != gate.tu_path(args.tu):
        parser.error("publish from the reviewed source already at --tu")
    lock = symbols.LOCK
    if args.publish:
        lock.parent.mkdir(parents=True,exist_ok=True)
        lock.touch(exist_ok=False)
    try:
        db = symbols.load()
        before = deepcopy(db)
        at = compare.placements(args.at,args.placements,args.tu)
        report = dict(tu=args.tu)
        try:
            proposed, rows = proposal(symbols.ledger(),args.src,args.tu,args.profile,at,args.imply,db,report,args.segments)
        except ValueError as exc:
            report.update(error=str(exc),published=False)
            dump_json(scratch()/"promotion.json",report)
            if args.json:
                print(json.dumps(report,indent=2))
                raise SystemExit(1)
            raise SystemExit(str(exc))
        changes = {k:v for k,v in db.items() if before.get(k)!=v}
        report.update(changes=changes,entry=proposed["tus"][args.tu])
        dump_json(scratch()/"promotion.json",report)
        if args.publish:
            publish(proposed,db)
        if args.json:
            print(json.dumps(dict(**report,published=args.publish),indent=2))
        else:
            compare.display(rows)
            for k,v in changes.items():
                print(v["status"],k,v["va"],v["evidence"])
            print("published" if args.publish else "dry run OK",args.tu)
    finally:
        if args.publish:
            lock.unlink()


if __name__ == "__main__":
    main()
