"""C names are canonical. Only evidenced addresses participate in linking."""
import argparse
from collections import Counter
import json
import re

from common import CONFIG, ROOT, INFRA, default_oracle, load_json, dump_json, sha256_file

LEDGER = ROOT / "recovery.json"
DATABASE = CONFIG / "symbols.json"
LOCK = INFRA / "promote.lock"
JOURNAL = INFRA / "promote.journal.json"
ACTIVE = {"confirmed", "matched", "hypothesis", "lib", "import"}
STATUSES = ACTIVE | {"label", "original-candidate"}
IDENT = re.compile(r"[A-Za-z_]\w*", re.ASCII)


def ledger():
    if JOURNAL.exists():
        raise ValueError("publication in progress or interrupted, check promote --recover")
    if not LEDGER.exists():
        return dict(version=1, oracle=default_oracle(), tus={})
    state = load_json(LEDGER)
    if state["version"] != 1 or state["oracle"] != default_oracle():
        raise ValueError("wrong ledger version or oracle")
    return state


def bind(db, name, va):
    if db.setdefault(name, va) != va:
        raise ValueError(f"conflicting binding for {name}")


def spelling(name, kind):
    return name+"_" if kind == "func" else "_"+name


def external(name, row):
    return row.get("external", spelling(name,row["kind"]))


def scoped(tu, name):
    return tu+"::"+name if tu else name


def import_va(img, name):
    if re.fullmatch(r"__imp_\w+(?:@\d+)?",name):
        target = name[6:].removeprefix("_").split("@")[0]
        hits = [v for _, n, v in img.imports() if n == target]
        if len(hits) == 1:
            return hits[0]
    return None


def load(path=None):
    if path is None and JOURNAL.exists():
        raise ValueError("publication in progress or interrupted, check promote --recover")
    doc = load_json(path or DATABASE)
    if doc.get("version") != 2 or doc.get("oracle") != default_oracle() or doc.get("test_only"):
        raise ValueError("expected primary v2 database")
    return doc["symbols"]


def save(rows, path=None):
    dump_json(path or DATABASE, dict(version=2,oracle=default_oracle(),symbols=dict(sorted(rows.items()))))


def hashes():
    return {k:sha256_file(p) if p.exists() else None
            for k,p in (("symbols",DATABASE),("ledger",LEDGER))}


def publish_pair(state, catalog):
    """Caller owns LOCK. Journal is also a read barrier and rollback record."""
    import tempfile
    from pathlib import Path
    if JOURNAL.exists():
        raise ValueError("recover previous publication first")
    with tempfile.TemporaryDirectory(dir=JOURNAL.parent) as tmp:
        db,ledger_file = Path(tmp)/"db",Path(tmp)/"ledger"
        save(catalog,db)
        dump_json(ledger_file,state)
        records = []
        for path,new in ((DATABASE,db),(LEDGER,ledger_file)):
            records.append(dict(before=path.read_bytes().hex() if path.exists() else None,
                                after=sha256_file(new)))
        dump_json(JOURNAL,dict(version=1,files=records))
        try:
            save(catalog)
            dump_json(LEDGER,state)
            if list(hashes().values())!=[r["after"] for r in records]:
                raise ValueError("publication changed")
            JOURNAL.unlink()
        except BaseException:
            rollback()
            raise


def rollback():
    """Idempotent even if a second interruption occurs during rollback."""
    from common import sha256_bytes
    doc = load_json(JOURNAL)
    if doc["version"]!=1 or len(doc["files"])!=2:
        raise ValueError("unknown recovery journal")
    restore = []
    for path,r in zip((DATABASE,LEDGER),doc["files"]):
        old = bytes.fromhex(r["before"]) if r["before"] is not None else None
        current = sha256_file(path) if path.exists() else None
        if current == (sha256_bytes(old) if old is not None else None):
            continue
        if current!=r["after"]:
            raise ValueError("external change during interrupted publication")
        restore.append((path,old))
    for path,old in restore:
        if old is None:
            path.unlink()
        else:
            tmp = path.with_suffix(".rollback.tmp")
            tmp.write_bytes(old)
            tmp.replace(path)
    JOURNAL.unlink()


def check_target(img, funcs, kind, va):
    sec = img.section_at_rva(va-img.image_base)
    if kind == "func" and va in funcs:
        return
    if (kind == "data" and sec and sec.name in ("DGROUP",".bss")
            and va < img.image_base+sec.rva+sec.rawsize):
        return
    raise ValueError(f"invalid {kind} address {va:08x}")


def check(rows, img, funcs):
    names, vas, keys = set(), set(), set()
    for name,r in rows.items():
        va = int(r["va"],16)
        status, kind = r["status"], r["kind"]
        if (status not in STATUSES or kind not in ("func","data") or
                not r.get("provenance") or not r.get("evidence") or not isinstance(r.get("aliases"),list)
                or ("size" in r and (type(r["size"]) != int or r["size"] <= 0))):
            raise ValueError(f"invalid record {name}")
        scope = r.get("scope","")
        if scope:
            import gate
            gate.tu_path(scope)
        key = scoped(scope,external(name,r))
        if va in vas or key in keys:
            raise ValueError(f"duplicate address or external {name}")
        vas.add(va)
        keys.add(key)
        for n in [name,*r["aliases"]]:
            if not IDENT.fullmatch(n) or n in names:
                raise ValueError(f"invalid or ambiguous identifier {n}")
            names.add(n)
        if "external" in r and (not r.get("abi_evidence") or not re.fullmatch(r"[\w@$]+",r["external"])):
            raise ValueError(f"external override needs ABI evidence for {name}")
        if r.get("abi_aliases"):
            if status!="lib" or not r.get("abi_evidence"):
                raise ValueError(f"unverified co-export {name}")
            for alias in r["abi_aliases"]:
                if alias in keys or alias not in funcs[va].get("names",[]):
                    raise ValueError(f"conflicting co-export {alias}")
                keys.add(alias)
        if status == "import":
            if kind != "func" or scope or import_va(img,external(name,r)) != va:
                raise ValueError("wrong IAT slot")
        else:
            check_target(img,funcs,kind,va)
        if status == "lib" and (kind != "func" or funcs[va]["kind"] != "runtime-library"
                                or external(name,r) not in funcs[va].get("names",[])):
            raise ValueError(f"missing library public {name}")
        if status in ("matched","hypothesis") and not r.get("tu"):
            raise ValueError(f"missing TU witness {name}")


class Bindings(dict):
    def __init__(self):
        super().__init__()
        self.status = {}
        self.kinds = {}
        self.data_maps = {}
        self.claims = {}


def bindings(img, funcs, state=None, path=None, catalog=None):
    db = Bindings()
    if path and load_json(path).get("test_only"):
        return db
    rows = catalog if catalog is not None else load(path)
    check(rows,img,funcs)
    state = state if state is not None else ledger()
    owners = {}
    for tu, entry in state["tus"].items():
        db.data_maps[tu] = {k:int(v,16) for k,v in entry.get("data_map",{}).items()}
        db.claims[tu] = set(entry["functions"])
        for name, row in entry["functions"].items():
            key = scoped(tu if row["local"] else "",name)
            bind(db,key,int(row["va"],16))
            owners[key] = tu
            db.status[key] = "matched"
            db.kinds[key] = "func"
    for name, row in rows.items():
        status = row["status"]
        if status not in ACTIVE:
            continue
        key = scoped(row.get("scope"), external(name,row))
        if status == "matched":
            if row["kind"]!="func" or owners.pop(key,None)!=row["tu"]:
                raise ValueError(f"unbacked match {name}")
        if status == "hypothesis" and row["tu"] not in state["tus"]:
            raise ValueError(f"unbacked hypothesis {name}")
        bind(db,key,int(row["va"],16))
        db.status[key] = status
        db.kinds[key] = row["kind"]
        for alias in row.get("abi_aliases",[]):
            bind(db,alias,int(row["va"],16))
            db.status[alias],db.kinds[alias] = status,row["kind"]
    if owners:
        raise ValueError(f"ledger lacks matched symbol records {sorted(owners)}")
    return db


def identify(rows, ext, kind, scope="", coff=False):
    for n,r in rows.items():
        if external(n,r)==ext and r.get("scope","")==scope:
            if kind != r["kind"]:
                raise ValueError(f"kind mismatch {ext}")
            return n
    if kind=="func" and re.fullmatch(r"_[a-zA-Z_]\w*@\d+",ext):
        return ext[1:].split("@")[0]
    if kind=="func" and coff and ext.startswith("_") and IDENT.fullmatch(ext[1:]):
        return ext[1:]
    if kind == "func" and ext.endswith("_"):
        return ext[:-1]
    if kind == "data" and ext.startswith("_"):
        return ext[1:]
    raise ValueError(f"register an ABI override first for {ext}")


def record(rows, img, funcs, ext, va, kind, status, tu, evidence, scope="", coff=False):
    """Reserve both directions, including inactive names and aliases."""
    check_target(img,funcs,kind,va)
    n = identify(rows,ext,kind,scope,coff)
    old = rows.get(n)
    for k,r in rows.items():
        if (int(r["va"],16)==va and k!=n) or n in r["aliases"]:
            raise ValueError(f"use DB name {k} instead of {n}")
    if old:
        if (int(old["va"],16),old["kind"],old.get("scope",""),external(n,old)) != (va,kind,scope,ext):
            raise ValueError(f"conflicting binding for {n}")
        if old["status"] in ("lib","import") or (status=="hypothesis" and old["status"] in ACTIVE):
            raise ValueError(f"cannot replace {n}")
    row = dict(old or dict(aliases=[],kind=kind,va=f"{va:08x}"))
    if scope:
        row["scope"] = scope
    if not old and spelling(n,kind)!=ext:
        abi = "MSVC 4.2 COFF" if coff else "Watcom stdcall OMF"
        row.update(external=ext,abi_evidence=abi+" decoration "+ext+" in "+tu)
    row.update(status=status,tu=tu,provenance="promote / "+tu,evidence=evidence)
    if status=="matched":
        row.pop("witness",None)
    if old and old["status"]!=status:
        row["previous"] = old
    rows[n] = row
    return n


def check_libraries(rows,img):
    import libscan
    found,_ = libscan.public_bindings(img)
    for n,r in rows.items():
        if r["status"]=="lib":
            for ext in [external(n,r),*r.get("abi_aliases",[])]:
                if found.get(ext,(None,))[0]!=int(r["va"],16):
                    raise ValueError(f"unverified library public {ext}")


def amend(rows, changes, img, funcs, state):
    """Apply a reviewed list in memory. All preconditions precede the single save."""
    from copy import deepcopy
    out = deepcopy(rows)
    for change in changes:
        name = change["name"]
        new = change.get("rename",name)
        old = out.get(name)
        expect = change["expect"]
        status = change["status"]
        if expect not in ("absent","label","original-candidate","hypothesis","confirmed"):
            raise ValueError("use promotion for accepted identities")
        if (old or {}).get("status","absent")!=expect or (old and old["va"]!=change["va"]):
            raise ValueError(f"stale amendment {name}")
        if (status not in ("label","original-candidate","confirmed","lib")
            or (expect in ACTIVE and (status not in ACTIVE or new!=name))
            or (new!=name and new in out)):
            raise ValueError(f"invalid identity change {name}")
        r = dict(old or dict(kind=change["kind"],va=change["va"],aliases=[]))
        if old:
            del out[name]
            r["previous"] = old
            if new!=name:
                r["aliases"] = [*old["aliases"],name]
        for k in ("status","provenance","evidence"):
            r[k] = change[k]
        for k in ("external","abi_evidence","abi_aliases"):
            if k in change:
                r[k] = change[k]
        if expect in ACTIVE and external(name,old)!=external(new,r):
            raise ValueError("cannot redirect an active external")
        out[new] = r
    bindings(img,funcs,state,catalog=out)
    check_libraries(out,img)
    return out


def main():
    import pe, funcmap
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action",required=True)
    sub.add_parser("check")
    edit = sub.add_parser("amend",help="review a JSON array of guarded changes")
    edit.add_argument("file")
    edit.add_argument("--apply",action="store_true")
    sub.add_parser("show").add_argument("query")
    add = sub.add_parser("add")
    add.add_argument("name")
    add.add_argument("va")
    add.add_argument("--kind",choices=["func","data"],required=True)
    add.add_argument("--status",choices=sorted(STATUSES-{"matched","hypothesis","lib"}),default="label")
    for option in ("provenance","evidence","scope","type","external","abi-evidence"):
        add.add_argument("--"+option,required=option in ("evidence","provenance"))
    add.add_argument("--size",type=int)
    add.add_argument("--alias",action="append",default=[])
    a = p.parse_args()
    img = pe.load()
    funcs = funcmap.inventory(img)
    write = a.action=="add" or (a.action=="amend" and a.apply)
    if write:
        LOCK.parent.mkdir(parents=True,exist_ok=True)
        LOCK.touch(exist_ok=False)
    try:
        rows = load()
        if a.action=="amend":
            rows = amend(rows,load_json(a.file),img,funcs,ledger())
            print("reviewed batch" if write else "preview only")
        if a.action=="add":
            if a.name in rows:
                p.error("name already exists")
            rows[a.name] = {k:v for k,v in vars(a).items() if v is not None and k not in ("name","action","alias")}
            rows[a.name].update(va=f"{int(a.va,16):08x}",aliases=a.alias)
        bindings(img,funcs,catalog=rows)
        if a.action=="check":
            check_libraries(rows,img)
        if a.action=="show":
            for n,r in rows.items():
                if a.query in [n,external(n,r),*r.get("abi_aliases",[]),*r["aliases"]] or r["va"]==a.query.lower().removeprefix("0x").zfill(8):
                    print(json.dumps(dict(name=n,**dict(r,external=external(n,r))),indent=2))
                    return
            p.error("unknown symbol")
        if write:
            save(rows)
        print(len(rows),dict(Counter(r["status"] for r in rows.values())))
    finally:
        if write:
            LOCK.unlink()


if __name__=="__main__":
    main()
