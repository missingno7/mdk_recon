"""Read-only cross-checks on pinned images. Reuse memerr's inventory and port scan."""
from lane import dest,common
import runpy,pe
runpy.run_path("research/memerr/evidence.py")
out=common.load_json(dest/"evidence.json")
assert out["ps1"]["msg"]["size"]==144
for key in ("mdkd3d","mdk95","mdk3dfx"):
    d=out[key]
    img=pe.load(key)
    base=int(d["heap"],16)
    refs={p:img.u32_va(p) for p in img.reloc_sites()}
    assert len([p for p,v in refs.items() if base<=v<base+68])==62
    following=base+72
    target=0x539878 if key=="mdk3dfx" else int(d["msg"],16)
    assert following==target
    tail={f"{p:08x}":f"{v:08x}" for p,v in refs.items() if base+68<=v<following}
    assert list(tail.values())==[f"{following-1:08x}"]
    d.update(heap_end=f"{base+68:08x}",tail=tail,following=f"{target:08x}",
             following_sites=[f"{p:08x}" for p,v in refs.items() if v==following])
    assert d["following_sites"] and d["references"]["0"]==11
assert len(out["mdk3dfx"]["preceding_word_direct"])==8
assert out["mdk95"]["heap_end"]=="0054b7a0"
common.dump_json(dest/"evidence.json",out)
