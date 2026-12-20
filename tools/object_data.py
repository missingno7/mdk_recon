"""Independent HIGHLOW witnesses for complete OMF and COFF contributions."""
from collections import Counter, defaultdict
from pathlib import Path

from common import ROOT, load_json, sha256_bytes, sha256_file

INITIALIZED = {"CONST","CONST2","_DATA"}
ALLOWED = INITIALIZED | {"_BSS"}


def initialized(seg):
    return seg.name in INITIALIZED or getattr(seg,"coff_name",None) in (".data",".rdata")


def bss(seg):
    return seg.name == "_BSS" or getattr(seg,"coff_name",None) == ".bss"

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

MESSAGE = "src/main/message.c"
MSG_STORE = 0x425806
MSG_STARTS = {0x4254dd,0x42557e,0x4255e0,0x42563d,0x42566b,0x425681,
              0x42570a,0x425767,0x425829,0x425842,0x42585a}


def message_store(img, tu, mod, d):
    """One local Watcom INC/store. Establish msg from ordinary operands first."""
    seg = mod.segments[d]
    if (tu!=MESSAGE or img.name!="mdkd3d" or mod.dialect!="intel"
            or seg.name!="_BSS" or seg.size!=144
            or [(n,x,l) for n,i,x,l in mod.publics if i==d]!=[("_msg",0,False)]):
        return False
    owners = [i for n,i,x,_ in mod.publics if n=="HandleMessages_" and x==0x74]
    if len(owners)!=1:
        return False
    si, = owners
    text = mod.segments[si]
    if (text.name!="_TEXT" or text.size!=1184
            or text.data[0x3fb:0x406].hex()!="6b0d4c0000002440889c01"
            or img.read_va(0x4257fb,11).hex()!="6b0ddcec57002440889c01"):
        return False
    # 36*nlines, INC EAX, MOV [ECX+EAX+msg-1],BL. No column bound implied.
    relocs = Counter(v for v,t in img.relocs() if t==3)
    for p in (*sorted(MSG_STARTS),MSG_STORE):
        k = p-0x425400
        fields = [f for f in mod.fixups if f.seg==si and f.off==k]
        if len(fields)!=1:
            return False
        f, = fields
        add = -1 if p==MSG_STORE else 0
        if (f.self_rel or f.loc!=9 or f.target[0]!=6 or f.disp or mod.target_name(f)!="_msg"
                or not f.frame or f.frame[0]!=1 or mod.groups[f.frame[1]][0]!="FLAT"
                or not all(text.covered[k:k+4]) or int.from_bytes(text.data[k:k+4],"little",signed=True)!=add
                or relocs[p]!=1 or img.u32_va(p)!=0x57ec90+add):
            return False
    return True


def save_store(img, tu, mod, d):
    """The indexed store to save_name[name_pos++] in optsave_action_."""
    seg = mod.segments[d]
    if (tu!="src/main/optsave.c" or img.name!="mdkd3d" or mod.dialect!="intel"
            or seg.name!="_DATA" or seg.size!=9
            or [(n,x,l) for n,i,x,l in mod.publics if i==d]!=[("_save_name",0,False)]):
        return False
    owners = [i for n,i,x,_ in mod.publics if n=="optsave_action_" and x==0x28c]
    if len(owners)!=1:
        return False
    si, = owners
    text = mod.segments[si]
    # mov eax,[name_pos] / inc eax / mov [eax+save_name-1],bl / mov [name_pos],eax
    if (text.name!="_TEXT" or img.read_va(0x42b8a7,17).hex()!="a1b4f2570040889893134900a3b4f25700"
            or text.data[0x42b8ac-0x42b4d0:0x42b8af-0x42b4d0].hex()!="408898"):
        return False
    # Neither the negative operand nor the +1 can bootstrap the base.
    relocs = Counter(v for v,t in img.relocs() if t==3)
    for site in (0x42b5c4,0x42b5d1,0x42b7a7,0x42b7e7,0x42b821,0x42b82a,0x42b85e,
                 0x42b899,0x42b8a3,0x42b8af,0x42b8cb,0x42b904,0x42b90c):
        k = site-0x42b4d0
        fields = [f for f in mod.fixups if f.seg==si and f.off==k]
        if len(fields)!=1:
            return False
        f, = fields
        add = {0x42b8a3:1,0x42b8af:-1}.get(site,0)
        if (f.self_rel or f.loc!=9 or f.target[0]!=6 or f.disp or mod.target_name(f)!="_save_name"
                or not f.frame or f.frame[0]!=1 or mod.groups[f.frame[1]][0]!="FLAT"
                or not all(text.covered[k:k+4]) or int.from_bytes(text.data[k:k+4],"little",signed=True)!=add
                or relocs[site]!=1 or img.u32_va(site)!=0x491394+add):
            return False
    return True


def indexed(c, f, d, offset, va, site):
    if site==0x42b8af:
        if (va==0x42b75c and c.placed.get("optsave_action_")==va and offset==0xffffffff
                and f.off==site-0x42b4d0 and c.m.target_name(f)=="_save_name"
                and save_store(c.img,c.tu,c.m,d)):
            return -1
        return None
    if site==MSG_STORE:
        if (va==0x425474 and c.placed.get("HandleMessages_")==va and offset==0xffffffff
                and f.off==site-0x425400 and c.m.target_name(f)=="_msg"
                and message_store(c.img,c.tu,c.m,d)):
            return -1
        return None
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
    kind = ".bss" if bss(seg) else "DGROUP"
    sec = img.section(kind)
    offset = base-img.image_base-sec.rva
    return ((initialized(seg) or bss(seg)) and seg.cls.upper()==("BSS" if kind==".bss" else "DATA")
            and (not hasattr(seg,"coff_name") or base % seg.align == 0)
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
    if not (initialized(c.m.segments[index]) or bss(c.m.segments[index])):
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
    contributions = [s.name for s in c.m.segments if s and s.size and (initialized(s) or bss(s))]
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
            errors[d] = f"unsupported incoming field at {src.name}+{f.off:x}"
            continue
        if src.cls.upper()=="CODE":
            owner = next(((lo,v,n) for a,b,lo,v,n in sources[f.seg] if a<=f.off and f.off+4<=b),None)
            if owner is None:
                errors[d] = f"unplaced incoming public at {src.name}+{f.off:x}"
                continue
            lo,v,n = owner
            site = v+f.off-lo
            if offset>=c.m.segments[d].size:
                offset = indexed(c,f,d,offset,v,site)
                if offset is None or n in different_peers:
                    errors[d] = f"out-of-range target at {site:08x} ({n})"
                    continue
                c.indexed[f.seg,f.off] = (d,offset)
            if retry and d in retry and n in different_peers:
                excluded[d].append((n,site,offset,different_peers[n]))
                continue
            if site+4>int(c.funcs[v]["end"],16):
                errors[d] = f"incoming field beyond inventory extent at {site:08x} ({n})"
                continue
            refs[d].append((None,site,offset,n))
        else:
            if offset>=c.m.segments[d].size:
                errors[d] = f"out-of-range target at {src.name}+{f.off:x}"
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
                    errors[d] = f"{n} at {site:08x} implies invalid range at {base:x}"
                elif d in bases and bases[d]!=base:
                    errors[d] = f"conflicting bases at {site:08x} ({n} implies {base:08x}, expected {bases[d]:08x})"
                elif d not in bases:
                    bases[d] = base
                    changed = True
        if not changed:
            break

    for d,fields in refs.items():
        for si,pos,off,n in fields:
            if si is not None and si not in bases:
                errors[d] = f"unplaced contributing data segment {n}+{pos:x}"
    for d,fields in refs.items():
        sites = sorted(pos if si is None else bases[si]+pos for si,pos,_,_ in fields
                       if si is None or si in bases)
        for a,b in zip(sites,sites[1:]):
            if b-a<4:
                errors[d] = f"duplicate incoming sites {a:08x}, {b:08x}"
        for si,pos,off,n in fields:
            if off<0:
                anchor = {MSG_STORE:0x425829,0x42b8af:0x42b5c4}.get(pos)
                if anchor is None:
                    anchor = INDEXED[pos][-1]
            if off<0 and not any(i is None and p==anchor and o==0
                                 for i,p,o,_ in fields):
                errors[d] = f"missing independent indexed base for {pos:08x}"
        if excluded[d] and (any(si==d for si,_,_,_ in fields) or
                            (d not in named and not independent(fields,c.claims))):
            errors.setdefault(d,"insufficient independent claim sites or self-reference")
        if any(si==d for si,_,_,_ in fields):
            if (c.m.segments[d].name!="_DATA" and getattr(c.m.segments[d],"coff_name",None)!=".data" or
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
                                section=".bss" if bss(seg) else "DGROUP",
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


OMF_ALIGNMENT = {1:1, 2:2, 3:16, 4:256, 5:4}


def check_bss_layout(img, mod, base, size):
    """Check the fresh SEGDEF against WLINK's unbacked DGROUP member."""
    segments = [s for s in mod.segments if s and s.name=="_BSS"] if mod else []
    if len(segments)!=1 or not any(g and g[0]=="DGROUP" and "_BSS" in g[1] for g in mod.groups):
        raise ValueError("missing or ambiguous DGROUP _BSS")
    seg, = segments
    # OMF ACBP alignment codes, not byte counts. The start is aligned,
    # but a packed final object need not end on an alignment boundary.
    alignment = OMF_ALIGNMENT.get(seg.align)
    sec = img.section(".bss")
    if (not alignment or base % alignment or size!=seg.size or not inside(img,seg,base)
            or sec.rawoff or not (sec.chars & 0x80)
            or base+size > img.image_base+sec.rva+min(sec.extent,img.size_udata)):
        raise ValueError(f"invalid _BSS layout at {base:08x}+{size:x}")
    return alignment


def superseded(img, old, current, mod=None):
    """Only for promotion. Both records refer to the same TU and locked image.

    The new STRICT readers must still own the old bytes and witness every
    retained HIGHLOW at its original VA. Excluded DIFF coordinates are not
    witnesses. They are derived afresh and pinned again on ordinary replay.
    """
    replaced = {}
    for name,prior in old.items():
        new = current.get(name)
        if new == prior:
            continue
        if not new or name not in ALLOWED:
            raise ValueError(f"lost or changed data obligation {name} at {prior['va']}")
        start = int(prior["va"],16)
        base = int(new["va"],16)
        end = start+prior["size"]
        section = ".bss" if name=="_BSS" else "DGROUP"
        if not (prior["section"]==new["section"]==section and
                base<=start<end<=base+new["size"]):
            raise ValueError(f"{name} at {base:08x}+{new['size']:x} does not cover "
                             f"prior bytes [{start:08x},{end:08x})")
        # A rebase may change every local offset. The pinned image target
        # at a retained site is invariant, as is the old subrange digest.
        missing = set(prior["sites"])-set(new["sites"])
        if missing:
            raise ValueError(f"{name} lost proven sites {sorted(missing)}")
        if name=="_BSS":
            # data_proven already checked zero-fill, coverage and fixups.
            # gate.verify reserves the complete replacement across all TUs.
            if set(new["sites"]).intersection(new.get("excluded",())):
                raise ValueError("lost or changed data obligation _BSS: excluded proven site")
            check_bss_layout(img,mod,base,new["size"])
            replaced[name] = prior
            continue
        content = img.read_va(base,new["size"])
        if new.get("sha256")!=sha256_bytes(content):
            raise ValueError(f"{name} unproven initialized bytes at {base:08x}+{new['size']:x}")
        if prior.get("sha256")!=sha256_bytes(content[start-base:end-base]):
            raise ValueError(f"{name} prior digest mismatch at {start:08x}+{prior['size']:x}")
        replaced[name] = prior
    return replaced


def reserve(used,tu,records):
    for name,r in records.items():
        start = int(r["va"],16)
        end = start+r["size"]
        for a,b,owner in used:
            if start<b and a<end:
                raise ValueError(f"data overlap {tu}/{name} with {owner} "
                                 f"at [{max(a,start):08x},{min(b,end):08x})")
        used.append((start,end,tu+"/"+name))


# D39. Apply only after D15/D32/D37 replay, before changing any binding status.
def bss_shape(img, mod, record, used):
    """No payload, competing owner, initialized bytes or relocation across the span."""
    base, size = int(record["va"],16), record["size"]
    if (img.name!="mdkd3d" or record["section"]!=".bss" or mod.dialect!="intel"
            or mod.unsupported or mod.comdefs or mod.weak or mod.comdat_index):
        raise ValueError("unsupported image, section or object")
    alignment = check_bss_layout(img,mod,base,size)
    i = next(i for i,s in enumerate(mod.segments) if s and s.name=="_BSS")
    seg = mod.segments[i]
    if (seg.combine!=2 or [g[0] for g in mod.groups if g for n in g[1] if n=="_BSS"]!=["DGROUP"]
            or len(seg.covered)!=size or any(seg.covered) or any(f.seg==i for f in mod.fixups)
            or any(t and base-3<=v<base+size for v,t in img.relocs())):
        raise ValueError("invalid BSS group, payload or relocation")
    reserve(list(used),"D39",{"_BSS":record})
    return alignment


def bss_fields(objects, rows, db):
    """Direct code fields only. Never infer an offset or owner by subtracting an image VA."""
    exports = defaultdict(list)
    publics = {}
    for tu,(m,_) in objects.items():
        publics[tu] = {n:(i,x) for n,i,x,_ in m.publics}
        for n,i,x,local in m.publics:
            if not local:
                exports[n].append((tu,i,x))
    fields = defaultdict(list)
    for va,(tu,row) in rows.items():
        if row["status"]!="STRICT":
            continue
        m = objects[tu][0]
        si,lo = publics[tu][row["name"]]
        for f in m.fixups:
            if f.seg!=si or not lo<=f.off<lo+row["size"]:
                continue
            method,i = f.target
            owner,start = tu,0
            name = None
            if method&3==2:
                name = m.externs[i]
                if name in publics[tu]:
                    i,start = publics[tu][name]
                else:
                    # An address hit or a same-spelled scoped symbol proves no cross-TU identity.
                    if (len(exports[name])!=1 or tu+"::"+name in db
                            or db.status.get(name)!="confirmed" or db.kinds.get(name)!="data"):
                        continue
                    owner,i,start = exports[name][0]
            elif method&3!=0:
                continue
            dest = objects[owner][0].segments[i]
            if dest.name!="_BSS":
                continue
            site = va+f.off-lo
            add = int.from_bytes(m.segments[si].data[f.off:f.off+4],"little")
            off = (start+add+(0 if method&4 else f.disp)) & 0xffffffff
            if site in INDEXED and off==2**32-INDEXED[site][3]:
                # D15 already checked the induction. This is a constraint only.
                off -= 2**32
            if (site==MSG_STORE and tu==owner==MESSAGE and va==0x425474
                    and row["name"]=="HandleMessages_" and name=="_msg" and off==0xffffffff):
                off = -1
            supported = (not f.self_rel and f.loc in (9,13) and f.off+4<=lo+row["size"]
                         and f.frame and f.frame[0]==1 and m.groups[f.frame[1]][0]=="FLAT")
            fields[owner].append(dict(reader=va,site=site,offset=off,external=tu!=owner,
                                      supported=bool(supported),symbol=name,start=start))
    return fields


def bss_agreement(img, mod, record, fields, tu=None):
    """Every field constrains the base, even a reader we will later withhold."""
    base = int(record["va"],16)
    sites = {int(p,16) for p in record["sites"]}
    relocs = Counter(v for v,t in img.relocs() if t==3)
    last = -4
    for f in sorted(fields,key=lambda r:r["site"]):
        p,x = f["site"],f["offset"]
        if (not f["supported"] or relocs[p]!=1 or p-last<4 or
                not f["external"] and p not in sites):
            raise ValueError(f"unproven HIGHLOW at {p:08x}")
        last = p
        if p==MSG_STORE:
            ids = [i for n,i,_,_ in mod.publics if n=="_msg"]
            if (f["external"] or f["reader"]!=0x425474 or f["symbol"]!="_msg" or f["start"]!=0
                    or x!=-1 or base!=0x57ec90 or record["size"]!=144 or len(ids)!=1
                    or not message_store(img,tu,mod,ids[0])
                    or {q["site"] for q in fields if not q["external"] and q["reader"]==0x425474
                        and q["offset"]==q["start"]==0 and q["symbol"]=="_msg"}!=MSG_STARTS):
                raise ValueError("unproven message store")
        elif not (0<=x<record["size"] or
                (p in INDEXED and not f["external"] and x==-INDEXED[p][3])):
            raise ValueError(f"out-of-range offset at {p:08x}")
        if img.u32_va(p)!=base+x:
            raise ValueError(f"conflicting offset at {p:08x}")
    starts = {x for _,i,x,_ in mod.publics if mod.segments[i].name=="_BSS"}
    for f in fields:
        # A nonzero EXTDEF addend into one array isn't a second symbol.
        f["anchor"] = f["offset"] in starts and (f["symbol"] is None or f["offset"]==f["start"])


# Reviewed initializer VA -> exact destination HIGHLOW. D39a is an interior block.
SOUND_CLEAR_SITES = {0x402b40:0x402b50, 0x46eeb0:0x46ef31}


def sound_span(img, tu, record, fields, rows, runtime):
    """Audited Watcom register ABI full-buffer clears, with the callee re-proved by D37."""
    if tu not in ("src/main/3d_sound.c","src/share/winsound.c"):
        return None
    if runtime["STRICT"].get("004793c0",{}).get("member")!="clib3r/memset":
        return None
    if tu=="src/share/winsound.c":
        va = 0x46eeb0
        if va not in rows:
            return None
        owner,row = rows[va]
        # D39a: mov ebx,1800h / mov eax,580000h / xor edx,edx / call memset_
        if (owner==tu and row["status"]=="STRICT" and row["name"]=="SoundInit_"
                and va+row["size"]>=0x46ef3c
                and record["va"]=="00580000" and record["size"]==0x1800
                and img.read_va(0x46ef2b,17).hex()=="bb00180000b80000580031d2e884a40000"
                and (0x46ef38,"memset_",0x4793c0) in row["resolved"]
                and any(f["reader"]==va and f["site"]==SOUND_CLEAR_SITES[va]
                        and f["anchor"] and f["offset"]==0 and not f["external"]
                        and f["symbol"]=="_sound_buffers" for f in fields)):
            return va
        return None
    va = 0x402b40
    if va not in rows:
        return None
    owner,row = rows[va]
    # mov ebx,size / mov eax,base / xor edx,edx / mov ecx,... / call memset_
    if (owner==tu and row["status"]=="STRICT" and row["name"]=="SOUND_Init_"
            and (0x402b5c,"memset_",0x4793c0) in row["resolved"]
            and img.read_va(va,11).hex()=="5589e5535152565789c7bb"
            and img.u32_va(va+11)==record["size"] and img.read_va(va+15,1)==b"\xb8"
            and img.read_va(va+20,3)==b"\x31\xd2\xb9" and img.read_va(va+27,1)==b"\xe8"
            and any(f["reader"]==va and f["site"]==SOUND_CLEAR_SITES[va] and f["anchor"] and f["offset"]==0
                    for f in fields)):
        return va


def bss_witness(fields, span=None, omit=None, evidence=None):
    """Keep a deterministic sufficient pair for inspection. All fields still constrain."""
    others = sorted((f for f in fields if f["reader"]!=omit),key=lambda f:f["site"])
    starts = {}
    for f in others:
        if f["anchor"]:
            starts.setdefault(f["offset"],f)
    if 0 in starts and len(starts)>=2:
        if evidence is not None:
            evidence.extend([starts[0],starts[min(starts.keys()-{0})]])
        return "distinct PUBDEF offsets"
    if span is not None and span!=omit:
        clear = next((f for f in others if f["reader"]==span and f["site"]==SOUND_CLEAR_SITES.get(span)
                      and f["anchor"] and f["offset"]==0),None)
        peer = next((f for f in others if f["reader"]!=span and f["offset"]>=0),None)
        if clear and peer:
            if evidence is not None:
                evidence.extend([clear,peer])
            return "full-buffer clear and second reader"
    if not others:
        raise ValueError("self-witness only" if fields else "no direct STRICT field")
    if len(others)==1:
        raise ValueError("single site")
    if 0 not in starts:
        raise ValueError("missing offset-zero PUBDEF witness")
    raise ValueError("no second PUBDEF or full span")


GAMEVARS = "src/main/gamevars.c"


def shared_storage(img, db, objects, used):
    """Check the storage-only D34 input separately from the D32 code partition.

    The contribution replaces the old loading and streamer reservations.
    No function, segment or object credit follows from this placement.
    """
    import gate
    pin = load_json(ROOT/"research/idata1/inputs.json")["sources"][GAMEVARS]
    mod, stamp = gate.compile_checked(ROOT/GAMEVARS, GAMEVARS, "base")
    rec = dict(va="00501474", size=470943, section=".bss", sites=[])
    if (pin["sha256"] != stamp["source_sha256"] or pin.get("storage_only") is not True
            or pin["profile"] != "wcc386" or mod.fixups
            or [s.name for s in mod.segments if s and s.size] != ["_BSS"]
            or bss_shape(img, mod, rec, used) != 4):
        raise ValueError("changed GAMEVARS contribution")
    base = int(rec["va"], 16)
    names = {n for n,_,_,_ in mod.publics}
    if (len(names) != len(mod.publics) or len(names) != 20
            or any(n in names for m,_ in objects.values() for n,_,_,local in m.publics if not local)):
        raise ValueError("missing or duplicate GAMEVARS public")
    for name,i,x,local in mod.publics:
        if (local or mod.segments[i].name != "_BSS" or not 0 <= x < rec["size"]
                or db.status.get(name) != "confirmed" or db.kinds.get(name) != "data"
                or db[name] != base+x):
            raise ValueError("unconfirmed GAMEVARS placement "+name)
    reserve(used, GAMEVARS, {"_BSS":rec})
    return (mod, stamp), rec


def bss_order(objects, groups, strict, parts):
    """D34 order, cross-checked against the D32 partition. Never sort by proposed bases."""
    path = ROOT/"research/idata1/inputs.json"
    if sha256_file(path)!="0a068c6ef32d48bac841637a3a100e2b4fc7ca7e1521087f1a4b8250e342f246":
        raise ValueError("review changed D34 order inputs")
    sources = load_json(path)["sources"]
    order = [t for t in sorted(sources,key=lambda t:sources[t]["first"]) if t in parts]
    paths = {Path(t).stem:t for t in objects}
    if GAMEVARS in parts:
        # findhit ends at 004148a8. Even fade's empty _BSS aligns to 16.
        # Insert a storage step without changing the D32 code partition.
        steps = list(groups.items())
        steps.insert(list(groups).index("findhit")+1, ("gamevars", ()))
        groups = dict(steps)
    if set(order)!=parts.keys() or order!=[paths[n] for n in groups if paths.get(n) in parts]:
        raise ValueError("D34 and TU partition disagree on BSS order")
    prior = cursor = None
    gap_open = False
    for name,vs in groups.items():
        tu = paths.get(name)
        complete = tu is not None and all(v in strict for v in vs)
        gap_open |= not complete
        if tu not in parts:
            continue
        r = parts[tu]
        if r["errors"]:
            # Even an unplaced SEGDEF needs room between its bounding records.
            if cursor is not None:
                a = r["alignment"]
                cursor = (cursor+a-1)//a*a+r["size"]
            gap_open = True
            continue
        if prior:
            prev = parts[prior]
            a = r["alignment"]
            minimum = (cursor+a-1)//a*a
            excess = r["base"]-minimum
            r.update(previous=prior,excess=excess,open_interval=gap_open)
            if excess<0 or (excess and not gap_open):
                error = f"inconsistent link order or fill {prior} -> {tu} ({excess:+d})"
                prev["errors"].append(error)
                r["errors"].append(error)
        prior = tu
        cursor = r["base"]+r["size"]
        gap_open = not complete
    return order


# Reviewed single-start contributions only. Both neighbouring starts must
# be re-established independently of the consumer. No chain of discharges.
BOUNDED = {
    # unit: (preceding unit, following unit, base, size, alignment)
    "abortcon": ("3d_sound", "bni", 0x4d3a30, 4, 16),
    "bni": ("abortcon", "chunks", 0x4d3a40, 4, 16),
    "endlev": ("demo", "drawbsp", 0x4d51d0, 384, 16),
    "gfx_rle": ("gf_text", "traverse", 0x574430, 4, 16),
    "mem": ("loadmto", "message", 0x57ec48, 72, 4),
    "winsound": ("wininput", "window", 0x580000, 6144, 4),
}


def bounded_witness(parts, order, tu, omit, evidence):
    """Three observed starts and only one aligned location for the middle object.

    Called after shape, reservation, all-field agreement and order vetoes,
    before marking any witness failure. No inferred fill counts as evidence.
    """
    spec = BOUNDED.get(Path(tu).stem)
    i = order.index(tu)
    if not spec or not 0<i<len(order)-1:
        raise ValueError("unreviewed interval")
    left,_,right = order[i-1:i+2]
    lo,r,hi = parts[left],parts[tu],parts[right]
    if (spec!=(Path(left).stem,Path(right).stem,r["base"],r["size"],r["alignment"])
            or any(p["errors"] for p in (lo,r,hi))
            or any(p.get("open_interval",True) or p.get("excess")!=0 for p in (r,hi))):
        raise ValueError("unproven boundaries")
    a = r["alignment"]
    first = (lo["base"]+lo["size"]+a-1)//a*a
    last = (hi["base"]-r["size"])//a*a
    if first!=last or first!=r["base"]:
        raise ValueError("non-unique fit")
    triplet = []
    for p in (lo,r,hi):
        starts = [f for f in p["fields"] if f["reader"]!=omit and f.get("anchor")
                  and f["offset"]==0 and f["supported"]]
        if not starts:
            raise ValueError("missing independent start")
        triplet.append(min(starts,key=lambda f:f["site"]))
    if len({f["reader"] for f in triplet})!=3:
        raise ValueError("shared reader")
    evidence.extend(triplet)
    return "three independent starts and unique aligned fit"


def d39(img, db, state, objects, strict, groups):
    """Derive every discharge from this replay, without reading saved D39 evidence."""
    parts = {}
    used = [(p["va"],p["va"]+p["size"],p["member"]) for p in strict.runtime["placements"]
            if p["segment"]=="_BSS"]
    for tu,entry in state["tus"].items():
        reserve(used,tu,entry.get("data",{}))
    # Reduced single-unit controls have no GAMEVARS interval.
    if "findhit" in groups:
        shared, record = shared_storage(img, db, objects, used)
        objects = {**objects, GAMEVARS:shared}
    fields = bss_fields(objects,strict.rows,db)
    for tu,(m,_) in objects.items():
        segments = [s for s in m.segments if s and s.name=="_BSS" and s.size]
        if not segments:
            continue
        if len(segments)!=1 or segments[0].align not in OMF_ALIGNMENT:
            raise ValueError(f"{tu}: ambiguous D39 contribution or alignment")
        seg, = segments
        rec = record if tu == GAMEVARS else state["tus"][tu].get("data",{}).get("_BSS")
        part = parts[tu] = dict(size=seg.size,alignment=OMF_ALIGNMENT[seg.align],
                                fields=fields[tu],errors=[],users={},span=None)
        if not rec:
            part["errors"].append("no claiming _BSS record")
            continue
        part["base"] = int(rec["va"],16)
        try:
            others = [r for r in used if r[2]!=tu+"/_BSS"]
            bss_shape(img,m,rec,others)
            bss_agreement(img,m,rec,fields[tu],tu)
            part["span"] = sound_span(img,tu,rec,fields[tu],strict.rows,strict.runtime)
        except ValueError as exc:
            part["errors"].append(str(exc))
    order = bss_order(objects,groups,strict,parts)
    # Freeze all pre-witness vetoes. A failed two-start test is not a
    # failed agreement check, and can never be used to hide a veto.
    eligible = {tu:dict(r,errors=list(r["errors"])) for tu,r in parts.items()}
    for tu in order:
        r = parts[tu]
        if not r["errors"]:
            try:
                r["proof"] = bss_witness(r["fields"],r["span"])
            except ValueError as exc:
                try:
                    r["proof"] = bounded_witness(eligible,order,tu,None,[])
                except ValueError:
                    r["errors"].append(str(exc))

    if GAMEVARS in parts:
        r = parts[GAMEVARS]
        witnessed = {f["symbol"] for f in r["fields"] if f.get("anchor")}
        if r["errors"] or len(witnessed) != 20:
            raise ValueError(f"GAMEVARS: {len(witnessed)} witnessed starts, {r['errors']}")
    newly, records = [], {}
    for va in sorted(strict.pending):
        tu,row = strict.rows[va]
        deps = row["dependencies"]
        bss_deps = [d for d in deps if d["source"]=="object-bss"]
        if not bss_deps or tu not in parts:
            continue
        r = parts[tu]
        other = [d["name"] for d in deps if d["source"]=="hypothesis"]
        user = r["users"][f"{va:08x}"] = dict(name=row["name"],size=row["size"],other=other)
        if r["errors"]:
            user["failure"] = r["errors"][0]
        elif any(d["name"]!="segment:_BSS" or d["va"]!=r["base"] for d in bss_deps):
            user["failure"] = "different BSS dependency"
        else:
            try:
                pair = []
                user["proof"] = bss_witness(r["fields"],r["span"],va,pair)
            except ValueError as exc:
                try:
                    user["proof"] = bounded_witness(eligible,order,tu,va,pair)
                except ValueError:
                    user["failure"] = str(exc)
                    continue
            records[f"{va:08x}"] = dict(tu=tu,public=row["name"],
                source_sha256=state["tus"][tu]["source_sha256"],
                base=f"{r['base']:08x}",size=r["size"],alignment=r["alignment"],
                proof=user["proof"],witnesses=[
                    dict(reader=f"{f['reader']:08x}",site=f"{f['site']:08x}",offset=f["offset"])
                    for f in pair])
            if not other:
                newly.append(va)
    usable = [r for r in parts.values() if any("proof" in u for u in r["users"].values())]
    return dict(placements={tu:parts[tu] for tu in order},newly_closed=newly,records=records,
                placed=sum("base" in r for r in parts.values()),
                before_omission=sum("proof" in r for r in parts.values()),
                passed=len(usable),
                discharged=sum("proof" in u for r in usable for u in r["users"].values()),
                users=sum(len(r["users"]) for r in parts.values()),
                sole=sum(not u["other"] for r in parts.values() for u in r["users"].values()))


def protect_d39(saved, fresh, *, refresh=False):
    """Ordinary replay requires exact evidence. Promotion may re-prove, never withdraw."""
    if not isinstance(saved,dict):
        raise ValueError("missing D39 publication")
    lost = sorted(saved.keys()-fresh.keys())
    if lost:
        raise ValueError(f"lost D39 consumer {lost[0]} (withdrawal requires a decision)")
    for va,old in saved.items():
        if any(old.get(k)!=fresh[va][k] for k in ("tu","public")):
            raise ValueError(f"changed D39 consumer {va}")
    if not refresh and saved!=fresh:
        va = next(v for v,r in fresh.items() if saved.get(v)!=r)
        raise ValueError(f"stale or missing D39 evidence at {va}")
