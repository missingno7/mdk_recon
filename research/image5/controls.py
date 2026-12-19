"""Diagnostic relinks only. Run after dry_run.py. Nothing is executed from the link."""
import re
import shutil
import dry_run as dry
root = dry.setup(True)
import playbuild
import cc
import idata
import measure
import account
from common import load_json,dump_json
from collections import defaultdict
import pe

work = dry.work/"controls"
work.mkdir(exist_ok=True)
wc = cc.install("wc110")[1]
src = load_json(idata.RESEARCH/"inputs.json")["sources"]
new = playbuild.sources(root,src)
old = sorted(src,key=lambda t:src[t]["first"]) + sorted(
    f.relative_to(dry.base).as_posix() for f in (dry.base/"play").iterdir()
    if f.suffix in (".asm",".c"))
movie = [t for t in new if t.startswith("src/movie/") or t.startswith("src/asm/mve_")]
assert len(movie)==5
base = dry.output_dir/"before-link"
stage = dry.output_dir/"after-link"
for d,prefix in [(base,"b"),(stage,"a")]:
    for path in d.glob("u*.obj"):
        shutil.copyfile(path,work/(prefix+path.name))
shutil.copyfile(stage/"original.obj",work/"original.obj")


def obj(t,after):
    folder,order,pfx = (stage,new,"a") if after else (base,old,"b")
    key = f"u{order.index(t)}"
    views = (folder/"play.lnk").read_text()
    return pfx+key+(".views.obj" if f"file {key}.views.obj\n" in views else ".obj")


def run(title,files,archive):
    (work/"movie.lib").unlink(missing_ok=True)
    assert playbuild.link(wc,work,["file "+name for name in files],archive)==0
    data = measure.check_link.measure(work)
    assert not data["W1027"] and data["highlow"]==18937
    report = (work/"MDKD3D.MAP").read_text(encoding="latin1")
    pubs = {n:a for a,n in re.findall(r"^([0-9a-f]{8})[+* ] +(\S+)",report,re.M)}
    data["starts"] = {n:pubs[n] for n in ("memset_","_movie_memory","mve_vga_","_movie_open_context",
                       "_movie_decode_dpcm_mono","_set_file_pointer_thunk","_build_date","_movie_video_flags")}
    print(title,data["regions"],flush=True)
    return data


def ranks(filename,delta):
    """Compare decoder fixup order within each pair of 4K pages."""
    out = {}
    for label,a,b,d in (("text",0x487c2c,0x48e13c,delta),("data",0x49a100,0x49ba40,-36)):
        def groups(img,shift):
            g = defaultdict(list)
            for page,sites in account.unpack(img):
                for site in sites:
                    x = site-shift
                    if a<=x<b:
                        g[x>>12,(x+d)>>12].append(x)
            return g
        x,y = groups(pe.load(),0),groups(pe.PE(filename.read_bytes()),d)
        assert x.keys()==y.keys()
        moved = []
        for key in x:
            assert sorted(x[key])==sorted(y[key])
            moved.extend(i for i,j in zip(x[key],y[key]) if i!=j)
        out[label] = dict(total=sum(map(len,x.values())),moved=len(moved),
                          range=[f"{v:08x}" for v in (min(moved),max(moved))] if moved else [])
    return out


def main():
    # Keep one fixed import library set, original playable semantics, no
    # duplicate/unresolved inputs. Restore the earlier decoder's table order
    # without removing the endpoint needed by the MS library link.
    tu = "src/asm/mve_decode.asm"
    code = (dry.base/tu).read_text().replace("\n.data\n",
        "\npublic _set_file_pointer_thunk\n_set_file_pointer_thunk:\n.data\n")
    import asm
    (work/"tail.obj").write_bytes(asm.checked(code.encode(),str(work),cc.profile("masm600b"))[0])
    records = {}
    files = [t for t in new if t not in movie and t not in ("play/movie_storage.c","play/views.c")]
    archive = [obj("play/movie_storage.c",True)]+[obj(t,True) for t in movie]
    late = archive[:-1]+["tail.obj"]
    assert movie[-1]==tu
    # Prior st3 supplies every game initializer, prior st4 includes movie
    # storage. The new library requests are pure EXTRNs.
    before = [t for t in files if t in old and not t.startswith("play/")]
    before.insert(before.index("src/main/finish.c"),"play/movie_members.asm")
    before.extend(["play/nocd.c","play/st3.c","play/st4.c"])
    def previous(ts):
        return [obj(t,t not in old) for t in ts]
    records["MS archive and nt_win"] = run("ms",previous(before),late[1:])
    before.remove("play/st4.c")
    basic = previous(before)
    basic.insert(before.index("src/share/allocenm.c"),obj("play/st4.c",True))
    records["COFF globals and scratch"] = run("storage",basic,late)
    # The next relinks use the accepted data definitions and split overlay.
    aligned = [obj(t,t!="play/nocd.c") for t in files]
    changes = {obj(t,True):obj(t,False) for t in files if t.startswith("src/asm/")
               and t!="src/asm/pixel_remap.asm" and t in load_json(dry.bundle/"manifest.json")["files"]}
    records["game definitions"] = run("game",[changes.get(x,x) for x in aligned],late)
    records["assembly segment declarations"] = run("para",aligned,late)
    final = [obj(t,True) for t in files]
    records["separate PLAY"] = run("play",final,late)
    records["separate PLAY"]["ranks"] = ranks(work/"MDKD3D.EXE",16)
    (work/"tail.lnk").write_text((stage/"plain.lnk").read_text().replace("plain.","tail.").replace(
        "file u","file au"),encoding="ascii")
    import idata
    idata.run(wc,work,"wlink.exe",["@tail.lnk"],"tail")
    control = measure.check_link.measure(work,"tail.EXE","tail.log")
    control["ranks"] = ranks(work/"tail.EXE",0)
    records["earlier decoder with historical main"] = control
    records["decoder tables"] = run("decoder",final,archive)
    records["decoder tables"]["ranks"] = ranks(work/"MDKD3D.EXE",16)
    records["decoder tables"]["original_main_ranks"] = ranks(stage/"plain.EXE",0)
    assert (work/"MDKD3D.EXE").read_bytes()[140:]==(stage/"MDKD3D.EXE").read_bytes()[140:]
    # Distinguish declaration order from WLINK's allocation of COMMON.
    # Keep names, types, initialized objects and all users unchanged.
    storage = "play/movie_storage.c"
    prefix,tail = (root/storage).read_text().split("/* Uninitialized externals follow CRT storage. */")
    decl = [s for s in tail.splitlines() if s.endswith(";")]
    assert len(decl)==58
    (work/"play").mkdir(exist_ok=True)
    shutil.copytree(root/"src/movie",work/"src/movie",dirs_exist_ok=True)
    (work/storage).write_text(prefix+"\n".join(reversed(decl))+"\n")
    playbuild.compile_unit(work,storage,work/"reverse.obj",{})
    reverse = records["reverse tentative definitions"] = run("reverse",final,["reverse.obj"]+archive[1:])
    pubs = {n:a for a,n in re.findall(r"^([0-9a-f]{8})[+* ] +(\S+)",
                                     (work/"MDKD3D.MAP").read_text(encoding="latin1"),re.M)}
    original = load_json(stage/"account.json")["MDKD3D"]["common"]
    reverse["changed_common_starts"] = [n for n,(_,a) in original.items() if pubs[n]!=a]
    # Reversing two archive requests must move the named routines. It
    # should leave the independently derived imports untouched.
    req = "play/movie_members.asm"
    text = (root/req).read_text()
    lines = text.splitlines()
    a,b = (next(i for i,s in enumerate(lines) if name in s) for name in ("_movie_memory","mve_vga_"))
    lines[a],lines[b] = lines[b],lines[a]
    (work/"swap.obj").write_bytes(asm.checked(("\n".join(lines)+"\n").encode(),str(work),
                                            cc.profile("tasm32-50"))[0])
    final[final.index(obj(req,True))]="swap.obj"
    swap=records["negative swap"]=run("swap",final,archive)
    for name in ("_movie_memory","mve_vga_"):
        assert swap["starts"][name]!=records["decoder tables"]["starts"][name]
    dump_json(dry.output_dir/"controls.json",records)


if __name__=="__main__":
    main()
