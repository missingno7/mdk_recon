"""Independent HIGHLOW witnesses for complete Watcom object contributions."""
from collections import defaultdict

ALLOWED = {"CONST","CONST2","_DATA","_BSS"}

# Watcom -d2 SEGDEFs discarded by the non-debug image link. Require
# both the class and an observed name. Unknown segments still contribute.
DWARF_SEGMENTS = {
    ".debug_info", ".debug_pubnames", ".debug_aranges", ".debug_line",
    ".debug_loc", ".debug_abbrev", ".debug_macinfo", ".WATCOM_references",
}

# Audited primary-only indexed stores. See verification.md for induction.
INDEXED = {
    0x42013e: (0x420130, "_accum", 0x574b30, 1, 254, 0x42010b),
    0x431dbb: (0x431b00, "_text", 0x57f3a0, 4, 8, 0x4328cd),
}


def indexed(c, f, d, offset, va, site):
    if site not in INDEXED or c.img.name!="mdkd3d":
        return None
    reader,name,base,stride,count,anchor = INDEXED[site]
    seg = c.m.segments[d]
    if (va!=reader or seg.name!="_BSS" or seg.size<count*stride or
            c.m.target_name(f)!=name or c.publics.get(name)!=(d,0,True) or
            f.loc!=9 or f.target[0]!=6 or offset!=2**32-stride or
            site not in c.sites or c.img.u32_va(site)!=base-stride or
            anchor not in c.sites or c.img.u32_va(anchor)!=base):
        return None
    if stride==1:
        if (c.img.read_va(0x42013b,3).hex()!="408890" or
                c.img.read_va(0x420147,7).hex()!="3dfe0000007d06"):
            return None
    elif (c.img.read_va(0x431d99,2).hex()!="31d2" or
          c.img.read_va(0x431db1,10).hex()!="83c204e86738feff8982" or
          c.img.read_va(0x431dbf,5).hex()!="83fa2075e7"):
        return None
    return -stride


def inside(img, seg, base):
    kind = ".bss" if seg.name=="_BSS" else "DGROUP"
    sec = img.section(kind)
    offset = base-img.image_base-sec.rva
    return (seg.name in ALLOWED and seg.cls.upper()==("BSS" if kind==".bss" else "DATA")
            and seg.use32 and 0<=offset and 0<seg.size<=sec.rawsize-offset)


def target(c, f):
    """Return local contribution and full offset, including an own EXTDEF's PUBDEF."""
    method,index = f.target
    if method&3==2:
        pub = c.publics.get(c.m.externs[index])
        if not pub:
            return None
        index,start,_ = pub
    elif method&3==0:
        start = 0
    else:
        return None
    if c.m.segments[index].name not in ALLOWED:
        return None
    add = int.from_bytes(c.m.segments[f.seg].data[f.off:f.off+4],"little")
    return index,(start+add+(0 if method&4 else f.disp)) & 0xffffffff


def different(c, si, lo, hi, va):
    """Prove DIFF without resolving any address, even the disputed field."""
    entry = c.funcs[va]
    if hi-lo != entry["size"]:
        return "extent"
    fields = [f for f in c.fx[si] if lo<=f.off<hi]
    expected = {p for p in c.sites if va<=p<va+hi-lo}
    if expected != {va+f.off-lo for f in fields if not f.self_rel}:
        return "HIGHLOW"
    masked = {i for f in fields for i in range(f.off,f.off+f.size())}
    data = c.m.segments[si].data
    if any(data[i]!=b and i not in masked
           for i,b in enumerate(c.img.read_va(va,hi-lo),lo)):
        return "ordinary byte"


def independent(fields, claims):
    # Distinct addends prevent repeated uses of one constant masquerading as
    # independent observations. Sites are checked for overlap separately.
    return len({off for si,_,off,n in fields if si is None and n in claims and off>=0})>=2


def confirmed(c, name):
    # Match Comparison.binding's scope selection. A confirmed global must
    # never vouch for a shadowing static with the same external spelling.
    scoped = c.tu+"::"+name if c.tu else name
    key = scoped if c.publics[name][2] or scoped in c.db else name
    return getattr(c.db,"status",{}).get(key)=="confirmed"


def infer(c, anchors, retry=None):
    """Check all inbound image fields, including those outside the requested claims.

    Anchors locate source fields only. They never enter the linker's symbol map.
    Propagate known data addresses first, then recheck the complete graph.
    """
    contributions = [s.name for s in c.m.segments if s and s.size and s.name in ALLOWED]
    if len(set(contributions))!=len(contributions):
        raise ValueError("ambiguous duplicate data segment name")
    refs = defaultdict(list)
    errors = {}
    bases = dict(c.data_bases)
    named = {d for d,names in c.data_sources.items() if any(confirmed(c,n) for n in names)}
    excluded = defaultdict(list)
    different_peers = {}
    sources = defaultdict(list)
    for name,i,lo,hi in c.extents:
        va = c.placed[name]
        if name in anchors:
            if va is not None and va!=anchors[name]:
                raise ValueError(f"{name} conflicts with recorded data-site anchor")
            va = anchors[name]
        if va in c.funcs:
            start = c.prefixes.get((i,lo),(None,lo))[1]
            sources[i].append((start,hi,lo,va,name))
            if retry:
                reason = different(c,i,lo,hi,va)
                if reason:
                    different_peers[name] = reason

    for f in c.m.fixups:
        src = c.m.segments[f.seg]
        if src.cls=="DWARF" and src.name in DWARF_SEGMENTS:
            continue
        dest = target(c,f)
        if not dest:
            continue
        d,offset = dest
        if (f.self_rel or f.loc not in (9,13) or not f.frame or f.frame[0]!=1 or
                c.m.groups[f.frame[1]][0]!="FLAT" or
                not all(c.m.segments[f.seg].covered[f.off:f.off+4])):
            errors[d] = "unsupported incoming field or out-of-range target"
            continue
        if src.cls.upper()=="CODE":
            owner = next(((lo,v,n) for a,b,lo,v,n in sources[f.seg] if a<=f.off and f.off+4<=b),None)
            if owner is None:
                errors[d] = "unplaced incoming public"
                continue
            lo,v,n = owner
            site = v+f.off-lo
            if offset>=c.m.segments[d].size:
                offset = indexed(c,f,d,offset,v,site)
                if offset is None or n in different_peers:
                    errors[d] = "out-of-range target"
                    continue
                c.indexed[f.seg,f.off] = (d,offset)
            if retry and d in retry and n in different_peers:
                excluded[d].append((n,site,offset,different_peers[n]))
                continue
            if site+4>int(c.funcs[v]["end"],16):
                errors[d] = "incoming field beyond inventory extent"
                continue
            refs[d].append((None,site,offset,n))
        else:
            if offset>=c.m.segments[d].size:
                errors[d] = "out-of-range target"
                continue
            refs[d].append((f.seg,f.off,offset,src.name))

    # Each edge is a constraint, never a vote. There is no search for content.
    for _ in range(len(refs)+1):
        changed = False
        for d,fields in refs.items():
            for si,pos,off,n in fields:
                if off<0 and d not in bases:
                    continue
                if si is not None and si not in bases:
                    continue
                site = pos if si is None else bases[si]+pos
                if site not in c.sites:
                    errors[d] = f"{n} has no HIGHLOW at {site:08x}"
                    continue
                base = c.img.u32_va(site)-off
                if not inside(c.img,c.m.segments[d],base):
                    errors[d] = f"{n} implies invalid range at {base:x}"
                elif d in bases and bases[d]!=base:
                    errors[d] = f"conflicting bases at {site:08x}"
                elif d not in bases:
                    bases[d] = base
                    changed = True
        if not changed:
            break

    for d,fields in refs.items():
        for si,pos,off,n in fields:
            if si is not None and si not in bases:
                errors[d] = "unplaced contributing data segment"
    for d,fields in refs.items():
        sites = sorted(pos if si is None else bases[si]+pos for si,pos,_,_ in fields
                       if si is None or si in bases)
        if any(b-a<4 for a,b in zip(sites,sites[1:])):
            errors[d] = "duplicate incoming sites"
        for si,pos,off,n in fields:
            if off<0 and not any(i is None and p==INDEXED[pos][-1] and o==0
                                 for i,p,o,_ in fields):
                errors[d] = "missing independent indexed base"
        if excluded[d] and (any(si==d for si,_,_,_ in fields) or
                            (d not in named and not independent(fields,c.claims))):
            errors.setdefault(d,"insufficient independent claim sites or self-reference")
        if any(si==d for si,_,_,_ in fields):
            if (c.m.segments[d].name!="_DATA" or
                    not any(si is None for si,_,_,_ in fields)):
                errors[d] = "unanchored or unsupported self-reference"
    # A rejected pointer owner cannot supply placement. For a literal leaf
    # already fixed by direct claims, retain every pointer as an extra check
    # at the independently witnessed offset-zero location of that array.
    checked = defaultdict(set)
    if retry:
        for d,fields in refs.items():
            if (c.m.segments[d].name!="CONST" or c.fx[d] or d in errors
                    or not independent(fields,c.claims)):
                continue
            for si,pos,off,n in fields:
                if si not in errors or not errors[si].startswith("conflicting bases"):
                    continue
                origins = {c.img.u32_va(p) for src,p,o,_ in refs[si]
                           if src is None and o==0 and p in c.sites}
                if (n=="_DATA" and origins=={bases.get(si)} and
                        all(src is None for src,_,_,_ in refs[si])):
                    checked[d].add(si)
    for _ in range(len(refs)):
        for d,fields in refs.items():
            if any(si in errors and si not in checked[d] for si,_,_,_ in fields):
                errors[d] = "inconsistent contributing data segment"
    if errors and not retry:
        return infer(c,anchors,set(errors))
    for d,peers in excluded.items():
        for n,site,offset,reason in peers:
            actual = c.img.u32_va(site) if site in c.sites else None
            c.excluded.setdefault(n,[]).append(dict(segment=c.m.segments[d].name,
                site=site,offset=offset,reason=reason,actual=actual,
                expected=bases[d]+offset if d in bases else None))
    for d,fields in refs.items():
        if d in errors or d not in bases:
            continue
        seg = c.m.segments[d]
        sites = sorted(pos if si is None else bases[si]+pos for si,pos,_,_ in fields)
        c.place_data(d,bases[d])
        c.obligations[d] = dict(va=f"{bases[d]:08x}",size=seg.size,
                                section=".bss" if seg.name=="_BSS" else "DGROUP",
                                sites=[f"{v:08x}" for v in sites])
        if excluded[d]:
            c.obligations[d]["excluded"] = sorted(f"{p:08x}" for _,p,_,_ in excluded[d])
        if checked[d]:
            c.obligations[d]["pointer_checks"] = sorted(f"{bases[i]:08x}" for i in checked[d])
        if any(si==d for si,_,_,_ in fields):
            c.self_edges[d] = {pos:off for si,pos,off,_ in fields if si==d}
            c.obligations[d]["self"] = {f"{bases[d]+p:08x}":o for p,o in c.self_edges[d].items()}
    c.data_errors = {c.m.segments[d].name:reason for d,reason in errors.items()}


def obligations(rows, claims):
    out = {}
    for r in rows:
        if r["name"] in claims:
            for name,record in r.get("data",{}).items():
                if out.setdefault(name,record)!=record:
                    raise ValueError(f"inconsistent obligation {name}")
    return out


def reserve(used,tu,records):
    for name,r in records.items():
        start = int(r["va"],16)
        end = start+r["size"]
        for a,b,owner in used:
            if start<b and a<end:
                raise ValueError(f"data overlap {tu}/{name} with {owner}")
        used.append((start,end,tu+"/"+name))
