"""MSVC 4.2 object and WLINK placement controls. Diagnostic images are never executed."""
import re, struct
from lane import common, cc, idata, dest, work
import coff

names = ("_movie_display_height","_movie_display_width","_movie_gradient_palette")
out = {}
prof = cc.profile("msvc42")
_,watcom = cc.install("wc110")
folder = work/"movie"
folder.mkdir(exist_ok=True)
prefix = common.SRC/"movie"

def inspect(path):
    data = path.read_bytes()
    machine,count,_,a,num = struct.unpack_from("<HHIII",data)
    assert machine==0x14c
    section = {0:"undefined"}
    initialized = {}
    code = []
    for i in range(1,count+1):
        raw,size,ptr = struct.unpack_from("<8s8xII",data,20+40*(i-1))
        key = section[i] = raw.rstrip(b"\0").decode()
        if key in (".data",".bss"):
            initialized[f"{key}#{i}"] = size
        if key==".text":
            code.append(data[ptr:ptr+size])
    strings = a+18*num
    j,syms = 0,{}
    while j<num:
        z,value,si,typ,storage,aux = struct.unpack_from("<8sIhHBB",data,a+18*j)
        if z[:4]==bytes(4):
            q = strings+int.from_bytes(z[4:],"little")
            z = data[q:data.index(b'\x00',q)]
        sym = z.rstrip(b"\0").decode()
        if sym.split("$")[0] in names:
            syms[sym] = dict(index=j,section=section[si],value=value,storage=storage,type=typ,aux=aux)
        j += 1+aux
    return dict(symbols=syms,sections=initialized,text_unrelocated=common.sha256_bytes(b"".join(code)))

for unit in ("mve_setup","mve_player"):
    cases = out[unit] = {}
    for kind in ("extern","common","zero","static"):
        src = (prefix/(unit+".c")).read_text()
        header = (prefix/"mve_player.h").read_text()
        if kind!="extern":
            if unit=="mve_setup":
                decl = "unsigned movie_display_width, movie_display_height;"
                if kind=="zero":
                    decl = "unsigned movie_display_width = 0, movie_display_height = 0;"
                if kind=="static":
                    decl = "static "+decl
                src = src.replace("extern unsigned movie_display_width, movie_display_height, movie_display_pitch;",
                                  decl+"\nextern unsigned movie_display_pitch;")
            elif kind=="static":
                header = header.replace(", movie_gradient_palette[256][3];",
                                        ";\nstatic byte movie_gradient_palette[256][3];")
            else:
                src += "\nbyte movie_gradient_palette[256][3]"+(" = {0}" if kind=="zero" else "")+";\n"
        (folder/"mve_player.h").write_text(header)
        p = folder/(unit+kind+".c")
        p.write_text(src)
        obj = p.with_suffix(".obj")
        rc,log = cc.compile_one(p,obj,prof["flags"],prof["install"],prof["tool"],
                                extra_include=[prefix],as_name="movie/"+unit+".c")
        assert rc==0,log
        case = cases[kind] = inspect(obj)
        if kind=="common":
            try:
                coff.parse(obj.read_bytes())
            except ValueError as exc:
                assert "unsupported common or weak external" in str(exc)
                case["refusal"] = str(exc)
            else:
                raise AssertionError("unexpected common acceptance")
            assert case["sections"]==cases["extern"]["sections"]
            assert case["text_unrelocated"]==cases["extern"]["text_unrelocated"]
            for name in (names[:2] if unit=="mve_setup" else names[2:]):
                s = case["symbols"][name]
                assert s["section"]=="undefined" and s["storage"]==2 and not (s["type"] or s["aux"])
                assert s["value"]==(768 if name==names[2] else 4)
        if kind=="static":
            mod = coff.parse(obj.read_bytes())
            seg, = [s for s in mod.segments if s and s.name==".bss"]
            case["bss_alignment"] = seg.align

def link(label,units):
    lines = ["format windows nt","option quiet,verbose,nodefaultlibs,undefsok,map="+label+".map",
             "name "+label+".exe", *["file "+u+"common.obj" for u in units]]
    (folder/(label+".lnk")).write_text("\n".join(lines)+"\n")
    log = idata.run(watcom,folder,"wlink.exe",["@"+label+".lnk"],label)
    report = (folder/(label+".map")).read_text()
    assert "c_common" in report
    positions = {n:int(re.search(r"^([0-9a-fA-F]{8})[* ]+\s*"+n+r"$",report,re.M)[1],16) for n in names}
    return dict(order=units,undefined=log.count("W1028"),addresses={n:f"{a:08x}" for n,a in positions.items()},
                width_minus_height=positions[names[1]]-positions[names[0]])

out["links"] = [link("forward",["mve_setup","mve_player"]),link("reverse",["mve_player","mve_setup"])]
assert all(d["width_minus_height"]==-4 for d in out["links"])
out["primary_width_minus_height"] = 0x59a69c-0x59a278
common.dump_json(dest/"movie.json",out)
print(out["links"])
