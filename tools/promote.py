"""Rebuild a proposal. Publication is explicit and never copies source."""
import argparse
from contextlib import contextmanager
from copy import deepcopy
import json
import os
from pathlib import Path

import cc
import compare
import funcmap
import gate
import symbols
import object_data
import pe
from common import dump_json, sha256_file, scratch, load_json, SRC, CONFIG


def imply(rows, catalog, ctx, tu, at, coff=False):
    img,funcs,_ = ctx
    new = {}
    for r in rows:
        if r["name"] not in at or r["status"]!="RELOC_NORMALIZED":
            continue
        if not r["unbound"] or len(r["unbound"])!=len(r["missing"]):
            raise ValueError(f"{r['name']} has unproven object or import references"+
                             gate.failure_details(rows,{r["name"]}))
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
            identifier = symbols.record(catalog,img,funcs,name,va,kind,"hypothesis",tu,witness,coff=coff)
            catalog[identifier]["witness"] = dict(public=r["name"],site=field["site"],target=target)
            new[name] = va
    return new


def peers_for(rows, requested, reviewed, catalog, ctx, tu, coff=False):
    """Only direct references from requested functions can authorize a new peer."""
    peers = {}
    by_name = {r["name"]:r for r in rows}
    for r in rows:
        if r["name"] not in requested or r["status"]=="DIFF":
            continue
        for name in r["provisional_placements"]:
            if name in requested or name in peers:
                continue
            peer = by_name[name]
            va = reviewed.get(name)
            if va!=peer["va"] or va not in ctx[1]:
                raise ValueError(f"unreviewed callee {name}")
            site = next((p for p,label,target in r["resolved"] if target==va
                         and (label==name or label.startswith("seg:"))),None)
            if site is None:
                # A switch boundary alone is not a call. Replay will have to
                # re-establish that boundary without the provisional address.
                continue
            ident = symbols.record(catalog,*ctx[:2],name,va,"func","hypothesis",tu,
                    f"reviewed same-object placement, {tu} {r['name']} at {site:08x}",
                    tu if peer["local"] else "",coff=coff)
            catalog[ident]["witness"] = dict(public=r["name"],site=site,target=va,same_object=True)
            peers[name] = f"{va:08x}"
    return peers


def prepare(state,tu,build,at,ctx,catalog,infer=False,reviewed=None,diagnostics=None):
    """Stage an in-memory dry run. Only gate.verify can validate a whole batch."""
    mod,stamp = build
    coff = mod.dialect == "coff"
    old = state["tus"].get(tu,{})
    names = {n for n,i,o,l in mod.publics if i and compare.code(mod.segments[i])}
    def canonical(mapping):
        result = {}
        for n,v in mapping.items():
            if n not in names:
                n = "_"+n if coff else n+"_"
            if n not in names or v not in ctx[1]:
                raise ValueError(f"{n}: expected a code public and inventory start")
            symbols.bind(result,n,v)
        return result

    at,reviewed = canonical(at),canonical(reviewed or {})
    merged = dict(at)
    for name,v in reviewed.items():
        symbols.bind(merged,name,v)
    if len(set(merged.values()))!=len(merged):
        raise ValueError("duplicate public placements")
    if reviewed and not at:
        raise ValueError("specify requested claims separately")
    draft = dict(catalog)
    data_map = {n:int(v,16) for n,v in old.get("data_map",{}).items()}
    data_map.update(reviewed)
    def evaluate(context,placement):
        rows = list(gate.GateComparison(mod,*context,placement,tu,data_map=data_map,claims=at).reports())
        if diagnostics is not None:
            diagnostics["rows"] = compare.receipt(rows)
            if "segments" in stamp:
                diagnostics["segments"] = stamp["segments"]
        return rows

    rows = evaluate(ctx,merged)
    if infer:
        imply(rows,draft,ctx,tu,at,coff=coff)
    peers = dict(old.get("peers",{}))
    peers.update(peers_for(rows,at,reviewed,draft,ctx,tu,coff=coff))
    proposed = dict(state,tus=dict(state["tus"]))
    proposed.setdefault("inventory_sha256",sha256_file(funcmap.SNAPSHOT))
    proposed["tus"].setdefault(tu,dict(functions={}))
    db = symbols.bindings(*ctx[:2],proposed,catalog=draft)
    rows = evaluate((*ctx[:2],db),at)
    claims = gate.accepted(rows)
    gate.protect(old.get("functions",{}),claims,rows)
    if not claims:
        raise ValueError("no STRICT claims"+gate.failure_details(rows,at))
    failed = at.keys()-claims.keys()
    if failed:
        raise ValueError(f"requested placement did not pass STRICT: {sorted(failed)}"+
                         gate.failure_details(rows,failed))
    if at:
        claims = {k:v for k,v in claims.items() if k in at or k in old.get("functions",{})}
    for name,r in claims.items():
        peers.pop(name,None)
        symbols.record(draft,*ctx[:2],name,int(r["va"],16),"func","matched",tu,
                       f"{tu} {name} full extent {r['size']}",tu if r["local"] else "",coff=coff)
    data = object_data.obligations(rows,claims)
    proposed["tus"][tu] = dict({k:v for k,v in stamp.items() if k!="segments"},
                              functions=claims,peers=peers,data_version=1,data=data,
                              data_map={n:f"{v:08x}" for n,v in data_map.items()} if data else {})
    # Report closure after upgrades to matched. Do not retain provisional
    # placements in the replay (only the site map may locate data fields).
    final_db = symbols.bindings(*ctx[:2],proposed,catalog=draft)
    rows = evaluate((*ctx[:2],final_db),{})
    gate.protect(claims,gate.accepted(rows),rows)
    replay = object_data.obligations(rows,claims)
    gate.check_records(tu,data,replay,rows)
    replaced = object_data.superseded(ctx[0],old.get("data",{}),replay,mod)
    if replaced and diagnostics is not None:
        diagnostics["superseded_data"] = replaced
    return proposed,rows,draft


def verify_proposal(state, sources=None, catalog=None):
    """Reissue evidence only in the staged ledger, after checking every prior consumer."""
    funcs,strict,normalized = gate.verify(state,sources,catalog,refresh_d39=True)
    if strict.d39:
        state["D39"] = strict.d39["records"]
    return funcs,strict,normalized


def proposal(state, src, tu, profile, at, infer=False, catalog=None, diagnostics=None, segments=False, reviewed=None):
    gate.tu_path(tu)
    catalog = symbols.load() if catalog is None else catalog
    ctx = gate.context(state,catalog)
    build = gate.compile_checked(src,tu,profile,segments)
    proposed,rows,draft = prepare(state,tu,build,at,ctx,catalog,infer,reviewed,diagnostics)
    verify_proposal(proposed,{tu:src},draft)
    catalog.update(draft)
    return proposed,rows


def publish(state, catalog):
    """Writer lock held. Restore the prior DB on a ledger write error."""
    previous = symbols.load()
    symbols.save(catalog)
    try:
        dump_json(symbols.LEDGER,state)
    except BaseException:
        symbols.save(previous)
        raise


def baseline():
    return dict(**symbols.hashes(),inventory=sha256_file(funcmap.SNAPSHOT),
                toolchain=sha256_file(CONFIG/"toolchain.json"),
                sources={p.relative_to(SRC).as_posix():sha256_file(p)
                         for p in sorted(SRC.rglob("*")) if p.is_file()})


@contextmanager
def writer():
    lock = symbols.LOCK
    lock.parent.mkdir(parents=True,exist_ok=True)
    lock.touch(exist_ok=False)
    try:
        yield
    finally:
        lock.unlink()


def repin_inventory(write=False):
    """Replay the unchanged ledger against a reviewed replacement inventory."""
    with writer():
        base = baseline()
        state = symbols.ledger()
        old = state["inventory_sha256"]
        proposed = dict(state, inventory_sha256=base["inventory"])
        funcs, strict, _ = gate.verify(proposed)
        if baseline() != base:
            raise ValueError("stale inputs during inventory replay")
        if write:
            dump_json(symbols.LEDGER, proposed)
        return dict(published=write, previous=old, inventory=base["inventory"],
                    tus=len(state["tus"]), strict=len(strict), bytes=sum(funcs[v]["size"] for v in strict))


def publish_d39(manifest, write):
    """Under the writer lock, adopt D39 only on the reviewed pre-D39 ledger."""
    if set(manifest)!={"base","rule"}:
        raise ValueError("D39 requires a whole-ledger batch")
    if baseline()!=manifest["base"]:
        raise ValueError("stale D39 batch base")
    state = symbols.ledger()
    if "D39" not in state:
        if manifest["base"]["ledger"]!="e27f49f86e9d831ba1263c16bde29852de34e29cbe442b47a05c99ae836dc409":
            raise ValueError("missing D39 publication outside reviewed initial ledger")
        state["D39"] = {}
    funcs,strict,normalized = verify_proposal(state)
    if baseline()!=manifest["base"]:
        raise ValueError("stale D39 batch inputs during verification")
    if write:
        dump_json(symbols.LEDGER,state)
        if symbols.ledger()!=state:
            raise ValueError("D39 readback differs")
    return dict(published=write,rule="D39",**strict.d39,strict=len(strict),
                bytes=sum(funcs[v]["size"] for v in strict),normalized=len(normalized),
                pending=len(strict.pending),closed=len(strict-strict.pending),
                newly_closed_bytes=sum(funcs[v]["size"] for v in strict.d39["newly_closed"]),
                certificates=strict.certificates)


def extend_owned_data(state, funcs):
    """Add newly mapped leading data to accepted claims. The replay must then prove those bytes too."""
    for entry in state["tus"].values():
        for row in entry["functions"].values():
            va = int(row["va"],16)
            size = funcs[va].get("leading_aggregate",0)
            if size and "owned_data" not in row:
                row["owned_data"] = [va-size,va]


def batch(manifest, write=False):
    """Single writer, including dry runs. No worker receipts or cached OBJs."""
    with writer():
        if manifest is None:
            symbols.rollback()
            return {"recovered":True}
        if manifest.get("rule")=="D39":
            return publish_d39(manifest,write)
        if set(manifest)-{"inventory"}!={"base","tus"} or not manifest["tus"]:
            raise ValueError("expected base and nonempty tus")
        if baseline()!=manifest["base"]:
            raise ValueError("stale batch base")
        state,catalog = symbols.ledger(),symbols.load()
        if "inventory" in manifest:
            # A reviewed map correction that needs source changes in the same step (D44).
            # The whole ledger is still replayed against the new map below.
            if manifest["inventory"]!={"previous":state.get("inventory_sha256"),"new":manifest["base"]["inventory"]}:
                raise ValueError("stale inventory replacement")
            state["inventory_sha256"] = manifest["base"]["inventory"]
            extend_owned_data(state,funcmap.inventory(pe.load()))
            if "runtime-library" in state:  # only the pin moves, the replay compares every other field
                state["runtime-library"]["inventory"] = manifest["base"]["inventory"]
        ctx = gate.context(state,catalog)
        seen = set()
        for item in manifest["tus"]:
            tu = item["tu"]
            if (tu in seen or not item.get("at") or type(item.get("imply",False))!=bool
                    or item.keys()-{"tu","profile","at","reviewed","imply"}):
                raise ValueError("invalid or duplicate batch TU")
            seen.add(tu)
            src = gate.tu_path(tu)
            profile = item.get("profile") or cc.default_profile(tu)
            build = gate.compile_checked(src,tu,profile)
            at = {k:int(v,16) for k,v in item["at"].items()}
            reviewed = {k:int(v,16) for k,v in item.get("reviewed",{}).items()}
            state,_,catalog = prepare(state,tu,build,at,ctx,catalog,item.get("imply",False),reviewed)
            ctx = (*ctx[:2],symbols.bindings(*ctx[:2],state,catalog=catalog))
        funcs,strict,_ = verify_proposal(state,catalog=catalog)
        if baseline()!=manifest["base"]:
            raise ValueError("stale batch inputs during verification")
        if write:
            symbols.publish_pair(state,catalog)
        return dict(published=write,strict=len(strict),bytes=sum(funcs[v]["size"] for v in strict),
                    entries={tu:state["tus"][tu] for tu in sorted(seen)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src",type=Path,nargs="?")
    parser.add_argument("--tu",help="src/dir/file.c or src/dir/file.asm")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--batch",type=Path)
    modes.add_argument("--base",action="store_true",help="print current batch input hashes")
    modes.add_argument("--recover",action="store_true",help="roll back interrupted group")
    modes.add_argument("--repin-inventory",action="store_true",
                       help="replay all accepted claims before updating the inventory pin with --publish")
    parser.add_argument("--profile")
    parser.add_argument("--at",action="append",default=[])
    parser.add_argument("--placements",type=Path)
    parser.add_argument("--scratch")
    parser.add_argument("--reviewed-placements",type=Path,help="map peer and data-site addresses without claiming their code")
    parser.add_argument("--imply",action="store_true")
    parser.add_argument("--json",action="store_true")
    parser.add_argument("--segments","--segment-bytes",action="store_true")
    parser.add_argument("--publish",action="store_true")
    args = parser.parse_args()
    if args.scratch:
        os.environ["MDK_SCRATCH"]=args.scratch
    if args.batch or args.base or args.recover or args.repin_inventory:
        if (args.src or args.tu or args.at or args.placements or args.reviewed_placements
                or args.profile or args.imply or args.segments or (args.publish and not (args.batch or args.repin_inventory))):
            parser.error("batch options belong in the manifest")
        if args.repin_inventory:
            result = repin_inventory(args.publish)
        else:
            result = baseline() if args.base else batch(load_json(args.batch) if args.batch else None,args.publish)
        print(json.dumps(result,indent=2))
        return
    if not args.src or not args.tu:
        parser.error("expected source and --tu")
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
            reviewed = compare.placements([],args.reviewed_placements,args.tu)
            proposed, rows = proposal(symbols.ledger(),args.src,args.tu,args.profile,at,args.imply,db,report,args.segments,reviewed)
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
