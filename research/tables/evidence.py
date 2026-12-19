"""Independent extent checks from verified PC and Mac images. No candidate inputs."""
import sys, struct
from collections import defaultdict, Counter
from lane import common, dest
import pe
sys.path.insert(0,"research/mac")
import pef

def hx(x):
    return f"{x:08x}"

primary = pe.load()
ranges = {"level_order":(0x490030,32), "haze_and_vectors":(0x490d1c,48),
          "mortar_frames":(0x491e4c,60), "biases":(0x4900f0,8)}
original = {k:primary.read_va(a,n) for k,(a,n) in ranges.items()}
assert struct.unpack("<ff",original["biases"]) == (1.5*2**23,1.5*2**36)
assert struct.unpack("<6f",original["haze_and_vectors"][24:]) == (0,0,0,0,0,1)
tripnts = primary.read_va(0x490060,144)
movie = (0x59a278,0x59a69c,0x59a280)
out = {}
for nm,mode in [("mdkd3d",0x485c70),("mdk95",0x489a50),("mdk3dfx",0x481020)]:
    img = pe.load(nm)
    refs = defaultdict(list)
    for p in sorted(img.reloc_sites()):
        refs[img.u32_va(p)].append(p)
    pool = img.section_bytes("DGROUP")
    def unique(z):
        assert pool.count(z)==1
        return img.image_base+img.section("DGROUP").rva+pool.index(z)
    def sites(a,b):
        return {hx(t):list(map(hx,refs[t])) for t in sorted(refs) if a<=t<b}
    row = out[nm] = dict(sha256=common.sha256_bytes(img.data))
    for k,data in original.items():
        a = unique(data)
        b = a+len(data)
        assert refs[b] and not any(a-3<=v<b for v in img.reloc_sites())
        if nm=="mdkd3d": assert a==ranges[k][0]
        row[k] = dict(start=hx(a),end=hx(b),references=sites(a,b),next_sites=list(map(hx,refs[b])))
    a = unique(original["biases"])
    assert img.read_va(a-144,144)==tripnts
    row["tripnts"] = sites(a-144,a)
    assert not refs[a] and len(refs[a+4])==(21 if nm=="mdk95" else 0)
    if nm=="mdk95":
        for p in refs[a+4]:
            # mov [scratch],eax; fld dword [scratch]; fadd dword [bias];
            # fstp qword [scratch]; mov eax,[scratch].
            for delta,opcode in [(-12,"a3"),(-6,"d905"),(0,"d805"),(6,"dd1d"),(11,"a1")]:
                site = p+delta
                z = bytes.fromhex(opcode)
                assert img.read_va(site-len(z),len(z))==z
                assert site in refs[a+4 if not delta else 0x4a1e30]
        row["conversion"] = dict(groups=21,scratch="004a1e30",overlap="004a1e34")
    # Locate the same movie block by the mirror of screen height.
    delta = img.u32_va(mode+31)-movie[0]
    assert refs[movie[0]+delta]==[mode+31] and refs[movie[1]+delta]==[mode+21]
    assert len(refs[movie[2]+delta])==1
    assert img.section_at_rva(movie[0]+delta-img.image_base).name==".bss"
    assert not img.section(".bss").filesize
    assert img.read_va(movie[0]+delta,0x428)==bytes(0x428)
    assert not any(movie[2]+delta<t<0x59a580+delta for t in refs) and refs[0x59a580+delta]
    shape = {hx(t-delta):len(v) for t,v in refs.items() if 0x59a228<=t-delta<0x59ac14 and v}
    if nm=="mdkd3d": expected = shape
    assert shape==expected
    row["movie"] = dict(delta=delta,addresses=len(shape),fields=sum(shape.values()),
                        single_sites={hx(t+delta):hx(refs[t+delta][0]) for t in movie})
for k,path in [("cd",pef.OEM),("update",pef.UPDATE)]:
    info,_,_,_,data = pef.read_pef(path)
    assert info["sha256"]==common.load_json("research/mac/pef.json")[k]["sha256"]
    row = out[k] = dict(sha256=info["sha256"])
    for name,z in [("tripnts",tripnts),("level_order",original["level_order"]),
                   ("haze_blend",original["haze_and_vectors"][:24]),
                   ("mortar_frames",original["mortar_frames"]),("biases",original["biases"])]:
        if name!="haze_blend":
            z = b"".join(z[i:i+4][::-1] for i in range(0,len(z),4))
        if name=="biases":
            assert z[:4] not in data and z[4:] not in data
            row[name] = "neither float found"
            continue
        assert data.count(z)==1
        a = data.index(z)
        row[name] = dict(offset=hx(a),size=len(z),following=data[a+len(z):a+len(z)+8].hex())
common.dump_json(dest/"evidence.json",out)
print("Verified",list(out))
