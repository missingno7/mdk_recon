"""Independent HIGHLOW witnesses for complete Watcom object contributions."""
from collections import defaultdict

ALLOWED = {"CONST","CONST2","_DATA","_BSS"}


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


def infer(c, anchors):
    """Check all inbound fields, including those outside the requested claims.

    Anchors locate source fields only. They never enter the linker's symbol map.
    Propagate known data addresses first, then recheck the complete graph.
    """
    contributions = [s.name for s in c.m.segments if s and s.size and s.name in ALLOWED]
    if len(set(contributions))!=len(contributions):
        raise ValueError("ambiguous duplicate data segment name")
    refs = defaultdict(list)
    errors = {}
    bases = dict(c.data_bases)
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

    for f in c.m.fixups:
        dest = target(c,f)
        if not dest:
            continue
        d,offset = dest
        if (f.self_rel or f.loc not in (9,13) or not f.frame or f.frame[0]!=1 or
                c.m.groups[f.frame[1]][0]!="FLAT" or offset>=c.m.segments[d].size or
                not all(c.m.segments[f.seg].covered[f.off:f.off+4])):
            errors[d] = "unsupported incoming field or out-of-range target"
            continue
        src = c.m.segments[f.seg]
        if src.cls.upper()=="CODE":
            owner = next(((lo,v,n) for a,b,lo,v,n in sources[f.seg] if a<=f.off and f.off+4<=b),None)
            if owner is None:
                errors[d] = "unplaced incoming public"
                continue
            lo,v,n = owner
            site = v+f.off-lo
            if site+4>int(c.funcs[v]["end"],16):
                errors[d] = "incoming field beyond inventory extent"
                continue
            refs[d].append((None,site,offset,n))
        else:
            refs[d].append((f.seg,f.off,offset,src.name))

    # Each edge is a constraint, never a vote. There is no search for content.
    for _ in range(len(refs)+1):
        changed = False
        for d,fields in refs.items():
            for si,pos,off,n in fields:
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
    for _ in range(len(refs)):
        for d,fields in refs.items():
            if any(si in errors for si,_,_,_ in fields):
                errors[d] = "inconsistent contributing data segment"
    for d,fields in refs.items():
        if d in errors or d not in bases:
            continue
        seg = c.m.segments[d]
        sites = sorted(pos if si is None else bases[si]+pos for si,pos,_,_ in fields)
        c.place_data(d,bases[d])
        c.obligations[d] = dict(va=f"{bases[d]:08x}",size=seg.size,
                                section=".bss" if seg.name=="_BSS" else "DGROUP",
                                sites=[f"{v:08x}" for v in sites])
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
