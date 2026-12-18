"""Whole-image MDKD3D diagnostic. Run python -B tools/image.py from the root.

The only build-side order model is idata's. Extra sources use path order.
No oracle, post-link patch, reserve object, or synthetic definitions in the link.
The reports are diagnostics only and confer no acceptance.
"""
import csv
import io
import re
import struct
import subprocess
import tempfile
import zipfile
from collections import Counter
from itertools import zip_longest
from pathlib import Path
from types import SimpleNamespace

import cc
import coff
import idata
import objcert
import omf
import pe
import symbols
from common import BUILD, ROOT, SRC, dump_json, load_json, sha256_bytes, sha256_file
from idata import require

LANE = BUILD / "image2"
OUT = ROOT / "research/image2"
REV = "7879c0afdd54b97ab3207e0c1048253b3897c3d1"


def shared_headers(work):
    """Keep cc's absolute include path. Verify every snapshot header there too."""
    snapshot = work/"src/include"
    for h in snapshot.rglob("*"):
        if h.is_file():
            require(sha256_file(h)==sha256_file(SRC/"include"/h.relative_to(snapshot)),
                    "shared header changed "+h.name)
    # Other lanes may have added headers after REV. Reject possible use.
    extras = [h for h in (SRC/"include").rglob("*") if h.is_file()
              and not (snapshot/h.relative_to(SRC/"include")).exists()]
    for h in extras:
        require(not any(h.name.lower().encode() in p.read_bytes().lower()
                        for p in (work/"src").rglob("*") if p.is_file()),
                "new include name found in snapshot: "+h.name)


def rebuild():
    # Keep cc's 42-byte absolute Watcom cwd (image2 is one longer than infra).
    cc.INFRA = idata.BUILD_DIR = LANE
    cc.tempfile = SimpleNamespace(TemporaryDirectory=lambda prefix, dir:
                                  tempfile.TemporaryDirectory(prefix="", dir=dir))
    LANE.mkdir(parents=True,exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="r",dir=LANE))
    print(work, flush=True)
    snapshot = subprocess.check_output(["git", "archive", "--format=zip", REV, "src", "recovery.json"])
    with zipfile.ZipFile(io.BytesIO(snapshot)) as archive:
        archive.extractall(work)
    idata.ROOT, idata.SRC = work, work/"src"
    inputs, w, empty = idata.setup()
    empty.rmdir()
    # Keep the canonical, hash-checked shared include path. Its absolute
    # length affects WCC386 code generation even with cwd held constant.
    shared_headers(work)
    ledger = load_json(work / "recovery.json")["tus"]
    sources = inputs["sources"]
    frozen = sorted(sources, key=lambda x: sources[x]["first"])
    paths = {p.relative_to(work).as_posix() for p in (work / "src").rglob("*")
             if p.suffix.lower() in (".c", ".asm")}
    require(set(frozen) <= paths, "missing D34 source")
    order = frozen + sorted(paths.difference(frozen))
    for rank, tu in enumerate(order):
        inputs["profiles"][tu] = cc.profile(ledger.get(tu, {}).get("profile", cc.default_profile(tu)))
        sources[tu] = dict(profile=tu, first=rank, sha256=sha256_file(work / tu))
    require(idata.rebuild(inputs, work) == order, "compile order")
    shared_headers(work)
    for tu, entry in idata.LEDGER.items():
        require(inputs["profiles"][tu] == entry["options"], f"profile drift {tu}")
    dump_json(work / "sources.json", sources)
    # First replay only the trace behind D34, with today's decoder profile.
    trace, report, seq, _, libs, imports = idata.trace(w, work, frozen)
    commands = (work / "trace.lnk").read_text().splitlines()[3:]
    i = next(i for i, line in enumerate(commands) if line.startswith("library "))
    commands[i:i] = [f"file u{n}.obj" for n in range(len(frozen), len(order))]
    commands.append("reference _movie_open_context")
    img, full, sequence, log = idata.link(w, work, "image", commands, diagnostic=True)
    undef = undefined(log)
    require(log.count("Warning!") == len(undef), "unexpected warnings")
    print("Undefined", len(undef), "transfer", hex(idata.transfer(full)), flush=True)
    # Check order AFTER both links. Reconstruct only relative slot positions,
    # never use the clean-link placement helper or its synthetic objects.
    defaults, evidence = idata.first_uses(work, frozen, report, seq, libs, imports)
    dlls, slots = idata.inspect_link(trace, seq, idata.transfer(report))
    pin = load_json(idata.RESEARCH / "order.json")
    require(pin["libraries"] == [p.relative_to(idata.TOOLS_DIR).as_posix() for p in imports], "D34 libraries")
    require(pin["default_libraries"] == defaults and pin["dlls"] == dlls and
            pin["inputs"] == sha256_file(idata.RESEARCH / "inputs.json"), "D34 inputs")
    for record, slot, saved in zip(evidence, slots, pin["resolution"], strict=True):
        for key, value in record.items():
            if key == "first":
                value = {k:v for k,v in value.items() if k != "sites"}
                require(all(saved[key][k] == v for k,v in value.items()), "first use")
            else:
                require(saved[key] == value, key)
        require(slot["hint"] == saved["hint"] and
                slot["thunk_va"]-idata.transfer(report) == saved["thunk_va"]-pin["transfer"] and
                slot["iat_va"]-slots[0]["iat_va"] == saved["iat_va"]-pin["resolution"][0]["iat_va"] and
                slot["name_rva"]-slots[0]["name_rva"] == saved["name_rva"]-pin["resolution"][0]["name_rva"],
                "D34 slot drift")
    require(seq == sequence, "full link changes import sequence")
    linked_dlls, linked_slots = idata.inspect_link(img, sequence, idata.transfer(full))
    require(linked_dlls==dlls, "DLL sequence changed")
    for a,b in zip(linked_slots,slots,strict=True):
        require(a["hint"]==b["hint"] and
                a["iat_va"]-img.dirs[1][0]==b["iat_va"]-trace.dirs[1][0], "relative IAT drift")
    snapshot = subprocess.check_output(["git", "archive", "--format=zip", REV,
                                        "config/functions.json", "config/symbols.json"])
    with zipfile.ZipFile(io.BytesIO(snapshot)) as archive:
        archive.extractall(work)
    return work


def undefined(log):
    return re.findall(r"^Warning! W1028: (.+?) is an undefined reference", log, re.M)



def hx(va):
    return "" if va is None else f"{va:08x}"


def save(name, rows):
    with (OUT / (name+".csv")).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def sdk_fixups(public, bases, fixes):
    """Read the two single-section SDK data members, outside coff.parse's /Gy subset."""
    lib = idata.dx_libraries(cc.install("wc110")[1])[1]
    archive = lib.read_bytes()
    members = idata.member_index(lib)
    for (t,name),address in public.items():
        if not t.startswith("dinput/"):
            continue
        h = members[name]
        data = archive[h+60:h+60+int(archive[h+48:h+58])]
        require(data[:4]==b"L\x01\x01\0" and data[20:28]==b".text\0\0\0", "SDK header")
        table,num = struct.unpack_from("<II", data, 8)
        size,start,rel = struct.unpack_from("<III", data, 36)
        base = bases[t,1]
        require(address==base+size-24, "SDK data format offset")
        for j in range(struct.unpack_from("<H",data,52)[0]):
            off,index,typ = struct.unpack_from("<IIH",data,rel+10*j)
            require(typ==6 and index<num and off+4<=size, "SDK DIR32")
            zero,k = struct.unpack_from("<II",data,table+18*index)
            require(not zero and data[start+off:start+off+4]==bytes(4), "SDK relocation")
            external = data[table+18*num+k:].split(b"\0")[0].decode("ascii")
            fixes[base+off] = (external,False,0)


def parse_map(work, report, sources):
    """Join both MAP tables. Reconcile nonempty contributions and every PUBLIC."""
    import runtime
    _, archive, _ = runtime.extract()
    objects = {}
    for i, tu in enumerate(sources):
        p = work / f"u{i}.obj"
        objects[tu] = coff.parse(p.read_bytes()) if "/movie/" in tu else omf.load(p)[0]
    modules, public = [], {}
    for line in report.split("Module          Segment")[0].splitlines():
        if match := re.fullmatch(r"Module: (.+?)\((.+)\)", line):
            lib, member = match.groups()
            if lib.endswith(".obj"):
                key = sources[int(lib[1:-4])]
            elif lib == "movie.lib":
                key, = [k for k,m in objects.items() if m.name == member]
            else:
                key = Path(lib).stem+"/"+member
                if key in archive:
                    objects[key] = archive[key]
            modules.append((key,member))
        elif match := re.fullmatch(r"([0-9a-f]{8})[+* ] +(.+)", line):
            va, name = match.groups()
            require((key,name) not in public, "duplicate MAP symbol "+name)
            public[key,name] = int(va,16)
    require(set(objects) <= {k for k,n in modules}, "unselected object")
    require(len(set(modules)) == len(modules), "duplicate module")
    lines = report.split("Module          Segment")[1].splitlines()[3:]
    owner, bases, pieces = None, {}, []
    it = iter(modules)
    for line in lines:
        if not line:
            break
        fields = line.split()
        seg, cls, a, flags, n = fields[-5:]
        if not line[0].isspace():
            if line.startswith("LINKER MODULE"):
                owner = "linker"
                continue
            owner, member = next(it)
            require(fields[0] == member, f"misaligned MAP {owner} {line}")
            used = set()
        if owner == "linker":
            continue
        a, n = int(a,16), int(n,16)
        require(flags in ("!", "c!"), "MAP flags")
        if owner in objects:
            m = objects[owner]
            require(not m.unsupported and member == m.name, "unsupported "+owner)
            options = [i for i,s in enumerate(m.segments) if s and s.name.split("#")[0]==seg
                       and s.size==n and i not in used]
            require(options, f"{owner} {line}")
            i = options[0]
            used.add(i)
            seg = m.segments[i].name
        else:
            require(owner.startswith("dinput/") and seg == ".text", owner)
            i = 1
        bases[owner,i] = a
        if n and cls != "STACK":
            pieces.append((owner,i,seg,a,n))
    require(next(it,None) is None, "lost module")
    fixes = {}
    for t,m in objects.items():
        for i,s in enumerate(m.segments):
            if s and s.size and s.cls != "DWARF":
                require((t,i) in bases, f"missing {t} {i}")
        for name,i,off,local in m.publics:
            loc = (bases[t,i] if i else 0)+off
            if not local or (t,name) in public:
                require(public.get((t,name))==loc, f"PUBLIC {t} {name} {hx(loc)}")
        for f in m.fixups:
            if m.segments[f.seg].cls == "DWARF":
                continue
            b = bases[t,f.seg] + f.off
            require(f.size()==4 and b not in fixes, f"fixup {b:x}")
            name = m.externs[f.target[1]] if f.target[0]&3==2 else ""
            fixes[b] = (name, f.self_rel, runtime.addend(m,f))
    sdk_fixups(public,bases,fixes)
    return objects, public, bases, pieces, fixes


# These pairing hypotheses are comparison-only. The first seven are the
# remaining TU groups and COFF slots from the open list. The last three
# cover unowned RET and alignment spans in the movie code.
EXTRA = {
    "raster_triangle_clipped_": 0x415540, "draw_shaded_line_": 0x416d00,
    "processor_type_": 0x42db70, "cyrix_type_": 0x42dc90,
    "_movie_timer_elapsed": 0x485ba0, "_movie_io_buffer": 0x485be0,
    "_movie_set_default_vga_timing": 0x485d40, "_movie_timer_noop": 0x485bc0,
    "mve_unused_ret_a_": 0x48a02d, "mve_unused_ret_b_": 0x48b19d,
}


def pair(work, state, fs, objects, pieces, transfer):
    """Construct nonoverlapping oracle and linked intervals independently of raw diff."""
    ts = state["tus"]
    claims = {(r["member"],r["index"]):r["va"] for r in state["runtime-library"]["placements"]}
    # D37 ambiguous names. WLINK extracts two competing jump wrappers.
    claims.update({("clib3r/_istricm",1):0x4793e0, ("clib3r/atoi",1):0x4793f3})
    prefixes = {int(s["end"],16):int(s["va"],16)
                for s in load_json(work/"config/functions.json")["spans"]
                if s["kind"]=="data-in-code" and "owner" not in s}
    pairs = []
    for t,i,seg,b,m in pieces:
        if t.startswith("dinput/"):
            a = {136:0x484ad0,4120:0x484b60}[m]
            pairs.append((a,b,m,m,t,seg,"SDK"))
        elif t.startswith("src/") and seg in ("_TEXT",".text"):
            tu = ts.get(t,{})
            pubs = sorted((o,name) for name,j,o,_ in objects[t].publics if i==j)
            starts = []
            for o,name in pubs:
                row = tu.get("functions",{}).get(name)
                a = int(row["va"],16) if row else int(tu.get("data_map",{}).get(name,"0"),16) or EXTRA[name]
                starts.append((a,o,name,"accepted" if row else "open" if a in fs else "RET"))
            for k,(a,o,name,kind) in enumerate(starts):
                prefix = a-prefixes.get(a,a)
                if prefix:
                    pairs.append((a-prefix,b+o-prefix,prefix,prefix,t,name,"prefix"))
                end = m
                if k+1<len(starts):
                    nxt,no,*_ = starts[k+1]
                    end = no - (nxt-prefixes.get(nxt,nxt))
                size = fs[a]["size"] if a in fs else {0x485bc0:1,0x48a02d:3,0x48b19d:3}[a]
                require(end>o and (kind=="open" or end-o==size),
                        f"unexpected code size {t} {name} {end-o} vs {size}")
                pairs.append((a,b+o,size,end-o,t,name,kind))
            require(sum(r[3] for r in pairs if r[4]==t and b<=r[1]<b+m)==m, "unowned "+t)
        else:
            if t.startswith("src/"):
                # The /Zl object omits .drectve before the literal COMDATs.
                label = f".data#{i+1}" if seg.startswith(".data#") else seg
                if t=="src/main/processor.c":
                    a = 0x495934
                else:
                    d = ts[t]["data"][label]
                    require(d["size"]==m, "data size "+t)
                    a = int(d["va"],16)
                kind = "data"
            else:
                if t=="clib3r/_istrcmp":
                    continue
                a = claims[t,i]
                kind = "runtime"
            pairs.append((a,b,m,m,t,seg,kind))
    thunks = sorted(a for a,f in fs.items() if f["kind"]=="import thunk")
    for j,a in enumerate(thunks):
        pairs.append((a, transfer+6*j, 6, 6, "linker", "transfer", "thunk"))
    for idx in (0,1):
        end = 0
        for r in sorted(pairs,key=lambda r:r[idx]):
            require(end<=r[idx], f"overlap {idx} {r} {end:x}")
            end = r[idx]+r[idx+2]
    return sorted(pairs)



def region(img, v):
    s = img.section_at_rva(v-img.image_base)
    return s.name if s else "outside"


def view(img, v, n):
    if region(img,v)==".bss":
        s = img.section(".bss")
        require(not s.filesize and v+n<=img.image_base+s.rva+s.rawsize, "not zero fill")
        return bytes(n)
    off = img.rva_to_off(v-img.image_base)
    require(off is not None, "not backed "+hx(v))
    return img.data[off:off+n]


def count(x,y):
    return sum(a!=b for a,b in zip_longest(x,y))


def intervals(pairs, idx):
    from bisect import bisect_right
    rows = sorted(pairs,key=lambda r:r[idx])
    starts = [r[idx] for r in rows]

    def lookup(v):
        i = bisect_right(starts,v)-1
        if i>=0 and v<starts[i]+rows[i][idx+2]:
            return rows[i]
    return lookup


def symbol_table(o,l,fs,objects,public,bases,pairs):
    """Use inventory extents for code and next distinct PUBLIC/segment end for data."""
    original,linked = (intervals(pairs,i) for i in (0,1))
    records = []
    def add(t,name,how,a,b,n,m,scope):
        x,y = view(o,a,n) if n else b"",view(l,b,m) if m else b""
        records.append(dict(module=t,symbol=name,basis=how,oracle=hx(a),linked=hx(b),
                            delta=b-a if a is not None else "",oracle_size=n,linked_size=m,
                            different=count(x,y) if n or m else "",extent=scope))
    for t,mod in objects.items():
        for name,i,off,local in mod.publics:
            how = "MAP" if (t,name) in public else "local"
            b = bases[t,i]+off if i else off
            if not i or not mod.segments[i].size:
                a = dict(__Start_XI=0x499be8,__End_XI=0x499c24,
                         __Start_YI=0x499c24,__End_YI=0x499c36).get(name)
                add(t,name,how,a,b,0,0,"boundary" if a else "absolute, no PE location")
                continue
            r = linked(b)
            if not r:
                require(t=="clib3r/_istrcmp", name)
                add(t,name,how,0x4793e0,b,5,5,"alternative identity only")
                continue
            a = r[0]+b-r[1]
            if a in fs:
                n = fs[a]["size"]
                m = r[3] if r[6]=="open" else n
                scope = "inventory"
                require(b+m<=r[1]+r[3], "function crosses member")
            else:
                end = min([q for _,j,q,_ in mod.publics if j==i and q>off]+[mod.segments[i].size])
                n = m = end-off
                scope = "zero fill" if region(o,a)==".bss" else "to next public/end"
            add(t,name,how,a,b,n,m,scope)
    for (t,name),b in public.items():
        if t not in objects:
            a,v,_,m,*_ = linked(b)
            add(t,name,"MAP",a+b-v,b,m-(b-v),m-(b-v),"to end of SDK table")
    require(sum(s["basis"]=="MAP" for s in records)==len(public), "MAP coverage")
    save("symbols",records)
    funcs = []
    for a,f in fs.items():
        row = original(a)
        require(row, "unpaired function "+hx(a))
        x,y,_,m,t,key,kind = row
        b,n = y+a-x,f["size"]
        m = m if kind=="open" else n
        if kind=="thunk":
            key = next(name for _,name,va in o.imports() if va==o.u32_va(a+2))
        if kind=="runtime":
            key = "/".join(f.get("names",[])) or key
        level = ("open" if f["kind"] in ("function","asm") and kind!="accepted"
                 else kind)
        require(a+n<=x+row[2] and b+m<=y+row[3], "function extent")
        funcs.append(dict(oracle=hx(a),linked=hx(b),delta=b-a,module=t,symbol=key,
                          group=level,oracle_size=n,linked_size=m,different=count(view(o,a,n),view(l,b,m))))
    save("functions",funcs)
    return funcs


def gap_type(o, sec, pos, end, after, objects):
    if sec=="AUTO":
        require(not any(view(o,pos,end-pos)), f"nonzero code gap {pos:x}")
        return "AUTO fill"
    if not after:
        return "DGROUP file fill" if sec=="DGROUP" else "BSS tail"
    if sec==".bss":
        return "BSS gap"
    t,key = after[4:6]
    if t in objects:
        s, = [s for s in objects[t].segments if s and s.name==key]
        align = s.align if objects[t].dialect=="coff" else objcert.alignment(s)
        if objcert.align(pos,align)==end and not any(view(o,pos,end-pos)):
            return "data alignment"
    return "unpaired DGROUP"


def gaps(o,l,pairs,objects,next_istrcmp):
    rows = []
    for idx,img in enumerate((o,l)):
        for sec in ("AUTO","DGROUP",".bss"):
            s = img.section(sec)
            pos = img.image_base+s.rva
            stop = pos+s.rawsize
            for r in sorted((p for p in pairs if region(img,p[idx])==sec),
                            key=lambda p:p[idx])+[None]:
                end = r[idx] if r else stop
                if end>pos:
                    if idx==0:
                        label = gap_type(o,sec,pos,end,r,objects)
                    elif sec=="AUTO" and pos<=next_istrcmp<end:
                        label = "alignment and extra strcmpi"
                    else:
                        label = "linked slack"
                    rows.append(dict(side="link" if idx else "oracle",section=sec,
                                     start=hx(pos),end=hx(end),size=end-pos,kind=label,
                                     nonzero=sum(bool(x) for x in view(img,pos,end-pos)),
                                     next_module=r[4] if r else ""))
                require(end>=pos, "section overrun")
                if r:
                    pos=end+r[2+idx]
    save("gaps",rows)
    return rows


def placement(r, extra, first):
    a,b,n,m,t,key,kind = r
    if a>=0x490000:
        if t=="src/asm/mve_decode.asm":
            return "movie DATA order"
        if key=="CONST":
            return "CONST placement"
        if kind=="runtime":
            return "runtime data placement"
        return "game data placement"
    if kind=="runtime":
        return "runtime code placement"
    if kind=="SDK":
        return "SDK placement"
    if kind=="thunk":
        return "transfer placement"
    if "mve_" in t:
        return "movie code placement"
    if t in extra:
        return "appended units"
    if a<first:
        return "early size shift"
    return "downstream game shift"


def rel_entries(img):
    """Relocation stream ownership, including block headers and ABSOLUTE entries."""
    data = img.section_bytes(".reloc")
    labels, index = [], {}
    p = 0
    while p<img.dirs[5][1]:
        page,size = struct.unpack_from("<II",data,p)
        labels.extend(["block header"]*8)
        for k in range(p+8,p+size,2):
            entry = struct.unpack_from("<H",data,k)[0]
            v = img.image_base+page+(entry&4095)
            if entry:
                require(entry>>12==3 and v not in index, "unsupported relocation")
                index[v] = k
            labels.extend([v if entry else "ABSOLUTE padding"]*2)
        p += size
    require(set(index)==img.reloc_sites() and p==img.dirs[5][1], "directory")
    return labels+["file fill"]*(len(data)-p),index


def headers(o,l):
    fields = []
    for field in ("e_lfanew","timestamp","linker","size_code","size_idata","size_udata",
                  "entry_rva","size_image","checksum","stack_reserve","subsystem"):
        fields.append((field,getattr(o,field),getattr(l,field)))
    fields.append(("relocation directory",o.dirs[5],l.dirs[5]))
    for s in o.sections:
        for field in ("rva","rawsize","rawoff","extent"):
            fields.append((s.name+" "+field,getattr(s,field),getattr(l.section(s.name),field)))
    result = []
    for i in range(o.size_headers):
        j = i-o.e_lfanew
        if j<0:
            label = "DOS stub and offset"
        elif o.data[i]==l.data[l.e_lfanew+j]:
            label = "PE header shift"
        elif 8<=j<12:
            label = "timestamp"
        elif 40<=j<44:
            label = "entry point"
        else:
            label = "PE sizes and offsets"
        result.append(label)
    return result,fields



def deltas(o,l,units):
    """Split each VA delta by prefix sums, without changing either image."""
    for sec in ("AUTO","DGROUP",".bss"):
        rows = [r for r in units if r["section"]==sec]
        original = o.image_base+o.section(sec).rva
        linked = l.image_base+l.section(sec).rva
        prior = 0
        for r in rows:
            r["origin_delta"] = linked-original
            r["order_delta"] = -prior
            r["gap_delta"] = -(int(r["oracle"],16)-original-prior)
            prior += r["oracle_size"]
        prior = width = 0
        for r in sorted(rows,key=lambda x:x["linked"]):
            r["order_delta"] += prior
            r["width_delta"] = width
            r["gap_delta"] += int(r["linked"],16)-linked-prior-width
            prior += r["oracle_size"]
            width += r["linked_size"]-r["oracle_size"]
            require(sum(r[k+"_delta"] for k in ("origin","order","width","gap"))==r["delta"],
                    "displacement accounting")


def analyze(o,l,pairs,fx,undef,db,gaprows,extra):
    """Classify the two origins of each mismatch: payload at own position, then layout."""
    first = min(a for a,_,_,_,t,_,_ in pairs if t in extra)
    oslots,osites = rel_entries(o)
    _,lsites = rel_entries(l)
    lookup = intervals(pairs,0)
    bysite, matched, reasons, own = {},set(),{},Counter()
    unitrows, und, stats = [],{},Counter()
    first_undef = {}
    endpoints = {a+n:b+m for a,b,n,m,_,_,_ in pairs}
    slots = {va for _,_,va in o.imports()}
    require(o.imports()==l.imports(), "IAT drift")
    for name in sorted(undef):
        und[name] = dict(name=name, catalog=hx(db.get(name)), section=region(o,db[name]) if name in db else "",
                         direct=0, relative=0, in_open=0, aligned_diff=0, measured_base="")
    for site,(name,rel,add) in fx.items():
        if name in undef and site not in lsites:
            und[name]["relative" if rel else "direct"] += 1
            require(l.u32_va(site)==add%2**32, f"unexpected unresolved operand {name}")
        else:
            require((site in lsites)!=rel, "fixup type drift")
    for row in gaprows:
        if row["side"]!="oracle" or row["section"]==".bss":
            continue
        a = int(row["start"],16)
        for v in range(a,a+row["size"]):
            reasons[v] = row["kind"]
            if v in osites:
                bysite[v] = "unpaired data"
    for r in pairs:
        a,b,n,m,t,key,kind = r
        sec = region(o,a)
        require(region(l,b)==sec,"section changed")
        movement = placement(r,extra,first)
        x,y = view(o,a,n),view(l,b,m)
        diff = count(x,y)
        oo = sum(a+j in osites for j in range(n))
        ll = sum(b+j in lsites for j in range(m))
        unitrows.append(dict(oracle=hx(a),linked=hx(b),delta=b-a,module=t,symbol=key,kind=kind,
                             section=sec,oracle_size=n,linked_size=m,different=diff,
                             oracle_sites=oo,linked_sites=ll,placement=movement if a!=b else "same"))
        if sec==".bss":
            require(oo==ll==0,"BSS reloc")
            continue
        fields = {}
        if kind=="open":
            for j in range(n):
                if a+j in osites:
                    bysite[a+j] = "open code"
            for j in range(m):
                if b+j in fx and b+j not in lsites and fx[b+j][0] in undef:
                    und[fx[b+j][0]]["in_open"] += 1
            own["open bodies"] += diff
        else:
            for j in range(n):
                v,w = a+j,b+j
                if kind=="thunk" and v in osites:
                    name,rel,add = "",False,0
                elif w in fx:
                    name,rel,add = fx[w]
                else:
                    require(v not in osites and w not in lsites, f"unexplained site {v:x}")
                    continue
                require(j+4<=n and (v in osites)!=rel,"unexpected site "+hx(v))
                src,dst = o.u32_va(v),l.u32_va(w)
                target = (src+(v+4 if rel else 0))%2**32
                got = (dst+(w+4 if rel else 0))%2**32
                where = region(o,target)
                changes = count(x[j:j+4],y[j:j+4])
                if not rel and w not in lsites:
                    require(name in undef,"missing HIGHLOW "+hx(v))
                    rec = und[name]
                    rec["aligned_diff"] += changes
                    base = (target-add)%2**32
                    first_undef.setdefault(name,set()).add(base)
                    reason = "undefined "+where
                    bysite[v] = reason
                    stats[reason] += 1
                else:
                    predicted = None
                    if target in slots:
                        predicted = target
                    elif name=="__End_YI":
                        predicted = endpoints[target]
                    else:
                        for off in (0,add):
                            base = (target-off)%2**32
                            dest = lookup(base)
                            if dest:
                                predicted = (dest[1]+base-dest[0]+off)%2**32
                                if predicted==got:
                                    break
                    require(predicted==got, f"target {v:x} {target:x} {got:x} {name}")
                    reason = "relative code" if rel else "absolute "+where
                    stats[reason] += 1
                    if not rel:
                        matched.add(w)
                        bysite[v] = "retained in place" if v==w else "transported"
                for k in range(j,j+4):
                    require(k not in fields,"overlapping operands")
                    fields[k] = reason
        for j in range(n):
            if j<m and x[j]==y[j]:
                reasons[a+j] = movement
            elif kind=="open":
                reasons[a+j] = "open bodies"
            else:
                reason = fields.get(j)
                if reason is None:
                    require(kind=="SDK",f"non-fixup residue {a+j:x}")
                    reason = "SDK mouse flags"
                own[reason] += 1
                reasons[a+j] = reason
    require(bysite.keys()==osites.keys(),"relocation attribution")
    for name,vals in first_undef.items():
        rec = und[name]
        rec["measured_base"] = " ".join(hx(v) for v in sorted(vals))
        if not rec["section"]:
            rec["section"] = region(o,min(vals))
    for rec in und.values():
        v = rec["catalog"] or rec["measured_base"]
        require(rec["direct"]+rec["relative"], "unaccounted W1028")
        r = lookup(int(v,16)) if v else None
        rec["inside_pair"] = r[4] if r else ""
    save("undefined",list(und.values()))
    deltas(o,l,unitrows)
    save("pairs",unitrows)
    # Exact conservation across both ordered relocation streams.
    require(len(lsites)-len(matched)==sum(u["linked_sites"] for u in unitrows if u["kind"]=="open"),
            "extra relocation outside opens")
    reloc = ["reloc "+(bysite[v] if isinstance(v,int) else v) for v in oslots]
    return reasons,reloc,dict(operands=stats,own_position_diffs=own,
                             oracle_sites=Counter(bysite.values()),linked_sites=len(lsites),
                             linked_open=len(lsites)-len(matched),
                             common_site_addresses=len(osites.keys() & lsites.keys()),
                             undefined=len(undef),undefined_sites=sum(r["direct"]+r["relative"] for r in und.values()))


def compare(o,l,reasons,reloc):
    """Two complete partitions. Section-relative and raw file offsets never mix."""
    header,fields = headers(o,l)
    rows,summary,flat = [],{},Counter()
    require(not pe.census(o)[1] and not pe.census(l)[1], "gaps or overlay")
    require(o.size_headers==l.size_headers and len(o.data)>=len(l.data),"file order")
    for sec in ["headers"]+[s.name for s in o.sections]:
        if sec=="headers":
            x,y = o.data[:o.size_headers],l.data[:l.size_headers]
            labels,off = header,0
        else:
            s = o.section(sec)
            x,y = o.section_bytes(sec),l.section_bytes(sec)
            off = s.rawoff
            if sec==".reloc":
                labels = reloc
            elif sec==".idata":
                require(x==y and s.rawoff==l.section(sec).rawoff,"import drift")
                labels = ["imports"]*len(x)
            else:
                labels = [reasons[o.image_base+s.rva+j] for j in range(len(x))]
        require(len(y)<=len(x)==len(labels),"uncovered section")
        counts = Counter()
        for j,why in enumerate(labels):
            section_diff = j>=len(y) or x[j]!=y[j]
            file_diff = off+j>=len(l.data) or x[j]!=l.data[off+j]
            if not (section_diff or file_diff):
                continue
            if section_diff:
                counts[why] += 1
            else:
                why = "raw offset only"
            if file_diff:
                flat[why] += 1
            mode = "both" if section_diff and file_diff else "section" if section_diff else "file"
            if rows and rows[-1]["file_offset"]+rows[-1]["length"]==off+j and (
                    rows[-1]["section"],rows[-1]["cause"],rows[-1]["view"])==(sec,why,mode):
                rows[-1]["length"]+=1
            else:
                rows.append(dict(section=sec,file_offset=off+j,section_offset=j,length=1,cause=why,view=mode))
        require(sum(counts.values())==count(x,y),sec)
        summary[sec] = dict(oracle=len(x),linked=len(y),different=count(x,y),causes=counts)
    require(sum(flat.values())==count(o.data,l.data),"flat mismatch")
    save("differences",rows)
    return dict(sections=summary,raw_causes=flat,raw_different=sum(flat.values()),
                section_different=sum(s["different"] for s in summary.values()),headers=fields)


def diagnose(work):
    OUT.mkdir(exist_ok=True,parents=True)
    state = load_json(work/"recovery.json")
    fs = {int(f["va"],16):f for f in load_json(work/"config/functions.json")["functions"]}
    catalog = load_json(work/"config/symbols.json")["symbols"]
    sources = load_json(work/"sources.json")
    order = sorted(sources,key=lambda k:sources[k]["first"])
    extra = set(order)-load_json(idata.RESEARCH/"inputs.json")["sources"].keys()
    report = (work/"image.map").read_text(encoding="latin-1")
    undef = set(undefined((work/"image.log").read_text(encoding="latin-1")))
    transfer = idata.transfer(report)
    o,l = pe.load("mdkd3d"),pe.PE((work/"image.exe").read_bytes())
    db = symbols.bindings(o,fs,state,catalog=catalog)
    objects,public,bases,pieces,fx = parse_map(work,report,order)
    pairs = pair(work,state,fs,objects,pieces,transfer)
    funcs = symbol_table(o,l,fs,objects,public,bases,pairs)
    gs = gaps(o,l,pairs,objects,public["clib3r/_istrcmp","strcmpi_"])
    reasons,reloc,stats = analyze(o,l,pairs,fx,undef,db,gs,extra)
    results = compare(o,l,reasons,reloc)
    results.update(stats,revision=REV,oracle=sha256_bytes(o.data),linked=sha256_bytes(l.data),
                   map_publics=len(public),order=order,transfer=hx(transfer))
    dump_json(OUT/"summary.json",results)
    print(results["raw_different"], "file differences,",results["section_different"],
          "by section,",len(funcs),"functions")


if __name__=="__main__":
    diagnose(rebuild())

