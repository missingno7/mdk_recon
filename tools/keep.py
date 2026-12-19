"""Does an edited source still compile to the same object? The hard constraint of every post-match cleanup.

  python tools/keep.py snapshot                      compile every accepted unit of the working tree into build/keep/base
  python tools/keep.py check [TU ...]                compare the working tree's units with the snapshot (default: all changed)
  python tools/keep.py check TU --file COPY.c        compare a full copy outside src/ (a worker's candidate) with the snapshot
  python tools/keep.py check TU --rename old=new ... the listed external names may change, nothing else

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
    segs = []
    for i, s in enumerate(mod.segments):
        if s is None:
            continue
        segs.append(dict(index=i, name=s.name, cls=getattr(s, "cls", ""), size=s.size, data=bytes(s.data).hex()))
    fixes = sorted((f.seg, f.off, _target(mod, f), f.disp or 0, bool(f.self_rel), _kind(f)) for f in mod.fixups)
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


def build(tu, path=None):
    """(signature, object sha256) of one unit, compiled the way the gate compiles it."""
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
    return differences(renamed(saved["signature"], names), sig) if True else []


def changed():
    """Units whose text, or any header, differs from the snapshot."""
    index = load_json(BASE/"index.json")
    if index["headers"] != header_digest():
        return units()
    return [tu for tu in units() if load_json(store(tu))["source_sha256"] != sha256_file(gate.tu_path(tu))]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("snapshot", "check"))
    ap.add_argument("tus", nargs="*")
    ap.add_argument("--file", help="full copy to compile as the single TU given")
    ap.add_argument("--rename", action="append", default=[], help="old=new external (object spelling, e.g. _old=_new)")
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    if a.command == "snapshot":
        snapshot(a.jobs)
        return 0
    if a.file and len(a.tus) != 1:
        ap.error("--file needs exactly one TU")
    names = dict(r.split("=", 1) for r in a.rename)
    tus = a.tus or changed()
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
