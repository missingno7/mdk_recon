"""Independent, comparison-only coordinates. Never passed to a linker or verifier."""
import csv
import re
from collections import Counter, defaultdict
import sys
sys.path.append("tools")
from common import ROOT, dump_json
import pe

# Image4 and layout report object starts, plus the observed displacement
# plateaus. Validate the entire spans and both sides of every gap.
DATA = [(0x490000,0x491190,0),
        (0x491194,0x491e94,-4),
        (0x491eac,0x491ee4,-28),
        (0x491ef0,0x4922f4,-32),
        (0x4922f8,0x499c36,-36),
        (0x499c38,0x499f20,-32),
        (0x499f24,0x49bcf4,-36)]


def unpack(image):
    pages = defaultdict(list)
    for v,k in image.relocs():
        if k:
            assert k==3
            pages[v>>12].append(v)
    for key,vs in pages.items():
        first = len(vs)%256 or 256
        yield key,sum([vs[i:i+256] for i in range(first,len(vs),256)][::-1],[])+vs[:first]


def explain(path,play):
    img = pe.load()
    z = pe.PE(path.read_bytes())
    report = path.with_suffix(".MAP").read_text(encoding="latin1")
    pubs = {n:int(a,16) for a,n in re.findall(r"^([0-9a-f]{8})[+* ] +(\S+)",report,re.M)}
    delta = 16 if play else 0
    assert pubs["memset_"]==0x4793c0
    for name,val in [("_c_dfDIMouse",0x484b40),("_c_dfDIKeyboard",0x485b60),
                     ("_movie_memory",0x485b80),("mve_vga_",0x485e40),
                     ("_movie_set_graphics_mode",0x485e70),("_movie_open_context",0x487720),
                     ("_movie_decode_dpcm_mono",0x487c2c),("_set_file_pointer_thunk",0x48e13c)]:
        assert pubs[name]==val+delta,(name,pubs.get(name))
    assert z.u32_va(0x486104+delta)==pubs["_set_file_pointer_thunk"]
    assert re.findall(r"^Module: movie.lib\((.*)\)",report,re.M)==[
        "movie_storage.c",r"movie\mve_setup.c","unit.asm",r"movie\mve_player.c",
        r"movie\mve_context.c","unit.asm"]
    if play:
        assert pubs["play_disc_present_"]==0x484ad0
    assert z.e_lfanew==img.e_lfanew==128
    header = [i for i in range(img.size_headers) if img.data[i]!=z.data[i]]
    assert set(header) <= {136,137,138,139,292,293,294,295},header
    assert img.imports()==z.imports() and img.section_bytes(".idata")==z.section_bytes(".idata")
    common = {}
    with open(ROOT/"research/layout/map.csv") as f:
        for x in csv.DictReader(f):
            v = int(x["oracle"],16)
            if x["module"]=="play/st4.c" and v>=0x59a228:
                common[x["name"]]=(v,pubs[x["name"]])
    assert len(common)==58 and len({b for a,b in common.values()})==58
    assert min(b for a,b in common.values())==0x59a228
    runs = [(0x401000,0x484ad0,0),(0x484ad0,0x48e3ca,delta)] + DATA
    def move(addr):
        for a,b,d in runs:
            if a<=addr<b:
                return addr+d
        return addr
    def target(x):
        t = int(x["target"],16)
        if 0x59a228<=t<0x59ac14:
            a,b = common[x["external"]]
            assert t==a+int(x["addend"])
            return b+t-a,"COMMON"
        if t==0x4d3a3c:
            return pubs["_fp_control"],"x87"
        if 0x581e98<=t<0x582a90:
            return t-4,"d3d_init BSS"
        if t==0x499c36:
            return t-36,"YI end"
        if t==0x491393:
            return t-4,"save_name-1"
        if 0x490000<=t<0x49c000:
            return move(t),"DGROUP"
        if play and x["site"]=="00402946":
            return pubs["play_disc_present_"],"D58"
        return move(t),"code" if t<0x48f000 else "other"
    def word(image,q,absolute):
        return (image.u32_va(q)+(0 if absolute else q+4))&0xffffffff
    counters,marked,sites = Counter(),set(),{}
    with open(ROOT/"research/image4/references.csv") as f:
        for x in csv.DictReader(f):
            s = int(x["site"],16)
            u = move(s)
            absolute = x["mode"]=="HIGHLOW"
            assert word(img,s,absolute)==int(x["target"],16)
            expected,why = target(x)
            actual = word(z,u,absolute)
            assert actual==expected,(x,hex(expected),hex(actual))
            if absolute:
                sites[u]=s
            for i,(l,r) in enumerate(zip(img.read_va(s,4),z.read_va(u,4))):
                assert s+i not in marked
                marked.add(s+i)
                if l!=r:
                    counters[("AUTO " if s<0x490000 else "DGROUP ")+why]+=1
    assert len(marked)==25885*4 and sites.keys()==z.reloc_sites() and set(sites.values())==img.reloc_sites()
    ordinary = [i+a for a,b,d in runs for i,(l,r) in enumerate(
        zip(img.read_va(a,b-a),z.read_va(a+d,b-a))) if l!=r and i+a not in marked]
    assert ordinary==[0x402945], [hex(a) for a in ordinary[:20]]
    assert img.read_va(0x402945,1)==b"\xb8" and z.read_va(0x402945,1)==b"\xe8"
    for image,j in ((img,0),(z,1)):
        cursor = 0x490000
        for a,b,d in DATA:
            assert not any(image.read_va(cursor,a+j*d-cursor))
            cursor=b+j*d
        assert not any(image.read_va(cursor,0x49be00-cursor))
        assert not any(image.read_va(0x48e3ca+j*delta,0x48e400-0x48e3ca-j*delta))
    # Compare deserialized module-local order. Restrict each comparison
    # to sites on the same pair of pages, since WLINK groups by page.
    orig = {v:k for k,v in sites.items()}
    def grouped(image,back):
        result = defaultdict(list)
        for page,vals in unpack(image):
            for site in vals:
                a = sites[site] if back else site
                tag = ("decoder code" if 0x487c2c<=a<0x48e13c else
                       "decoder data" if 0x49a100<=a<0x49ba40 else "other")
                result[tag,a>>12,orig[a]>>12].append(a)
        return result
    expected,actual = grouped(img,False),grouped(z,True)
    assert expected.keys()==actual.keys()
    rank = Counter()
    for key,vs in expected.items():
        assert sorted(vs)==sorted(actual[key])
        rank[key[0]]+=sum(x!=y for x,y in zip(vs,actual[key]))
    assert rank["other"]==0 and rank["decoder data"]==0,rank
    return dict(header_offsets=header,stamp=z.timestamp,paired_fields=len(marked)//4,
                different_field_bytes=counters,ordinary=ordinary,common_moved=sum(a!=b for a,b in common.values()),
                common={k:[f"{a:08x}",f"{b:08x}"] for k,(a,b) in common.items()},
                changed_ranks=rank,highlow_moved=sum(a!=b for a,b in sites.items()),
                blocks=len(list(unpack(z))),pads=sum(k==0 for a,k in z.relocs()))


def check(directory):
    data = {n:explain(directory/(n+".EXE"),n=="MDKD3D") for n in ("MDKD3D","plain")}
    dump_json(directory/"account.json",data)
    return {n:{k:v for k,v in d.items() if k!="common"} for n,d in data.items()}


if __name__=="__main__":
    print(check(ROOT/"build/image5/out/after-link"))
