"""Locate Watcom library members inside the oracle's AUTO (PE version of rayman/kegg libscan).

For every CODE segment of every module, search AUTO for its bytes with fixup fields masked. Classes:
  exact+sites  unmasked bytes equal, every absolute (off32) fixup coincides with a PE base relocation,
               self-relative fixups have none, and no extra base relocation falls inside the extent;
  masked       bytes equal modulo fixup fields only.
Hits are library-identity evidence, not proof of targets.

    python tools/libscan.py [--oracle O] LIB...                  hits sorted by address
    python tools/libscan.py [--oracle O] --compare A.LIB B.LIB   members found with one release only
    python tools/libscan.py [--oracle O] --symbols LIB...        write build/infra/libsyms/O.json (unique exact+sites)
"""
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import symbols
import omf  # noqa: E402
import pe as pemod  # noqa: E402
from common import INFRA, dump_json
import cc  # noqa: E402


def masked_pattern(mod, si):
    seg = mod.segments[si]
    mask = bytearray(seg.covered)
    sites = []
    for f in mod.fixups:
        if f.seg == si:
            sites.append((f.off, f.size(), f.self_rel))
            for k in range(f.size()):
                if f.off + k < len(mask):
                    mask[f.off + k] = 0
    return bytes(seg.data), bytes(mask), sites


def find_masked(hay, pat, mask, min_anchor=8):
    n = len(pat)
    best, cur, start = (0, 0), 0, 0
    for i, m in enumerate(mask):
        if m:
            if cur == 0:
                start = i
            cur += 1
            if cur > best[1]:
                best = (start, cur)
        else:
            cur = 0
    a0, alen = best
    if alen < min_anchor:
        return []
    anchor = pat[a0:a0 + alen]
    hits, p = [], hay.find(anchor)
    while p != -1:
        base = p - a0
        if base >= 0 and base + n <= len(hay) and all(not mask[i] or hay[base + i] == pat[i] for i in range(n)):
            hits.append(base)
        p = hay.find(anchor, p + 1)
    return hits


def pinned_libraries():
    ent, base = cc.install(cc.profile()["install"])
    if set(ent["libraries"]) - ent["key_files"].keys():
        raise ValueError("unlocked library")
    return [base / p for p in ent["libraries"]]


def scan(img, libs):
    """Pass 1: members with an unmasked anchor >= 8 bytes. Pass 2 (repeated): short members (anchor >= 4)
    accepted only where every self-relative call/jump fixup lands on a library public already identified
    with the same name (so look-alike wrappers such as operator new[] / delete[] are told apart)."""
    text = img.section("AUTO")
    code = img.section_bytes("AUTO")
    tva = img.image_base + text.rva
    sites = {v - tva for v in img.reloc_sites() if tva <= v < tva + len(code)}
    out = []
    short = []
    modules = {}
    for lib in libs:
        for m in omf.load(lib):
            modules[str(lib),m.name] = m
            for si, seg in enumerate(m.segments):
                if not seg or seg.cls.upper() != "CODE" or seg.size == 0:
                    continue
                pat, mask, fx = masked_pattern(m, si)
                hits = find_masked(code, pat, mask)
                if not hits:
                    hits4 = find_masked(code, pat, mask, min_anchor=4)
                    if hits4 and len(hits4) <= 64:
                        short.append((lib, m, si, seg, pat, mask, fx, hits4))
                    continue
                for base in hits:
                    out.append(_hit(lib, m, si, seg, fx, base, sites, tva))
    known = defaultdict(set)
    for r in out:
        if r["class"] == "exact+sites":
            for name, va in r["public_vas"].items():
                known[name].add(va)
    changed = True
    while changed:
        changed = False
        for item in list(short):
            lib, m, si, seg, pat, mask, fx, hits = item
            good = []
            for base in hits:
                ok = True
                for f in m.fixups:
                    if f.seg != si or not f.self_rel or f.size() != 4:
                        continue
                    if f.target[0] & 3 != 2:
                        ok = False
                        break
                    name = m.externs[f.target[1]]
                    disp = 0 if f.target[0] & 4 else f.disp
                    field = int.from_bytes(code[base + f.off:base + f.off + 4], "little")
                    dest = (tva + base + f.off + 4 + field) & 0xFFFFFFFF
                    add = int.from_bytes(pat[f.off:f.off+4],"little")
                    if known.get(name) != {(dest-disp-add) & 0xffffffff}:
                        ok = False
                        break
                if ok and any(f.seg == si and f.self_rel for f in m.fixups):
                    good.append(base)
            if len(good) == 1:
                r = _hit(lib, m, si, seg, fx, good[0], sites, tva)
                r["short"] = True
                out.append(r)
                if r["class"] == "exact+sites":
                    for name, va in r["public_vas"].items():
                        known[name].add(va)
                short.remove(item)
                changed = True
    supplement(img, modules, out, code, sites, tva)
    return out


def supplement(img, modules, out, code, sites, tva):
    """Corroborate small modules inside holes between long CODE signatures."""
    anchors, incoming, occupied = defaultdict(set), defaultdict(set), set()
    for hit in out:
        if hit["class"] != "exact+sites":
            continue
        a = hit["va"]
        occupied.update(range(a, a+hit["size"]))
        if hit.get("short"):
            continue
        for name, va in hit["public_vas"].items():
            anchors[name].add(va)
        mod = modules[hit["lib"], hit["module"]]
        for f in mod.fixups:
            if mod.segments[f.seg].name != hit["seg"] or f.target[0] & 3 != 2 or f.size() != 4:
                continue
            field = int.from_bytes(mod.segments[f.seg].data[f.off:f.off+4],"little")
            dest = img.u32_va(a+f.off) + (a+f.off+4 if f.self_rel else 0)
            incoming[(dest-field-f.disp) & 0xffffffff].add(mod.target_name(f))
    if not occupied:
        return
    max_end = max(occupied)+1
    # Avoid scanning large stretches between unrelated anchors.
    holes = [a for a in range(min(occupied)+1,max_end) if a not in occupied and a-1 in occupied]
    holes = sorted({v for a in holes for v in range(a,min(max_end,a+64)) if v not in occupied})
    reloc = img.reloc_sites()
    data = img.section("DGROUP")
    start = img.image_base + data.rva
    # XI and YI records each contain two priority bytes and a relocated pointer.
    priority_one = {img.u32_va(v):v for v in reloc
                    if start+2 <= v < start+data.filesize-3 and img.read_va(v-2,2)==b"\x00\x01"}
    code_refs = defaultdict(set)
    for v in reloc:
        if start <= v < start + data.filesize-3:
            code_refs[img.u32_va(v)].add(v)
    for (lib, _), mod in modules.items():
        for si, seg in enumerate(mod.segments):
            if not seg or seg.cls != "CODE" or not 0 < seg.size <= 64:
                continue
            pat, mask, fx = masked_pattern(mod,si)
            names = [(n,o) for n,i,o,_ in mod.publics if i==si]
            if any(r["module"]==mod.name and r["lib"]==lib for r in out):
                continue
            correlated = []
            for a in holes:
                if a+seg.size-1 in occupied or a+seg.size > max_end:
                    continue
                reason = None
                if any(n in incoming.get(a+o,()) for n,o in names):
                    reason = "incoming library fixup"
                if mod.name == "386inite" and a in priority_one and a+1 in priority_one:
                    reason = "XI/YI priority 1, sites %08x and %08x" % (priority_one[a],priority_one[a+1])
                # The single RET in each of these CLIB members is far too
                # common alone. Also require the complete companion _DATA
                # record including every relocated pointer to that RET.
                if mod.name in ("crwdata","save8087") and a in code_refs and seg.size == 1:
                    ds = next((k for k,s in enumerate(mod.segments) if s and s.name=="_DATA"),None)
                    if ds is None:
                        continue
                    raw, fixed, refs = masked_pattern(mod,ds)
                    if not refs or any(rel or size!=4 for _,size,rel in refs):
                        continue
                    for site in sorted(code_refs[a]):
                        base_data = site - min(o for o,_,_ in refs)
                        if (not all(mod.segments[ds].covered)
                                or not all(base_data+o in code_refs[a] for o,_,_ in refs)):
                            continue
                        if any(base_data+k in reloc or img.read_va(base_data+k,1)[0]!=raw[k]
                               for k,keep in enumerate(fixed) if keep):
                            continue
                        reason = f"complete {len(raw)}-byte _DATA signature at {base_data:08x}"
                if not reason and sum(mask)<1:
                    continue
                base = a-tva
                if any(keep and pat[k]!=code[base+k] for k,keep in enumerate(mask)):
                    continue
                if any(x in occupied for x in range(a,a+seg.size)):
                    continue
                r = _hit(lib,mod,si,seg,fx,base,sites,tva)
                if r["class"] != "exact+sites":
                    continue
                conflict = False
                for f in mod.fixups:
                    if f.seg != si or f.target[0]&3 != 2 or f.size()!=4:
                        continue
                    dest = img.u32_va(a+f.off) + (a+f.off+4 if f.self_rel else 0)
                    dest -= f.disp + int.from_bytes(pat[f.off:f.off+4],"little")
                    if mod.target_name(f).startswith("__imp_"):
                        if symbols.import_va(img, mod.target_name(f)) != (dest & 0xffffffff):
                            conflict = True
                    if anchors.get(mod.target_name(f)) == {dest & 0xffffffff}:
                        reason = "outgoing library fixup"
                if conflict:
                    continue
                if not reason and sum(mask)>=7 and len(fx)>=1:
                    reason = "short signature in runtime gap"
                if reason:
                    r.update(short=True, corroboration=reason)
                    correlated.append(r)
            if len(correlated)==1:
                out.extend(correlated)


def _hit(lib, m, si, seg, fx, base, sites, tva):
    want = {base + o for o, sz, rel in fx if not rel and sz == 4}
    have = {s for s in sites if base <= s < base + seg.size}
    rel_ok = all(sz == 4 and 0 <= o <= seg.size-4 for o, sz, rel in fx)
    cls = "exact+sites" if want == have and rel_ok and all(seg.covered) and not m.unsupported else "masked"
    return {"lib": str(lib), "module": m.name, "seg": seg.name, "size": seg.size,
            "va": tva + base, "class": cls,
            "fields": [tva + base + o for o, sz, rel in fx],
            "publics": [n for n, s, o, _ in m.publics if s == si],
            "public_vas": {n: tva + base + o for n, s, o, _ in m.publics if s == si}}


# WCC386 non-C entry points. Co-exports must share one archive member
# and one offset. Other masked aliases remain ambiguous.
HELPERS = {
    "__CHP","__CHK","__STK","__GRO","__alloca_probe","__U8D","__I8D","__U8M","__I8M",
    "__FDA","__FDC","__FDD","__FDM","__FDS","__FDFS","__STOSB","__STOSD",
    "__init_387_emulator","__fini_387_emulator","IF@ATAN","IF@DATAN","IF@ATAN2",
    "IF@DATAN2","IF@ASIN","IF@DASIN","IF@SQRT","IF@DSQRT","__@DSQRT",
}


def public_bindings(img):
    """External PUBDEF only. Reject equal signatures unless independently distinguished."""
    libs = pinned_libraries()
    exported = {(str(lib),m.name,n) for lib in libs
                if lib.stem.lower() in ("clib3r","math387r","emu387")
                for m in omf.load(lib) for n,i,o,local in m.publics if not local}
    names, byva = defaultdict(set),defaultdict(set)
    members = defaultdict(set)
    for h in scan(img,libs):
        if h["class"]!="exact+sites":
            continue
        for ext,va in h["public_vas"].items():
            if (h["lib"],h["module"],ext) in exported:
                members[ext].add((h["lib"],h["module"],va))
                names[ext].add(va)
                byva[va].add(ext)
    wrappers = {"sprintf_":"vsprintf_","fprintf_":"__fprtf_","sscanf_":"vsscanf_"}
    found, skipped = {},{}
    for ext,vas in sorted(names.items()):
        if ext in HELPERS:
            if len(vas)==1:
                v = next(iter(vas))
                peers = byva[v]
                if peers <= HELPERS and all(members[p]==members[ext] for p in peers):
                    found[ext] = v,"exact+sites helper PUBDEF "+next(iter(members[ext]))[1]
                    continue
            skipped[ext] = sorted(vas)
            continue
        if not ext.endswith("_") or not symbols.IDENT.fullmatch(ext):
            continue
        reason = "unique exact+sites PUBDEF"
        if ext in wrappers:
            target = wrappers[ext]
            vas = {v for v in vas if img.read_va(v+22,1)==bytes([0xe8]) and
                   v+27+int.from_bytes(img.read_va(v+23,4),"little",signed=True) in names[target]}
            reason = "exact+sites PUBDEF and rel32 at +23 calls "+target
        if len(vas)!=1 or (ext not in wrappers and len(byva[next(iter(vas))])>1):
            skipped[ext] = sorted(vas)
            continue
        found[ext] = next(iter(vas)),reason
    return found,skipped


def normalized_functions(img, funcs):
    """Only complete, fixup-bearing public extents. No identity or target proof."""
    result = set()
    for hit in scan(img, pinned_libraries()):
        if hit["class"] != "exact+sites":
            continue
        starts = sorted(set(hit["public_vas"].values()))
        for a,b in zip(starts, starts[1:] + [hit["va"]+hit["size"]]):
            entry = funcs.get(a)
            if (not entry or entry["kind"] != "runtime-library" or not entry["eligible"]
                    or b-a != entry["size"]):
                continue
            fields = sorted(v for v in hit["fields"] if a-3 <= v < b)
            if (fields and a <= fields[0] and fields[-1]+4 <= b
                    and all(v+4 <= w for v,w in zip(fields, fields[1:]))):
                result.add(a)
    return result


def main(argv):
    argv = list(argv)
    name = None
    if "--oracle" in argv:
        i = argv.index("--oracle")
        name = argv[i + 1]
        del argv[i:i + 2]
    img = pemod.load(name)
    if len(argv) == 1:
        argv.extend(pinned_libraries())
    if argv[1] == "--compare":
        a, b = argv[2], argv[3]
        ra, rb = scan(img, [a]), scan(img, [b])
        ka = {(r["module"], r["va"], r["class"]) for r in ra}
        kb = {(r["module"], r["va"], r["class"]) for r in rb}
        for lab, rr in ((a, ra), (b, rb)):
            ex = [r for r in rr if r["class"] == "exact+sites"]
            print(f"{lab}: {len(rr)} hits {sum(r['size'] for r in rr)} B; exact+sites {len(ex)} "
                  f"{sum(r['size'] for r in ex)} B")
        for k in sorted(ka - kb, key=lambda x: x[1]):
            print(f"  only A: {k[1]:08x} {k[0]} {k[2]}")
        for k in sorted(kb - ka, key=lambda x: x[1]):
            print(f"  only B: {k[1]:08x} {k[0]} {k[2]}")
        return 0
    if argv[1] == "--symbols":
        res = scan(img, argv[2:] or pinned_libraries())
        count = {}
        for r in res:
            count[(r["lib"], r["module"])] = count.get((r["lib"], r["module"]), 0) + 1
        syms = {}
        for r in res:
            if r["class"] != "exact+sites" or count[(r["lib"], r["module"])] != 1:
                continue
            for n, a in r["public_vas"].items():
                syms[n] = {"va": f"{a:08x}", "module": r["module"], "lib": Path(r["lib"]).as_posix(),
                           "size": r["size"] if a == r["va"] else None}
        out = INFRA / "libsyms" / f"{img.name}.json"
        dump_json(out, syms)
        print(f"{len(syms)} library symbols -> {out}")
        return 0
    res = scan(img, argv[1:])
    for r in sorted(res, key=lambda r: r["va"]):
        print(f"{r['va']:08x} +{r['size']:<5x} {r['class']:11s} {Path(r['lib']).name}:{r['module']} "
              f"{' '.join(r['publics'][:3])}")
    print(f"# {len(res)} hits, {sum(r['size'] for r in res)} bytes, "
          f"{sum(1 for r in res if r['class'] == 'exact+sites')} exact+sites")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
