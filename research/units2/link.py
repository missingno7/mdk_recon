"""Run python -B research/units2/link.py at repo root. Scratch-only paired replay."""
import os,sys,shutil,tempfile,copy,collections,re
from types import SimpleNamespace
sys.path.insert(0,"tools")
import cc,image,idata,pe
from common import ROOT,BUILD,load_json,dump_json,sha256_file,sha256_bytes
lane=BUILD/"units2"
lane.mkdir(exist_ok=True)
os.environ["MDK_SCRATCH"]=str(lane)
cc.INFRA=idata.BUILD_DIR=lane
cc.tempfile=SimpleNamespace(TemporaryDirectory=lambda prefix,dir:tempfile.TemporaryDirectory(prefix="",dir=dir))
rle="src/main/gfx_rle.c"
units={"src/share/float_raster_wrap.c":"00415540","src/main/gfx_span.c":"00416d00"}
def prepare(work,add):
    shutil.copytree(ROOT/"src",work/"src")
    state=load_json(ROOT/"recovery.json")
    if add:
        for tu in units:
            shutil.copyfile(ROOT/"research/dead"/tu.split("/")[-1],work/tu)
        p=work/rle
        assert sha256_file(p)==state["tus"][rle]["source_sha256"]
        p.write_bytes(p.read_bytes().replace(b"int y, byte colour)",b"int y, int colour)",1))
        state["tus"][rle]["source_sha256"]=sha256_file(p)
    return state

def run(add):
    work=tempfile.mkdtemp(dir=lane,prefix="new" if add else "old")
    work=lane/work
    print(work,flush=True)
    state=prepare(work,add)
    pins=work/"pins"
    pins.mkdir()
    original=ROOT/"research/idata1"
    for file in ("inputs.json","order.json"):
        shutil.copyfile(original/file,pins/file)
    spec=load_json(pins/"inputs.json")
    old=sorted(spec["sources"],key=lambda t:spec["sources"][t]["first"])
    if add:
        for tu,va in units.items():
            spec["sources"][tu]=dict(first=va,sha256=sha256_file(work/tu),profile="wcc386")
        dump_json(pins/"inputs.json",spec)
    idata.ROOT,idata.SRC,idata.RESEARCH=work,work/"src",pins
    idata.load_json=lambda p: state if p==work/"recovery.json" else load_json(p)
    spec,w,d=idata.setup()
    d.rmdir()
    image.shared_headers(work)
    frozen=idata.rebuild(spec,work)
    assert [t for t in frozen if t not in units]==old
    _,cand,order=idata.link_objects(spec,w,work,frozen)
    result=idata.verify(cand,order)
    assert result["match"]
    print("scoped",len(frozen),result["idata_equal"],result["thunks_equal"],result["targets_verified"],hex(order["trace_transfer"]),order["trace_undefined"],order["inputs"],flush=True)
    print("original review",idata.reviewed_order(work))
    saved=load_json(original/"order.json")
    if add:
        saved["inputs"]=sha256_file(pins/"inputs.json")
        delta=collections.Counter()
        for row in saved["resolution"]:
            first=row["first"]
            n=sum(first["module_rank"]>=i for i in [28,32])
            first["module_rank"]+=n
            delta[n]+=1
        print("predicted ranks",delta)
        dump_json(pins/"order.json",saved)
    assert idata.reviewed_order(work)
    # image.rebuild, current tree, same order + remaining sources, current profiles
    full=work/"full"
    full.mkdir()
    paths={p.relative_to(work).as_posix() for p in (work/"src").rglob("*") if p.suffix.lower() in (".c",".asm")}
    ordered=frozen+sorted(paths-set(frozen))
    for rank,t in enumerate(ordered):
        spec["profiles"][t]=cc.profile(state["tus"].get(t,{}).get("profile",cc.default_profile(t)))
        spec["sources"][t]=dict(profile=t,first=rank,sha256=sha256_file(work/t))
    assert idata.rebuild(spec,full)==ordered
    dump_json(full/"sources.json",spec["sources"])
    trace,report,seq,_,libs,imports=idata.trace(w,full,frozen)
    defaults,ev=idata.first_uses(full,frozen,report,seq,libs,imports)
    assert defaults==saved["default_libraries"]
    for row,pin in zip(ev,saved["resolution"],strict=True):
        row["first"]["sites"]=pin["first"]["sites"]
        assert all(pin[k]==v for k,v in row.items())
    cmd=(full/"trace.lnk").read_text().splitlines()[3:]
    i=next(i for i,s in enumerate(cmd) if s.startswith("library "))
    cmd[i:i]=[f"file u{n}.obj" for n in range(len(frozen),len(ordered))]
    cmd.append("reference _movie_open_context")
    oracle=pe.load()
    def link(label,commands):
        img,mp,seq2,log=idata.link(w,full,label,commands,diagnostic=True)
        assert seq==seq2
        dlls,slots=idata.inspect_link(img,seq2,idata.transfer(mp))
        assert dlls==saved["dlls"]
        for a,b in zip(slots,saved["resolution"],strict=True):
            for field in ("iat_va","name_rva","thunk_va"):
                assert a[field]-slots[0][field]==b[field]-saved["resolution"][0][field]
            assert a["hint"]==b["hint"]
        section=img.section_bytes(".idata")
        print(label,len(ordered),len(image.undefined(log)),hex(idata.transfer(mp)),hex(img.section(".idata").rawoff),hex(img.section(".idata").rva),len(section),sum(a!=b for a,b in zip(section,oracle.section_bytes(".idata"))),sha256_bytes(section))
        return mp
    mp=link("image",cmd)
    if add:
        for t in units:
            n=ordered.index(t)
            c=cmd.copy()
            i=c.index(f"file u{n}.obj")
            c[i],c[i+1]=c[i+1],c[i]
            link(f"wrong{n}",c)
    print("extras",ordered[len(frozen):])
if __name__=="__main__":
    run(False)
    run(True)
