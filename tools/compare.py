"""Prove complete OMF function extents at independent AUTO boundaries."""
import argparse
from common import load_json,sha256_bytes
import parked
from pathlib import Path
from collections import defaultdict
import struct

import funcmap
import omf
import object_data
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
    def __init__(self, mod, img, funcs, db, at, tu="", find=False, data_map=None, legacy=False):
        self.m, self.img, self.funcs, self.db = mod, img, funcs, db
        self.obligations = {}
        self.legacy = legacy
        self.data_errors = {}
        # Some pilot manifests use undecorated register-call function names.
        names = {n for n,i,o,l in mod.publics if i and code(mod.segments[i])}
        exact = {}
        for n,v in at.items():
            symbols.bind(exact,n if n in names else n+"_",v)
        at = exact
        self.sites = img.reloc_sites()
        self.fx = defaultdict(list)
        self.publics, self.placed = {}, {}
        self.data_bases, self.proving = {}, set()
        self.extents = []
        self.prefixes = {}
        self.invalid = {}
        self.dependencies = []
        self.search_hits = {}
        self.data_sources = {}
        self.split_after = {}
        self.table_errors = {}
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
                    self.data_sources.setdefault(si,[]).append(name)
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
                    hits = self.search(si, lo, hi)
                    self.search_hits[name] = hits
                    va = hits[0] if len(hits)==1 else None
                if va is not None and va in self.placed.values():
                    raise ValueError("two functions placed at one VA")
                self.placed[name] = va
                self.extents.append((name, si, lo, hi))
        self.partition()
        if not legacy:
            if data_map is None:
                data_map = getattr(db,"data_maps",{}).get(tu,{})
            object_data.infer(self,data_map)
        extra = at.keys() - self.placed.keys()
        if extra:
            raise ValueError(f"--at needs exact OMF code publics, unknown {sorted(extra)}")

    def partition(self):
        """Partition by the inventory and OMF topology. Prove targets separately."""
        by_start = {v-f["leading_table"]:v for v,f in self.funcs.items() if f.get("leading_table")}
        for j,(name,si,lo,hi) in enumerate(self.extents):
            va = self.placed[name]
            if va is None and j and self.extents[j-1][1]==si:
                # The previous public can prove its own end even if the table
                # reader has no binding. This grants no placement to the reader.
                prev,_,begin,_ = self.extents[j-1]
                before = self.funcs.get(self.placed[prev])
                if before:
                    reader = by_start.get(int(before["end"],16))
                    if reader and begin+before["size"]==lo-self.funcs[reader]["leading_table"]:
                        va = reader
            entry = self.funcs.get(va,{})
            table = entry.get("leading_table",0)
            size = table or entry.get("leading_aggregate",0)
            first = j==0 or self.extents[j-1][1]!=si
            if not size:
                if first and lo:
                    self.invalid[name] = "unowned CODE prefix"
                continue
            start = lo-size
            if start<0 or (first and start!=0) or (not first and start<=self.extents[j-1][2]):
                self.invalid[name] = "missing or ambiguous CODE prefix"
                continue
            self.prefixes[si,lo] = (name,start,va-size,table)
            if table:
                original = self.placed[name]
                self.placed[name] = va
                try:
                    errors = self.switch_errors(si,lo,va,va-size,va,hi)
                finally:
                    self.placed[name] = original
                if errors is None:
                    self.invalid[name] = "invalid switch topology"
                    del self.prefixes[si,lo]
                    continue
                if errors:
                    self.table_errors[name] = errors
            if not first:
                prev,_,begin,_ = self.extents[j-1]
                before = self.funcs.get(self.placed[prev])
                if before and int(before["end"],16)!=va-size:
                    self.invalid[name] = "nonadjacent prefix"
                    continue
                self.extents[j-1] = (prev,si,begin,start)
                self.split_after[prev] = (name,va)

    def switch_errors(self,si,lo,va,a,b,hi):
        errors = []
        seg = self.m.segments[si]
        fields = {f.off:f for f in self.fx[si]}
        for site in range(a,b,4):
            i = lo+site-va
            f = fields.get(i)
            if (not f or f.self_rel or f.loc not in (9,13) or f.target[0]&3 or f.target[1]!=si
                    or site not in self.sites or i<0 or i+4>hi):
                return None
            off = (struct.unpack_from("<I",seg.data,i)[0]+(0 if f.target[0]&4 else f.disp)) & MASK
            if not lo<=off<hi:
                return None
            if va+off-lo!=self.img.u32_va(site):
                errors.append(dict(site=site,expected=self.img.u32_va(site),actual=va+off-lo))
        # Uncovered bytes, extra fields, unsupported frames and split fixups
        # disqualify even the structural boundary between adjacent publics.
        proof = self.evaluate(si,lo+a-va,lo+b-va,a,public=lo)
        if proof["missing"] or not proof["fields_valid"]:
            return None
        return errors

    def place_data(self, si, base):
        if self.data_bases.setdefault(si, base) != base:
            raise ValueError("inconsistent data placement")

    def binding(self, name):
        if name in self.publics and self.publics[name][2]:
            return self.db.get(f"{self.tu}::{name}")
        if name.startswith("__imp_"):
            return symbols.import_va(self.img, name)
        return self.db.get(symbols.scoped(self.tu,name), self.db.get(name))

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
        return hits

    def data_proven(self, si):
        """Conservative whole-segment proof, including references through extern names."""
        base = self.data_bases.get(si)
        seg = self.m.segments[si]
        if base is None or not seg.size or si in self.proving:
            return False
        if not object_data.inside(self.img,seg,base):
            return False
        if si not in self.obligations:
            if not self.legacy or not self.data_sources.get(si):
                return False
            self.obligations[si] = dict(va=f"{base:08x}",size=seg.size,
                                        section=".bss" if seg.name=="_BSS" else "DGROUP",sites=[])
        sec = self.img.section_at_rva(base-self.img.image_base)
        if seg.cls.upper() == "BSS":
            return (not any(seg.covered) and not self.fx[si]
                    and not any(self.img.read_va(base, seg.size))
                    and not any(base-3 <= v < base+seg.size for v in self.sites))
        if sec.name != "DGROUP" or base+seg.size > self.img.image_base+sec.rva+sec.filesize:
            return False
        self.proving.add(si)
        try:
            proof = self.evaluate(si,0,seg.size,base)
            if proof["status"]!="STRICT":
                self.data_errors[seg.name] = "whole segment proof failed"
                return False
            self.obligations[si]["sha256"] = sha256_bytes(proof["got"])
            return True
        finally:
            self.proving.remove(si)

    def depend(self,name,va,source=None):
        local = symbols.scoped(self.tu,name)
        key = local if local in self.db else name
        status = getattr(self.db,"status",{}).get(key)
        if source=="placement" and status=="hypothesis":
            source = status
        source = source or status or ("import" if name.startswith("__imp_") else "binding")
        self.dependencies.append(dict(name=name,va=va,source=source))

    def resolve(self, f, add, origin):
        method, d = f.target
        off = (add + (0 if method & 4 else f.disp)) & MASK
        if method & 3 == 2:
            name = self.m.externs[d]
            if name not in self.publics:
                va = self.binding(name)
                if va is not None:
                    self.depend(name,va)
                    key = symbols.scoped(self.tu,name)
                    kind = getattr(self.db,"kinds",{}).get(key if key in self.db else name)
                    if kind=="data" and getattr(self.db,"status",{}).get(key if key in self.db else name)=="hypothesis":
                        symbols.check_target(self.img,self.funcs,"data",(va+off)&MASK)
                    if (kind=="func" and off) or (kind=="data" and f.self_rel):
                        raise ValueError(f"incompatible target/addend {name}")
                return None if va is None else (va+off) & MASK
            d, start, _ = self.publics[name]
            off = (off+start) & MASK
        elif method & 3 != 0:
            return None
        seg = self.m.segments[d]
        if not code(seg):
            if off < seg.size and self.data_proven(d):
                self.depend("segment:"+seg.name,self.data_bases[d],
                            "object-bss" if seg.name=="_BSS" else "object-data")
                return self.data_bases[d]+off
            return None
        for (si,lo),(name,start,base,table) in self.prefixes.items():
            if si==d and start<=off<lo and name not in self.invalid:
                if (si,lo)!=origin:
                    if table or si in self.proving:
                        return None
                    self.proving.add(si)
                    try:
                        if self.evaluate(si,start,lo,base,public=lo)["status"]!="STRICT":
                            return None
                    finally:
                        self.proving.remove(si)
                    self.depend(name,base+lo-start,"placement")
                return base+off-start
        for name, si, lo, hi in self.extents:
            if si == d and lo <= off < hi:
                va = self.placed[name]
                if (si,lo)!=origin and off!=lo:
                    # An interior code address is private. A different public
                    # may use a proven data block in the same CODE segment.
                    entry = self.funcs.get(va,{})
                    if si in self.proving or hi-lo!=entry.get("size"):
                        return None
                    for a,b in entry.get("embedded_data",[]):
                        if a<=va+off-lo<b and (a,b) not in entry.get("switch_ranges",[]):
                            self.proving.add(si)
                            try:
                                block = self.evaluate(si,lo+a-va,lo+b-va,a,public=lo)
                            finally:
                                self.proving.remove(si)
                            if block["status"]=="STRICT":
                                self.depend(name,va,"placement")
                                return va+off-lo
                    return None
                if va in self.funcs:
                    if (si,lo)!=origin:
                        self.depend(name,va,"placement")
                    return va + off-lo
        return None

    def evaluate(self, si, lo, hi, va, public=None):
        seg = self.m.segments[si]
        got = bytearray(seg.data[lo:hi])
        want = self.img.read_va(va, hi-lo)
        missing, problems, resolved, unbound = [], [], [], []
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
            add = struct.unpack_from("<I",got,i)[0]
            target = self.resolve(f, add, (si,lo if public is None else public))
            label = self.m.target_name(f)
            if target is None:
                missing.append(f"{site:08x} {label}")
                if f.target[0]&3==2 and label not in self.publics and not label.startswith("__imp_"):
                    plus = (add+(0 if f.target[0]&4 else f.disp)) & MASK
                    dest = (self.img.u32_va(site)+(site+4 if f.self_rel else 0)) & MASK
                    unbound.append(dict(name=label,site=site,va=(dest-plus)&MASK,
                                        target=dest,relative=f.self_rel,addend=plus))
                unknown.update(field)
                continue
            value = (target - (site+4 if f.self_rel else 0)) & MASK
            struct.pack_into("<I",got,i,value)
            resolved.append((site,label,target))
        have = {v for v in self.sites if va-3 <= v < va+hi-lo}
        if have != absolute:
            problems.append(f"HIGHLOW mismatch at {sorted(hex(x) for x in absolute ^ have)}")
        fields_valid = not problems
        mismatch = next((i for i,(a,b) in enumerate(zip(want,got)) if a != b and i not in unknown),None)
        if mismatch is not None:
            problems.append(f"byte mismatch at +{mismatch:x}")
        status = "DIFF" if problems else "RELOC_NORMALIZED" if missing else "STRICT"
        return dict(status=status, missing=missing, problems=problems, resolved=resolved, got=bytes(got), want=want,
                    unbound=unbound, unknown=sorted(unknown),fields=sorted(fields),fields_valid=fields_valid)

    def reports(self):
        for name, si, lo, hi in self.extents:
            va = self.placed[name]
            row = dict(name=name, va=va, size=hi-lo, local=self.publics[name][2],
                       status="DIFF", problems=[], missing=[], resolved=[])
            self.dependencies = []
            if name in self.split_after:
                reader,anchor = self.split_after[name]
                self.depend(reader,anchor,"inventory-table" if self.placed[reader] is None else "placement")
            entry = self.funcs.get(va)
            if name in self.search_hits:
                row["search_hits"] = self.search_hits[name]
            row["offset"] = lo
            if (entry or {}).get("embedded_data"):
                row["embedded_data"] = entry["embedded_data"]
            if not entry:
                row["problems"].append("unplaced or not an inventory start")
            else:
                if hi-lo != entry["size"]:
                    row["problems"].append(f"extent {hi-lo} != {entry['size']}")
                if not entry["eligible"]:
                    row["held"] = True
                    if entry.get("held_evidence"):
                        row["held-boundary"] = entry["held_evidence"]
                    else:
                        row["problems"].append("boundary needs review")
                if name in self.invalid:
                    row["problems"].append(self.invalid[name])
                if (si,lo) in self.prefixes:
                    _,start,base,table = self.prefixes[si,lo]
                    row["leading_table" if table else "leading_aggregate"] = lo-start
                    row["owned_data"] = [base,va]
                else:
                    start,base = lo,va
                if name in self.table_errors:
                    row["table_errors"] = self.table_errors[name]
                    row["problems"].append("wrong switch targets")
                for a,b in entry.get("switch_ranges",[]):
                    if self.switch_errors(si,lo,va,a,b,hi)!=[]:
                        row["problems"].append("invalid embedded switch")
                row["diff_base"] = base
                if hi-lo==entry["size"]:
                    proof = self.evaluate(si,start,hi,base,public=lo)
                    proof["problems"] = row["problems"]+proof["problems"]
                    row.update(proof)
                    if row["problems"]:
                        row["status"]="DIFF"
                else:
                    row.update(want=self.img.read_va(base,entry["size"]+lo-start),
                               got=bytes(self.m.segments[si].data[start:hi]),raw=True,
                               fields=[k-start for f in self.fx[si] if start<=f.off<hi
                                       for k in range(f.off,f.off+f.size())])
            row["dependencies"] = list({(d["source"],d["name"],d["va"]):d for d in self.dependencies}.values())
            row["data"] = {self.m.segments[d].name:record for d,record in self.obligations.items()
                           if any(dep["name"]=="segment:"+self.m.segments[d].name for dep in self.dependencies)}
            if self.data_errors:
                row["data_errors"] = dict(self.data_errors)
            row["provisional_placements"] = [d["name"] for d in row["dependencies"]
                                             if d["source"]=="placement" and not self.binding(d["name"])]
            if row["status"]=="STRICT":
                row["closure"] = "pending-binding" if any(d["source"] in ("hypothesis","object-bss") for d in self.dependencies) else "closed"
            yield row


def compare_object(path, at, tu="", find=False):
    img = pe.load()
    funcs = funcmap.inventory(img)
    db = symbols.bindings(img, funcs)
    return list(Comparison(object_module(path), img, funcs, db, at, tu, find).reports())


def receipt(rows):
    records = []
    for r in rows:
        rec = {k:sha256_bytes(v) if isinstance(v,bytes) else v for k,v in r.items()}
        if r["status"]!="STRICT":
            rec["residue"],rec["stack_changes"] = parked.diagnose(r)
        records.append(rec)
    return records


def placements(values, path=None, tu=""):
    at = {}
    if path:
        block = load_json(path)
        if isinstance(block,dict) and any(isinstance(v,(list,dict)) for v in block.values()):
            keys = [k for k in (tu,Path(tu).name,Path(tu).stem) if k and k in block]
            if len(set(keys))!=1:
                raise ValueError(f"missing or ambiguous manifest TU {tu}")
            block = block[keys[0]]
        if isinstance(block,dict):
            for name,va in block.items():
                symbols.bind(at,name,int(va,16) if isinstance(va,str) else va)
        else:
            values = list(values)+block
    for arg in values:
        name, va = arg.split("=")
        symbols.bind(at, name, int(va,16))
    return at


def options(parser):
    parser.add_argument("--at", action="append", default=[], metavar="PUBLIC=HEXVA")
    parser.add_argument("--tu", default="", help="src/dir/name.c for scoped symbols")
    parser.add_argument("--find", action="store_true", help="unique equal-sized masked search")
    parser.add_argument("--diff", action="store_true")
    parser.add_argument("--placements",type=Path)
    parser.add_argument("--hide-unresolved",action="store_true")
    parser.add_argument("--stack-summary",action="store_true")


def display(rows, diff=False, hide=False, stack=False):
    for r in rows:
        loc = f"{r['va']:08x}" if r["va"] is not None else "????????"
        print(loc, r["status"], r["name"], r["size"], "B", *r["problems"])
        if r.get("provisional_placements"):
            print("  provisional placements",*r["provisional_placements"])
        for d in r["dependencies"]:
            print("  depends",d["source"],d["name"],"%08x"%d["va"])
        if r.get("search_hits") is not None:
            print("  search hits",len(r["search_hits"]),*[f"{v:08x}" for v in r["search_hits"]])
        if r.get("held-boundary"):
            print("  held-boundary",r["held-boundary"])
        for m in r["missing"]:
            print("  unresolved", m)
        for site, label, target in r["resolved"]:
            print(f"  {site:08x} {label} -> {target:08x}")
        if diff and r["status"] != "STRICT" and "want" in r:
            if stack:
                kind,changes = parked.diagnose(r)
                if kind=="STACK-SLOTS":
                    print("  stack displacements only",len(changes),"sites",
                          sorted({(x["expected"],x["actual"]) for x in changes}))
                    continue
            show.diff(r["want"], parked.masked(r) if hide else r["got"], r.get("diff_base",r["va"]),
                      "masked diagnostic" if hide else "raw object" if r.get("raw") else "resolved fields")
    return 0 if rows and all(r["status"] == "STRICT" for r in rows) else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("obj",type=Path)
    options(parser)
    args = parser.parse_args()
    raise SystemExit(display(compare_object(args.obj,placements(args.at,args.placements,args.tu),args.tu,args.find),args.diff,args.hide_unresolved,args.stack_summary))
