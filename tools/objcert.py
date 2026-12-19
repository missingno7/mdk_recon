"""D32 object and segment proof. Only fresh gate inputs can establish a claim."""
import csv
import os
import re
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path

import cc
import funcmap
import libscan
import object_data
import omf
import pe
import symbols
from common import ROOT, dump_json, load_json, scratch, sha256_bytes, sha256_file

PAIR = ("src/asm/pixel_lookup.asm", "src/asm/scan_words.asm")
# Publication allowlist only. These limits never enter placement or linking.
# Each tuple is (logical segment, primary VA, payload length, incoming fill).
REVIEWED = {
    "src/main/mdkinit.c": [("_TEXT",0x4240a0,1180,13),("CONST",0x494a0c,382,0)],
    "src/asm/raster_float.asm": [("_TEXT",0x40f9c0,493,1)],
    "src/main/password.c": [("_TEXT",0x42c540,3290,3),("CONST",0x49567c,535,0)],
    "src/d3d/d3d_overlay.c": [("_TEXT",0x472610,280,4)],
    "src/main/draw_scan.c": [("_TEXT",0x40e720,69,1)],
    "src/main/fade.c": [("_TEXT",0x4148b0,251,8)],
    "src/main/mdkfopen.c": [("_TEXT",0x4235c0,2771,0),("CONST",0x4949c4,72,1)],
    "src/main/message.c": [("_TEXT",0x425400,1184,8),("CONST",0x494f14,24,0),
                           ("_BSS",0x57ec90,144,0)],
    "src/main/pause.c": [("_TEXT",0x42d220,429,6),("_DATA",0x4913bc,16,0),("CONST",0x495894,7,1)],
    "src/asm/masked_pixel.asm": [("_TEXT",0x416260,81,0)],
    "src/asm/pixel_lookup.asm": [("_TEXT",0x45d800,187,9)],
    "src/asm/scale_words.asm": [("_TEXT",0x470b40,635,9)],
    "src/asm/scan_words.asm": [("_TEXT",0x45d8c0,382,5)],
    "src/main/memblock.c": [("_TEXT",0x4250b0,840,4),("CONST",0x494e18,252,2)],
    "src/main/setup_stub.c": [("_TEXT",0x430ce0,7,8)],
    "src/main/strmatch.c": [("_TEXT",0x43a040,210,10)],
    "src/main/trig.c": [("_TEXT",0x440220,222,3),("CONST",0x496be4,48,0)],
    "src/share/derivs.c": [("_TEXT",0x40a790,585,12),("CONST",0x49362c,16,3)],
    "src/share/gifread.c": [("_TEXT",0x41f630,2562,3),("CONST",0x494764,35,0)],
    "src/share/ray_test.c": [("_TEXT",0x42de60,505,7)],
    "src/share/wintime.c": [("_TEXT",0x46f440,19,13)],
}
MEMBERS = {
    "segdefns": (135184, "a41001d658b258e967f1bf99187c39aacdea7a5b74cde8ce39e1bf5dbb596980"),
    "hugeval": (296624, "bcb8ed6519d21c00a6372a29a3a63529690f490e233c30075034633551464180"),
    "timeutil": (26784, "d214e77f11833bfc3e96d98ba77950e0c2587826439b736257b7b617f7d6980e"),
}
IMPORTS = {
    "kernel32.lib": "095f231e13cb3e6a6c4913d33ca8048506011034c89774b6ba0857466abba3cf",
    "user32.lib": "5badb752dbcd6355a666d5b88aa9fd5e27291c16edc76f1b5258468d994f1809",
}


class Unresolved(ValueError):
    """No certificate for this scope."""


def require(test, reason):
    if not test:
        raise Unresolved(reason)


def alignment(seg):
    n = {1:1, 2:2, 3:16, 4:256, 5:4}.get(seg.align)
    require(n and seg.use32 and seg.combine == 2, "unsupported SEGDEF")
    return n


def align(va, n):
    return (va+n-1)//n*n


def extent(img, lo, hi, data, sites=()):
    require(hi > lo and len(data) == hi-lo, "missing or extra bytes (including fill)")
    have = sorted((v,t) for v,t in img.relocs() if t and lo-3 <= v < hi)
    require(have == sorted((v,3) for v in sites), "relocation sites differ")
    require(img.read_va(lo, hi-lo) == data, f"byte mismatch at extent {lo:08x}")


def fill(img, end, va, n):
    require(align(end,n) == va, "misplaced contribution or excess fill")
    if end != va:
        extent(img,end,va,bytes(va-end))
    return va-end


def check_run(img, start, end, expected, placed, linked):
    """Check a complete relocation-free run. MAP offsets are observations only."""
    # expected comes from independent boundaries, never the link under test.
    require([p[0] for p in placed] == [p[0] for p in expected], "wrong contribution order")
    require(placed == expected, "moved or resized contribution")
    extent(img,start,end,linked)
    cursor = 0
    for _,offset,size in placed:
        require(size>0 and cursor<=offset and not any(linked[cursor:offset]), "overlap or nonzero fill")
        cursor = offset+size
    require(cursor==end-start, "unowned tail")


def relocate(mod, bases, db, img, tu):
    """Resolve the entire OMF payload at once, including private and data fields."""
    contents = {i:bytearray(mod.segments[i].data) for i in bases}
    publics = {n:(i,o) for n,i,o,_ in mod.publics}
    sites = defaultdict(list)
    used = set()
    for f in mod.fixups:
        i,k = f.seg,f.off
        field = {(i,j) for j in range(k,k+4)}
        require(i in bases and f.loc in (9,13) and f.frame and f.frame[0]==1
                and mod.groups[f.frame[1]][0]=="FLAT" and not used & field
                and 0 <= k <= len(contents[i])-4, "unsupported or overlapping fixup")
        used.update(field)
        method,d = f.target
        add = int.from_bytes(contents[i][k:k+4],"little") + f.disp
        name = mod.target_name(f)
        if method & 3 == 2 and name not in publics:
            if name.startswith("__imp_"):
                target = symbols.import_va(img,name)
            else:
                scoped = symbols.scoped(tu,name)
                key = scoped if scoped in db else name
                target = db.get(key) if db.status.get(key) in ("matched","confirmed","lib","import") else None
            require(target is not None, "unresolved relocation target "+name)
            target += add
        else:
            if method & 3 == 2:
                d,offset = publics[name]
                add += offset
            else:
                require(method & 3 == 0, "unsupported target method")
            add &= 0xffffffff
            if (bases[i]+k==object_data.MSG_STORE and name=="_msg" and method==6
                    and bases.get(d)==0x57ec90 and add==0xffffffff
                    and object_data.message_store(img,tu,mod,d)):
                add = -1
            require(d in bases and add < mod.segments[d].size, "unplaced local target")
            target = bases[d]+add
        site = bases[i]+k
        if f.self_rel:
            target -= site+4
        else:
            sites[i].append(site)
        contents[i][k:k+4] = (target & 0xffffffff).to_bytes(4,"little")
    return contents,sites


def membership(funcs, strict):
    # The partition restricts reconstructed TU scope. Never pass it to WLINK.
    path = ROOT/"research/tumap/functions.csv"
    require(sha256_file(path)=="e50b962015b6b7c0f7c52b3b63001986345a213701131ce2c1e17b9ad43527e5",
            "review changed TU membership before using D32")
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig",newline="") as stream:
        for r in csv.DictReader(stream):
            v,name = int(r["va"],16),r["tu_name"]
            # The two splits documented in research/image1.
            if name=="d3d_device" and v>=0x472df0:
                name = "d3d_init"
            if name=="mve_player" and v>=0x487720:
                name = "mve_context"
            groups[name].append(v)
    # D36 delta to the frozen partition. Keep new holds inside the
    # surrounding source ranges without expanding any certified scope.
    for v in (0x4877b4, 0x487980):
        groups["mve_context"].remove(v)
    for name, additions in (("mve_setup", [0x485ba0]), ("mve_player", [0x485ed0, 0x485ef0])):
        groups[name] = sorted(groups[name] + additions)
    # D55: the frozen singleton was a runtime callback, never a game TU.
    require(groups.pop("matherr_bridge", None)==[0x48420e]
            and funcs[0x48420e]["kind"]=="runtime-library", "changed D55 partition")
    starts = [v for vs in groups.values() for v in vs]
    require(starts==sorted(v for v,f in funcs.items() if f["kind"] in ("function","asm")),
            "TU partition disagrees with inventory")
    for name,vs in groups.items():
        require(all(Path(strict.rows[v][0]).stem==name for v in vs if v in strict),
                "accepted TU disagrees with membership "+name)
    return groups


def prefix_start(funcs,v):
    f = funcs[v]
    return v-f.get("leading_table",f.get("leading_aggregate",0))


def incoming_reference(img,funcs,vs,base,stop):
    """Re-decode a field outside the contribution, independent of the link."""
    sites = img.reloc_sites()
    for v in vs:
        for field in funcs[v]["callers"]:
            pc = int(field,16)
            if pc+5<=base or pc>=stop:
                target = (pc+5+img.u32_va(pc+1)) & 0xffffffff
                if (img.read_va(pc,1)==b"\xe8" and target==v
                        and sites.isdisjoint(range(pc-3,pc+5))):
                    return dict(kind="call",site=pc,target=v)
        for field in funcs[v]["ptr_refs"]:
            pc = int(field,16)
            if (pc+4<=base or pc>=stop) and pc in sites and img.u32_va(pc)==v:
                return dict(kind="HIGHLOW",site=pc,target=v)
    raise Unresolved("no external reference to an object PUBLIC")


def initialized(mod,i):
    seg = mod.segments[i]
    return (len(seg.covered)==seg.size and all(seg.covered)
            and sum(n for j,_,n in mod.chunks if i==j)==seg.size)


def game_layout(tu, state, objects, strict, funcs, groups, paths, padding, img):
    """Check boundaries independently of closure. This alone proves no payload."""
    mod,_ = objects[tu]
    entry = state["tus"][tu]
    name = Path(tu).stem
    order = list(groups)
    index = order.index(name)
    vs = groups[name]
    require(all(v in strict and strict.rows[v][0]==tu for v in vs), "missing STRICT inventory start")
    require(mod.dialect=="intel" and not (mod.comdefs or mod.weak or mod.comdat_index or mod.unsupported),
            "unsupported object format or selection")
    require(vs[0] not in strict.held, "held object boundary")
    segs = {s.name:i for i,s in enumerate(mod.segments) if s and s.size}
    require(len(segs)==sum(bool(s and s.size) for s in mod.segments)
            and "_TEXT" in segs and mod.segments[segs["_TEXT"]].cls=="CODE"
            and segs.keys()-{"_TEXT"}==entry.get("data",{}).keys()
            and segs.keys() <= {"_TEXT","CONST","_DATA","_BSS"}, "unproven or extra contribution")
    si = segs["_TEXT"]
    text = mod.segments[si]
    pubs = {n:o for n,i,o,_ in mod.publics if i==si}
    require(len({n for n,_,_,_ in mod.publics})==len(mod.publics), "ambiguous PUBLIC")
    require(pubs.keys()==entry["functions"].keys(), "extra or missing code PUBLIC")
    require(0 < index < len(order)-1, "no surrounding code witnesses")
    prev = groups[order[index-1]][-1]
    nxt = groups[order[index+1]][0]
    before = int(funcs[prev]["end"],16)
    base = prefix_start(funcs,vs[0])
    stop = int(funcs[vs[-1]]["end"],16)
    after = prefix_start(funcs,nxt)
    incoming = fill(img,before,base,alignment(text))
    require(not incoming or (before,base) in padding, "incoming gap not inventory padding")
    require(stop==after or (stop,after) in padding, "unexplained following gap")
    successor = paths.get(order[index+1])
    lookahead = None
    if successor:
        tail = [s for s in objects[successor][0].segments if s and s.name=="_TEXT" and s.size]
        require(len(tail)==1, "unsupported following segment")
        fill(img,stop,after,alignment(tail[0]))
    else:
        # No ownership of this gap. Check the following boundary directly.
        lookahead = incoming_reference(img,funcs,[nxt],base,int(funcs[nxt]["end"],16))
        if stop!=after:
            extent(img,stop,after,bytes(after-stop))
    cursor = base
    for v in vs:
        row = strict.rows[v][1]
        require(row["status"]=="STRICT" and row["diff_base"]==cursor
                and v-pubs[row["name"]]==base and not row["provisional_placements"],
                "inconsistent PUBLIC displacement or code gap")
        cursor = v+row["size"]
    require(cursor==stop==base+text.size, "incomplete code partition")
    reference = incoming_reference(img,funcs,vs,base,stop)
    bases = {si:base}
    fills = {si:incoming}
    neighbors = {}
    for key,rec in entry.get("data",{}).items():
        i = segs[key]
        s = mod.segments[i]
        va = int(rec["va"],16)
        require(s.size==rec["size"] and object_data.inside(img,s,va)
                and any(g and g[0]=="DGROUP" and key in g[1] for g in mod.groups),
                "data placement or group")
        require(rec["sites"], "no independent data-site anchor")
        if object_data.bss(s):
            object_data.check_bss_layout(img,mod,va,s.size)
        # Bridge only rebuilt units that emit no contribution in this segment.
        for step in (-1,1):
            for j in range(index+step, len(order) if step==1 else -1, step):
                peer = paths.get(order[j])
                require(peer is not None, "unknown "+key+" neighbor "+order[j])
                other = objects[peer][0]
                adjacent = [p for p in other.segments if p and p.name==key and p.size]
                if not adjacent:
                    continue
                witness = state["tus"][peer].get("data",{}).get(key)
                require(len(adjacent)==1 and witness and witness["size"]==adjacent[0].size,
                        "unplaced "+key+" neighbor "+peer)
                address = int(witness["va"],16)
                neighbors.setdefault(key,[]).append(dict(tu=peer,va=address,size=witness["size"]))
                if step<0:
                    fills[i] = fill(img,address+witness["size"],va,alignment(s))
                else:
                    fill(img,va+s.size,address,alignment(adjacent[0]))
                break
            else:
                raise Unresolved("missing data boundary")
        bases[i] = va
    witnesses = dict(preceding_start=prev,following_start=nxt,reference=reference,data_neighbors=neighbors,
                     held_internal=sorted(strict.held.intersection(vs)),following_reference=lookahead)
    return bases,fills,witnesses


def game_object(tu, state, objects, strict, funcs, groups, paths, padding, img, db):
    vs = groups[Path(tu).stem]
    require(all(v in strict for v in vs), "missing STRICT inventory start")
    require(not strict.pending.intersection(vs), "pending binding")
    mod,raw = objects[tu]
    entry = state["tus"][tu]
    bases,fills,witnesses = game_layout(tu,state,objects,strict,funcs,groups,paths,padding,img)
    contents,sites = relocate(mod,bases,db,img,tu)
    parts = []
    for i,va in bases.items():
        seg = mod.segments[i]
        if object_data.bss(seg):
            require(not any(seg.covered) and not any(f.seg==i for f in mod.fixups), "BSS payload")
        else:
            require(initialized(mod,i), "uncovered or overlapping bytes")
        extent(img,va,va+seg.size,contents[i],sites[i])
        anchors = entry.get("data",{}).get(seg.name,{}).get("sites",[])
        if tu==object_data.MESSAGE and seg.name=="_BSS":
            anchors = [p for p in anchors if img.u32_va(int(p,16))==va]
            require(anchors==sorted(f"{p:08x}" for p in object_data.MSG_STARTS),
                    "missing direct message anchors")
        parts.append(dict(segment=seg.name,va=va,size=seg.size,alignment=alignment(seg),
                          fill_before=fills[i],highlow=sites[i],sha256=sha256_bytes(contents[i]),
                          data_anchors=anchors))
    return dict(contributions=parts,fixups=len(mod.fixups),functions=len(vs),
                object_sha256=sha256_bytes(raw),**witnesses)


def link(files, runtime=False):
    """No placement directives, oracle addresses, undefined externals or input MAP."""
    cfg,w = cc.install("wc110")
    libraries = []
    hashes = {}
    if runtime:
        libraries = cfg["runtime"] + ["lib386/nt/nt.lib"] + ["lib386/nt/"+n for n in IMPORTS]
        for lib in libraries:
            hashes[lib] = sha256_file(w/lib)
            require(hashes[lib]==cfg["key_files"].get(lib,IMPORTS.get(Path(lib).name)), "unlocked library")
    lines = ["format windows nt","option nodefaultlibs,quiet,verbose,map=run.map,stack=80000",
             "name run.exe"] + ["file "+n for n in files] + ["library "+str(w/p) for p in libraries]
    with tempfile.TemporaryDirectory(dir=scratch()) as work:
        td = Path(work)
        for name,data in files.items():
            (td/name).write_bytes(data)
        (td/"run.lnk").write_text("\n".join(lines)+"\n",encoding="ascii")
        env = dict(SYSTEMROOT=os.environ["SYSTEMROOT"],TMP=work,TEMP=work,WATCOM=str(w),
                   PATH=str(w/"binnt")+";"+str(w/"binw"))
        run = subprocess.run([w/"binnt/wlink.exe","@run.lnk"],cwd=td,env=env,
                             capture_output=True,timeout=25)
        log = (run.stdout+run.stderr).decode("latin-1").strip()
        require(run.returncode==0 and (not log or (not runtime and
                log=="Warning! W1023: no starting address found, using 00401000")), "link failed "+log)
        result = pe.PE((td/"run.exe").read_bytes())
        report = (td/"run.map").read_text(encoding="latin-1")
    return result,report,dict(wlink=cfg["key_files"]["binnt/wlink.exe"],response=lines,
                              libraries=hashes,diagnostics=log)


def observe(report,segment,cls,group,size):
    matches = re.findall(rf"^{segment}\s+{cls}\s+{group}\s+([0-9a-f]+)\s+([0-9a-f]+)$",
                         report,re.M)
    require(len(matches)==1 and int(matches[0][1],16)==size, "link segment extent")
    base = int(matches[0][0],16)
    placed = []
    owner = None
    for line in report.split("Module          Segment")[-1].splitlines():
        fields = line.split()
        if line and not line[0].isspace():
            owner = fields[0]
        if len(fields)>=5 and fields[-5:-3]==[segment,cls]:
            require(fields[-2]=="!", "unexpected MAP flags")
            if int(fields[-1],16):
                placed.append((owner,int(fields[-3],16)-base,int(fields[-1],16)))
    return base,placed


def public(report,module,name,va):
    regex = r"^Module: "+re.escape(module)+r"\n((?:[0-9a-f]{8}[+* ] +[^\n]+\n)+)"
    block = re.findall(regex,report,re.M)
    require(len(block)==1 and re.findall(r"^([0-9a-f]{8})[+* ] +"+re.escape(name)+r"$",block[0],re.M)
            == [f"{va:08x}"], "wrong MAP owner or address "+name)


def pair(img,objects,strict):
    start,stop = 0x45d800,0x45da3e
    require({0x45d770,0x45da40} <= strict, "missing pair neighbors")
    sibling = pe.load("mdk3dfx")
    require(sibling.section_bytes("AUTO").count(img.read_va(start,574))==1, "ambiguous sibling run")
    extent(sibling,0x46f460,0x46f69e,img.read_va(start,574))
    for tu in PAIR:
        require(not objects[tu][0].fixups, "pair is no longer relocation-free")
    p,report,proof = link({"a.obj":objects[PAIR[0]][1],"b.obj":objects[PAIR[1]][1]})
    base,rows = observe(report,"_TEXT","CODE","AUTO",574)
    require(not p.dirs[5][1] and [n for n,_,_ in rows]==["unit.asm"]*2, "unexpected pair link")
    public(report,"a.obj(unit.asm)","blit_skull_row_",base)
    public(report,"a.obj(unit.asm)","pixel_lookup_opaque_",base+96)
    public(report,"b.obj(unit.asm)","draw_scan_pixels_",base+192)
    placed = [(tu,o,n) for tu,(_,o,n) in zip(PAIR,rows)]
    check_run(img,start,stop,[(PAIR[0],0,187),(PAIR[1],192,382)],placed,p.read_va(base,574))
    return dict(start=start,end=stop,sibling_start=0x46f460,placed=placed,link=proof,link_base=base,
                sha256=sha256_bytes(p.read_va(base,574)))


def references(img,m,names):
    """Locate independent consumers outside DGROUP, then undo OMF addends."""
    si = next(i for i,s in enumerate(m.segments) if s and s.name=="_TEXT")
    pat,mask,fields = libscan.masked_pattern(m,si)
    hits = libscan.find_masked(img.section_bytes("AUTO"),pat,mask)
    require(not m.unsupported and all(m.segments[si].covered) and len(hits)==1,
            "ambiguous library consumer "+m.name)
    base = img.image_base+img.section("AUTO").rva+hits[0]
    require(sorted(v for v,t in img.relocs() if t and base-3<=v<base+len(pat)) ==
            sorted(base+off for off,_,rel in fields if not rel), "consumer site mismatch")
    found = []
    for f in m.fixups:
        name = m.target_name(f)
        if f.seg==si and name in names:
            require(f.loc==9 and not f.self_rel, "unsupported consumer field")
            add = int.from_bytes(pat[f.off:f.off+4],"little")+f.disp
            target = (img.u32_va(base+f.off)-add) & 0xffffffff
            found.append(dict(module=m.name,site=base+f.off,name=name,addend=add,target=target))
    require({r["name"] for r in found}==set(names), "missing reference")
    return found


HEADS = {
    "BEGTEXT": (3,"CODE","AUTO",0x401000,7,2,"___begtext",3),
    "_NULL": (4,"BEGDATA","DGROUP",0x490000,4,16,"__nullarea",0),
}


def group_heads(img,objects,state,m):
    # Establish both bounds before linking. The startup HIGHLOW selects
    # segdefns, including its non-optional DGROUP head in the same member.
    site = img.image_base+img.entry_rva+5
    require(site==0x479751 and img.u32_va(site)==0x401003 and not m.unsupported,
            "startup anchor")
    extent(img,site,site+4,(0x401003).to_bytes(4,"little"),[site])
    for name,(i,cls,group,lo,size,n,sym,off) in HEADS.items():
        s = m.segments[i]
        require(img.image_base+img.section(group).rva==lo and lo%n==0
                and [j for j,t in enumerate(m.segments) if t and t.name==name]==[i]
                and [g[0] for g in m.groups if g and name in g[1]]==([] if group=="AUTO" else [group])
                and (s.cls,s.size,alignment(s))==(cls,size,n)
                and [(p,o) for p,j,o,_ in m.publics if j==i]==[(sym,off)]
                and initialized(m,i) and not any(f.seg==i for f in m.fixups), "invalid "+name)
        for tu,(mod,_) in objects.items():
            require(not any(t and t.name==name and t.size for t in mod.segments),"game "+name)
            for rec in state["tus"][tu].get("data",{}).values():
                v = int(rec["va"],16)
                require(v>=lo+size or v+rec["size"]<=lo,"game overlap "+name)
        extent(img,lo,lo+size,s.data)


def const2(img,objects,state,heads=None):
    cfg,w = cc.install("wc110")
    clib,math = cfg["runtime"][:2]
    calendar = ("___diyr","___dilyr")
    anchors = {"thredwnt":("seg:CONST",),"initrtns":("__Start_XI",),
               "strtod":("__HugeValue",),"math2err":("__HugeValue",),
               "mktime":calendar,"timeutil":calendar}
    mods = {}
    for lib in (clib,math):
        raw = (w/lib).read_bytes()
        require(sha256_bytes(raw)==cfg["key_files"][lib], "library hash")
        for off,m in omf.parse_library(raw):
            if m.name in anchors or m.name in MEMBERS:
                require(m.name not in mods, "ambiguous library member")
                mods[m.name] = m
                if m.name in MEMBERS:
                    _,end = omf.parse_module(raw,off)
                    require(lib==clib and (off,sha256_bytes(raw[off:end]))==MEMBERS[m.name],
                            "changed pinned member "+m.name)
    if heads is not None:
        group_heads(img,objects,state,mods["segdefns"])
    refs = [r for n,names in anchors.items() for r in references(img,mods[n],names)]
    addresses = {}
    for r in refs:
        require(addresses.setdefault(r["name"],r["target"])==r["target"], "conflicting consumer")
    lo,mid,hi = (addresses[n] for n in ("__HugeValue","___diyr","__Start_XI"))
    prev = addresses["seg:CONST"]
    tail = next(s for s in mods["thredwnt"].segments if s and s.name=="CONST")
    require(tail.size==9 and all(tail.covered), "missing CONST tail")
    extent(img,prev,prev+9,tail.data)
    fill(img,prev+9,lo,4)
    require((mid-lo,addresses["___dilyr"]-mid,hi-mid)==(8,26,52), "wrong CONST2 boundaries")
    for tu,(mod,_) in objects.items():
        require(not any(s and s.name=="CONST2" and s.size for s in mod.segments), "game CONST2")
        for rec in state["tus"][tu].get("data",{}).values():
            v = int(rec["va"],16)
            require(v>=hi or v+rec["size"]<=lo, "overlapping game data")
    expected = []
    owners = {"hugeval":(lo,mid,{"__HugeValue":0}),"timeutil":(mid,hi,{"___diyr":0,"___dilyr":26})}
    for name,(va,end,pubs) in owners.items():
        m = mods[name]
        indices = [i for i,s in enumerate(m.segments) if s and s.name=="CONST2"]
        require(len(indices)==1 and not m.unsupported, "missing or ambiguous member segment")
        i = indices[0]
        s = m.segments[i]
        require(s.cls=="DATA" and alignment(s)==4 and va%4==0 and s.size==end-va
                and any(g and g[0]=="DGROUP" and "CONST2" in g[1] for g in m.groups)
                and initialized(m,i) and not any(f.seg==i for f in m.fixups)
                and {n:o for n,j,o,_ in m.publics if j==i}==pubs, "incomplete member "+name)
        extent(img,va,end,s.data)
        expected.append((name,va-lo,end-va))
    source = '#include <stdlib.h>\n#include <time.h>\nint main(void){time(0); strtod("0",0);return 0;}\n'
    with tempfile.TemporaryDirectory(dir=scratch()) as work:
        src = Path(work)/"root.c"
        src.write_text(source,encoding="ascii")
        rc,msg = cc.compile_one(src,src.with_suffix(".obj"))
        require(rc==0,"probe compile "+msg)
        p,report,proof = link({"root.obj":src.with_suffix(".obj").read_bytes()},runtime=True)
    if heads is not None:
        for name,(i,cls,group,start,size,_,sym,off) in HEADS.items():
            base,placed = observe(report,name,cls,group,size)
            public(report,str(w/clib)+"(segdefns)",sym,base+off)
            require(base==p.image_base+p.section(group).rva,"linked group head "+name)
            extent(p,base,base+size,mods["segdefns"].segments[i].data)
            check_run(img,start,start+size,[("segdefns",0,size)],placed,p.read_va(base,size))
            heads[name] = dict(start=start,end=start+size,placed=placed,link_base=base,
                               link=proof,probe=source,startup_site=0x479751,
                               sha256=sha256_bytes(p.read_va(base,size)))
    base,placed = observe(report,"CONST2","DATA","DGROUP",60)
    for name,(va,_,pubs) in owners.items():
        for symbol,offset in pubs.items():
            public(report,str(w/clib)+"("+name+")",symbol,base+va-lo+offset)
    require(not any(t and base-3<=v<base+60 for v,t in p.relocs()), "linked CONST2 site")
    check_run(img,lo,hi,expected,placed,p.read_va(base,60))
    return dict(start=lo,end=hi,placed=placed,pins=MEMBERS,references=refs,probe=source,link=proof,
                link_base=base,sha256=sha256_bytes(p.read_va(base,60)))


def message_bindings(img, state, strict, objects, groups, db):
    """Re-prove the confirmed names at message.c's new BSS and its outgoing boundary.

    No D39 witness credit. Require the exact three single-PUBLIC contributions,
    their complete reader sets, independent peers and both bounding placements.
    """
    units = ["mem","memblock","message","optdispl","opthelp","options"]
    start = list(groups).index("mem")
    require(list(groups)[start:start+len(units)]==units and
            all(v in strict for n in units for v in groups[n]), "incomplete message neighbors")
    def record(tu):
        return state["tus"][tu].get("data",{}).get("_BSS",{})
    left,right = record("src/main/mem.c"),record("src/main/options.c")
    require((left.get("va"),left.get("size"),right.get("va"))==("0057ec48",72,"0057ed40")
            and object_data.check_bss_layout(img,objects["src/main/options.c"][0],0x57ed40,right["size"])==16
            and not any(s and s.name=="_BSS" and s.size for s in objects["src/main/memblock.c"][0].segments),
            "changed message bounds")
    # The producer and consumer are pinned separately. A byte load in help
    # suffices to locate the word, only the dword store establishes its width.
    require(img.read_va(0x425962,2)==b"\x89\x15" and img.read_va(0x425b1c,2)==b"\x8b\x15"
            and img.read_va(0x425e9b,1)==b"\xa3" and img.read_va(0x425eaf,1)==b"\xa0",
            "changed menu operations")
    fields = object_data.bss_fields(objects,strict.rows,db)
    used = [(p["va"],p["va"]+p["size"],p["member"]) for p in state["runtime-library"]["placements"]
            if p["segment"]=="_BSS"]
    consumers,peers = {},{}
    cursor = int(left["va"],16)+left["size"]
    for tu,name,base,size,a,counts in (
            (object_data.MESSAGE,"_msg",0x57ec90,144,4,{0x425400:6,0x425474:48,0x42587c:4}),
            ("src/main/optdispl.c","_display_row",0x57ed20,4,16,{0x425940:1,0x425b08:13}),
            ("src/main/opthelp.c","_previous_mode",0x57ed30,4,16,{0x425e70:1,0x425eac:1})):
        m,rec,refs = objects[tu][0],record(tu),fields[tu]
        require(db.get(name)==base and db.status.get(name)=="confirmed" and db.kinds.get(name)=="data"
                and symbols.scoped(tu,name) not in db and
                [(u,x,mm.segments[i].name) for u,(mm,_) in objects.items()
                 for n,i,x,l in mm.publics if n==name and not l]==[(tu,0,"_BSS")]
                and [(n,x,l) for n,i,x,l in m.publics if m.segments[i].name=="_BSS"]==[(name,0,False)],
                "unconfirmed message boundary symbol "+name)
        sites = sorted(p for p in img.reloc_sites() if base<=img.u32_va(p)<base+size
                       or (tu==object_data.MESSAGE and p==object_data.MSG_STORE))
        require(rec==dict(va=f"{base:08x}",section=".bss",size=size,sites=[f"{p:08x}" for p in sites])
                and sorted(f["site"] for f in refs)==sites and len(refs)==sum(counts.values())
                and all(not f["external"] and f["symbol"]==name and f["start"]==0 for f in refs)
                and object_data.bss_shape(img,m,rec,used)==a, "incomplete message boundary "+name)
        object_data.bss_agreement(img,m,rec,refs,tu)
        fill(img,cursor,base,a)
        extent(img,base,base+size,bytes(size))
        cursor = base+size
        for v,count in counts.items():
            other = [f for f in refs if f["reader"]!=v and f["offset"]>=0]
            require(sum(f["reader"]==v for f in refs)==count
                    and {img.u32_va(f["site"])-f["offset"] for f in other}=={base}
                    and strict.rows[v][0]==tu and v in strict.pending, "missing independent peer "+name)
            deps = [d for d in strict.rows[v][1]["dependencies"] if d["source"]=="object-bss"]
            require(deps and all(d["name"]=="segment:_BSS" and d["va"]==base for d in deps),
                    "unexpected message boundary dependency")
            consumers[v] = name
            peer = min(other,key=lambda f:(f["offset"]!=0,f["site"]))
            peers[f"{v:08x}"] = dict(symbol=name,site=f"{peer['site']:08x}",offset=peer["offset"])
    fill(img,cursor,int(right["va"],16),16)
    # Restore only these seven previously confirmed bindings. Other obligations
    # still block the normal pending-binding check, before D37 or D39 runs.
    for v,name in consumers.items():
        row = strict.rows[v][1]
        row["dependencies"] = [dict(d,name=name,source="D32") if d["source"]=="object-bss" else d
                               for d in row["dependencies"]]
        if not any(d["source"]=="hypothesis" for d in row["dependencies"]):
            strict.pending.remove(v)
            row["closure"] = "closed"
    return peers


def audit(state,funcs,strict,objects,catalog):
    img = pe.load()
    db = symbols.bindings(img,funcs,state,catalog=catalog)
    groups = membership(funcs,strict)
    paths = {Path(tu).stem:tu for tu in objects}
    require(objects.keys()==state["tus"].keys() and len(paths)==len(objects)
            and paths.keys()<=groups.keys(), "incomplete replay or ambiguous TU")
    padding = {(int(s["va"],16),int(s["end"],16)) for s in load_json(funcmap.SNAPSHOT)["spans"]
               if s["kind"]=="padding" and "owner" not in s}
    if object_data.MESSAGE in objects and object_data.MESSAGE in REVIEWED:
        peers = message_bindings(img,state,strict,objects,groups,db)
    passed,blocked,segments = {},{},{}
    for tu in sorted(objects):
        try:
            passed[tu] = game_object(tu,state,objects,strict,funcs,groups,paths,padding,img,db)
            if tu==object_data.MESSAGE and tu in REVIEWED:
                part, = [p for p in passed[tu]["contributions"] if p["segment"]=="_BSS"]
                part["binding_peers"] = peers
        except Unresolved as exc:
            blocked[tu] = str(exc)
    try:
        require(all(tu in passed for tu in PAIR), "incomplete pair")
        run = pair(img,objects,strict)
    except Unresolved as exc:
        run = dict(reason=str(exc))
        for tu in PAIR:
            if tu in passed:
                del passed[tu]
                blocked[tu] = "pair: "+str(exc)
    errors = {}
    try:
        segments["CONST2"] = const2(img,objects,state,segments)
    except Unresolved as exc:
        errors["CONST2"] = str(exc)
    return dict(inventory=state["inventory_sha256"],oracle=state["oracle"],
                objects=passed,blocked=blocked,pair=run,segments=segments,segment_errors=errors)


def reviewed(result):
    """Select only D32 scopes after proving them. No raw OMF timestamp/path pins."""
    records = {}
    for tu,scope in REVIEWED.items():
        require(tu in result["objects"], f"{tu}: "+result["blocked"].get(tu,"lost object"))
        row = result["objects"][tu]
        parts = sorted(row["contributions"],key=lambda p:p["va"])
        require([(p["segment"],p["va"],p["size"],p["fill_before"]) for p in parts]==scope,
                "changed D32 scope "+tu)
        records[tu] = dict(contributions=parts,functions=row["functions"],fixups=row["fixups"])
    require("CONST2" in result["segments"], "CONST2: "+result["segment_errors"].get("CONST2","lost segment"))
    seg = result["segments"]["CONST2"]
    require((seg["start"],seg["end"])==(0x499bac,0x499be8), "changed CONST2 extent")
    members = [dict(member=name,offset=offset,size=size,archive_offset=MEMBERS[name][0],
                    sha256=MEMBERS[name][1]) for name,offset,size in seg["placed"]]
    segment = dict(group="DGROUP",start=seg["start"],end=seg["end"],sha256=seg["sha256"],
                   members=members)
    return dict(OBJECT_STRICT=records,SEGMENT_STRICT={"CONST2":segment,**reviewed_heads(result["segments"])})


def reviewed_heads(segments):
    records = {}
    offset,digest = MEMBERS["segdefns"]
    for name,(_,_,group,start,size,*_) in HEADS.items():
        require(name in segments,"lost "+name)
        seg = segments[name]
        require((seg["start"],seg["end"],seg["placed"])==
                (start,start+size,[("segdefns",0,size)]),"changed D32 scope "+name)
        records[name] = dict(group=group,start=start,end=start+size,sha256=seg["sha256"],
                             members=[dict(member="segdefns",offset=0,size=size,
                                           archive_offset=offset,sha256=digest)])
    return records


def protect(saved,result):
    fresh = reviewed(result)
    require(saved==fresh, "D32 certificate missing, changed or outside reviewed scope")
    return {level:len(rows) for level,rows in fresh.items()}


def replay(*,publish=False):
    """Live snapshot for publication and dashboards. Proposals use gate.verify directly."""
    import gate
    import promote

    before = promote.baseline()
    state,catalog = symbols.ledger(),symbols.load()
    require(publish or "certificates" in state, "missing D32 publication")
    objects = {}
    funcs,strict,normalized = gate.verify(state,catalog=catalog,objects=objects)
    if "certificates" not in state:
        strict.audit = audit(state,funcs,strict,objects,catalog)
        state["certificates"] = reviewed(strict.audit)
        strict.certificates = protect(state["certificates"],strict.audit)
        # Match the existing single-writer protocol. Do not overwrite any
        # concurrent ledger, inventory, source, toolchain or catalog change.
        with promote.writer():
            require(before==promote.baseline(), "stale inputs during D32 publication")
            dump_json(symbols.LEDGER,state)
            require(symbols.ledger()==state, "D32 readback differs")
    else:
        require(before==promote.baseline(), "stale inputs during D32 replay")
    strict.audit.update(ledger_sha256=sha256_file(symbols.LEDGER),
                        catalog_sha256=before["symbols"],counts=strict.certificates)
    return state,catalog,funcs,strict,normalized
