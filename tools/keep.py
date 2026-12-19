"""Does an edited source still compile to the same object? The hard constraint of every post-match cleanup.

  python tools/keep.py snapshot                      compile every accepted unit of the working tree into build/keep/base
  python tools/keep.py check [TU ...]                compare the working tree's units with the snapshot (default: all changed)
  python tools/keep.py check TU --file COPY.c        compare a full copy outside src/ (a worker's candidate) with the snapshot
  python tools/keep.py check TU --rename old=new ... the listed external names may change, nothing else
  python tools/keep.py gate TU [--file COPY.c]       the gate's own comparison of the unit: every accepted function
                                                     still STRICT, and which open dependencies changed
  python tools/keep.py check --tree build/k          all Watcom C units from a staging tree (edited headers in
  python tools/keep.py gate  --tree build/k [TU]     build/k/inc, edited units in build/k/src/...), nothing in src/ touched

An object is "kept" when every segment has the same bytes, every fixup the same place, kind, target and addend,
and every public and external the same name and place: then each function, each datum and each reference of the
unit is what the gate accepted, whatever was done to the text. A changed `__LINE__` operand, a moved variable or a
new temporary shows as a difference and names the functions it touches.

The snapshot is taken from a verified tree (run tools/verify.py first) with the gate's own compile step, so
profiles, policy checks and the pinned compiler paths are the same. Diagnostic only: it replaces no gate check.
After integrating kept edits, tools/republish.py re-stamps the units and replays the whole ledger.
"""
import argparse
import hashlib
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cc
import gate
import symbols
from common import ROOT, SRC, dump_json, load_json, sha256_file

BASE = ROOT/"build"/"keep"/"base"


def signature(mod):
    """Everything of an object that the linker or the gate can see, as plain data."""
    segs, debug = [], set()
    for i, s in enumerate(mod.segments):
        if s is None:
            continue
        if str(s.name).startswith(".debug"):
            # tr_alcmd.c (-d2): the debug sections hold a path of the compiler's temporary directory and differ from
            # run to run. They are not loaded and no proof reads them.
            debug.add(i)
            continue
        segs.append(dict(index=i, name=s.name, cls=getattr(s, "cls", ""), size=s.size, data=bytes(s.data).hex()))
    fixes = sorted((f.seg, f.off, _target(mod, f), f.disp or 0, bool(f.self_rel), _kind(f)) for f in mod.fixups
                   if f.seg not in debug)
    return dict(segments=segs, fixups=[list(f) for f in fixes],
                publics=sorted([n, i, o, bool(l)] for n, i, o, l in mod.publics),
                externs=[e for e in mod.externs if e], comdefs=[list(map(str, c)) for c in getattr(mod, "comdefs", [])])


def _target(mod, f):
    try:
        return str(mod.target_name(f))
    except Exception:
        return repr(f.target)


def _kind(f):
    k = getattr(f, "kind", None)
    try:
        return str(k() if callable(k) else k)
    except Exception:
        return ""


def units():
    return list(symbols.ledger()["tus"])


TREE = None                    # a staging tree: TREE/inc holds a full copy of src/include, TREE/src/<dir>/<file> the edited units


def staged(tu):
    """The unit's file in the staging tree if it is there, else the accepted one."""
    if TREE is not None:
        p = TREE/tu
        if p.is_file():
            return p
    return gate.tu_path(tu)


def tree_module(tu, path=None):
    """Compile from the staging tree: its headers come before src/include (the unit's own directory stays first).

    The header root has to be 29 bytes long like src/include (Q11: the compiler's code can depend on the length of the
    paths it opens), which `D:/Prog/mdk_recon/build/<one letter>/inc` is. Skips the gate's policy scan; the gate runs
    it again at integration.
    """
    import compare
    import tempfile
    entry = symbols.ledger()["tus"][tu]
    prof = cc.profile(entry["profile"])
    if prof["tool"] != "wcc386":
        raise ValueError("a staging tree compiles the Watcom C units only")
    inc = TREE/"inc"
    if len(str(inc.resolve())) != len(str((SRC/"include").resolve())):
        raise ValueError(f"header root {inc} must be as long as src/include")
    src = Path(path) if path else staged(tu)
    with tempfile.TemporaryDirectory(dir=ROOT/"build"/"keep") as d:
        obj = Path(d)/"unit.obj"
        rc, log = cc.compile_one(src, obj, prof["flags"], prof["install"], prof["tool"],
                                 extra_include=[inc, gate.tu_path(tu).parent], as_name=tu.removeprefix("src/"))
        if rc:
            raise ValueError(f"{src} compile failed\n{log}")
        return compare.object_module(obj), obj.read_bytes()


def build(tu, path=None):
    """(signature, object sha256) of one unit, compiled the way the gate compiles it."""
    if TREE is not None:
        mod, raw = tree_module(tu, path)
        return signature(mod), hashlib.sha256(raw).hexdigest()
    entry = symbols.ledger()["tus"][tu]
    objects = {}
    gate.compile_checked(Path(path) if path else gate.tu_path(tu), tu, entry["profile"], objects=objects)
    mod, raw = objects[tu]
    return signature(mod), hashlib.sha256(raw).hexdigest()


def store(tu):
    return BASE/(tu.replace("/", "__")+".json")


def snapshot(jobs):
    BASE.mkdir(parents=True, exist_ok=True)
    cc.install(cc.profile()["install"])

    def one(tu):
        sig, digest = build(tu)
        dump_json(store(tu), dict(tu=tu, source_sha256=sha256_file(gate.tu_path(tu)), object_sha256=digest, signature=sig))
        return tu
    with ThreadPoolExecutor(jobs) as pool:
        done = list(pool.map(one, units()))
    dump_json(BASE/"index.json", dict(units=len(done), headers=header_digest()))
    print(f"snapshot of {len(done)} units in {BASE.relative_to(ROOT).as_posix()}")


def header_digest():
    h = hashlib.sha256()
    for p in sorted(SRC.rglob("*")):
        if p.is_file() and p.suffix.lower() in (".h", ".inc"):
            h.update(p.relative_to(SRC).as_posix().encode()+b"\0"+sha256_file(p).encode())
    return h.hexdigest()


def functions(sig):
    """{public: (segment name, start, end)} for code publics, split at the next public of the segment."""
    out = {}
    by = {}
    for n, i, o, l in sig["publics"]:
        by.setdefault(i, []).append((o, n))
    segs = {s["index"]: s for s in sig["segments"]}
    for i, rows in by.items():
        rows.sort()
        for k, (o, n) in enumerate(rows):
            out[n] = (i, o, rows[k+1][0] if k+1 < len(rows) else segs[i]["size"])
    return out


def renamed(sig, names):
    if not names:
        return sig
    text = json.dumps(sig)
    obj = json.loads(text)
    def f(n):
        return names.get(n, n)
    obj["publics"] = sorted([f(n), i, o, l] for n, i, o, l in obj["publics"])
    obj["externs"] = [f(e) for e in obj["externs"]]
    obj["fixups"] = sorted([s, o, f(t), d, r, k] for s, o, t, d, r, k in obj["fixups"])
    return obj


def differences(old, new):
    """Readable lines; empty when the object is kept."""
    out = []
    if [(s["name"], s["cls"], s["size"]) for s in old["segments"]] != [(s["name"], s["cls"], s["size"]) for s in new["segments"]]:
        a = {s["name"]: s["size"] for s in old["segments"]}
        b = {s["name"]: s["size"] for s in new["segments"]}
        out.append("segments: "+", ".join(f"{n} {a.get(n)} -> {b.get(n)}" for n in sorted(a.keys() | b.keys()) if a.get(n) != b.get(n)))
    fo, fn = functions(old), functions(new)
    so = {s["index"]: s for s in old["segments"]}
    sn = {s["index"]: s for s in new["segments"]}
    for name in sorted(fo.keys() | fn.keys(), key=lambda n: fo.get(n, fn.get(n))[:2]):
        if name not in fo or name not in fn:
            out.append(f"public {name}: {'added' if name in fn else 'removed'}")
            continue
        (i, a, b), (j, c, d) = fo[name], fn[name]
        x, y = bytes.fromhex(so[i]["data"])[a:b], bytes.fromhex(sn[j]["data"])[c:d]
        rx = sorted((o-a, t, dd, r, k) for s, o, t, dd, r, k in old["fixups"] if s == i and a <= o < b)
        ry = sorted((o-c, t, dd, r, k) for s, o, t, dd, r, k in new["fixups"] if s == j and c <= o < d)
        if x != y:
            first = next((k for k, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
            out.append(f"{name}: bytes differ, size {len(x)} -> {len(y)}, first at +{first:x}")
        elif rx != ry:
            only = [f for f in rx if f not in ry][:3]+[f for f in ry if f not in rx][:3]
            out.append(f"{name}: references differ, e.g. {only}")
        elif (so[i]["name"], a) != (sn[j]["name"], c):
            out.append(f"{name}: moved {so[i]['name']}+{a:x} -> {sn[j]['name']}+{c:x}")
    if not out:
        if old["segments"] != new["segments"]:
            names = [s["name"] for s, t in zip(old["segments"], new["segments"]) if s != t]
            out.append("data differs outside publics in "+", ".join(names))
        elif old["fixups"] != new["fixups"]:
            out.append("references differ outside publics")
        elif old["publics"] != new["publics"]:
            out.append("publics differ")
        elif old["externs"] != new["externs"]:
            a, b = old["externs"], new["externs"]
            out.append(f"externals differ: -{[e for e in a if e not in b][:6]} +{[e for e in b if e not in a][:6]}"
                       if set(a) != set(b) else "externals: same names, other order")
        elif old.get("comdefs") != new.get("comdefs"):
            out.append("communal definitions differ")
    return out


def check(tu, path=None, names=None):
    saved = load_json(store(tu))
    sig, digest = build(tu, path)
    if digest == saved["object_sha256"]:
        return []
    return differences(renamed(saved["signature"], names), sig)


_CTX = None


def gate_rows(tu, path=None):
    """{public: (status, closure, unproven dependencies)} of the unit's accepted functions, compared by the gate itself.

    Unlike the object comparison this resolves every reference to its address, so a reference written another way
    (`damp_loc.jumping` for a separately declared `damp_jumping`) counts as the same when it reaches the same place.
    """
    global _CTX
    state = symbols.ledger()
    if _CTX is None:
        _CTX = gate.context(state)
    entry = state["tus"][tu]
    data_map = {n: int(v, 16) for n, v in entry.get("data_map", {}).items()}
    if TREE is not None:
        mod, _ = tree_module(tu, path)
        rows = list(gate.GateComparison(mod, *_CTX, {}, tu, False, data_map, "data_version" not in entry).reports())
    else:
        rows, _ = gate.rebuild(Path(path) if path else gate.tu_path(tu), tu, entry["profile"], _CTX, {}, data_map=data_map,
                               legacy="data_version" not in entry)
    out = {}
    for r in rows:
        if r["name"] in entry["functions"]:
            deps = sorted({f"{d['source']}:{d['name']}" for d in r.get("dependencies", [])
                           if d["source"] in ("hypothesis", "object-bss")})
            out[r["name"]] = (r["status"], r.get("closure"), deps, "; ".join(r.get("problems") or [])[:200])
    for name in entry["functions"]:
        out.setdefault(name, ("MISSING", None, [], "no such public"))
    return out


def gate_check(tu, path=None):
    """Lines for functions that are not STRICT any more, and the changes of open dependencies against src/."""
    global TREE
    new = gate_rows(tu, path)
    tree, TREE = TREE, None
    try:
        old = gate_rows(tu) if path or tree is not None else None
    finally:
        TREE = tree
    lost, notes = [], []
    for name, (status, closure, deps, why) in sorted(new.items()):
        if status != "STRICT":
            lost.append(f"{name}: {status} {why}")
        elif old and old[name][0] == "STRICT":
            before, after = set(old[name][2]), set(deps)
            if before-after:
                notes.append(f"{name}: no longer depends on {sorted(before-after)}" + ("" if after else " -> closed"))
            if after-before:
                lost.append(f"{name}: new open dependency {sorted(after-before)}")
    return lost, notes


def changed():
    """Units whose text, or any header, differs from the snapshot."""
    index = load_json(BASE/"index.json")
    if index["headers"] != header_digest():
        return units()
    return [tu for tu in units() if load_json(store(tu))["source_sha256"] != sha256_file(gate.tu_path(tu))]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("snapshot", "check", "gate"))
    ap.add_argument("tus", nargs="*")
    ap.add_argument("--file", help="full copy to compile as the single TU given")
    ap.add_argument("--rename", action="append", default=[], help="old=new external (object spelling, e.g. _old=_new)")
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--tree", help="staging tree: DIR/inc (full header copy, 29-byte path) and DIR/src/<dir>/<file>.c")
    a = ap.parse_args()
    global TREE
    if a.tree:
        TREE = Path(a.tree).resolve()
        if a.command == "snapshot":
            ap.error("the snapshot is taken from src/")
    if a.command == "snapshot":
        snapshot(a.jobs)
        return 0
    if a.file and len(a.tus) != 1:
        ap.error("--file needs exactly one TU")
    if a.command == "gate":
        cc.install(cc.profile()["install"])
        bad = 0
        watcom = [tu for tu, e in symbols.ledger()["tus"].items() if tu.endswith(".c") and cc.profile(e["profile"])["tool"] == "wcc386"]
        for tu in a.tus or (watcom if TREE is not None else changed()):
            lost, notes = gate_check(tu, a.file)
            for line in notes:
                print("   ", line)
            for line in lost:
                print("LOST", line)
            bad += bool(lost)
            print(f"{tu}: {'every accepted function STRICT' if not lost else 'NOT kept'}")
        return int(bool(bad))
    names = dict(r.split("=", 1) for r in a.rename)
    watcom = [tu for tu, e in symbols.ledger()["tus"].items() if tu.endswith(".c") and cc.profile(e["profile"])["tool"] == "wcc386"]
    tus = a.tus or (watcom if TREE is not None else changed())
    cc.install(cc.profile()["install"])
    bad = 0

    def one(tu):
        try:
            return tu, check(tu, a.file, names)
        except Exception as e:                                 # a compile error is a difference too
            return tu, [f"does not build: {str(e).strip().splitlines()[-1][:300] if str(e).strip() else type(e).__name__}"]
    with ThreadPoolExecutor(1 if a.file else a.jobs) as pool:
        for tu, lines in pool.map(one, tus):
            if lines:
                bad += 1
                print(f"CHANGED {tu}")
                for line in lines[:40]:
                    print("   ", line)
                if len(lines) > 40:
                    print(f"    ... {len(lines)-40} more")
    print(f"{len(tus)-bad} of {len(tus)} units kept" if tus else "nothing changed")
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
