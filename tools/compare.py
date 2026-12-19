"""Prove complete OMF or COFF function extents at independent AUTO boundaries."""
import argparse
from bisect import bisect_left
from common import load_json,sha256_bytes
import parked
from pathlib import Path
from collections import defaultdict
import struct

import funcmap
import coff
import omf
import object_data
import oracle_patches
import pe
import show
import symbols

MASK = 0xffffffff


def code(seg):
    return seg.cls.upper() == "CODE"


def object_module(path):
    data = path.read_bytes()
    if data.startswith(coff.I386):
        return coff.parse(data)
    mod, end = omf.parse_module(data)
    if end != len(data) or mod.unsupported or not mod.name:
        raise ValueError(f"expected one supported OMF object, unsupported={mod.unsupported}")
    return mod


class Comparison:
    def __init__(self, mod, img, funcs, db, at, tu="", find=False, data_map=None, legacy=False, claims=None):
        self.m, self.img, self.funcs, self.db = mod, img, funcs, db
        self.obligations = {}
        self.legacy = legacy
        self.data_errors = {}
        # Some pilot manifests use undecorated register-call function names.
        names = {n for n,i,o,l in mod.publics if i and code(mod.segments[i])}
        exact = {}
        for n,v in at.items():
            decorated = "_"+n if mod.dialect=="coff" else n+"_"
            symbols.bind(exact,n if n in names else decorated,v)
        at = exact
        self.claims = set(at if claims is None else claims)
        self.claims.update(getattr(db,"claims",{}).get(tu,()))
        self.excluded = {}
        self.self_edges = {}
        self.indexed = {}
        self.sites = img.reloc_sites()
        self.ordered_sites = sorted(self.sites)
        self.patches = oracle_patches.reviewed(img)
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
            if name=="_set_file_pointer_thunk" and tu=="src/asm/mve_decode.asm":
                # Exclusive end, never an instruction or callable definition.
                # Check both existing bindings and the reader independently.
                start = "_movie_decode_dpcm_mono"
                if (img.name!="mdkd3d" or mod.dialect!="intel" or si!=1 or local
                        or mod.segments[si].name!="_TEXT" or mod.segments[si].cls!="CODE"
                        or off!=mod.segments[si].size or off!=0x6510
                        or sum(n==name for n,*_ in mod.publics)!=1
                        or (start,si,0,False) not in mod.publics
                        or db.get(start)!=0x487c2c or db.get(name)!=0x487c2c+off
                        or 0x486104 not in self.sites or img.u32_va(0x486104)!=db[name]
                        or name in at or name in self.claims or name in mod.externs):
                    raise ValueError("unproven decoder endpoint")
                continue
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
            fmt = "COFF" if mod.dialect=="coff" else "OMF"
            raise ValueError(f"--at needs exact {fmt} code publics, unknown {sorted(extra)}")

    def partition(self):
        """Partition by the inventory and object topology. Prove targets separately."""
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
                if "scaled_dispatch" in entry:
                    pos = lo+entry["scaled_dispatch"]-va
                    fields = [f for f in self.fx[si] if f.off==pos]
                    prev = self.extents[j-1]
                    if (first or original!=va or self.placed[prev[0]]!=0x432d40
                            or start-prev[2]!=self.funcs[0x432d40]["size"]
                            or len(fields)!=1 or fields[0].target!=(4,si)
                            or fields[0].loc!=9 or fields[0].self_rel or pos+4>hi
                            or struct.unpack_from("<I",self.m.segments[si].data,pos)[0]!=start):
                        self.invalid[name] = "invalid pre-scaled dispatch"
                        del self.prefixes[si,lo]
                        continue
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
                                        section=".bss" if object_data.bss(seg) else "DGROUP",sites=[])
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
            if self.obligations[si].keys() & {"excluded","pointer_checks"}:
                pool = self.img.section_bytes("DGROUP")
                if pool.find(proof["got"]) != pool.rfind(proof["got"]):
                    self.data_errors[seg.name] = "ambiguous initialized contribution"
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
            indexed = self.indexed.get((f.seg,f.off))
            if indexed and indexed==(d,off-2**32):
                off = indexed[1]
            if (d==f.seg and d in self.proving and off<seg.size and
                    self.self_edges.get(d,{}).get(f.off)==off):
                return self.data_bases[d]+off
            if off < seg.size and self.data_proven(d):
                self.depend("segment:"+seg.name,self.data_bases[d],
                            "object-bss" if object_data.bss(seg) else "object-data")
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
            # DX3 formats are COFF data in AUTO. No catalog or runtime binding.
            if (target is None and self.tu == "src/share/wininput.c"
                    and self.img.name == "mdkd3d" and self.m.dialect == "intel"
                    and va == 0x46ea04 and hi-lo == 484 and public == lo
                    and self.publics.get("init_direct_input_") == (si, lo, False)
                    and self.placed.get("init_direct_input_") == va
                    and (site, label) in ((0x46eb28, "_c_dfDIMouse"),
                                          (0x46eb62, "_c_dfDIKeyboard"))
                    and label not in self.publics and f.target[0] == 6
                    and f.loc == 9 and not f.self_rel and add == f.disp == 0):
                import dx3sdk
                target = dx3sdk.verify(self.img, self.funcs, label)
                self.depend(label, target, "dx3-format")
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
        start = bisect_left(self.ordered_sites,va-3)
        stop = bisect_left(self.ordered_sites,va+hi-lo)
        have = set(self.ordered_sites[start:stop])
        if have != absolute:
            problems.append(f"HIGHLOW mismatch at {sorted(hex(x) for x in absolute ^ have)}")
        fields_valid = not problems
        mismatch = next((i for i,(a,b) in enumerate(zip(want,got)) if a != b and i not in unknown),None)
        if mismatch is not None:
            problems.append(f"byte mismatch at +{mismatch:x}")
        status = "DIFF" if problems else "RELOC_NORMALIZED" if missing else "STRICT"
        return dict(status=status, missing=missing, problems=problems, resolved=resolved, got=bytes(got), want=want,
                    unbound=unbound, unknown=sorted(unknown),fields=sorted(fields),fields_valid=fields_valid)

    def shared_tail(self, prior, si, lo, va):
        if not prior or va!=0x4153ec or self.img.name!="mdkd3d":
            return False
        return (prior["va"]==0x415368 and prior["status"]=="STRICT"
                and prior["name"] in self.claims
                and self.publics[prior["name"]][0]==si and prior["offset"]+132==lo
                and self.funcs[va].get("range_conflicts")==["004153d2"]
                and all(p in self.sites and self.img.u32_va(p)==addr
                        for p,addr in [(0x490d94,prior["va"]),(0x490d90,va)])
                and all(self.img.read_va(v,7).hex()=="5589e553515657" for v in (prior["va"],va))
                and self.img.read_va(0x415417,2).hex()=="74b9"
                and self.img.read_va(0x4153d2,9).hex()=="8d65f05f5e595b5dc3")

    def endlev_tail(self, owner, si, lo):
        # D18 extension for one nonadjacent owner. The three JEs are
        # segment-relative instruction bytes, not OMF target fixups.
        start, reader, tail = 0x40af9c, 0x40b438, 0x40b18d
        data = self.m.segments[si].data
        return (self.img.name=="mdkd3d" and self.tu=="src/main/endlev.c"
                and owner is not None and owner["va"]==start
                and owner["status"]=="STRICT" and owner["name"] in self.claims
                and self.publics[owner["name"]][0]==si and owner["size"]==668
                and lo-owner["offset"]==reader-start
                and self.funcs[reader].get("range_conflicts")==["0040b18d"]
                and self.funcs[reader]["end"]=="0040b4e8" and 0x40b4e8 in self.funcs
                and self.funcs[reader]["callers"]==["0040c64b"]
                and self.img.read_va(0x40c64b,5).hex()=="e8e8edffff"
                and 0x40af8c in self.sites and self.img.u32_va(0x40af8c)==start
                and all(self.img.read_va(v,8).hex()=="5589e55351525657" for v in (start,reader))
                and self.img.read_va(tail,10).hex()=="8d65ec5f5e5a595b5dc3"
                and all(data[lo+p-reader:lo+p-reader+6]==self.img.read_va(p,6)
                        ==struct.pack("<BBi",0x0f,0x84,tail-p-6)
                        for p in (0x40b44f,0x40b45c,0x40b467)))

    def reports(self):
        prior = endlev_owner = None
        for name, si, lo, hi in self.extents:
            va = self.placed[name]
            row = dict(name=name, va=va, size=hi-lo, local=self.publics[name][2],
                       status="DIFF", problems=[], missing=[], resolved=[])
            self.dependencies = []
            if name in self.excluded:
                row["excluded_sites"] = self.excluded[name]
                row["problems"].append("independent DIFF in data-site peer")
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
                if self.m.dialect=="coff" and va % self.m.segments[si].align:
                    row["problems"].append("misaligned COFF contribution")
                if hi-lo != entry["size"]:
                    row["problems"].append(f"extent {hi-lo} != {entry['size']}")
                if not entry["eligible"]:
                    row["held"] = True
                    if entry.get("held_evidence") and (
                            # D51 reviews name their unit and public.
                            "review_tu" not in entry or (entry["review_tu"]==self.tu
                                                         and entry["review_public"]==name)):
                        row["held-boundary"] = entry["held_evidence"]
                    elif (va==0x40b438 and name=="ENDLEV_PlacePolys_"
                          and self.endlev_tail(endlev_owner,si,lo)):
                        row["held-boundary"] = "shared return 0040b18d owned by 0040af9c"
                        self.dependencies.extend(endlev_owner["dependencies"])
                    elif self.shared_tail(prior,si,lo,va):
                        row["held-boundary"] = "shared return 004153d2 owned by 00415368"
                        self.dependencies.extend(prior["dependencies"])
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
            restored = oracle_patches.restored(row,self.patches)
            if restored:
                row.update(status="STRICT_RESTORED",restored_sites=restored)
            if name=="splitPoly_":
                endlev_owner = row
            prior = row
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
