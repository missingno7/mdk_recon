"""Static DX3 image audit, run by dry_run.py. Nothing is executed from the link."""
import csv
import re
from collections import Counter
from pathlib import Path

import cc
import coff
import dx3sdk
import idata
import omf
import pe
import playbuild
import symbols
from common import ROOT, load_json, sha256_bytes
from idata import require
from image import count, hx, intervals, pair, view


def measure(directory, image_name="MDKD3D.EXE", log_name="link.log"):
    oracle = pe.load("mdkd3d")
    link = pe.PE((directory/image_name).read_bytes())
    assert link.imports() == oracle.imports()
    # The tables integration can grow DGROUP by one disk block in the
    # unmodified link. Measure against original file offsets, then count
    # any extra bytes once. The cleaned image must restore every extent.
    extra = len(link.data)-len(oracle.data)
    assert extra in (0,512)
    assert len(link.sections)==len(oracle.sections)
    for a,b in zip(oracle.sections,link.sections):
        expected = vars(a).copy()
        if a.name=="DGROUP":
            expected["rawsize"] += extra
        if a.name==".reloc":
            expected["rawoff"] += extra
        assert vars(b)==expected, a.name
    assert not pe.census(link)[1]
    differences = {s.name:count(oracle.section_bytes(s.name),link.data[s.rawoff:s.rawoff+s.filesize])
                   for s in oracle.sections if s.filesize}
    differences["headers"] = count(oracle.data[:oracle.size_headers],link.data[:link.size_headers])
    differences["extra"] = extra
    total = count(oracle.data,link.data[:len(oracle.data)])+extra
    assert total == sum(differences.values()) and not differences[".idata"]
    log = (directory/log_name).read_text(encoding="latin1")
    return dict(file_bytes=len(link.data), sha256=sha256_bytes(link.data), differing=total,
                regions=differences, highlow=len(link.reloc_sites()), reloc_directory=link.dirs[5][1],
                W1027=log.count("W1027"), W1008=log.count("W1008"))


# Adapted from research/image4/audit.py. Select the objects named by this
# link, including the play-only view exports. Reject any duplicate PUBLIC.
def parse_map(work, report, sources):
    """Join both MAP tables. Reconcile nonempty contributions and every PUBLIC."""
    import runtime
    _, archive, _ = runtime.extract()
    objects = {}
    for i, tu in enumerate(sources):
        p = work / f"u{i}.obj"
        if f"Module: u{i}.views.obj(" in report:
            p = p.with_suffix(".views.obj")
        objects[tu] = coff.parse(p.read_bytes()) if "/movie/" in tu else omf.load(p)[0]
    modules, public = [], {}
    for line in report.split("Module          Segment")[0].splitlines():
        if match := re.fullmatch(r"Module: (.+?)\((.+)\)", line):
            lib, member = match.groups()
            if lib.endswith(".obj"):
                key = sources[int(lib.split(".")[0][1:])]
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
            require((owner.startswith("dinput/") and seg == ".text") or (owner.startswith("dxguid/") and seg == ".rdata"), owner)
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
    return objects,public,bases,pieces,fixes,modules


def check(root, directory):
    """Match the two MAP tables to objects, then reconcile every PE field."""
    oracle = pe.load("mdkd3d")
    link = pe.PE((directory/"MDKD3D.EXE").read_bytes())
    fs = {int(f["va"],16):f for f in load_json(ROOT/"config/functions.json")["functions"]}
    state = load_json(root/"recovery.json")
    db = symbols.bindings(oracle,fs,state,catalog=load_json(root/"config/symbols.json")["symbols"])
    spec = load_json(root/"research/idata1/inputs.json")
    order = playbuild.sources(root,spec["sources"])
    assert order.pop() == "play/views.c"
    report = (directory/"MDKD3D.MAP").read_text(encoding="latin1")
    assert "redefinition of" not in report and "undefsok" not in (directory/"play.lnk").read_text().lower()
    objects,pub,bases,pieces,fx,modules = parse_map(directory,report,order)
    assert [t for t,_ in modules if t in order and not t.startswith("src/movie/")] == [
        t for t in order if not t.startswith("src/movie/")]
    bound = {n:a for (t,n),a in pub.items()}
    files = [t for t in order if t.startswith("src/")]
    assert len(files) == len(spec["sources"]) == 121
    code = [t for t in files if t != "src/main/gamevars.c"]
    assert code == sorted(state["tus"],key=lambda t:min(f["va"] for f in state["tus"][t]["functions"].values()))
    # Check sizes and all starts, including the packed tail, independently of MAP order.
    with (ROOT/"research/data1/gamevars.csv").open() as f:
        rows = list(csv.DictReader(f))
    observations = []
    cursor = 0x501474
    references_by_build = {}
    for tag in ("mdkd3d","mdk95","mdk3dfx"):
        img = pe.load(tag)
        references_by_build[tag] = Counter(img.u32_va(site) for site in img.reloc_sites())
    for r in rows:
        addr = int(r["mdkd3d"],16)
        symbol = "_"+r["name"]
        assert addr == cursor == bound[symbol] == db[symbol]
        for tag in ("mdk95","mdk3dfx"):
            adjust = 12 if symbol in ("_player","_quit_game") else 0
            assert int(r[tag],16)-int(rows[0][tag],16) == addr-0x501474-adjust
        hits = {tag:counts[int(r[tag],16)] for tag,counts in references_by_build.items()}
        assert all(hits.values())
        observations.append([symbol,addr-0x501474,r["typed_bytes"],hx(bound[symbol]),r["mdkd3d"],
                             r["mdk95"],r["mdk3dfx"],*hits.values()])
        cursor += int(r["typed_bytes"])
    with (directory/"gamevars.csv").open("w",newline="") as fp:
        out = csv.writer(fp,lineterminator="\n")
        out.writerow(["name","offset","size","map","mdkd3d","mdk95","mdk3dfx","d3d_refs","95_refs","3dfx_refs"])
        out.writerows(observations)
    assert len(rows) == 20 and cursor == 0x574413
    assert bound["_stream_light"] == 0x57f870
    assert bound["_fontsml"] == 0x574420 and bound["_fontbig"] == 0x574424 and bound["_font8"] == 0x574428
    # pair() takes an independent original-side placement for each contribution.
    # These are comparison-only extensions to its private dictionary.
    for t,i,key,b,size in pieces:
        if t.startswith("src/") and key == "_BSS":
            data = state["tus"].setdefault(t,{"data":{}})["data"]
            if key not in data:
                name, = [name for name,j,x,_ in objects[t].publics if i==j and x==0]
                data[key] = dict(size=size,va=hx(db[name]))
    transfer = idata.transfer(report)
    pairs = pair(ROOT,state,fs,objects,[r for r in pieces if not r[0].startswith(("play/","dxguid"))],transfer)
    for t,i,key,b,size in pieces:
        if t.startswith("dxguid/"):
            name, = [k for z,k in pub if z==t]
            pairs.append((db.get(name) or dx3sdk.GUIDS[name][1],b,size,size,t,name,"GUID"))
        if t.startswith("dinput/"):
            name, = [k for z,k in pub if z==t]
            sdk = dx3sdk.build(name)
            assert sdk.payload == view(oracle,sdk.base,size)
            for x in sdk.sites:
                fx[b+x-sdk.base] = ("",False,0)
        if t == "src/asm/mve_decode.asm" and key == "_TEXT":
            assert b+size == bound["_set_file_pointer_thunk"]
    views = playbuild.field_views(directory/f"u{len(order)}.obj")
    aliases = {name:(target,d) for target,fields in views.items() for name,d in fields}
    references = Counter(name for name,_,_ in fx.values())
    with (ROOT/"research/image4/overlay.csv").open() as f:
        original = list(csv.DictReader(f))
    assert aliases.keys() == {r["symbol"] for r in original if r["action"]=="keep alias"}
    for n,(owner,d) in aliases.items():
        assert bound[n] == bound[owner]+d and references[n], n
    remaining = set()
    for t,i,key,b,size in pieces:
        if not t.startswith("play/") or key == "_TEXT":
            continue
        if key == "CONST":
            assert t == "play/st3.c" and size == 21
            pairs.extend([(0x4994bc,b,12,12,t,"date text","literal"),(0x4994c8,b+12,9,9,t,"time text","literal")])
            continue
        starts = sorted((x,n) for n,j,x,_ in objects[t].publics if i==j and n not in aliases)
        for (off,n),(end,_) in zip(starts,starts[1:]+[(size,"")]):
            addr = db.get(n,{"_build_date":0x4923e4,"_build_time":0x4923e8}.get(n))
            width = {"_save_name":9,"_null_uv":8,"_bsp_message":32,"_window_title":4}.get(n,end-off)
            assert addr and (references[n] or n in ("_build_date","_build_time")), n
            remaining.add(n)
            pairs.append((addr,b+off,width,width,t,n,"overlay"))
    shared = {"_level_order", "_haze_blend", "_fall_intro_view", "_fall_world_up",
              "_mortar_frames", "_stream_light"}
    assert shared <= {n for tu,n in pub if tu.startswith("src/")}
    assert remaining == {r["symbol"] for r in original if r["unit"] in ("play/st3.c","play/st4.c")
                         and r["action"] in ("recover storage","keep metadata") and r["symbol"] not in shared}
    # Give a concrete reader and required spelling for every surviving view.
    # The storage comments in st3/st4 give the remaining ownership questions.
    with (directory/"overlay.csv").open("w",newline="") as fp:
        out = csv.writer(fp,lineterminator="\n")
        out.writerow(["unit","name","linked","references","consumers","reason"])
        for r in original:
            n,t = r["symbol"],r["unit"]
            if n in aliases:
                owner,offset = aliases[n]
                reason = f"Readers need {n} for {owner} + {offset}. No separate storage."
            elif n in remaining:
                text = (root/t).read_text()
                pos = re.search(r"\b"+re.escape(n[1:])+r"\b",text).start()
                reason = " ".join(text[text.rindex("/*",0,pos)+2:text.rindex("*/",0,pos)].split())
            elif t=="play/nocd.c":
                reason = "D58 play-only redirect. Omitted from historical control."
            elif t=="play/decoder_end.asm":
                reason = "The player needs the decoder end. The assembly gate disallows a trailing PUBLIC."
            else:
                continue
            readers = sorted({tu for tu,m in objects.items() if n in m.externs})
            assert references[n] or r["action"]=="keep metadata"
            out.writerow([t,n,hx(bound[n]),references[n]," ".join(readers),reason])
    pairs.sort()
    for idx in (0,1):
        ordered = sorted(pairs,key=lambda p:p[idx])
        for prev,nxt in zip(ordered,ordered[1:]):
            assert prev[idx]+prev[idx+2] <= nxt[idx], (prev,nxt)
    orig = intervals(pairs,0)
    # As in image4, IAT, end labels and the historical/playable call are distinct.
    slots = {a for _,_,a in oracle.imports()}
    def resolve(wanted,actual,name,add):
        if wanted in slots and actual==wanted:
            return "IAT"
        for key,addr in (("__End_YI",0x499c36),("_set_file_pointer_thunk",0x48e13c),
                         ("play_disc_present_",0x479160)):
            if name==key and wanted==addr and actual==bound[name]:
                return key
        for offset in (add,0):
            base = (wanted-offset)&0xffffffff
            dest = orig(base)
            if dest and (dest[1]+base-dest[0]+offset)&0xffffffff == actual:
                return "mapped"
        raise ValueError(f"{name}: unresolved {wanted:x} -> {actual:x}")

    osites,lsites = set(oracle.reloc_sites()),set(link.reloc_sites())
    bindings = Counter()
    residual = []
    by_section = Counter()
    with (directory/"map.csv").open("w",newline="") as fp:
        out = csv.writer(fp,lineterminator="\n")
        out.writerow(["module","name","kind","oracle","linked","delta","bytes","different"])
        for a,b,n,m,t,key,kind in pairs:
            assert n == m
            x,y = view(oracle,a,n),view(link,b,n)
            out.writerow([t,key,kind,hx(a),hx(b),b-a,n,count(x,y)])
            if a >= 0x49c000:
                continue
            by_section["AUTO" if a<0x490000 else "DGROUP"] += n
            j = 0
            while j < n:
                site,pos = a+j,b+j
                if kind=="thunk" and site in osites:
                    fx[pos] = ("",False,0)
                if pos not in fx:
                    if x[j]!=y[j]:
                        residual.append((hx(site),x[j],y[j]))
                    j+=1
                    continue
                name,rel,add = fx.pop(pos)
                assert j+4<=n and (site in osites)==(pos in lsites)==(not rel)
                if not rel:
                    osites.remove(site)
                    lsites.remove(pos)
                wanted = (oracle.u32_va(site)+(site+4 if rel else 0))&0xffffffff
                actual = (link.u32_va(pos)+(pos+4 if rel else 0))&0xffffffff
                bindings[resolve(wanted,actual,name,add)] += 1
                j+=4
    assert not (fx or osites or lsites), (len(fx),len(osites),len(lsites))
    assert residual == [("00402945",0xb8,0xe8)], residual[:10]
    regular = [p for p in pairs if p[4].startswith("src/") and 0x401000<=p[0]<0x4793c0]
    assert all(r[0]==r[1] for r in regular)
    bss = [r for r in pairs if r[4].startswith("src/") and r[0]>=0x49c000]
    return dict(modules=len(modules),publics=len(pub),aliases=len(aliases),overlay_storage=len(remaining),
                matched_game_starts=sum(1 for v in fs if 0x401000<=v<0x4793c0 and orig(v) and orig(v)[0]==orig(v)[1]),
                bss=len(bss),bss_moved=[(t,hx(a),hx(b)) for a,b,_,_,t,_,_ in bss if a!=b],
                paired_bytes=dict(by_section),bindings=dict(bindings),residual=residual,transfer=hx(transfer),
                decoder_end=hx(bound["_set_file_pointer_thunk"]))


def controls(root, directory, units):
    """Relink seven swapped pairs. Import bytes alone must not select a layout."""
    w = cc.install("wc110")[1]
    sources = load_json(root/"research/idata1/inputs.json")["sources"]
    seq = playbuild.sources(root,sources)
    commands = ["option verbose",*(directory/"play.lnk").read_text().splitlines()[3:]]
    exact = (directory/"MDKD3D.MAP").read_text(encoding="latin1")
    oracle = pe.load("mdkd3d")

    def index(t):
        label = "file u"+str(seq.index(t))+"."
        return next(i for i,cmd in enumerate(commands) if cmd.startswith(label))

    def observe(report,tu):
        if tu.endswith("gamevars.c"):
            return re.search(r"^([0-9a-f]{8})[+* ] +_memblock$",report,re.M)[1]
        return re.search(re.escape("\\"+Path(tu).name)+r" _TEXT CODE +([0-9a-f]{8})",report)[1]

    def relink(label,lines):
        img,report,imports,log = idata.link(w,directory,label,lines,diagnostic=True)
        assert "W1027" not in log and "undefsok" not in str(lines).lower()
        assert img.section_bytes(".idata")==oracle.section_bytes(".idata")
        assert img.imports()==oracle.imports()
        idata.inspect_link(img,imports,idata.transfer(report))
        return img,report

    results = {}
    for tu in units:
        rank = seq.index(tu)
        following = seq[rank+1]
        i = index(tu)
        assert index(following)==i+1
        swap = commands.copy()
        swap[i],swap[i+1] = swap[i+1],swap[i]
        _,wrong = relink(f"swap{rank}",swap)
        good = observe(exact,tu)
        bad = observe(wrong,tu)
        assert good==("00501474" if tu.endswith("gamevars.c") else sources[tu]["first"])
        assert good!=bad
        results[tu] = dict(rank=rank,following=following,correct=good,swapped=bad,
                           following_correct=observe(exact,following),following_swapped=observe(wrong,following))

    # Additional historical call-site comparison. No substitution for verify_cd
    # and no helper object. Keep the regular playbuild result untouched.
    tu = "src/main/main.c"
    profile = cc.profile(load_json(root/"recovery.json")["tus"][tu]["profile"])
    rc,log = cc.compile_one(root/tu,directory/"main.obj",profile["flags"],
                            profile["install"],profile["tool"],as_name=tu[4:])
    assert not rc,log
    original = commands.copy()
    original[index(tu)] = "file main.obj"
    original.pop(index("play/nocd.c"))
    img,report = relink("historical",original)
    site = 0x402945
    assert img.read_va(site,1)==b"\xe8" and site+5+img.u32_va(site+1)==0x479160
    assert img.read_va(site+1,4)==oracle.read_va(site+1,4)
    results["historical"] = dict(transfer=hx(idata.transfer(report)),highlow=len(img.reloc_sites()),
                                 differing=count(img.data,oracle.data))
    return results
