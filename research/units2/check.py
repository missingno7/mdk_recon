"""Recheck the scratch RLE change, held extents and reviewed runtime dependencies."""
from link import *
import gate,stable,runtime,funcmap,libscan,object_data
from pathlib import Path
w=Path(tempfile.mkdtemp(dir=lane,prefix="chk"))
state=prepare(w,True)
ctx=gate.context(state)
img,fs,db=ctx
for t,n in zip(units,("raster_triangle_clipped_","gfx_line_fade_")):
    v=units[t]
    a=int(v,16)
    try:
        funcmap.apply_uncalled_reviews(img,copy.deepcopy(fs),dict(decision="D51",evidence="units2 trial",
            entries={v:dict(end=fs[a]["end"],tu=t,public=n,unit="trial",siblings="trial")}))
    except ValueError as e: print(e)
    else: raise AssertionError
    rows,_=gate.rebuild(w/t,t,"base",ctx,{n:a})
    print([(r["name"],r["status"],r["size"],r["problems"],r["missing"]) for r in rows])
    # Trial of compare's name binding only, on a private copy. No inventory or gate changes.
    trial=copy.deepcopy(fs)
    trial[a].update(held_evidence="hypothetical",review_tu=t,review_public=n)
    for wrong in ("none","tu","public"):
        m,_=gate.compile_checked(w/t,t,"base")
        name=n
        if wrong=="public":
            name=n+"bad_"
            m.publics=[(name if x==n else x,i,o,l) for x,i,o,l in m.publics]
        r,=gate.GateComparison(m,img,trial,db,{name:a},t if wrong!="tu" else "src/main/wrong.c").reports()
        print("binding probe",wrong,r["status"],r["problems"])
        assert ("boundary needs review" in r["problems"])==(wrong!="none")
for t in (rle,*units):
    variants=collections.Counter()
    for _ in range(8):
        m,_=gate.compile_checked(w/t,t,"base")
        variants[stable.whole(m)]+=1
    print(t,variants,[(s.name,s.size,s.align) for s in m.segments if s and s.size])
    assert len(variants)==1
for t,x,append in (("src/share/flic.c",0,True),("src/main/gf_text.c",0,False),
                   (rle,1,True),("src/main/gfx_fade.c",1,False)):
    extra=(w/list(units)[x]).read_bytes()
    orig=(w/t).read_bytes()
    p=w/Path(t).name
    p.write_bytes(b"\n".join([orig,extra] if append else [extra,orig]))
    m,_=gate.compile_checked(p,t,"base")
    print("fusion",t,list(stable.functions(m))[-2:] if append else list(stable.functions(m))[:2])
p=w/"byte.c"
t=list(units)[1]
p.write_bytes((w/t).read_bytes().replace(b"screen_plot(int, int, int)",b"screen_plot(int, int, unsigned char)"))
print("byte",list(stable.functions(gate.compile_checked(p,t,"base")[0])))
e=state["tus"][rle]
rows,stamp=gate.rebuild(w/rle,rle,"base",ctx,{},data_map={n:int(v,16) for n,v in e["data_map"].items()})
print(gate.accepted(rows))
assert gate.accepted(rows)==e["functions"]
assert object_data.obligations(rows,e["functions"])==e["data"]
e["preprocessed_sha256"]=stamp["preprocessed_sha256"]
print("full in-memory gate replay",flush=True)
_,seen,_=gate.verify(state,{rle:w/rle})
assert 0x402ab8 in seen-seen.pending and 0x48420e not in seen
print("accepted",len(seen),"pending",len(seen.pending))
paths,mods,pins=runtime.extract()
bases,candidates,keys=runtime.select(img,paths,mods)
k="math387r/__mtherr"
print("scan",[(h["class"],h["va"]) for h in libscan.scan(img,paths) if h["module"]=="__mtherr"])
layout=runtime.Layout(img,mods,bases,db["matherr_"])
m=mods[k]
print(k,pins[k],m.publics,m.externs,bytes(m.segments[1].data).hex(),m.fixups)
a=0x48420e
print(img.read_va(a,5).hex(),layout.check(k,1,a),db.status["matherr_"])
for (key,i),v in layout.positions.items():
    if v<=0x492e00<v+mods[key].segments[i].size or abs(v-a)<40:
        print(key,hex(v),mods[key].segments[i].size,[r for r in layout.check(key,i,v) if r["site"]==0x492e00])
layout.matherr+=1
try: layout.check(k,1,a)
except ValueError as e: print("bad target refused",e)
else: raise AssertionError
