"""After link.py, pass the new work directory. Check placement independently of imports."""
from link import *
from pathlib import Path
w=Path(sys.argv[1])
state=load_json(ROOT/"recovery.json")["tus"]
sources=load_json(w/"pins/inputs.json")["sources"]
def minimum(t):
    if t in units:return units[t]
    return min(r["va"] for r in state[t]["functions"].values())
expected=sorted(sources,key=minimum)
assert expected==sorted(sources,key=lambda t:sources[t]["first"])
assert [expected.index(t) for t in units]==[28,33]
for t,b,a in zip(units,["src/share/flic.c",rle],["src/main/gf_text.c","src/main/gfx_fade.c"]):
    seq=sorted(set(state)|set(units),key=minimum)
    n=seq.index(t)
    assert seq[n-1:n+2]==[b,t,a]
print("preserved",len(sources)-2,"old rankings, older numeric minima",sum(minimum(t)!=r["first"] for t,r in sources.items()))
for label in ("image","wrong28","wrong33"):
    mp=(w/"full"/(label+".map")).read_text(encoding="latin-1")
    rows=re.findall(r"^Module: u(\d+)\.obj\(",mp,re.M)
    got=[expected[int(i)] for i in rows if int(i)<len(expected)]
    intended=[t for t in expected if not t.startswith("src/movie/")]
    bad=[i for i,(x,y) in enumerate(zip(got,intended,strict=True)) if x!=y]
    assert bad=={"image":[],"wrong28":[28,29],"wrong33":[33,34]}[label]
    print(label,bad)
    for t,b,a,base in zip(units,["src/share/flic.c",rle],["src/main/gf_text.c","src/main/gfx_fade.c"],[0x4149b0,0x4162c0]):
        def address(t):
            return int(re.search(re.escape(Path(t).name)+r" _TEXT CODE +([0-9a-f]+)",mp)[1],16)
        offsets=[address(x)-address(b) for x in (t,a)]
        want=[int(minimum(x),16)-base for x in (t,a)]
        assert (offsets!=want)==(expected.index(t) in bad)
        print(t,list(map(hex,offsets)),list(map(hex,want)))
    img=pe.PE((w/"full"/(label+".exe")).read_bytes())
    assert img.section_bytes(".idata")==pe.load().section_bytes(".idata")
for t in units:
    for field in ("path","first"):
        pins=load_json(w/"pins/inputs.json")
        if field=="path":
            pins["sources"][t+".bad"]=pins["sources"].pop(t)
        else:
            pins["sources"][t]["first"]="00417500"
        dump_json(w/"bad.json",pins)
        assert sha256_file(w/"bad.json")!=load_json(w/"pins/order.json")["inputs"]
        print("rejected by input digest",t,field)
