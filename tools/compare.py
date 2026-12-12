"""Prove complete OMF function extents at independent AUTO boundaries."""
import argparse
from collections import defaultdict
import struct

import funcmap
import omf
import pe
import show
import symbols

MASK = 0xffffffff


def code(seg):
    return seg.cls.upper() == "CODE"


def object_module(path):
    data = path.read_bytes()
    mod, end = omf.parse_module(data)
    if end != len(data) or mod.unsupported or not mod.name:
        raise ValueError(f"expected one supported OMF object, unsupported={mod.unsupported}")
    return mod


class Comparison:
    def __init__(self, mod, img, funcs, db, at, tu="", find=False):
        self.m, self.img, self.funcs, self.db = mod, img, funcs, db
        self.sites = img.reloc_sites()
        self.fx = defaultdict(list)
        self.publics, self.placed = {}, {}
        self.data_bases, self.proving = {}, set()
        self.extents = []
        self.tu = tu
        if mod.unsupported:
            raise ValueError("unsupported OMF records")
        for f in mod.fixups:
            if (not f.seg or not f.size() or f.off < 0 or f.off+f.size() > mod.segments[f.seg].size
                    or f.target[1] == 0):
                raise ValueError("invalid fixup")
            self.fx[f.seg].append(f)

        by_seg = defaultdict(dict)
        for name, si, off, local in mod.publics:
            if not si or name in self.publics or off >= mod.segments[si].size:
                raise ValueError(f"unsupported or duplicate public {name}")
            self.publics[name] = (si, off, local)
            seg = mod.segments[si]
            if code(seg):
                if off in by_seg[si]:
                    raise ValueError("ambiguous public aliases")
                by_seg[si][off] = name
            else:
                va = self.binding(name)
                if va is not None:
                    self.place_data(si, va-off)
        for si, seg in enumerate(mod.segments):
            if seg and not code(seg) and tu:
                va = db.get(f"{tu}::segment:{seg.name}")
                if va is not None:
                    self.place_data(si, va)
        for si, entries in by_seg.items():
            offsets = sorted(entries)
            seg = mod.segments[si]
            for lo, hi in zip(offsets, offsets[1:]+[seg.size]):
                name = entries[lo]
                va = self.binding(name)
                if name in at:
                    if va is not None and va != at[name]:
                        raise ValueError(f"{name} conflicts with its existing VA")
                    va = at[name]
                if va is None and find:
                    va = self.search(si, lo, hi)
                if va is not None and va in self.placed.values():
                    raise ValueError("two functions placed at one VA")
                self.placed[name] = va
                self.extents.append((name, si, lo, hi))
        extra = at.keys() - self.placed.keys()
        if extra:
            raise ValueError(f"--at needs exact OMF code publics, unknown {sorted(extra)}")

    def place_data(self, si, base):
        if self.data_bases.setdefault(si, base) != base:
            raise ValueError("inconsistent data placement")

    def binding(self, name):
        if name in self.publics and self.publics[name][2]:
            return self.db.get(f"{self.tu}::{name}")
        if name.startswith("__imp_"):
            return symbols.import_va(self.img, name)
        return self.db.get(name)

    def search(self, si, lo, hi):
        data = self.m.segments[si].data[lo:hi]
        fields = {k-lo for f in self.fx[si] for k in range(f.off, f.off+f.size())}
        hits = []
        for va, entry in self.funcs.items():
            if entry["size"] != hi-lo:
                continue
            want = self.img.read_va(va, hi-lo)
            if all(i in fields or x == want[i] for i,x in enumerate(data)):
                hits.append(va)
        return hits[0] if len(hits) == 1 else None

    def data_proven(self, si):
        """Conservative whole-segment proof, including references through extern names."""
        base = self.data_bases.get(si)
        seg = self.m.segments[si]
        if base is None or not seg.size or si in self.proving:
            return False
        sec = self.img.section_at_rva(base-self.img.image_base)
        if not sec or sec.name not in ("DGROUP", ".bss") or base+seg.size > self.img.image_base+sec.rva+sec.extent:
            return False
        if seg.cls.upper() == "BSS":
            return (not any(seg.covered) and not self.fx[si]
                    and not any(self.img.read_va(base, seg.size))
                    and not any(base-3 <= v < base+seg.size for v in self.sites))
        if sec.name != "DGROUP" or base+seg.size > self.img.image_base+sec.rva+sec.filesize:
            return False
        self.proving.add(si)
        try:
            return self.evaluate(si, 0, seg.size, base)["status"] == "STRICT"
        finally:
            self.proving.remove(si)

    def resolve(self, f, add, origin):
        method, d = f.target
        off = (add + (0 if method & 4 else f.disp)) & MASK
        if method & 3 == 2:
            name = self.m.externs[d]
            if name not in self.publics:
                va = self.binding(name)
                return None if va is None else (va+off) & MASK
            d, start, _ = self.publics[name]
            off = (off+start) & MASK
        elif method & 3 != 0:
            return None
        seg = self.m.segments[d]
        if not code(seg):
            if off < seg.size and self.data_proven(d):
                return self.data_bases[d]+off
            return None
        for name, si, lo, hi in self.extents:
            if si == d and (si, lo) == origin and off < lo:
                va = self.placed[name]
                prefix = self.funcs.get(va, {}).get("leading_table", 0)
                if lo == prefix:
                    return va + off-lo
            if si == d and lo <= off < hi:
                # Interior pointers are only established within this extent.
                if (si, lo) != origin and off != lo:
                    return None
                va = self.placed[name]
                if va in self.funcs:
                    return va + off-lo
        return None

    def evaluate(self, si, lo, hi, va, public=None):
        seg = self.m.segments[si]
        got = bytearray(seg.data[lo:hi])
        want = self.img.read_va(va, hi-lo)
        missing, problems, resolved = [], [], []
        unknown, absolute, fields = set(), set(), set()
        if (not seg.use32 or len(seg.data) != seg.size or len(seg.covered) != seg.size
                or len(got) != hi-lo or not all(seg.covered[lo:hi])):
            problems.append("uncovered or non-32-bit segment")
        for f in self.fx[si]:
            if f.off >= hi or f.off+f.size() <= lo:
                continue
            i = f.off-lo
            field = set(range(i,i+4))
            if (i < 0 or i+4 > hi-lo or f.loc not in (9,13) or fields & field
                    or not f.frame or f.frame[0] != 1 or self.m.groups[f.frame[1]][0] != "FLAT"):
                problems.append(f"unsupported, overlapping or split FIXUPP at {f.off:x}")
                continue
            fields.update(field)
            site = va+i
            if not f.self_rel:
                absolute.add(site)
            target = self.resolve(f, struct.unpack_from("<I",got,i)[0], (si,lo if public is None else public))
            label = self.m.target_name(f)
            if target is None:
                missing.append(f"{site:08x} {label}")
                unknown.update(field)
                continue
            value = (target - (site+4 if f.self_rel else 0)) & MASK
            struct.pack_into("<I",got,i,value)
            resolved.append((site,label,target))
        have = {v for v in self.sites if va-3 <= v < va+hi-lo}
        if have != absolute:
            problems.append(f"HIGHLOW mismatch at {sorted(hex(x) for x in absolute ^ have)}")
        mismatch = next((i for i,(a,b) in enumerate(zip(want,got)) if a != b and i not in unknown),None)
        if mismatch is not None:
            problems.append(f"byte mismatch at +{mismatch:x}")
        status = "DIFF" if problems else "RELOC_NORMALIZED" if missing else "STRICT"
        return dict(status=status, missing=missing, problems=problems, resolved=resolved, got=bytes(got), want=want)

    def reports(self):
        for name, si, lo, hi in self.extents:
            va = self.placed[name]
            row = dict(name=name, va=va, size=hi-lo, local=self.publics[name][2],
                       status="DIFF", problems=[], missing=[], resolved=[])
            entry = self.funcs.get(va)
            if not entry:
                row["problems"].append("unplaced or not an inventory start")
            else:
                if hi-lo != entry["size"]:
                    row["problems"].append(f"extent {hi-lo} != {entry['size']}")
                if not entry["eligible"]:
                    row["problems"].append("boundary needs review")
                prefix = entry.get("leading_table",0)
                if prefix:
                    # Only handle an entire leading CODE prefix of the first public.
                    # Never trim the preceding public or infer the table from it.
                    if lo != prefix or any(s == si and o < lo for _,s,o,_ in self.extents):
                        row["problems"].append("missing or ambiguous leading switch table")
                    row["leading_table"] = prefix
                if not row["problems"]:
                    row.update(self.evaluate(si,lo-prefix,hi,va-prefix,public=lo))
                    row["diff_base"] = va-prefix
                else:
                    row.update(want=self.img.read_va(va,entry["size"]), got=bytes(self.m.segments[si].data[lo:hi]))
            yield row


def compare_object(path, at, tu="", find=False):
    img = pe.load()
    funcs = funcmap.inventory(img)
    db = symbols.bindings(img, funcs)
    return list(Comparison(object_module(path), img, funcs, db, at, tu, find).reports())


def placements(values):
    at = {}
    for arg in values:
        name, va = arg.split("=")
        symbols.bind(at, name, int(va,16))
    return at


def options(parser):
    parser.add_argument("--at", action="append", default=[], metavar="PUBLIC=HEXVA")
    parser.add_argument("--tu", default="", help="src/dir/name.c for scoped symbols")
    parser.add_argument("--find", action="store_true", help="unique equal-sized masked search")
    parser.add_argument("--diff", action="store_true")


def display(rows, diff=False):
    for r in rows:
        loc = f"{r['va']:08x}" if r["va"] is not None else "????????"
        print(loc, r["status"], r["name"], r["size"], "B", *r["problems"])
        for m in r["missing"]:
            print("  unresolved", m)
        for site, label, target in r["resolved"]:
            print(f"  {site:08x} {label} -> {target:08x}")
        if diff and r["status"] != "STRICT" and "want" in r:
            show.diff(r["want"], r["got"], r.get("diff_base",r["va"]))
    return 0 if rows and all(r["status"] == "STRICT" for r in rows) else 1


if __name__ == "__main__":
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("obj",type=Path)
    options(parser)
    args = parser.parse_args()
    raise SystemExit(display(compare_object(args.obj,placements(args.at),args.tu,args.find),args.diff))
